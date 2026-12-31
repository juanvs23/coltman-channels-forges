#!/usr/bin/env python3
"""Proof test: exact Western standoff musical mechanics on SFT (thinking=False)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
OUT_DIR = Path(__file__).resolve().parent / "acestep-v15-sft-western-mechanics"

CAPTION = (
    "Instrumental spaghetti western standoff cue, 60 BPM, D minor, sparse and dry. "
    "No drums, no drum kit, no cymbals, no hi-hat, no snare groove, no modern beat, "
    "no synth, no vocals. Built solely from a slow, heavy wooden clock-tick pulse on "
    "every second, a single deep resonant bronze church bell tolling far away, a lone "
    "reverb-drenched twangy baritone electric guitar plucking bleak minor notes with "
    "long silence between phrases, and a faint dry desert wind drone. Stark, dusty, "
    "classic 1960s Italian western film tension."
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
        bpm=60,
        keyscale="D minor",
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
            dst_p = OUT_DIR / "western-duel-mechanics-nothink.wav"
            Path(src).rename(dst_p)
            dst = str(dst_p)

    summary = {
        "model": "acestep-v15-sft",
        "thinking": False,
        "seed": 101,
        "bpm": 60,
        "keyscale": "D minor",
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
