#!/usr/bin/env python3
"""Reusable audio mixer & timing builder for En Contexto.

Takes a voice-forge `fragments_<name>/manifest.json` + joined `<name>-voices.wav`,
builds seamless crossfade-looped music beds per scene (`electronica-downtempo`,
`electronica-suave-4x4`, `electronica-sobria`, `epica-crisis-a`, `epica-crisis-b`),
applies `tools/music_mix.py` rules (bed_db: -6, music_gain_db: -10.46, -18 LUFS-I),
adds subtle factory SFX cues, and exports `timings.json`, `words.json`, and `subtitles.srt`.
"""

from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
MUSIC_MAP = {
    "electronica-downtempo": REPO_ROOT / "channels/dato-a-dato/branding/audio/music/electronica-suave-b-60s.wav",
    "electronica-suave-4x4": REPO_ROOT / "channels/dato-a-dato/branding/audio/music/electronica-suave-a-60s.wav",
    "electronica-sobria": REPO_ROOT / "channels/dato-a-dato/branding/audio/music/electronica-sobria-60s.wav",
    "epica-crisis-a": REPO_ROOT / "channels/en-contexto/branding/audio/music/epica-crisis-a-60s.wav",
    "epica-crisis-b": REPO_ROOT / "channels/en-contexto/branding/audio/music/epica-crisis-b-60s.wav",
    "epica-estridente": REPO_ROOT / "tests/e2e/voz-canal-v2/evidence/music/pasado-epica-estridente-60s.wav",
}
SFX_DIR = REPO_ROOT / "assets/sfx"


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _build_seamless_loop(src_wav: Path, target_s: float, out_wav: Path, xfade_s: float = 2.0) -> None:
    """Create a click-free stereo 48 kHz looped music bed covering target_s."""
    dur = _wav_duration(src_wav)
    step = max(10.0, dur - xfade_s)
    copies = max(2, int(target_s / step) + 2)
    # Build pairwise acrossfade chain via ffmpeg filter_complex
    inputs = []
    for _ in range(copies):
        inputs.extend(["-i", str(src_wav)])
    filters = []
    prev = "[0:a]"
    for i in range(1, copies):
        nxt = f"[a{i}]"
        filters.append(f"{prev}[{i}:a]acrossfade=d={xfade_s}:c1=tri:c2=tri{nxt}")
        prev = nxt
    filters.append(f"{prev}atrim=0:{target_s:.3f},asetpts=PTS-STARTPTS[out]")
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "48000", "-ac", "2", str(out_wav)],
        check=True, capture_output=True,
    )


def _compute_timings(manifest: dict, lines: list[dict], voice_wav: Path) -> tuple[list[dict], list[list[dict]], float]:
    """Compute per-line start/end + weighted word karaoke timings aligned to real voice WAV."""
    frags = manifest.get("fragments") or manifest.get("lines") or []
    assert len(frags) == len(lines), f"manifest fragments ({len(frags)}) != script lines ({len(lines)})"
    total_wav_s = _wav_duration(voice_wav)
    raw_items = []
    cursor = 0.0
    for fr, ln in zip(frags, lines):
        raw_f = Path(fr.get("file") or fr.get("path") or "")
        p = raw_f if raw_f.is_file() else (voice_wav.parent / f"fragments_{voice_wav.stem.removesuffix('-voices')}" / raw_f.name)
        if not p.is_file():
            dur = float(fr.get("duration_s") or fr.get("duration") or 0.0)
        else:
            dur = _wav_duration(p)
        pause_s = float(ln.get("pause_after_ms", fr.get("pause_after_ms", 450))) / 1000.0
        raw_items.append({"id": ln.get("id"), "dur": dur, "pause": pause_s, "start": cursor, "end": cursor + dur})
        cursor += dur + pause_s

    scale = total_wav_s / max(0.01, cursor)
    items = []
    words_lines = []
    for it, ln in zip(raw_items, lines):
        s = it["start"] * scale
        e = it["end"] * scale
        items.append({
            "id": ln.get("id"),
            "scene": ln.get("scene"),
            "start_s": round(s, 3),
            "end_s": round(e, 3),
            "duration_s": round(e - s, 3),
            "pause_after_ms": int(ln.get("pause_after_ms", 450)),
            "text": ln["text"],
        })
        toks = str(ln["text"]).split()
        weights = [max(1, len(w.strip(".,;:!?¡¿«»\"'()"))) for w in toks]
        wsum = float(sum(weights) or 1)
        wc = s
        wlist = []
        span = max(0.05, e - s)
        for tok, wt in zip(toks, weights):
            wd = span * (wt / wsum)
            wlist.append({"w": tok, "s": round(wc, 3), "e": round(wc + wd, 3)})
            wc += wd
        words_lines.append(wlist)
    return items, words_lines, total_wav_s


def build_mix(
    ep_dir: Path,
    name: str,
    seg_yaml: Path,
    bed_name: str = "electronica-downtempo",
    sfx_events: list[tuple[float, str, float]] | None = None,
) -> Path:
    audio_dir = ep_dir / "audio"
    frags_dir = audio_dir / f"fragments_{name}"
    voice_wav = audio_dir / f"{name}-voices.wav"
    manifest = json.loads((frags_dir / "manifest.json").read_text(encoding="utf-8"))
    doc = yaml.safe_load(seg_yaml.read_text(encoding="utf-8"))
    lines = doc["lines"]

    items, words_lines, total_s = _compute_timings(manifest, lines, voice_wav)
    # Write authoritative timings, karaoke words, and SRT sidecar
    (audio_dir / f"{name}-timings.json").write_text(
        json.dumps({"name": name, "duration_s": round(total_s, 3), "items": items}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (audio_dir / f"{name}-words.json").write_text(
        json.dumps({"name": name, "lines": words_lines}, ensure_ascii=False),
        encoding="utf-8",
    )
    srt_rows = []
    for idx, it in enumerate(items, 1):
        srt_rows.append(f"{idx}\n{_fmt_srt_time(it['start_s'])} --> {_fmt_srt_time(it['end_s'])}\n{it['text']}\n")
    (audio_dir / f"{name}.srt").write_text("\n".join(srt_rows), encoding="utf-8")

    # Build seamless looped bed & run official tools/music_mix.py (bed_db: -6, music_gain_db: -10.46)
    bed_src = MUSIC_MAP[bed_name]
    loop_bed = audio_dir / f"_{name}-bed-loop.wav"
    _build_seamless_loop(bed_src, total_s + 1.5, loop_bed, xfade_s=2.0)

    mixed_wav = audio_dir / f"{name}-voicemusic.wav"
    master_wav = audio_dir / f"{name}-master.wav"
    subprocess.run(
        [
            "python3", str(REPO_ROOT / "tools/music_mix.py"),
            "--music", str(loop_bed),
            "--narration", str(voice_wav),
            "--out", str(mixed_wav),
            "--duck-db", "6",
            "--duck-ratio", "5",
            "--duck-attack-ms", "15",
            "--duck-release-ms", "600",
            "--music-gain-db", "-10.46",
            "--target-lufs", "-18",
            "--ceiling-db", "-1.0",
        ],
        check=True,
    )
    loop_bed.unlink(missing_ok=True)

    # Layer optional subtle factory SFX cues cleanly with ffmpeg adelay+amix
    valid_cues = [(t, SFX_DIR / fn, g) for (t, fn, g) in (sfx_events or []) if (SFX_DIR / fn).is_file()]
    if valid_cues:
        inputs = ["-i", str(mixed_wav)]
        fparts = []
        mix_labels = ["[0:a]"]
        for i, (at_s, sfx_path, gain_db) in enumerate(valid_cues, 1):
            inputs.extend(["-i", str(sfx_path)])
            delay_ms = max(0, int(round(at_s * 1000)))
            fparts.append(f"[{i}:a]volume={gain_db}dB,aresample=48000,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms}[s{i}]")
            mix_labels.append(f"[s{i}]")
        fparts.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0:duration=first,"
            f"alimiter=limit=0.891:level=disabled[out]"
        )
        subprocess.run(
            ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fparts), "-map", "[out]", "-ar", "48000", "-ac", "2", str(master_wav)],
            check=True, capture_output=True,
        )
    else:
        mixed_wav.replace(master_wav)
    if mixed_wav.exists() and master_wav.exists() and mixed_wav != master_wav:
        mixed_wav.unlink(missing_ok=True)

    print(f"BUILT {master_wav.name}: {total_s:.2f}s | {len(items)} lines | bed={bed_name} | sfx={len(valid_cues)}")
    return master_wav


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit("Usage: build_audio_mix.py <ep-dir> <name> <seg-yaml> [bed-name]")
    build_mix(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "electronica-downtempo")
