#!/usr/bin/env python3
"""Generate the Inmaterium channel-air sample cue: imperium-sacro-industrial
(operator-directed 2026-12-17: sacred church chants+organs fused with
technological/industrial sound). PROPOSED — pending operator listen.

Run: python3 ace_inmaterium_demo.py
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

INMATERIUM = {
    "name": "inmaterium-imperium-sacro-industrial-60s.wav",
    "prompt": (
        "sacred industrial Imperium underscore, pipe organ and wordless "
        "sacred choral chants fused with deep industrial drone, machine and "
        "technological textures, metal percussion hits, slow heavy synth "
        "pulse, sub-bass pressure, vast cathedral-and-machinery dread, slow "
        "relentless build, sacred wordless choral voices allowed, no lyrics, "
        "no pop vocals, no medieval folk instruments, no hurdy-gurdy, no "
        "bright adventure lift"
    ),
    "bpm": 60,
    "key_scale": "D minor",
    "seed": 9902,
}


def main():
    print("status-before:", json.dumps(backend.status())[:200], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:200], flush=True)
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:200], flush=True)
        results = {}
        for spec in (INMATERIUM,):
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
        (EV / "ace-inmaterium-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:20000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:200], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()
