#!/usr/bin/env python3
"""Generate the two 60 s ACE-Step typology sample cues (T3).

Drives the ace-step-mcp RUNTIME headlessly (backend boot/warm/generate/
shutdown — the same lifecycle its MCP tools wrap; nothing tracked in that
tree is edited). Pasado cue uses the operator-approved G caption verbatim
(tests/e2e/prueba-prologo/README.md, cue G); the Inmaterium cue is the
PROPOSED grimdark-industrial caption.

Run: python3 ace_cues.py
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

PASADO = {
    "name": "pasado-epica-estridente-60s.wav",
    "prompt": (
        "epic strident striking emotional cinematic underscore, piercing "
        "high string accents and staccato swells, a crying solo cello and "
        "violin melodic motif that leads and soars with raw emotion, "
        "dramatic dynamic swings from whisper quiet to huge fortissimo "
        "peaks, bold brass fanfare stabs, cinematic percussion hits, "
        "rising dissonant emotional tension, strong from the first second, "
        "instrumental background music, no lyrics, no vocals, no medieval "
        "instruments, no hurdy-gurdy, no folk instruments"
    ),
    "bpm": 96,
    "key_scale": "D minor",
    "seed": 8801,
}

INMATERIUM = {
    "name": "inmaterium-grimdark-industrial-60s.wav",
    "prompt": (
        "grimdark industrial sci-fi underscore, deep industrial drone, "
        "slow heavy synth pulse, distant orchestral brass swells, vast "
        "cosmic dread, oppressive empty pressure, slow relentless build, "
        "instrumental background music, no lyrics, no vocals, no medieval "
        "instruments, no folk instruments"
    ),
    "bpm": 60,
    "key_scale": "D minor",
    "seed": 9901,
}


def main():
    print("status-before:", json.dumps(backend.status())[:300], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:300], flush=True)
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:300], flush=True)
        results = {}
        for spec in (PASADO, INMATERIUM):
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
        (EV / "ace-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:20000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:300], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()
