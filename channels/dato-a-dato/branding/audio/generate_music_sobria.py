#!/usr/bin/env python3
"""Generate a sober, dark-neutral minimal electronic underscore (D minor, 72 BPM)
for serious/loss-of-life spans in Dato vs Dato so upbeat beds never clash with
tragedy or gravity.

Matches the D tonic of `electronica-suave-b` (D major) for smooth crossfades.
Always calls backend.stop() in finally so the 8 GB RTX 4060 VRAM is freed.
Run with: /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python generate_music_sobria.py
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

PROMPT = (
    "sober minimal dark ambient electronic underscore, slow gentle D minor warm "
    "analog synthesizer pads, subtle soft muted low pulse, very sparse reflective "
    "space, respectful serious documentary atmosphere for sensitive human loss "
    "topics, no drums, no kick, no sparkling bells, no bright arpeggios, no upbeat "
    "groove, no horror screeching, no vocals, no lyrics, even quiet volume under voiceover"
)


def main() -> int:
    try:
        print("Booting ACE-Step backend...", flush=True)
        backend.start()
        backend.warm()
        dst_wav = MUSIC_OUT / "electronica-sobria-60s.wav"
        t0 = time.time()
        res = pipeline.generate(
            prompt=PROMPT,
            lyrics="",
            duration=60,
            vocal_language="unknown",
            thinking=True,
            audio_format="wav",
            batch_size=1,
            bpm=72,
            key_scale="D minor",
            time_signature="4/4",
            save_to_library=True,
            postprocess_enabled=True,
            loudness=-18.0,
            true_peak=-1.0,
            fade_in=0.5,
            fade_out=1.5,
            tags=["dato-a-dato", "electronica-sobria", "minor-underscore"],
        )
        song = res["songs"][0]
        shutil.copy2(Path(song["audio_file"]), dst_wav)
        rec = {
            "slug": "electronica-sobria",
            "bpm": 72,
            "key_scale": "D minor",
            "duration": 60,
            "elapsed_s": round(time.time() - t0, 1),
            "library_wav": str(song["audio_file"]),
            "copied_wav": str(dst_wav),
            "prompt": PROMPT,
        }
        (MUSIC_OUT / "manifest-sobria.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
        print("DONE:", json.dumps(rec, ensure_ascii=False), flush=True)
        return 0
    finally:
        try:
            backend.stop()
            print("STOPPED ACE-Step", flush=True)
        except Exception as exc:
            print(f"STOP ERROR: {exc}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
