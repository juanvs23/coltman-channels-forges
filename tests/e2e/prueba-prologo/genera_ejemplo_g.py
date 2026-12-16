#!/usr/bin/env python3
"""ACE-Step 1.5 local — example G: operator's REFINED direction after F —
EPIC, STRIDENT, STRIKING, and it must influence EMOTIONS. After listening to
F (epic-tense non-medieval), the operator asked to push past tense background
into music that pierces, grabs attention and moves the chest, while staying
non-medieval and building on F's orchestral-tension base.

Same proven local path as genera_ejemplo_f.py (which produced F) and
genera_ejemplos.py (A–D): ACE-Step outputs/background-tests/genera_suspenso.py
90 s variant — pt backend + CPU offload for the 8 GB card, checkpoints from
ACESTEP_CHECKPOINTS_DIR. One process, one cue on the GPU (single-instance rule).

Caption keeps F's orchestral-tension base (cinematic percussion, rising
dissonant tension, strong from the first second, explicit no-medieval/no-folk
negative) and adds the emotional-strident mechanisms: piercing high-string
accents and staccato swells, a crying solo cello/violin melodic motif that
leads and soars (the emotional lead), dramatic dynamic swings from whisper to
huge fortissimo peaks, and bold brass fanfare stabs.

Usage:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python genera_ejemplo_g.py [--out-dir DIR]

Writes the 90 s raw cue into the out dir (default evidence/ejemplos/cues beside
this file) and appends G's caption/seed/metadata into the sibling cues.json,
preserving A–F and the engine line.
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
    "id": "G",
    "file": "G-epica-estridente-raw.wav",
    "direction": ("epic strident striking emotional (operator's refined "
                  "direction after F, building on F's orchestral-tension base, "
                  "still NOT medieval): piercing high strings + crying "
                  "solo-cello/violin emotional lead + whisper-to-fortissimo "
                  "dynamic swings + brass fanfare stabs"),
    "caption": ("epic strident striking emotional cinematic underscore, "
                "piercing high string accents and staccato swells, a crying "
                "solo cello and violin melodic motif that leads and soars "
                "with raw emotion, dramatic dynamic swings from whisper quiet "
                "to huge fortissimo peaks, bold brass fanfare stabs, cinematic "
                "percussion hits, rising dissonant emotional tension, strong "
                "from the first second, instrumental background music, no "
                "lyrics, no vocals, no medieval instruments, no hurdy-gurdy, "
                "no folk instruments"),
    "bpm": 96,
    "keyscale": "D minor",
    "seed": 7707,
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
        logger.error(f"Cue G FAILED ({time.time() - t0:.1f}s): {result.status_message}")
        return 1
    src = result.audios[0].get("path") if result.audios else None
    if not src or not Path(src).exists():
        logger.error("Cue G FAILED: no audio path in result")
        return 1
    dst = save_dir / CUE["file"]
    if Path(src).resolve() != dst.resolve():
        shutil.copy2(src, dst)
    entry = {**CUE, "duration_s_requested": CUE_DURATION_S,
             "generation_s": round(time.time() - t0, 1)}
    logger.info(f"Cue G OK ({entry['generation_s']}s) -> {dst}")

    # Append G to the sibling cues.json, preserving engine line + A–F; idempotent.
    meta_path = save_dir.parent / "cues.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    cues = [c for c in meta.get("cues", []) if c.get("id") != "G"]
    cues.append(entry)
    meta["cues"] = cues
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    logger.info(f"cues.json updated ({len(cues)} cues) -> {meta_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())