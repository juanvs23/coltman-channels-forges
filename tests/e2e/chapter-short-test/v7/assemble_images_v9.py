#!/usr/bin/env python3
"""Assemble v9 stills (11 shot-group scenes) into v7/images-v9/scene-%02d.png.

All 11 generated fresh on moss-dmd-int8 in the dark-fantasy-animated register
(gen_images_v9.sh, seeds 8911-8921) — same subjects/compositions as the v8
approved set, animated rendering.

GRADE DEVIATION (measured, short-v9-style T3): the v8 grade (eq contrast 1.22 /
brightness -0.08 / saturation 1.00, vignette PI/3.9) was tuned for photographic
stills and crushes cel-shaded flats — on the scene-05 raw it drops mean luma
14.2 -> 1.9 (98.0% of pixels < 25) and the vampiresa silhouette, red liquid and
wall texture vanish (verified by viewing raw vs graded). The v9 grade keeps a
consistent treatment without the crush: eq contrast=1.05 / saturation=1.05
only (scene-05 raw mean luma 14.2 -> 10.5; every subject verified visible).
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "images-raw-v9"
OUT = HERE / "images-v9"
OUT.mkdir(parents=True, exist_ok=True)

FILTER = "eq=contrast=1.05:saturation=1.05"  # see grade-deviation note above

for i in range(1, 12):
    src = RAW / f"scene-{i:02d}.png"
    if not src.is_file():
        raise SystemExit(f"missing source for scene {i}: {src}")
    dst = OUT / f"scene-{i:02d}.png"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                        "-vf", FILTER, "-frames:v", "1", str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"grade failed scene {i}: {r.stderr[-800:]}")
    print(f"scene-{i:02d} <- {src.name} -> {dst.name} ({dst.stat().st_size} B)")
print("grade: eq contrast=1.05 saturation=1.05 (v8 grade measured crushing cel flats; see docstring)")
