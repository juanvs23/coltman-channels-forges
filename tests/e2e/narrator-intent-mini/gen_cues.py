#!/usr/bin/env python3
"""Generate the intent-chain ACE cues missing from the cache (T6).

Same proven local path as the suspenso-v1 smoke (pt backend + CPU offload
for 8 GB, checkpoints from ACESTEP_CHECKPOINTS_DIR): one handler load, then
one 60 s instrumental cue per cue type, captions/BPM/key from the
translation table in workers/music.md. suspense-dark is NOT regenerated:
the cached suspenso-v1.wav is reused by type, as the assembler prescribes.

Run with the ACE venv python:
  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python gen_cues.py
Writes evidence/cues/<type>.wav (gitignored, like every wav here).
"""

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
SAVE_DIR = HERE / "evidence" / "cues"

sys.path.insert(0, str(ACE_ROOT))

from loguru import logger  # noqa: E402

from acestep.handler import AceStepHandler  # noqa: E402
from acestep.inference import GenerationConfig, GenerationParams, generate_music  # noqa: E402
from acestep.llm_inference import LLMHandler  # noqa: E402

CUES = [
    ("tension",
     "cinematic tension underscore, pulsing low strings and muted percussion, "
     "rising pressure, sparse and urgent, instrumental, no vocals", 84, "D minor", 43),
    ("neutral-bed",
     "neutral ambient background bed, soft sustained pads, low activity, "
     "unobtrusive under narration, instrumental, no vocals", 72, "C major", 44),
    ("calm-resolve",
     "calm reflective cinematic underscore, soft piano and warm sustained "
     "strings, resolved and quiet, instrumental, no vocals, slow settling decay",
     66, "D major", 45),
]


def main() -> int:
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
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

    for name, caption, bpm, keyscale, seed in CUES:
        params = GenerationParams(
            task_type="text2music", thinking=False, caption=caption,
            lyrics="[Instrumental]", bpm=bpm, keyscale=keyscale,
            timesignature="4", vocal_language="en", duration=60,
            inference_steps=8, guidance_scale=1.0, seed=seed)
        t0 = time.time()
        result = generate_music(dit, llm, params=params,
                                config=GenerationConfig(batch_size=1, audio_format="wav"),
                                save_dir=str(SAVE_DIR))
        if not result.success:
            logger.error(f"{name} FAILED ({time.time() - t0:.1f}s): {result.status_message}")
            return 1
        logger.info(f"{name} OK ({time.time() - t0:.1f}s)")
        for audio in result.audios:
            src = audio.get("path")
            if src and Path(src).exists():
                dst = SAVE_DIR / f"{name}.wav"
                shutil.copy2(src, dst)
                logger.info(f"  -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
