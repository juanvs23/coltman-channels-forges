#!/usr/bin/env python3
"""ACE-Step 1.5 local — four background-music example cues (2026-12-16).

Same proven local path as ACE-Step outputs/background-tests/genera_suspenso.py
(pt backend + CPU offload for 8GB), checkpoints from ACESTEP_CHECKPOINTS_DIR.
One process, four cues generated serially on the GPU (single instance rule).

Usage:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python genera_ejemplos.py [--out-dir DIR]

Writes one 90 s instrumental cue per example plus cues.json (captions/seeds)
into the out dir (default: evidence/ejemplos/cues beside this file).

Cues are rendered at 90 s so a single generation spans the whole 90 s
narration excerpt with no loop seam (ACE duration range is 10–600 s).
"""
import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(k, None)

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get(
    "ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")
HERE = Path(__file__).resolve().parent
CUE_DURATION_S = 90

sys.path.insert(0, str(ACE_ROOT))

from loguru import logger

from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music
from acestep.llm_inference import LLMHandler

CUES = [
    {
        "id": "A",
        "file": "A-terror-raw.wav",
        "direction": "terror high-suspense",
        "caption": ("high-suspense horror film underscore, dissonant string "
                    "glissandi, detuned music-box figure, deep sub-bass pulse, "
                    "swelling wordless choir shrieks, dark and strong from the "
                    "first second, instrumental background music, no lyrics, "
                    "no sung vocals, no melody"),
        "bpm": 80,
        "keyscale": "D minor",
        "seed": 1101,
    },
    {
        "id": "B",
        "file": "B-epica-medieval-raw.wav",
        "direction": "epic medieval strong",
        "caption": ("epic medieval film underscore, frame drums and deep taiko "
                    "low hits, hurdy-gurdy drone edge, low wordless male choir "
                    "drone, driving string ostinato, powerful warlike pulse "
                    "from the first second, instrumental background music, "
                    "no lyrics, no sung vocals"),
        "bpm": 100,
        "keyscale": "E minor",
        "seed": 2202,
    },
    {
        "id": "C",
        "file": "C-tension-ostinato-raw.wav",
        "direction": "tension ostinato",
        "caption": ("tense ostinato underscore, repeating low-string "
                    "heartbeat pulse slowly accelerating, sparse piano stabs, "
                    "rising dissonance, pressure without melody, instrumental "
                    "background music, no lyrics, no vocals"),
        "bpm": 90,
        "keyscale": "D minor",
        "seed": 3303,
    },
    {
        "id": "D",
        "file": "D-ambient-oscuro-raw.wav",
        "direction": "dark ambient minimal (control)",
        "caption": ("dark ambient underscore, low root drone, sparse detuned "
                    "piano notes, cold wind texture, quiet menace, minimal "
                    "instrumental background music, no lyrics, no vocals"),
        "bpm": 60,
        "keyscale": "C minor",
        "seed": 4404,
    },
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", default=str(HERE / "evidence" / "ejemplos" / "cues"))
    args = parser.parse_args()
    save_dir = Path(args.out_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    dit = AceStepHandler()
    msg, ok = dit.initialize_service(
        project_root=str(ACE_ROOT), config_path="acestep-v15-turbo",
        device="auto", offload_to_cpu=True)
    if not ok:
        logger.error(f"DiT init failed: {msg}")
        return 1
    logger.info(f"DiT ready: {msg}")

    llm = LLMHandler()
    msg, ok = llm.initialize(
        checkpoint_dir=CHECKPOINT_DIR, lm_model_path="acestep-5Hz-lm-0.6B",
        backend="pt", device="auto", offload_to_cpu=True, dtype=None)
    if not ok:
        logger.error(f"LLM init failed: {msg}")
        return 1
    logger.info(f"LLM ready: {msg}")

    written = []
    for cue in CUES:
        params = GenerationParams(
            task_type="text2music",
            thinking=False,
            caption=cue["caption"],
            lyrics="[Instrumental]",
            bpm=cue["bpm"],
            keyscale=cue["keyscale"],
            timesignature="4",
            vocal_language="en",
            duration=CUE_DURATION_S,
            inference_steps=8,
            guidance_scale=1.0,
            seed=cue["seed"],
        )
        t0 = time.time()
        result = generate_music(dit, llm, params=params,
                                config=GenerationConfig(batch_size=1, audio_format="wav"),
                                save_dir=str(save_dir))
        if not result.success:
            logger.error(f"Cue {cue['id']} FAILED ({time.time() - t0:.1f}s): {result.status_message}")
            return 1
        src = result.audios[0].get("path") if result.audios else None
        if not src or not Path(src).exists():
            logger.error(f"Cue {cue['id']} FAILED: no audio path in result")
            return 1
        dst = save_dir / cue["file"]
        if Path(src).resolve() != dst.resolve():
            shutil.copy2(src, dst)
        logger.info(f"Cue {cue['id']} OK ({time.time() - t0:.1f}s) -> {dst}")
        written.append({**cue, "duration_s_requested": CUE_DURATION_S,
                        "generation_s": round(time.time() - t0, 1)})

    meta_path = save_dir.parent / "cues.json"
    meta_path.write_text(json.dumps(
        {"engine": "ACE-Step 1.5 (acestep-v15-turbo, pt backend, offload_to_cpu)",
         "cues": written}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    logger.info(f"cues.json -> {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
