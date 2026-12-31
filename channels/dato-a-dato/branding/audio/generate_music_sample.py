#!/usr/bin/env python3
"""Generate 2 instrumental music-bed candidates for Dato vs Dato via ACE-Step.

Always calls backend.stop() in finally so the 8 GB RTX 4060 VRAM is freed.
Run with: /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python generate_music_sample.py
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")

import backend  # noqa: E402
import pipeline  # noqa: E402

HERE = Path(__file__).resolve().parent
MUSIC_OUT = HERE / "music"
MUSIC_OUT.mkdir(parents=True, exist_ok=True)

CANDIDATES = [
    {
        "slug": "laboratorio-curioso-a",
        "label": "A — Pizzicato & Marimba (curiosidad investigativa, 108 BPM, Re menor / Fa mayor)",
        "prompt": (
            "curious modern science explainer underscore, light pizzicato strings, "
            "warm wooden marimba arpeggios, soft muted analog bass pulse, subtle "
            "brushed hi-hat groove, clever investigative atmosphere, clean spacious "
            "midrange leaving room for narration, steady energy without harsh peaks, "
            "instrumental background music, no vocals, no lyrics, no choirs, "
            "no heavy brass, no horror drone, no medieval instruments, no folk instruments"
        ),
        "bpm": 108,
        "key_scale": "F major",
        "duration": 60,
    },
    {
        "slug": "laboratorio-curioso-b",
        "label": "B — Synth-Lab Minimal (laboratorio oscuro moderno, 114 BPM, Sol mayor)",
        "prompt": (
            "sleek minimalist science lab underscore, warm plucked analog synth "
            "arpeggios, soft glassy electric piano chords, subtle crisp rimshot and "
            "light shaker pulse, thoughtful discovery mood, clean modern dark-mode "
            "tech elegance, spacious midrange for spoken voiceover, steady unobtrusive "
            "bed, instrumental background music, no vocals, no lyrics, no choirs, "
            "no heavy brass, no aggressive drops, no horror dread, no folk instruments"
        ),
        "bpm": 114,
        "key_scale": "G major",
        "duration": 60,
    },
]


def main() -> int:
    results = []
    try:
        print("Booting ACE-Step backend...", flush=True)
        boot = backend.start()
        print("BOOT:", json.dumps(boot, ensure_ascii=False), flush=True)

        print("Warming ACE-Step models...", flush=True)
        warm = backend.warm()
        print("WARM:", json.dumps(warm, ensure_ascii=False), flush=True)

        for cand in CANDIDATES:
            dst_wav = MUSIC_OUT / f"{cand['slug']}-60s.wav"
            if dst_wav.exists() and dst_wav.stat().st_size > 1_000_000:
                print(f"SKIPPING {cand['slug']} (exists: {dst_wav})", flush=True)
                results.append({
                    "slug": cand["slug"],
                    "label": cand["label"],
                    "copied_wav": str(dst_wav),
                    "skipped": "exists",
                    "bpm": cand["bpm"],
                    "key_scale": cand["key_scale"],
                    "prompt": cand["prompt"],
                })
                continue
            t0 = time.time()
            print(f"Generating {cand['slug']}...", flush=True)
            res = pipeline.generate(
                prompt=cand["prompt"],
                lyrics="",
                duration=cand["duration"],
                vocal_language="unknown",
                thinking=True,
                audio_format="wav",
                batch_size=1,
                bpm=cand["bpm"],
                key_scale=cand["key_scale"],
                time_signature="4/4",
                save_to_library=True,
                postprocess_enabled=True,
                loudness=-18.0,
                true_peak=-1.0,
                fade_in=0.5,
                fade_out=1.5,
                tags=["dato-a-dato", "laboratorio-curioso", cand["slug"]],
            )
            song = res["songs"][0]
            src_wav = Path(song["audio_file"])
            shutil.copy2(src_wav, dst_wav)
            rec = {
                "slug": cand["slug"],
                "label": cand["label"],
                "library_wav": str(src_wav),
                "copied_wav": str(dst_wav),
                "elapsed_s": round(time.time() - t0, 1),
                "bpm": cand["bpm"],
                "key_scale": cand["key_scale"],
                "seed": song.get("seed"),
                "postprocess": song.get("postprocess"),
                "prompt": cand["prompt"],
            }
            results.append(rec)
            print("DONE:", json.dumps(rec, ensure_ascii=False), flush=True)

        (MUSIC_OUT / "manifest.json").write_text(
            json.dumps(results, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return 0
    finally:
        print("Shutting down ACE-Step backend...", flush=True)
        try:
            stop = backend.stop()
            print("STOP:", json.dumps(stop, ensure_ascii=False), flush=True)
        except Exception as exc:
            print(f"STOP ERROR: {exc}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
