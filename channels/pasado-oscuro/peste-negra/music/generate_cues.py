#!/usr/bin/env python3
"""La Peste Negra music cues — three-layer (AIR + COLOR + MOMENT), per music-plan.md.

Seven cues, one per emotional moment of the chapter (act 3 splits into
escalation / reveal / turn — its declared scene functions). Caption = AIR
(channel constant, verbatim approved cue G) + COLOR (funereal dirge weight —
the Black Death chapter color) + MOMENT (per-scene state). BPM inside the
approved band 84-104; key D minor; each cue >= its act span so the mix has NO
loop seam. Seeds echoed for audit (DiT sampler is stochastic — equal seeds do
NOT reproduce audio).

GPU exclusive: the wrapper owns the lifecycle (status -> boot -> warm ->
generate -> shutdown). Run: python3 generate_cues.py
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")
import backend  # noqa: E402
import pipeline  # noqa: E402

EV = Path(__file__).resolve().parent  # cues land here

# Layer 1 — AIR (channel constant: epica-estridente, verbatim approved cue G).
AIR = (
    "epic strident striking emotional cinematic underscore, "
    "piercing high string accents and staccato swells, a crying solo cello "
    "and violin melodic motif that leads and soars with raw emotion, "
    "dramatic dynamic swings from whisper quiet to huge fortissimo peaks, "
    "bold brass fanfare stabs, cinematic percussion hits, rising dissonant "
    "emotional tension, strong from the first second, instrumental "
    "background music, no lyrics, no vocals, no medieval instruments, "
    "no hurdy-gurdy, no folk instruments"
)

# Layer 2 — COLOR (Peste Negra chapter; the funereal dirge weight — Bathory is
# the gothic-noble menace, the Black Death is the funeral train; inside the
# air's rules — no forbidden elements).
COLOR = (
    ", a funereal dirge weight, slow processional grief carried by the low "
    "strings, mournful dread as if a vast funeral train passes beneath the "
    "melody, mass-grave solemnity, heavy somber weight pressing through "
    "every dynamic swing"
)

KEY_SCALE = "D minor"

# Layer 3 — MOMENT (one per emotional moment; duration >= act span + margin).
# Spans measured from the P2 narration manifest (1955.58 s joined).
CUES = [
    {"name": "capa-1-prologo-impacto.wav", "bpm": 100, "duration": 208, "seed": 5701,
     "moment": ", strong and dramatic from the first second, huge fortissimo brass fanfare stabs, powerful cinematic percussion hits, urgent driving ostinato, death announced on silent sails before it is seen, intense climactic energy"},
    {"name": "capa-2-act1-contexto.wav", "bpm": 88, "duration": 418, "seed": 5702,
     "moment": ", held and present beneath the story, steady low-string ostinato at low activity, breathing space between phrases, watchful and restrained, the tension waiting under the surface, a slow dread travelling with the cargo, no big hits yet"},
    {"name": "capa-3-act2-escalada.wav", "bpm": 96, "duration": 440, "seed": 5703,
     "moment": ", rising pressure and mounting tension, tightening ostinato, staccato string swells climbing, muted percussion building, pressure rising toward a breaking point, urgent and driving, a whole world fleeing its own shadows"},
    {"name": "capa-4-act3-escalada.wav", "bpm": 104, "duration": 254, "seed": 5704,
     "moment": ", mounting conflict and violence approaching, urgent driving ostinato, brass and percussion tightening, fanatical crowds surging through the streets, pressure with a predatory edge, strident and relentless"},
    {"name": "capa-5-act3-revelacion.wav", "bpm": 90, "duration": 148, "seed": 5705,
     "moment": ", a cold unveiling, the hidden mechanism laid bare beneath the grief, a precise and relentless pulse under the mournful strings, dread sharpened into understanding, the invisible killer given form, sparse and chilling clarity"},
    {"name": "capa-6-act3-giro.wav", "bpm": 86, "duration": 76, "seed": 5706,
     "moment": ", a vast cold turn, the storm reaching the edge of the world and exhausting itself, weight slowing toward an eerie stillness, low strings descending into the ice, dread without a target, heavy and hollow, no triumph in the passing"},
    {"name": "capa-7-epilogo-cierre.wav", "bpm": 84, "duration": 460, "seed": 5707,
     "moment": ", a slow closure, the only soft moment, the funeral train fading into the distance, the melody settling into a weary resolved cadence, soft sustained strings carrying unmatched weight, an unanswered question hanging in the air, the world changed and not healed"},
]


def main():
    print("status-before:", json.dumps(backend.status())[:200], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:200], flush=True)
    results = {}
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:200], flush=True)
        for spec in CUES:
            print(f"generating {spec['name']} ({spec['duration']}s)", flush=True)
            r = pipeline.generate(
                prompt=AIR + COLOR + spec["moment"], lyrics="",
                duration=spec["duration"], vocal_language="en", thinking=False,
                audio_format="wav", batch_size=1, bpm=spec["bpm"],
                key_scale=KEY_SCALE, seed=spec["seed"], loudness=-18.0,
                true_peak=-1.0, timeout_seconds=600,
            )
            results[spec["name"]] = {"bpm": spec["bpm"], "seed": spec["seed"],
                                     "duration": spec["duration"], "result": r}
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
        (EV / "ace-capas-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:80000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:200], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()
