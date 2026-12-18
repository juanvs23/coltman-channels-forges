#!/usr/bin/env python3
"""Bathory music cues — three-layer (AIR + COLOR + MOMENT), per music-plan.md.

Seven cues, one per emotional moment of the chapter (act 3 splits into
escalation / reveal / turn — its real scene structure). Caption = AIR
(channel constant, verbatim approved cue G) + COLOR (Bathory gothic-noble
menace, distinct from Black Death's funereal dirge) + MOMENT (per-act state).
BPM inside the approved band 84-104; key D minor; each cue >= its act span so
the mix has NO loop seam. Seeds echoed for audit (DiT sampler is stochastic —
equal seeds do NOT reproduce audio).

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

# Layer 2 — COLOR (Bathory chapter; gothic noble menace, distinct from Black
# Death's funereal dirge; inside the air's rules — no forbidden elements).
COLOR = (
    ", a colder gothic weight, noble menace and predatory gravity in the low "
    "strings, cold dread beneath the melody as if the house is watching, "
    "solemn and menacing"
)

KEY_SCALE = "D minor"

# Layer 3 — MOMENT (one per emotional moment; duration >= act span).
CUES = [
    {"name": "capa-1-prologo-impacto.wav", "bpm": 100, "duration": 172, "seed": 5201,
     "moment": ", strong and dramatic from the first second, huge fortissimo brass fanfare stabs, powerful cinematic percussion hits, urgent driving ostinato, a shocking revelation or a monster unveiled, intense climactic energy"},
    {"name": "capa-2-act1-contexto.wav", "bpm": 88, "duration": 363, "seed": 5202,
     "moment": ", held and present beneath the story, steady low-string ostinato at low activity, breathing space between phrases, watchful and restrained, the tension waiting under the surface, no big hits yet"},
    {"name": "capa-3-act2-escalada.wav", "bpm": 96, "duration": 371, "seed": 5203,
     "moment": ", rising pressure and mounting tension, tightening ostinato, staccato string swells climbing, muted percussion building, pressure rising toward a breaking point, urgent and driving"},
    {"name": "capa-4-act3-escalada.wav", "bpm": 100, "duration": 182, "seed": 5204,
     "moment": ", mounting conflict and violence approaching, urgent driving ostinato, brass and percussion tightening, the house under siege, pressure with a predatory edge, strident and relentless"},
    {"name": "capa-5-act3-revelacion.wav", "bpm": 84, "duration": 50, "seed": 5205,
     "moment": ", a slow heavy moment of grief, the crying solo lead over sustained low strings, restrained sorrow carried by the melody, tension held underneath, sparse percussion, slow breathing weight"},
    {"name": "capa-6-act3-giro.wav", "bpm": 104, "duration": 160, "seed": 5206,
     "moment": ", a violent turn, abrupt fortissimo hits, angry driving energy, brass stabs and percussion slams, the situation breaks open, strident and forceful"},
    {"name": "capa-7-epilogo-cierre.wav", "bpm": 84, "duration": 373, "seed": 5207,
     "moment": ", a quiet closure, the only soft moment, the melody settling into a slow resolved cadence, soft sustained strings, gentle final cello phrase, calm aftermath, weight fading away"},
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