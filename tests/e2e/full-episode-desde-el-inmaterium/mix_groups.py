#!/usr/bin/env python3
"""Per-group music mix for a full episode (generalized for v2 evidence dirs).

Groups consecutive lines by their writer `music.type` intent, slices the
joined narration at the fragments manifest's exact line boundaries
(duration + authored pause, never guessed), lays each group's cue under
its span with tools/music_mix.py (the single ducking owner — explicit
--duck-db 12, pasado-oscuro envelope attack 15 / release 600), and
concatenates the group mixes in order into the final episode mix.

Cue cache by type: the cues dir carries one wav per type (reused across
runs/episodes; suspense-dark is the existing suspenso-v1 lineage).

Usage (defaults reproduce the v1 T8 run):
  python3 mix_groups.py [--evidence-dir DIR] [--segmented FILE]
      [--cues-dir DIR] [--narration FILE] [--out-name NAME]
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("$", " ".join(cmd), "\n", r.stderr[-1500:] if r.stderr else "", file=sys.stderr)
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({r.returncode}): {' '.join(cmd)}\n{r.stderr[-2000:]}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--evidence-dir", default=str(HERE / "evidence"))
    parser.add_argument("--segmented", default=str(HERE / "segmented.yaml"))
    parser.add_argument("--cues-dir", help="default: <evidence-dir>/cues")
    parser.add_argument("--narration", help="default: <evidence-dir>/narration.wav")
    parser.add_argument("--out-name", default="episodio-mezcla.wav")
    args = parser.parse_args()

    ev = Path(args.evidence_dir).resolve()
    cues_dir = Path(args.cues_dir).resolve() if args.cues_dir else ev / "cues"
    narration = Path(args.narration).resolve() if args.narration else ev / "narration.wav"
    cues = {t: cues_dir / f"{t}.wav" for t in
            ("neutral-bed", "tension", "suspense-dark", "calm-resolve")}

    manifest = json.loads((ev / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    import yaml
    lines = yaml.safe_load(Path(args.segmented).read_text(encoding="utf-8"))["lines"]

    # Exact line spans on the joined narration timeline.
    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"]))
        t += dur

    # Group consecutive lines by cue type.
    groups: list[dict] = []
    for start, end, cue_type in spans:
        if groups and groups[-1]["type"] == cue_type:
            groups[-1]["end"] = end
        else:
            groups.append({"start": start, "end": end, "type": cue_type})

    for cue_type, cue_path in cues.items():
        if any(g["type"] == cue_type for g in groups) and not cue_path.is_file():
            raise SystemExit(f"missing cached cue for type {cue_type!r}: {cue_path}")

    mix_parts: list[Path] = []
    for i, g in enumerate(groups):
        seg = ev / f"seg{i}-{g['type']}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(narration),
             "-ss", f"{g['start']:.3f}", "-t", f"{g['end'] - g['start']:.3f}", str(seg)])
        mix = ev / f"mix{i}-{g['type']}.wav"
        run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
             "--music", str(cues[g["type"]]), "--narration", str(seg),
             "--out", str(mix), "--duck-db", "12",
             "--duck-attack-ms", "15", "--duck-release-ms", "600"])
        mix_parts.append(mix)
        print(f"group {i} {g['type']}: {g['start']:.3f}..{g['end']:.3f}s -> {mix.name}")

    concat_list = ev / "concat.txt"
    concat_list.write_text("".join(f"file '{p.resolve()}'\n" for p in mix_parts), encoding="utf-8")
    out = ev / args.out_name
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat_list), "-c", "copy", str(out)])
    print(f"final mix: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
