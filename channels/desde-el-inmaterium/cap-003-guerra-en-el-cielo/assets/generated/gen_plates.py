#!/usr/bin/env python3
"""Generate 10 grimdark 16:9 plates (g01-g10) for Cap 003: La Guerra en el Cielo via local coltman-images-service."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

CLI = "/mnt/1TB/IA/coltman-images-service/bin/coltman-images"
OUT_DIR = Path("/mnt/1TB/IA/video-channels/channel-studio/channels/desde-el-inmaterium/cap-003-guerra-en-el-cielo/assets/generated")

STYLE_TAIL = (
    "grimdark epic sci-fi concept art, oil painting brushwork, rich chiaroscuro lighting, "
    "obsidian iron bone and muted auric gold palette, atmospheric depth, cinematic 16:9 wide shot, "
    "no text, no watermark, no logos, no letters"
)

PLATES = [
    ("g01_dying_star_necropolis.png", 10301,
     "Colossal ancient obsidian necropolis spires under a huge sickly pale dying sun, "
     "drifting mineral ash across arid black dunes, monumental pyramidal stone tombs, harsh tragic shadows, " + STYLE_TAIL),
    ("g02_scribe_plaza_necrontyr.png", 10302,
     "Vast brutalist dark stone plaza at twilight framed by towering monoliths carved with abstract geometric lines, "
     "distant small gaunt hooded robed figures standing in silent rows under dusty amber haze, " + STYLE_TAIL),
    ("g03_biotransfer_furnaces.png", 10303,
     "Cavernous subterranean cathedral filled with colossal roaring industrial furnaces pouring molten pale emerald and gold plasma glow, "
     "dark billowing ash smoke, tiny silhouettes marching into blinding furnace light, terrifying mythic scale, " + STYLE_TAIL),
    ("g04_living_metal_legion.png", 10304,
     "Endless silent ranks of ancient tarnished dark-iron skeletal automaton soldiers standing in strict geometric formation "
     "across a barren basalt plain under a dark bruised nebula sky, cold metallic rim light, " + STYLE_TAIL),
    ("g05_wooden_amulet_metal_floor.png", 10305,
     "Intimate cinematic close-up of a single small weathered hand-carved wooden amulet resting alone on a dark scratched obsidian metal floor, "
     "soft shaft of warm fading gold dust light across cold iron surface, melancholic stillness, " + STYLE_TAIL),
    ("g06_webway_gates.png", 10306,
     "Gigantic ancient ivory bone-white alien archways suspended inside a shimmering translucent dimensional corridor "
     "of muted emerald, verdigris, and pale gold starlight mist, soaring impossible architecture, immense sense of wonder, " + STYLE_TAIL),
    ("g07_aeldari_ruined_citadel.png", 10307,
     "Shattered graceful curved ivory and tarnished gold alien spire citadel standing abandoned in dead silence "
     "atop a jagged dark cliff overlooking dead stars, drifting ash dust, melancholic overcast cosmic light, " + STYLE_TAIL),
    ("g08_immaterium_rift.png", 10308,
     "Colossal jagged dimensional rift tearing open deep black space, boiling violet crimson and dark gold psychic storm clouds, "
     "unexplained cosmic horror atmosphere, tiny dark silhouettes of ancient crescent starships tossed near the breach, " + STYLE_TAIL),
    ("g09_lone_warrior_scarred_galaxy.png", 10309,
     "Solitary ancient crowned metallic sovereign seen from behind standing motionless on a vast dark obsidian cathedral bridge deck, "
     "gazing through a monumental pointed gothic viewport at a scarred wounded spiral galaxy drifting in void darkness, " + STYLE_TAIL),
    ("g10_immaterium_archive_library.png", 10310,
     "Vast gothic cathedral archive library floating outside linear time, towering dark iron and brass bookshelves "
     "packed with ancient aged parchment codices and dark crimson wax seals, warm floating candle embers, deep obsidian shadows, " + STYLE_TAIL),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    t0 = time.time()
    for fname, seed, prompt in PLATES:
        if only and fname not in only:
            continue
        out = OUT_DIR / fname
        if out.exists() and out.stat().st_size > 100_000 and not only:
            print(f"SKIP {fname} ({out.stat().st_size // 1024} KB)")
            continue
        ts = time.time()
        print(f"GEN  {fname} (seed={seed})...", flush=True)
        res = subprocess.run(
            [CLI, "generate", "--prompt", prompt, "--width", "1536", "--height", "864",
             "--steps", "8", "--seed", str(seed), "--out", str(out)],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            print(f"FAIL {fname}: rc={res.returncode}\n{res.stderr}\n{res.stdout}", file=sys.stderr)
            return res.returncode
        dt = time.time() - ts
        sz = out.stat().st_size // 1024 if out.exists() else 0
        print(f"OK   {fname} ({sz} KB, {dt:.1f}s)", flush=True)
    print(f"DONE in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
