#!/usr/bin/env python3
"""Assemble v7 stills (11 shot-group scenes) into v7/images/scene-%02d.png.

New (moss-dmd-int8 production model, gen_images_v7.sh): 01 vampiresa portrait,
02 moonlit courtyard, 03 empty-beds corridor, 04 hearth kitchen, 05 manuscript
+ red wax seal, 06 notary table + red wax seal.
Reused era-clean (content matches the new beats): 07 raid gate <- v5 scene-06
(armed entry, night courtyard); 08 tribunal <- v5 scene-08 (candle table,
sealed act); 09 library <- v6 prologo scene-07; 10 witness/empty chair <- v5
scene-09 (regenerated peasant witness, hand raised, empty chair); 11 silent
castle <- v6 prologo scene-08 (v5 scene-12 dark tower).

Every still gets the stronger v7 grade (vs v5 eq contrast 1.12 / brightness
-0.06 / saturation 0.92, vignette PI/4.2): contrast 1.22 / brightness -0.08 /
saturation 1.00, vignette PI/3.9.
"""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = HERE / "images-raw"
OUT = HERE / "images"
OUT.mkdir(parents=True, exist_ok=True)

V5 = ROOT / "tests/e2e/full-chapter-bathory/evidence/v5/images"
V6 = ROOT / "tests/e2e/chapter-short-test/prologo/images"
SOURCES = {
    1: RAW / "scene-01.png", 2: RAW / "scene-02.png", 3: RAW / "scene-03.png",
    4: RAW / "scene-04.png",
    # v7.1 (operator correction): scene-05 basin tableau take1 (seed 8741,
    # empty stone basin + dark red liquid, silhouette at drape) supersedes
    # the v7 take-3 plain sealed book. See gen_images_v71.sh.
    5: RAW / "v71-takes" / "take1.png", 6: RAW / "scene-06.png",
    7: V5 / "scene-06.png", 8: V5 / "scene-08.png", 9: V6 / "scene-07.png",
    10: V5 / "scene-09.png", 11: V6 / "scene-08.png",
}
FILTER = "eq=contrast=1.22:brightness=-0.08:saturation=1.00,vignette=PI/3.9"

for i, src in SOURCES.items():
    if not src.is_file():
        raise SystemExit(f"missing source for scene {i}: {src}")
    dst = OUT / f"scene-{i:02d}.png"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                        "-vf", FILTER, "-frames:v", "1", str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"grade failed scene {i}: {r.stderr[-800:]}")
    print(f"scene-{i:02d} <- {src} -> {dst.name} ({dst.stat().st_size} B)")
print("grade: eq contrast=1.22 brightness=-0.08 saturation=1.00, vignette=PI/3.9 "
      "(v5: 1.12/-0.06/0.92, PI/4.2)")
