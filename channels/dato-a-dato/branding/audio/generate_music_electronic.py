#!/usr/bin/env python3
"""Generate 2 soft-electronic simple-rhythm beds for Dato vs Dato via ACE-Step.

Operator direction (2026-12-24): "la musica debe ser una musica electronica suave
un ritmo sencillo".

Always calls backend.stop() in finally so the 8 GB RTX 4060 VRAM is freed.
Run with: /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python generate_music_electronic.py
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
        "slug": "electronica-suave-a",
        "label": "E1 — Electrónica suave, pulso cálido y ritmo sencillo (100 BPM, La menor / Do mayor)",
        "prompt": (
            "soft minimal electronic background music, simple steady four-on-the-floor "
            "gentle kick drum and light crisp shaker, warm rounded synth pad chords, "
            "delicate mellow analog synth pluck melody, clean modern relaxed science "
            "explainer feel, steady unobtrusive energy, spacious midrange leaving room "
            "for spoken narration, instrumental only, no vocals, no lyrics, no drops, "
            "no aggressive bass, no distortion, no orchestral strings, no guitars"
        ),
        "bpm": 100,
        "key_scale": "C major",
        "duration": 60,
    },
    {
        "slug": "electronica-suave-b",
        "label": "E2 — Downtempo electrónico limpio y curioso (106 BPM, Re mayor)",
        "prompt": (
            "calm downtempo soft electronic underscore, simple minimalist drum machine "
            "beat with soft muted kick and subtle closed hi-hat, airy warm analog "
            "synthesizer chords, light sparkling bell-like synth arpeggio, sleek dark-mode "
            "modern laboratory atmosphere, gentle hypnotic steady groove, even volume "
            "under voiceover, instrumental background music, no vocals, no lyrics, "
            "no heavy drops, no harsh treble, no acoustic folk, no brass, no choir"
        ),
        "bpm": 106,
        "key_scale": "D major",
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
                tags=["dato-a-dato", "electronica-suave", cand["slug"]],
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

        (MUSIC_OUT / "manifest-electronica.json").write_text(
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
