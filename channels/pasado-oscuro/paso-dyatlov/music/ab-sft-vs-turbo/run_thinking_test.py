#!/usr/bin/env python3
"""Test ACE-Step 1.5 SFT with thinking=True (5Hz LM 0.6B planner)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
OUT_DIR = Path(__file__).resolve().parent / "acestep-v15-sft-thinking"

CAPTION = (
    "Cold psychological horror suspense, strictly minimalist instrumental. "
    "Built on an eerie two-note alternating motif — one sharp high glassy note "
    "and one deep low menacing bass note — slowly accelerating in tempo over time "
    "to build unbearable dread. Icy, sparse, cavernous dark hall, no drums, no vocals."
)


def main() -> None:
    sys.path.insert(0, str(ACE_ROOT))
    import torch
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    t_init = time.time()
    llm = LLMHandler()
    lm_status, lm_ok = llm.initialize(
        checkpoint_dir=str(ACE_ROOT / "checkpoints"),
        lm_model_path="acestep-5Hz-lm-0.6B",
        backend="pt",
        device="cuda",
        offload_to_cpu=True,
    )
    if not lm_ok:
        raise RuntimeError(f"LM init failed: {lm_status}")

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
        seed=99,
        thinking=True,
        use_cot_metas=True,
        use_cot_caption=True,
    )
    cfg = GenerationConfig(
        batch_size=1,
        use_random_seed=False,
        seeds=[99],
        audio_format="wav",
    )
    res = generate_music(
        dit_handler=dit,
        llm_handler=llm,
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
            dst_p = OUT_DIR / "cold-horror-two-notes-thinking.wav"
            Path(src).rename(dst_p)
            dst = str(dst_p)

    summary = {
        "model": "acestep-v15-sft",
        "lm": "acestep-5Hz-lm-0.6B (pt)",
        "thinking": True,
        "init_s": init_s,
        "elapsed_s": elapsed_s,
        "peak_allocated_mb": peak_mb,
        "peak_reserved_mb": peak_reserved_mb,
        "success": bool(res.success),
        "path": dst,
        "status_message": getattr(res, "status_message", None),
        "extra_outputs": {
            k: str(v)[:500]
            for k, v in (getattr(res, "extra_outputs", None) or {}).items()
            if k in ("lm_metadata", "caption", "metas", "thinking_output", "cot_caption")
        },
        "error": None if res.success else str(getattr(res, "error", None)),
    }
    (OUT_DIR / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
