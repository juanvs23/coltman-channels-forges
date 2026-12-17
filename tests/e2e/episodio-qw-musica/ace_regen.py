#!/usr/bin/env python3
"""Regenerate the four cues whose act spans outgrew them under the new voice.

The new narrator (narrador-qw-a) paces slower in the emotional acts, so four
act spans exceed their approved cue durations (spans 155.1/154.0/95.3/141.9 s
vs cues 155/150/90/130 s). Rather than loop seams or a tempo change, these
four cues are re-drawn LONGER with the SAME approved captions (imported
verbatim from musica-por-capas/ace_capas_demo.py — byte-identical design),
same bpm/keyscale/seed. The approved originals stay untouched in
musica-por-capas/evidence/music/; the longer draws land in this episode's own
evidence/music/ (episode inputs live with the episode, workers/music.md).

Seeds are echoed for audit; the DiT sampler is stochastic, so these are new
takes of the same design, not reproductions.

Run: python3 ace_regen.py   (GPU exclusive; wrapper owns the lifecycle)
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "musica-por-capas"))
sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")
import backend  # noqa: E402
import pipeline  # noqa: E402
from ace_capas_demo import CUES, KEY_SCALE  # noqa: E402  (approved captions)

EV = HERE / "evidence" / "music"
EV.mkdir(parents=True, exist_ok=True)

# name -> new duration (span + margin); captions/bpm/seed stay as approved.
REGEN = {
    "capa-2-act1-contexto.wav": 160,    # span 155.1 s
    "capa-3-act2-escalada.wav": 160,    # span 154.0 s
    "capa-4-act3-revelacion.wav": 100,  # span 95.3 s
    "capa-6-epilogo-cierre.wav": 145,   # span 141.9 s
}


def main():
    specs = [c for c in CUES if c["name"] in REGEN]
    if len(specs) != len(REGEN):
        sys.exit("caption set drift: a REGEN name is not in the approved CUES")
    print("status-before:", json.dumps(backend.status())[:200], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:200], flush=True)
    results = {}
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:200], flush=True)
        for spec in specs:
            dur = REGEN[spec["name"]]
            print(f"regenerating {spec['name']} at {dur}s", flush=True)
            r = pipeline.generate(
                prompt=spec["prompt"], lyrics="", duration=dur,
                vocal_language="en", thinking=False, audio_format="wav",
                batch_size=1, bpm=spec["bpm"], key_scale=KEY_SCALE,
                seed=spec["seed"], loudness=-18.0, true_peak=-1.0,
                timeout_seconds=480,
            )
            results[spec["name"]] = {"duration": dur, "result": r}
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
                print("FULL RESULT:", json.dumps(r, default=str)[:2000],
                      flush=True)
        (EV / "ace-regen-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:60000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:200], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()