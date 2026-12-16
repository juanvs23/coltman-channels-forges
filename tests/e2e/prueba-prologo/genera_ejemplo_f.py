#!/usr/bin/env python3
"""ACE-Step 1.5 local — example F: operator's NEW direction, epic but TENSE,
explicitly NOT medieval. After listening to example E (the B+C hybrid), the
operator asked to strip ALL medieval instrumentation (no hurdy-gurdy, no
frame drums/taiko medieval, no wordless male-choir drone) and keep the
accelerating-pressure idea fused with epic orchestral tension.

Same proven local path as genera_ejemplo_e.py (which produced E) and
genera_ejemplos.py (A–D): ACE-Step outputs/background-tests/genera_suspenso.py
90 s variant — pt backend + CPU offload for the 8 GB card, checkpoints from
ACESTEP_CHECKPOINTS_DIR. One process, one cue on the GPU (single-instance rule).

Caption keeps C's/E's accelerating low-string heartbeat ostinato and adds
epic orchestral mechanisms (deep brass swells, cinematic percussion hits,
rising dissonant tension, sparse low piano) with an explicit negative against
medieval/folk instrumentation.

Usage:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python genera_ejemplo_f.py [--out-dir DIR]

Writes the 90 s raw cue into the out dir (default evidence/ejemplos/cues beside
this file) and appends F's caption/seed/metadata into the sibling cues.json,
preserving A–E and the engine line.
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
    "id": "F",
    "file": "F-epica-tensa-raw.wav",
    "direction": ("epic cinematic orchestral tension (operator's new "
                  "direction, explicitly NOT medieval): accelerating "
                  "heartbeat ostinato + brass swells + cinematic percussion"),
    "caption": ("epic cinematic orchestral tension underscore, low string "
                "ostinato building and accelerating like a heartbeat pulse, "
                "deep brass swells, cinematic percussion hits, rising "
                "dissonant tension, sparse low piano notes, dark epic "
                "pressure, strong from the first second, instrumental "
                "background music, no lyrics, no vocals, no medieval "
                "instruments, no hurdy-gurdy, no folk instruments"),
    "bpm": 92,
    "keyscale": "D minor",
    "seed": 6606,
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
        logger.error(f"Cue F FAILED ({time.time() - t0:.1f}s): {result.status_message}")
        return 1
    src = result.audios[0].get("path") if result.audios else None
    if not src or not Path(src).exists():
        logger.error("Cue F FAILED: no audio path in result")
        return 1
    dst = save_dir / CUE["file"]
    if Path(src).resolve() != dst.resolve():
        shutil.copy2(src, dst)
    entry = {**CUE, "duration_s_requested": CUE_DURATION_S,
             "generation_s": round(time.time() - t0, 1)}
    logger.info(f"Cue F OK ({entry['generation_s']}s) -> {dst}")

    # Append F to the sibling cues.json, preserving engine line + A–E; idempotent.
    meta_path = save_dir.parent / "cues.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    cues = [c for c in meta.get("cues", []) if c.get("id") != "F"]
    cues.append(entry)
    meta["cues"] = cues
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    logger.info(f"cues.json updated ({len(cues)} cues) -> {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())