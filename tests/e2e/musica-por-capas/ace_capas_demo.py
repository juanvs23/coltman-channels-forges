#!/usr/bin/env python3
"""Three-layer bed test: channel AIR + chapter COLOR + scene MOMENT.

Seven cues for the Black Death mini-episode
(tests/e2e/prueba-actos-v2), pasado-oscuro channel air (epica-estridente,
operator-approved 2026-12-17):

  1-6  one cue per act span — caption = AIR + COLOR(peste negra) + MOMENT.
       Each cue is at least as long as its span, so the mix has NO loop seam.
  7    layer-2 contrast: SAME air + SAME impact moment, DIFFERENT chapter
       color (synthetic Maya-chapter flavor). Listening comparison only.

BPM stays inside the approved band 84-104: the moment layer shifts density
and dynamics, never tempo outside the band. Seeds are echoed for audit; the
DiT sampler is stochastic, so equal seeds do NOT reproduce audio.

Run: python3 ace_capas_demo.py
GPU is exclusive: the wrapper owns the lifecycle (status -> boot -> warm ->
generate -> stop) and refuses a job when free VRAM is low.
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

# ── Layer 1: the channel AIR (verbatim operator-approved cue G caption) ──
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

# ── Layer 2: chapter COLOR (inside the air's rules; shades weight/mood) ──
COLOR_PESTE = (
    ", a darker Old-World weight, funereal solemnity and dirge-like gravity "
    "in the low strings, cold dread beneath the melody, solemn and heavy"
)
COLOR_CONTRASTE = (
    ", a warmer sun-facing ceremonial weight, monumental brass gravity and "
    "ritual dread, majestic and relentless"
)

# ── Layer 3: scene MOMENT (one per act; density/dynamics, band 84-104) ──
CUES = [
    {
        "name": "capa-1-prologo-impacto.wav",
        "span_s": 67.6,
        "prompt": AIR + COLOR_PESTE + (
            ", strong and dramatic from the first second, huge fortissimo "
            "brass fanfare stabs, powerful cinematic percussion hits, urgent "
            "driving ostinato, a shocking revelation or a monster unveiled, "
            "intense climactic energy"
        ),
        "bpm": 100, "duration": 70, "seed": 5101,
    },
    {
        "name": "capa-2-act1-contexto.wav",
        "span_s": 150.4,
        "prompt": AIR + COLOR_PESTE + (
            ", held and present beneath the story, steady low-string ostinato "
            "at low activity, breathing space between phrases, watchful and "
            "restrained, the tension waiting under the surface, no big hits yet"
        ),
        "bpm": 88, "duration": 155, "seed": 5102,
    },
    {
        "name": "capa-3-act2-escalada.wav",
        "span_s": 148.7,
        "prompt": AIR + COLOR_PESTE + (
            ", rising pressure and mounting tension, tightening ostinato, "
            "staccato string swells climbing, muted percussion building, "
            "pressure rising toward a breaking point, urgent and driving"
        ),
        "bpm": 96, "duration": 150, "seed": 5103,
    },
    {
        "name": "capa-4-act3-revelacion.wav",
        "span_s": 86.6,
        "prompt": AIR + COLOR_PESTE + (
            ", a slow heavy moment of grief, the crying solo lead over "
            "sustained low strings, restrained sorrow carried by the melody, "
            "tension held underneath, sparse percussion, slow breathing weight"
        ),
        "bpm": 84, "duration": 90, "seed": 5104,
    },
    {
        "name": "capa-5-act3-giro.wav",
        "span_s": 106.9,
        "prompt": AIR + COLOR_PESTE + (
            ", a violent turn, abrupt fortissimo hits, angry driving energy, "
            "brass stabs and percussion slams, the situation breaks open, "
            "strident and forceful"
        ),
        "bpm": 104, "duration": 110, "seed": 5105,
    },
    {
        "name": "capa-6-epilogo-cierre.wav",
        "span_s": 128.3,
        "prompt": AIR + COLOR_PESTE + (
            ", a quiet closure, the only soft moment, the melody settling "
            "into a slow resolved cadence, soft sustained strings, gentle "
            "final cello phrase, calm aftermath, weight fading away"
        ),
        "bpm": 84, "duration": 130, "seed": 5106,
    },
    {
        "name": "capa-7-contraste-maya.wav",
        "span_s": None,
        "prompt": AIR + COLOR_CONTRASTE + (
            ", strong and dramatic from the first second, huge fortissimo "
            "brass fanfare stabs, powerful cinematic percussion hits, urgent "
            "driving ostinato, a shocking revelation or a monster unveiled, "
            "intense climactic energy"
        ),
        "bpm": 100, "duration": 60, "seed": 5107,
    },
]

KEY_SCALE = "D minor"  # the approved air's key; the closure resolves within it


def main():
    print("status-before:", json.dumps(backend.status())[:200], flush=True)
    started = backend.start()
    print("start:", json.dumps(started)[:200], flush=True)
    results = {}
    try:
        warmed = backend.warm()
        print("warm:", json.dumps(warmed)[:200], flush=True)
        for spec in CUES:
            print("generating", spec["name"], flush=True)
            r = pipeline.generate(
                prompt=spec["prompt"], lyrics="", duration=spec["duration"],
                vocal_language="en", thinking=False, audio_format="wav",
                batch_size=1, bpm=spec["bpm"], key_scale=KEY_SCALE,
                seed=spec["seed"], loudness=-18.0, true_peak=-1.0,
                timeout_seconds=480,
            )
            results[spec["name"]] = {
                "span_s": spec["span_s"],
                "bpm": spec["bpm"],
                "seed": spec["seed"],
                "result": r,
            }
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
        (EV / "ace-capas-results.json").write_text(
            json.dumps(results, indent=1, default=str)[:60000])
    finally:
        stopped = backend.stop()
        print("stop:", json.dumps(stopped)[:200], flush=True)
    print("DONE", EV)


if __name__ == "__main__":
    main()