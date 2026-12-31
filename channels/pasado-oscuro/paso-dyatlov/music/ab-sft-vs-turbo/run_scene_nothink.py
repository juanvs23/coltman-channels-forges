#!/usr/bin/env python3
"""Controlled A/B: exact same duel scene prompt on SFT with thinking=False."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
OUT_DIR = Path(__file__).resolve().parent / "acestep-v15-sft-scene-nothink"

CAPTION = (
    "Score for a tense standoff duel between two men with revolvers at the end of the day, "
    "staring intensely at each other on a quiet dusty street while a heavy bell tower clock "
    "ticks slowly forward toward the moment they draw. Pure instrumental film music."
)


def main() -> None:
    sys.path.insert(0, str(ACE_ROOT))
    import torch
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    t_init = time.time()
    dit = AceStepHandler()
    dit_status, dit_ok = dit.initialize_service(
        project_root=str(ACE_ROOT),
        config_path="acestep-v15-sft",
        device="cuda",
        offload_to_cpu=True,
        offload_dit_to_cpu=True,
    )
    if not dit_ok:
        raise RuntimeError(f"DiT init failed: {dit_status}")
    init_s = round(time.time() - t_init, 2)

    t0 = time.time()
    params = GenerationParams(
        task_type="text2music",
        caption=CAPTION,
        lyrics="[Instrumental]",
        instrumental=True,
        duration=30.0,
        inference_steps=50,
        guidance_scale=7.0,
        seed=101,
        thinking=False,
    )
    cfg = GenerationConfig(
        batch_size=1,
        use_random_seed=False,
        seeds=[101],
        audio_format="wav",
    )
    res = generate_music(
        dit_handler=dit,
        llm_handler=None,
        params=params,
        config=cfg,
        save_dir=str(OUT_DIR),
    )
    elapsed_s = round(time.time() - t0, 2)
    peak_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
    peak_reserved_mb = round(torch.cuda.max_memory_reserved() / (1024 * 1024), 1)

    dst = None
    if res.success and res.audios:
        src = res.audios[0].get("path")
        if src and Path(src).exists():
            dst_p = OUT_DIR / "western-duel-clock-nothink.wav"
            Path(src).rename(dst_p)
            dst = str(dst_p)

    summary = {
        "model": "acestep-v15-sft",
        "thinking": False,
        "seed": 101,
        "init_s": init_s,
        "elapsed_s": elapsed_s,
        "peak_allocated_mb": peak_mb,
        "peak_reserved_mb": peak_reserved_mb,
        "success": bool(res.success),
        "path": dst,
        "error": None if res.success else str(getattr(res, "error", None)),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
