#!/usr/bin/env python3
"""ACE-Step 1.5 local — example E: operator hybrid of B (epic medieval strong)
+ C (tension ostinato) as the prologue's background-music direction.

Same proven local path as genera_ejemplos.py (which produced A–D):
ACE-Step outputs/background-tests/genera_suspenso.py 90 s variant — pt backend
+ CPU offload for the 8 GB card, checkpoints from ACESTEP_CHECKPOINTS_DIR.
One process, one cue on the GPU (single-instance rule).

Caption fuses B's and C's mechanisms in ONE fresh generation (not an amix of
the two wavs — different structures produce mud): B's frame drums + taiko low
hits + hurdy-gurdy drone edge + male-choir drone, WITH C's accelerating
low-string heartbeat ostinato, sparse piano stabs and rising dissonance.

Usage:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python genera_ejemplo_e.py [--out-dir DIR]

Writes the 90 s raw cue into the out dir (default evidence/ejemplos/cues beside
this file) and appends E's caption/seed/metadata into the sibling cues.json,
preserving A–D and the engine line.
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

CUE = {
    "id": "E",
    "file": "E-hibrido-bc-raw.wav",
    "direction": "hybrid B+C (operator choice): epic medieval strong + tension ostinato",
    "caption": ("dark epic medieval-ostinato film underscore, frame drums and "
                "deep taiko low hits, hurdy-gurdy drone edge, low wordless male "
                "choir drone, a repeating low-string heartbeat ostinato pulse "
                "that accelerates as it goes, sparse piano stabs, rising "
                "dissonance underneath, dark epic building pressure, strong "
                "from the first second, instrumental background music, no "
                "lyrics, no sung vocals"),
    "bpm": 96,
    "keyscale": "E minor",
    "seed": 5505,
}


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

    params = GenerationParams(
        task_type="text2music",
        thinking=False,
        caption=CUE["caption"],
        lyrics="[Instrumental]",
        bpm=CUE["bpm"],
        keyscale=CUE["keyscale"],
        timesignature="4",
        vocal_language="en",
        duration=CUE_DURATION_S,
        inference_steps=8,
        guidance_scale=1.0,
        seed=CUE["seed"],
    )
    t0 = time.time()
    result = generate_music(dit, llm, params=params,
                            config=GenerationConfig(batch_size=1, audio_format="wav"),
                            save_dir=str(save_dir))
    if not result.success:
        logger.error(f"Cue E FAILED ({time.time() - t0:.1f}s): {result.status_message}")
        return 1
    src = result.audios[0].get("path") if result.audios else None
    if not src or not Path(src).exists():
        logger.error("Cue E FAILED: no audio path in result")
        return 1
    dst = save_dir / CUE["file"]
    if Path(src).resolve() != dst.resolve():
        shutil.copy2(src, dst)
    entry = {**CUE, "duration_s_requested": CUE_DURATION_S,
             "generation_s": round(time.time() - t0, 1)}
    logger.info(f"Cue E OK ({entry['generation_s']}s) -> {dst}")

    # Append E to the sibling cues.json, preserving engine line + A–D; idempotent.
    meta_path = save_dir.parent / "cues.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    cues = [c for c in meta.get("cues", []) if c.get("id") != "E"]
    cues.append(entry)
    meta["cues"] = cues
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    logger.info(f"cues.json updated ({len(cues)} cues) -> {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())