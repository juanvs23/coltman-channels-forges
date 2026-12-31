#!/usr/bin/env python3
"""Generate El Silbón dark-ambient music beds + eerie distant whistle via ACE-Step."""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

os.environ.setdefault("ACESTEP_API_URL", "http://127.0.0.1:8011")
sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")
import backend  # type: ignore
import pipeline  # type: ignore

OUT_DIR = Path(__file__).resolve().parent

JOBS = [
    {
        "name": "dark-ambient-llano",
        "duration": 120,
        "bpm": 62,
        "key_scale": "D minor",
        "prompt": (
            "dark ambient nocturnal plains underscore, vast empty savanna night wind, "
            "deep warm low cello drone, sparse distant muted acoustic guitar harmonics, "
            "ominous subtle mystery, slow breathing pads, instrumental background music, "
            "no vocals, no drums, minimal, cinematic folklore horror"
        ),
        "fade_in": 2.0,
        "fade_out": 2.5,
        "tags": ["el-umbral", "el-silbon", "dark-ambient", "llano"],
    },
    {
        "name": "folklore-night-minimal",
        "duration": 120,
        "bpm": 68,
        "key_scale": "A minor",
        "prompt": (
            "minimalist nocturnal Latin American folklore underscore, lonely soft plucked "
            "cuatro and nylon guitar notes with long reverb, haunting distant wooden flute "
            "breaths, melancholic quiet night crickets texture, warm dark acoustic ambiance, "
            "instrumental, no vocals, no heavy percussion, slow and intimate"
        ),
        "fade_in": 2.0,
        "fade_out": 2.5,
        "tags": ["el-umbral", "el-silbon", "folklore", "minimal"],
    },
    {
        "name": "low-drone-tension",
        "duration": 120,
        "bpm": 58,
        "key_scale": "C minor",
        "prompt": (
            "oppressive dark suspense drone underscore, deep sub bass rumble, dissonant "
            "low bowed contrabass swells, subtle distant creaking tension texture, slow "
            "creeping dread, folklore horror atmosphere, instrumental background music, "
            "no vocals, no loud drums, minimal"
        ),
        "fade_in": 2.0,
        "fade_out": 2.5,
        "tags": ["el-umbral", "el-silbon", "tension", "drone"],
    },
    {
        "name": "whistle-drone-bed",
        "duration": 90,
        "bpm": 60,
        "key_scale": "D minor",
        "prompt": (
            "eerie distant human whistling echoing across an empty dark plain at night, "
            "haunting slow mournful whistling melody ascending and falling slowly with "
            "heavy cavernous reverb, very low ominous dark drone and soft night wind "
            "underneath, chilling folklore horror atmosphere, no lyrics, no drums, sparse "
            "and ghostly"
        ),
        "fade_in": 1.5,
        "fade_out": 2.5,
        "tags": ["el-umbral", "el-silbon", "whistle", "drone"],
    },
    {
        "name": "el-silbon-whistle-solo",
        "duration": 15,
        "bpm": 60,
        "key_scale": "D minor",
        "prompt": (
            "isolated eerie distant human whistle echoing in open dark plains at night, "
            "slow ascending mournful seven-note haunting whistle call with hollow reverb "
            "and breathy wind tail, solitary ghostly whistling sound effect, no music, "
            "no drums, no instruments, no vocals"
        ),
        "fade_in": 0.4,
        "fade_out": 1.5,
        "tags": ["el-umbral", "el-silbon", "sfx", "whistle"],
    },
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta_records = []
    started = False
    try:
        print("[1/3] Starting ACE-Step backend...", flush=True)
        st = backend.start()
        started = True
        print("  start:", st.get("state") or st, flush=True)

        print("[2/3] Warming models (init_llm=True)...", flush=True)
        wm = backend.warm(init_llm=True)
        print("  warm:", wm.get("elapsed_s"), "s, vram:", wm.get("vram_delta_mib"), "MiB", flush=True)

        print("[3/3] Generating 5 tracks...", flush=True)
        for idx, job in enumerate(JOBS, start=1):
            t0 = time.monotonic()
            print(f"  -> ({idx}/{len(JOBS)}) {job['name']} ({job['duration']}s)...", flush=True)
            res = pipeline.generate(
                prompt=job["prompt"],
                lyrics="",
                duration=job["duration"],
                vocal_language="es",
                thinking=False,
                audio_format="wav",
                bpm=job["bpm"],
                key_scale=job["key_scale"],
                save_to_library=True,
                postprocess_enabled=True,
                loudness=-18.0,
                true_peak=-1.5,
                fade_in=job["fade_in"],
                fade_out=job["fade_out"],
                tags=job["tags"],
            )
            src = Path(res["path"]) if "path" in res else Path(res.get("audio_path", ""))
            if not src.is_file():
                # Inspect possible keys returned by pipeline.generate
                print(f"  WARN unexpected result keys: {list(res.keys())} -> {res}", flush=True)
                continue
            dst = OUT_DIR / f"{job['name']}.wav"
            shutil.copy2(src, dst)
            elapsed = round(time.monotonic() - t0, 1)
            print(f"     OK {dst.name} ({dst.stat().st_size // 1024} KB) in {elapsed}s", flush=True)
            meta_records.append({
                "name": job["name"],
                "file": dst.name,
                "duration_req_s": job["duration"],
                "bpm": job["bpm"],
                "key_scale": job["key_scale"],
                "prompt": job["prompt"],
                "library_source": str(src),
                "elapsed_s": elapsed,
            })

        (OUT_DIR / "meta.json").write_text(
            json.dumps(meta_records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"DONE: wrote {len(meta_records)}/{len(JOBS)} tracks to {OUT_DIR}", flush=True)
        return 0 if len(meta_records) == len(JOBS) else 1
    finally:
        if started:
            print("[cleanup] Stopping ACE-Step backend...", flush=True)
            sp = backend.stop()
            print("  stop:", sp, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
