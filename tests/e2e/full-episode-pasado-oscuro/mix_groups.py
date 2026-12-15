#!/usr/bin/env python3
"""Per-group music mix for a full episode (generalized for v2 evidence dirs).

Groups consecutive lines by their writer `music.type` intent, slices the
joined narration at the fragments manifest's exact line boundaries
(duration + authored pause, never guessed), lays each group's cue under
its span with tools/music_mix.py (the single ducking owner — explicit
--duck-db 12, pasado-oscuro envelope attack 15 / release 600), and
joins the group mixes into the final episode mix.

Group seams (v4 fix, `music-voice-fixes-v4`): the v1-v3 hard concat
(`ffmpeg -f concat -c copy`) left an audible level/bed jump at every
group seam. Each group mix except the last is now rendered 1 s long
(it runs 1 s into the next group's span, over the same narration), so
the seams are `acrossfade` crossfades of --crossfade-ms (default
1000 ms): the overlaps shorten the total by exactly the extensions,
and the final mix still equals the narration duration. Pass
--crossfade-ms 0 to reproduce the old hard concat.

Cues: by type cache (one wav per type in the cues dir, reused across
runs/episodes — the v1-v3 behaviour), or per moment with
--group-cues-dir: files named cue<i>-<type>.wav, one fresh cue per
scene group (the v4 behaviour; see gen_cues_v4.py).

Usage (defaults reproduce the v1 T8 spans; seams now crossfade):
  python3 mix_groups.py [--evidence-dir DIR] [--segmented FILE]
      [--cues-dir DIR] [--group-cues-dir DIR] [--narration FILE]
      [--out-name NAME] [--crossfade-ms MS]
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
    parser.add_argument("--group-cues-dir",
                        help="per-moment cues cue<i>-<type>.wav (overrides the type cache)")
    parser.add_argument("--narration", help="default: <evidence-dir>/narration.wav")
    parser.add_argument("--out-name", default="episodio-mezcla.wav")
    parser.add_argument("--crossfade-ms", type=int, default=1000,
                        help="seam crossfade in ms (default 1000; 0 = old hard concat)")
    args = parser.parse_args()
    if args.crossfade_ms < 0:
        raise SystemExit(f"--crossfade-ms must be >= 0, got {args.crossfade_ms}")
    crossfade_s = args.crossfade_ms / 1000.0
    group_cues_dir = Path(args.group_cues_dir).resolve() if args.group_cues_dir else None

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

    def cue_for(i: int, cue_type: str) -> Path:
        if group_cues_dir is not None:
            path = group_cues_dir / f"cue{i}-{cue_type}.wav"
            if not path.is_file():
                raise SystemExit(f"missing per-group cue for group {i} ({cue_type!r}): {path}")
            return path
        path = cues[cue_type]
        if not path.is_file():
            raise SystemExit(f"missing cached cue for type {cue_type!r}: {path}")
        return path

    total_s = groups[-1]["end"] if groups else 0.0
    mix_parts: list[Path] = []
    for i, g in enumerate(groups):
        # Seam overlap: every group but the last extends one crossfade
        # into the next span (same narration under both beds), so the
        # acrossfade below keeps the total exactly the narration.
        seg_end = g["end"]
        if crossfade_s > 0 and i < len(groups) - 1:
            seg_end = min(g["end"] + crossfade_s, total_s)
        seg = ev / f"seg{i}-{g['type']}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(narration),
             "-ss", f"{g['start']:.3f}", "-t", f"{seg_end - g['start']:.3f}", str(seg)])
        mix = ev / f"mix{i}-{g['type']}.wav"
        run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
             "--music", str(cue_for(i, g["type"])), "--narration", str(seg),
             "--out", str(mix), "--duck-db", "12",
             "--duck-attack-ms", "15", "--duck-release-ms", "600"])
        mix_parts.append(mix)
        print(f"group {i} {g['type']}: {g['start']:.3f}..{g['end']:.3f}s "
              f"(rendered to {seg_end:.3f}s) -> {mix.name}")

    out = ev / args.out_name
    if crossfade_s <= 0 or len(mix_parts) < 2:
        concat_list = ev / "concat.txt"
        concat_list.write_text("".join(f"file '{p.resolve()}'\n" for p in mix_parts), encoding="utf-8")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", str(concat_list), "-c", "copy", str(out)])
    else:
        inputs: list[str] = []
        for p in mix_parts:
            inputs += ["-i", str(p)]
        chain = "[0:a][1:a]acrossfade=d=%.3f:c1=tri:c2=tri[x1]" % crossfade_s
        prev = "x1"
        for i in range(2, len(mix_parts)):
            chain += f";[{prev}][{i}:a]acrossfade=d={crossfade_s:.3f}:c1=tri:c2=tri[x{i}]"
            prev = f"x{i}"
        run(["ffmpeg", "-y", "-v", "error", *inputs,
             "-filter_complex", chain, "-map", f"[{prev}]",
             "-c:a", "pcm_s16le", str(out)])
        print(f"seams: {len(mix_parts) - 1} acrossfades of {args.crossfade_ms} ms")
    print(f"final mix: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
