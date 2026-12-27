#!/usr/bin/env python3
"""Generate 3 instrumental music-bed candidates for Tecnologia Sin Humo via ACE-Step.

Combines the clean speech-friendly floor of `electronica-downtempo` (spacious midrange,
steady LRA, no vocals/drops) with competitor tech-explainer cues (ByteByteGo clarity,
refined Fireship dry pulse, and a sober D/A-minor bed for cost/limits blocks).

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
        "slug": "tsh-tech-pulse-a",
        "label": "A — Tech Pulse Clean (ByteByteGo × downtempo, 114 BPM, A minor)",
        "prompt": (
            "clean modern software engineering explainer underscore, steady minimalist "
            "electronic groove inspired by calm downtempo, soft muted kick drum and crisp "
            "subtle closed hi-hat, warm plucked analog synth ostinato, airy dark-mode "
            "synthesizer chords, light sparkling digital arpeggio, focused analytical "
            "workbench mood, spacious midrange leaving room for spoken narration, even "
            "steady volume under voiceover, instrumental background music only, no vocals, "
            "no lyrics, no heavy drops, no harsh treble, no acoustic folk, no orchestral "
            "brass, no choir, no horror drone"
        ),
        "bpm": 114,
        "key_scale": "A minor",
        "duration": 60,
    },
    {
        "slug": "tsh-synth-dry-b",
        "label": "B — Dry Synth Minimal (Fireship sobrio × downtempo, 118 BPM, E minor)",
        "prompt": (
            "sleek minimal tech documentary electronic underscore, tight dry muted bass "
            "synth pulse, crisp restrained drum machine beat with soft kick and delicate "
            "snare tick, subtle muted retro-modern synthwave arpeggio, cool witty smart "
            "energy without being frantic, clean dark studio atmosphere, wide open "
            "midrange for voiceover clarity, even unobtrusive dynamics, instrumental "
            "background music only, no vocals, no lyrics, no aggressive EDM drops, no "
            "distortion, no heavy guitars, no orchestral strings, no brass, no choir"
        ),
        "bpm": 118,
        "key_scale": "E minor",
        "duration": 60,
    },
    {
        "slug": "tsh-cost-sober-c",
        "label": "C — Sobria Costo/Límites (contraparte analítica, 76 BPM, A minor)",
        "prompt": (
            "sober minimal dark-mode tech ambient underscore, slow steady muted sub-bass "
            "pulse, gentle warm analog synthesizer pads, sparse clean electric piano notes, "
            "calm serious analytical weight for trade-offs and limitations sections, "
            "spacious midrange for clear spoken narration, even controlled dynamics, "
            "instrumental background music only, no vocals, no lyrics, no heavy drums, "
            "no horror dread, no orchestral brass, no choir, no harsh treble"
        ),
        "bpm": 76,
        "key_scale": "A minor",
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
                tags=["tecnologia-sin-humo", "banco-tecnico", cand["slug"]],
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
