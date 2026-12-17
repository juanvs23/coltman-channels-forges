#!/usr/bin/env python3
"""Moment-filter demo: two cues in the SAME channel air (epica-estridente),
different moment states (operator rule 2026-12-17: the bed is a FILTER on
the generation inspiration per moment, not a fixed catalog).

  pausa  — the channel air, but held and sparse (a pause/context moment)
  impacto — the same air, full dramatic energy (opening / a fight)

Run: python3 ace_filtro_demo.py
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")
import backend  # noqa: E402
import pipeline  # noqa: E402

EV = Path(__file__).resolve().parent / "evidence" / "music"
EV.mkdir(parents=True, exist_ok=True)

# Shared channel air (epica-estridente): orchestral tension, crying solo
# lead, cinematic percussion; never medieval/folk. Moment state varies.
AIR = (
    "epic emotional cinematic underscore in a dark orchestral air, "
    "a crying solo cello and violin melodic lead that carries the emotion, "
    "low strings, bold brass, cinematic percussion, instrumental background "
    "music, no lyrics, no vocals, no medieval instruments, no hurdy-gurdy, "
    "no folk instruments"
)

PAUSA = {
    "name": "filtro-pausa-60s.wav",
    "prompt": (
        AIR + ", paused and held, sparse and restrained, slow breathing "
        "low strings and a lone sustained cello note, minimal quiet tension, "
        "space and air between phrases, calm but watchful, no percussion hits"
    ),
    "bpm": 66,
    "key_scale": "D minor",
    "seed": 4401,
}

IMPACTO = {
    "name": "filtro-impacto-60s.wav",
    "prompt": (
        AIR + ", strong and dramatic from the first second, huge fortissimo "
        "brass fanfare stabs, powerful cinematic percussion hits, piercing "
        "high string swells, urgent driving ostinato, intense climactic "
        "energy, a fight or a shocking revelation"
    ),
    "bpm": 100,
    "key_scale": "D minor",
    "seed": 4402,
}


def main():
    print("status-before:", json.dumps(backend.status())[:200], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:200], flush=True)
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:200], flush=True)
        results = {}
        for spec in (PAUSA, IMPACTO):
            r = pipeline.generate(
                prompt=spec["prompt"], lyrics="", duration=60,
                vocal_language="en", thinking=False, audio_format="wav",
                batch_size=1, bpm=spec["bpm"], key_scale=spec["key_scale"],
                seed=spec["seed"], loudness=-18.0, true_peak=-1.0,
                timeout_seconds=480,
            )
            results[spec["name"]] = r
            src = None
            for song in (r.get("songs") or []):
                lib = song.get("library_path")
                if lib and (Path(lib) / "audio.wav").is_file():
                    src = str(Path(lib) / "audio.wav")
                    break
                src = song.get("source_path") or src
            print(spec["name"], "result-path:", src, flush=True)
            if src and Path(src).is_file():
                shutil.copy2(src, EV / spec["name"])
            else:
                print("FULL RESULT:", json.dumps(r, default=str)[:2000], flush=True)
        (EV / "ace-filtro-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:20000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:200], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()
