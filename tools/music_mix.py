"""tools/music_mix.py — lay a generated music cue under a narration waveform.

Usage:
    python3 tools/music_mix.py --music <cue.wav> --narration <voice.wav> --out <mix.wav> \\
        --duck-db <positive dB> [--target-duration <seconds>] [--music-gain-db <dB>] \\
        [--ceiling-db <dBTP>] [--target-lufs <LUFS>] [--fade-in <s>] [--fade-out <s>] \\
        [--duck-ratio <n>] [--duck-attack-ms <ms>] [--duck-release-ms <ms>]

The narration is authoritative: it is never time-stretched, trimmed except to an
explicitly requested `--target-duration`, or faded. The music adapts to it:

    1. the cue is looped with a hard seam (`-stream_loop`, trimmed to the target
       length) — there is NO crossfade at the join, so choose a cue whose end
       meets its head cleanly, or generate one at least as long as the target;
    2. the looped music is sidechain-ducked by the narration
       (`sidechaincompress`, RMS detection). `--duck-db` is a REQUIRED positive
       depth in dB (12 means "12 dB under the voice at the narration's measured
       active level", not −12). The compressor threshold is derived from that
       depth, the ratio (`--duck-ratio`, default 10) and the narration's gated
       integrated loudness measured with ffmpeg's `loudnorm`; the derivation is
       printed on stderr so the mapping is auditable, never silent. Attack and
       release default to 20 ms / 250 ms and accept the profile's declared
       `audio.ducking.attack` / `.release` values when a craft passes them;
    3. the music bed fades in/out at its own ends (`--fade-in` default 0.5 s,
       `--fade-out` default 1.0 s; both applied to the music only);
    4. voice and bed are summed without `amix` normalisation, then loudness is
       normalised in a deterministic two-pass way: the mix is rendered once to
       float, its integrated loudness and true peak are measured, and a constant
       gain toward `--target-lufs` (default −18 LUFS, the voice-forge convention)
       is applied in the second render. If that gain would push the measured
       true peak past `--ceiling-db` (default −1.0 dBTP), the ceiling wins, the
       gain is capped, the shortfall is reported on stderr, and a lookahead
       limiter (`latency` compensated, so narration timing does not shift) at
       the same ceiling guards the result.

Output format: stereo WAV (`pcm_s16le`) at the NARRATION input's sample rate.
The narration rate is canonical (ACE cues arrive at 48 kHz, IndexTTS voices at
22050 Hz): the music is resampled to it, and a mono narration is duplicated to
stereo rather than the bed being collapsed to mono.

This tool is the single ducking owner. A caller places the finished mix as-is;
no hand gain ride belongs in a timeline on top of it.

It calls ffmpeg/ffprobe only. It calls no model and decides no taste.

Exit codes: 0 the mix is written · 1 refused (an invalid parameter value, or an
output path that would overwrite an input) · 2 an input is unreadable, is not
audio, or an ffmpeg/ffprobe run failed.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path


class Refused(Exception):
    pass


class Unreadable(Exception):
    pass


def _run(cmd: list[str], what: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True)
    except OSError as error:
        raise Unreadable(f"{what}: cannot run {cmd[0]}: {error}") from error


def _probe(path: Path) -> dict:
    result = _run(
        ["ffprobe", "-hide_banner", "-v", "error", "-show_entries",
         "stream=codec_type,sample_rate,channels", "-show_entries", "format=duration",
         "-of", "json", str(path)],
        f"probe {path}")
    if result.returncode != 0:
        raise Unreadable(f"{path}: ffprobe failed: {result.stderr.strip()[-500:]}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise Unreadable(f"{path}: ffprobe output is not JSON: {error}") from error
    audio = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not audio:
        raise Unreadable(f"{path}: no audio stream")
    try:
        rate = int(audio[0]["sample_rate"])
        duration = float(data["format"]["duration"])
    except (KeyError, TypeError, ValueError) as error:
        raise Unreadable(f"{path}: probe lacks a sample rate or duration: {error}") from error
    if rate <= 0 or duration <= 0:
        raise Unreadable(f"{path}: probe reports a non-positive rate or duration")
    return {"sample_rate": rate, "duration": duration, "channels": audio[0].get("channels")}


def _loudnorm_stats(path: Path, what: str) -> dict:
    result = _run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json",
         "-f", "null", "-"],
        f"measure {what}")
    if result.returncode != 0:
        raise Unreadable(f"{what} {path}: loudness measurement failed: "
                         f"{result.stderr.strip()[-500:]}")
    # the stats block is the last JSON object ffmpeg prints; scan backwards for it
    for opening in range(len(result.stderr) - 1, -1, -1):
        if result.stderr[opening] == "{":
            try:
                stats = json.loads(result.stderr[opening:result.stderr.rfind("}") + 1])
            except (json.JSONDecodeError, ValueError):
                continue
            if "input_i" in stats and "input_tp" in stats:
                return stats
    raise Unreadable(f"{what} {path}: loudnorm printed no statistics")


def _db_to_linear(db: float) -> float:
    return 10 ** (db / 20.0)


def _fmt(value: float) -> str:
    return f"{value:.6f}"


def build_and_render(args: argparse.Namespace) -> dict:
    music = Path(args.music)
    narration = Path(args.narration)
    out = Path(args.out)
    for path, what in ((music, "music"), (narration, "narration")):
        if not path.is_file():
            raise Unreadable(f"{what} {path}: no such file")
    if out.resolve() in (music.resolve(), narration.resolve()):
        raise Refused("--out would overwrite an input; name a different mix file")
    if out.parent != Path(".") and not out.parent.is_dir():
        raise Unreadable(f"output directory {out.parent}: no such directory")

    narr_info = _probe(narration)
    music_info = _probe(music)
    sample_rate = narr_info["sample_rate"]
    target = args.target_duration if args.target_duration is not None else narr_info["duration"]
    if args.fade_in + args.fade_out >= target:
        raise Refused(f"--fade-in ({args.fade_in}s) + --fade-out ({args.fade_out}s) must be "
                      f"shorter than the target duration ({target}s)")

    narr_stats = _loudnorm_stats(narration, "narration")
    reference_db = float(narr_stats["input_i"])
    if not math.isfinite(reference_db) or reference_db <= -69.0:
        raise Refused("the narration measures as silence (gated integrated loudness "
                      f"{narr_stats['input_i']} LUFS); a ducking reference level is undefined")
    excess_for_depth = args.duck_db / (1.0 - 1.0 / args.duck_ratio)
    threshold_db = reference_db - excess_for_depth
    threshold = _db_to_linear(threshold_db)
    clamped = ""
    if threshold < 0.001:
        threshold, clamped = 0.001, " (clamped to the ffmpeg minimum; achieved depth will exceed --duck-db)"
    elif threshold > 1.0:
        threshold, clamped = 1.0, " (clamped to 1.0; achieved depth will fall short of --duck-db)"

    fade_out_start = target - args.fade_out
    filter_complex = (
        f"[0:a]aresample={sample_rate},aformat=channel_layouts=stereo,"
        f"volume={_fmt(_db_to_linear(args.music_gain_db))}[musicraw];"
        f"[1:a]aresample={sample_rate},aformat=channel_layouts=stereo,asplit=2[narr][keyraw];"
        f"[keyraw]apad,atrim=0:{_fmt(target)},asetpts=N/SR/TB[key];"
        f"[musicraw][key]sidechaincompress=threshold={_fmt(threshold)}:ratio={_fmt(args.duck_ratio)}:"
        f"attack={_fmt(args.duck_attack_ms)}:release={_fmt(args.duck_release_ms)}:"
        f"detection=rms:makeup=1[ducked];"
        f"[ducked]afade=t=in:st=0:d={_fmt(args.fade_in)},"
        f"afade=t=out:st={_fmt(fade_out_start)}:d={_fmt(args.fade_out)},"
        f"atrim=0:{_fmt(target)},asetpts=N/SR/TB[music];"
        f"[narr]apad,atrim=0:{_fmt(target)},asetpts=N/SR/TB[narrtrim];"
        f"[music][narrtrim]amix=inputs=2:normalize=0:dropout_transition=0,"
        f"atrim=0:{_fmt(target)},asetpts=N/SR/TB[out]"
    )

    with tempfile.TemporaryDirectory(prefix="music_mix_") as tmp:
        intermediate = Path(tmp) / "mix_float.wav"
        first = _run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-stream_loop", "-1", "-i", str(music), "-i", str(narration),
             "-filter_complex", filter_complex, "-map", "[out]",
             "-ar", str(sample_rate), "-ac", "2", "-c:a", "pcm_f32le", str(intermediate)],
            "render mix (pass 1)")
        if first.returncode != 0:
            raise Unreadable(f"ffmpeg pass 1 failed: {first.stderr.strip()[-800:]}")

        mix_stats = _loudnorm_stats(intermediate, "mix")
        integrated = float(mix_stats["input_i"])
        true_peak = float(mix_stats["input_tp"])
        if not math.isfinite(integrated) or integrated <= -69.0:
            raise Refused("the rendered mix measures as silence; nothing to normalise")
        gain_db = args.target_lufs - integrated
        ceiling_headroom = args.ceiling_db - true_peak
        ceiling_binds = gain_db > ceiling_headroom
        if ceiling_binds:
            gain_db = ceiling_headroom

        second_filter = (
            f"[0:a]volume={_fmt(_db_to_linear(gain_db))},"
            f"alimiter=limit={_fmt(_db_to_linear(args.ceiling_db))}:attack=1:release=50:"
            f"level=false:latency=true,"
            f"atrim=0:{_fmt(target)},asetpts=N/SR/TB[out]"
        )
        second = _run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(intermediate), "-filter_complex", second_filter, "-map", "[out]",
             "-ar", str(sample_rate), "-ac", "2", "-c:a", "pcm_s16le", str(out)],
            "render mix (pass 2)")
        if second.returncode != 0:
            raise Unreadable(f"ffmpeg pass 2 failed: {second.stderr.strip()[-800:]}")

    return {
        "sample_rate": sample_rate,
        "target_duration": target,
        "music_duration": music_info["duration"],
        "narration_lufs": reference_db,
        "duck_threshold": threshold,
        "duck_threshold_note": clamped,
        "mix_lufs_before_gain": integrated,
        "mix_true_peak_before_gain": true_peak,
        "applied_gain_db": gain_db,
        "ceiling_binds": ceiling_binds,
    }


def _positive_depth(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"--duck-db takes a number, got {text!r}")
    if not 0.0 < value <= 40.0:
        raise argparse.ArgumentTypeError(
            "--duck-db is a POSITIVE depth in dB (12 means 12 dB under the voice); "
            f"got {value}")
    return value


def _bounded(name: str, low: float, high: float):
    def check(text: str) -> float:
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{name} takes a number, got {text!r}")
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"{name} must be within {low}..{high}, got {value}")
        return value
    return check


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="music_mix.py",
        description="Loop/extend a music cue under a narration wav, sidechain-duck it "
                    "by the narration, and loudness-normalise the mix. Narration timing "
                    "is authoritative and never stretched; output is stereo at the "
                    "narration sample rate. See the module docstring for the contract.",
        epilog="Defaults: --target-duration = narration duration · --music-gain-db 0.0 · "
               "--ceiling-db -1.0 · --target-lufs -18.0 · --fade-in 0.5 s · --fade-out 1.0 s · "
               "--duck-ratio 10 · --duck-attack-ms 20 · --duck-release-ms 250. "
               "--duck-db has NO default: it must be stated on every call.")
    p.add_argument("--music", required=True, help="ACE-generated cue wav, any length (looped)")
    p.add_argument("--narration", required=True, help="voice track wav (authoritative timing)")
    p.add_argument("--out", required=True, help="mixed wav to write (must not overwrite an input)")
    p.add_argument("--duck-db", required=True, type=_positive_depth,
                   help="ducking depth under the voice in positive dB at the narration's "
                        "measured active level (required, no default)")
    p.add_argument("--target-duration", type=float, default=None,
                   help="output length in seconds (default: the narration duration)")
    p.add_argument("--music-gain-db", type=_bounded("--music-gain-db", -48.0, 24.0), default=0.0,
                   help="constant gain on the music bed in dB (default 0.0)")
    p.add_argument("--ceiling-db", type=_bounded("--ceiling-db", -24.0, 0.0), default=-1.0,
                   help="true-peak ceiling in dBTP (default -1.0)")
    p.add_argument("--target-lufs", type=_bounded("--target-lufs", -36.0, -5.0), default=-18.0,
                   help="integrated loudness target in LUFS (default -18.0)")
    p.add_argument("--fade-in", type=_bounded("--fade-in", 0.0, 60.0), default=0.5,
                   help="music fade-in seconds (default 0.5)")
    p.add_argument("--fade-out", type=_bounded("--fade-out", 0.0, 60.0), default=1.0,
                   help="music fade-out seconds (default 1.0)")
    p.add_argument("--duck-ratio", type=_bounded("--duck-ratio", 1.5, 20.0), default=10.0,
                   help="sidechain compressor ratio used to derive the threshold (default 10)")
    p.add_argument("--duck-attack-ms", type=_bounded("--duck-attack-ms", 1.0, 2000.0), default=20.0,
                   help="sidechain attack in ms (default 20; profile audio.ducking.attack fits here)")
    p.add_argument("--duck-release-ms", type=_bounded("--duck-release-ms", 1.0, 9000.0), default=250.0,
                   help="sidechain release in ms (default 250; profile audio.ducking.release fits here)")
    return p


def main(argv: list[str]) -> int:
    args = parser().parse_args(argv)
    if args.target_duration is not None and args.target_duration <= 0:
        print(f"REFUSED: --target-duration must be positive, got {args.target_duration}",
              file=sys.stderr)
        return 1
    try:
        report = build_and_render(args)
    except Refused as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1
    except Unreadable as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    print(
        f"music_mix: music {report['music_duration']:.2f}s fitted to {report['target_duration']:.2f}s; "
        f"duck threshold {_fmt(report['duck_threshold'])} "
        f"(narration reference {report['narration_lufs']:.2f} LUFS"
        f"{report['duck_threshold_note']}); "
        f"mix was {report['mix_lufs_before_gain']:.2f} LUFS / TP {report['mix_true_peak_before_gain']:.2f} dBTP; "
        f"applied {_fmt(report['applied_gain_db'])} dB toward target"
        + (" (ceiling binds: loudness undershoots the target rather than exceeding the ceiling)"
           if report["ceiling_binds"] else "")
        + f"; wrote {args.out} (stereo, {report['sample_rate']} Hz)",
        file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))