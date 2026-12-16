#!/usr/bin/env python3
"""S4 step 3 — loudness-match the cues, mix each group under its narration
span, join the group mixes into the full-chapter bed.

Pipeline (the v4 per-moment pattern, task parameters 2026-12-16):

  1. match: each raw ACE cue is loudness-matched PRE-DUCK to −18 LUFS by
     constant gain (loudnorm measure, gain = −18 − input_i) under a −1 dBTP
     lookahead limiter, so no group sits relatively louder merely because its
     cue happened to be mastered hotter (docs/locutor-norms.md §11). Before/
     after readings are recorded into evidence/s4/cues.json.

  2. mix: each group's matched cue is laid under ITS narration span with
     tools/music_mix.py — the single ducking owner — at the operator's
     settings: --duck-db 8 --music-gain-db -4 (bed ~30% lower so the
     narration dominates) --duck-attack-ms 15 --duck-release-ms 600 (the
     pasado-oscuro profile envelope). Each group mix except the last is
     rendered 1 s long (it runs 1 s into the next group's span over the same
     narration), so the seams are 1 s acrossfade crossfades and the total
     still equals the narration duration exactly.

  3. join: the group mixes are chained with acrossfade=d=1.000:c1=tri:c2=tri
     into evidence/musica-capitulo.wav (stereo pcm_s16le at the narration
     rate), aligned to narration-capitulo.wav.

Usage:
  python3 s4_match_mix.py            # match (skip if done) + mix + join
  python3 s4_match_mix.py --match-only
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE / "evidence"
S4 = EV / "s4"
CUES_DIR = EV / "cues"                 # raw cues (gitignored)
MATCHED_DIR = EV / "cues-matched"      # matched cues (gitignored)
NARRATION = EV / "narration-capitulo.wav"
OUT = EV / "musica-capitulo.wav"
TARGET_LUFS = -18.0
CEILING_DB = -1.0
CEILING_LIN = 10 ** (CEILING_DB / 20)
CROSSFADE_S = 1.0
DUCK_DB = "8"
MUSIC_GAIN_DB = "-4"
ATTACK_MS = "15"
RELEASE_MS = "600"


def run(cmd: list) -> None:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({r.returncode}): {' '.join(map(str, cmd))}\n"
                         f"{r.stderr[-2000:]}")
    return r


def loudnorm_measure(path: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    for opening in range(len(r.stderr) - 1, -1, -1):
        if r.stderr[opening] == "{":
            try:
                stats = json.loads(r.stderr[opening:r.stderr.rfind("}") + 1])
            except json.JSONDecodeError:
                continue
            if "input_i" in stats and "input_tp" in stats:
                return {"lufs": float(stats["input_i"]),
                        "true_peak_dbtp": float(stats["input_tp"])}
    raise SystemExit(f"loudnorm printed no stats for {path}")


def wav_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffprobe failed on {path}: {r.stderr}")
    return float(r.stdout.strip())


def match_cues(meta: list) -> None:
    MATCHED_DIR.mkdir(parents=True, exist_ok=True)
    for cue in meta:
        src = CUES_DIR / cue["file"]
        dst = MATCHED_DIR / cue["file"]
        if not dst.is_file() or "loudness_after" not in cue:
            before = loudnorm_measure(src)
            gain_db = TARGET_LUFS - before["lufs"]
            gain_lin = 10 ** (gain_db / 20)
            run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
                 f"volume={gain_lin:.6f},"
                 f"alimiter=limit={CEILING_LIN:.6f}:attack=1:release=50:"
                 f"level=false:latency=true",
                 "-ar", "48000", "-c:a", "pcm_s16le", str(dst)])
            after = loudnorm_measure(dst)
            cue["loudness_before"] = before
            cue["applied_gain_db"] = round(gain_db, 2)
            cue["loudness_after"] = after
            cue["matched_file"] = f"cues-matched/{cue['file']}"
            print(f"cue{cue['group']} {cue['type']}: {before['lufs']:.2f} LUFS "
                  f"TP {before['true_peak_dbtp']:.2f} -> gain {gain_db:+.2f} dB "
                  f"-> {after['lufs']:.2f} LUFS TP {after['true_peak_dbtp']:.2f}")
        else:
            print(f"cue{cue['group']} {cue['type']}: already matched "
                  f"({cue['loudness_after']['lufs']:.2f} LUFS)")


def mix(meta: list) -> None:
    doc = json.loads((S4 / "groups.json").read_text(encoding="utf-8"))
    groups = doc["groups"]
    total_s = doc["total_narration_s"]
    assert len(groups) == len(meta), (len(groups), len(meta))
    for g, cue in zip(groups, meta):
        assert g["id"] == cue["group"] and g["type"] == cue["type"]

    parts: list[Path] = []
    for i, g in enumerate(groups):
        # Seam overlap: every group but the last extends one crossfade into
        # the next span (same narration under both beds), so the acrossfade
        # chain keeps the total exactly the narration duration.
        seg_end = g["end"]
        if i < len(groups) - 1:
            seg_end = min(g["end"] + CROSSFADE_S, total_s)
        seg = S4 / f"seg{i}-{g['type']}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(NARRATION),
             "-ss", f"{g['start']:.3f}", "-t", f"{seg_end - g['start']:.3f}",
             str(seg)])
        mixp = S4 / f"mix{i}-{g['type']}.wav"
        r = run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
                 "--music", str(MATCHED_DIR / cue["file"]),
                 "--narration", str(seg), "--out", str(mixp),
                 "--duck-db", DUCK_DB, "--music-gain-db", MUSIC_GAIN_DB,
                 "--duck-attack-ms", ATTACK_MS, "--duck-release-ms", RELEASE_MS])
        parts.append(mixp)
        print(f"group {i} {g['type']} lines {g['first_line']}-{g['last_line']}: "
              f"{g['start']:.3f}..{seg_end:.3f}s -> {mixp.name}")
        print("   ", r.stderr.strip().splitlines()[-1] if r.stderr else "")

    inputs: list = []
    for p in parts:
        inputs += ["-i", str(p)]
    chain = "[0:a][1:a]acrossfade=d=%.3f:c1=tri:c2=tri[x1]" % CROSSFADE_S
    prev = "x1"
    for i in range(2, len(parts)):
        chain += (f";[{prev}][{i}:a]acrossfade=d={CROSSFADE_S:.3f}"
                  f":c1=tri:c2=tri[x{i}]")
        prev = f"x{i}"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", chain,
         "-map", f"[{prev}]", "-c:a", "pcm_s16le", str(OUT)])

    out_dur = wav_duration(OUT)
    delta = out_dur - total_s
    print(f"final bed: {OUT} ({out_dur:.6f}s vs narration {total_s:.6f}s, "
          f"delta {delta:+.6f}s; seams: {len(parts) - 1} x {CROSSFADE_S:.0f}s "
          f"acrossfade)")
    if abs(delta) > 0.05:
        raise SystemExit(f"duration mismatch: bed {out_dur:.6f}s vs narration "
                         f"{total_s:.6f}s (|delta| > 0.05 s)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--match-only", action="store_true")
    args = ap.parse_args()

    meta = json.loads((S4 / "cues.json").read_text(encoding="utf-8"))
    if len(meta) != json.loads((S4 / "groups.json").read_text(encoding="utf-8"))["group_count"]:
        raise SystemExit(f"cues.json has {len(meta)} entries, expected the group count")
    match_cues(meta)
    (S4 / "cues.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.match_only:
        return 0
    mix(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())