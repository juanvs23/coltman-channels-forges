#!/usr/bin/env python3
"""Controlled A/B benchmark: acestep-v15-turbo vs acestep-v15-sft on 8 GB VRAM."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
OUT_DIR = Path(__file__).resolve().parent

PROMPTS = [
    {
        "id": "cold-archive",
        "caption": (
            "Instrumental cold investigative documentary underscore, 58 BPM, D minor, "
            "4/4 time. Sparse low muted cello sustained notes, soft distant felt piano "
            "single-note motif with long room decay, subtle airy low-pass pad. No drums, "
            "no vocals, austere Soviet archive atmosphere, quiet headroom for narration."
        ),
        "bpm": 58,
        "keyscale": "D minor",
    },
    {
        "id": "tension-urals",
        "caption": (
            "Instrumental psychological horror suspense cue, 54 BPM, A minor, free pulse. "
            "High sul ponticello violin harmonic drone, dissonant minor second string swell, "
            "low contrabass heartbeat tremolo, rare distant muted timpani thud. No melodies, "
            "no vocals, oppressive cold mountain dread, slow tension build."
        ),
        "bpm": 54,
        "keyscale": "A minor",
    },
]


def run_model(model_name: str, steps: int, guidance_scale: float) -> dict:
    sys.path.insert(0, str(ACE_ROOT))
    import torch
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    t_init = time.time()
    handler = AceStepHandler()
    status, ok = handler.initialize_service(
        project_root=str(ACE_ROOT),
        config_path=model_name,
        device="cuda",
        offload_to_cpu=True,
        offload_dit_to_cpu=True,
    )
    init_s = round(time.time() - t_init, 2)
    if not ok:
        return {"model": model_name, "error": f"init failed: {status}"}

    model_out = OUT_DIR / model_name
    model_out.mkdir(parents=True, exist_ok=True)
    results = {"model": model_name, "steps": steps, "guidance_scale": guidance_scale, "init_s": init_s, "tracks": []}

    for item in PROMPTS:
        torch.cuda.reset_peak_memory_stats()
        t0 = time.time()
        params = GenerationParams(
            task_type="text2music",
            caption=item["caption"],
            lyrics="[Instrumental]",
            instrumental=True,
            bpm=item["bpm"],
            keyscale=item["keyscale"],
            duration=30.0,
            inference_steps=steps,
            guidance_scale=guidance_scale,
            seed=42,
            thinking=False,
        )
        cfg = GenerationConfig(
            batch_size=1,
            use_random_seed=False,
            seeds=[42],
            audio_format="wav",
        )
        res = generate_music(
            dit_handler=handler,
            llm_handler=None,
            params=params,
            config=cfg,
            save_dir=str(model_out),
        )
        elapsed_s = round(time.time() - t0, 2)
        peak_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
        peak_reserved_mb = round(torch.cuda.max_memory_reserved() / (1024 * 1024), 1)
        src_path = None
        if res.success and res.audios:
            src_path = res.audios[0].get("path")
            if src_path and Path(src_path).exists():
                dst = model_out / f"{item['id']}.wav"
                Path(src_path).rename(dst)
                src_path = str(dst)
        results["tracks"].append(
            {
                "id": item["id"],
                "success": bool(res.success),
                "path": src_path,
                "elapsed_s": elapsed_s,
                "peak_allocated_mb": peak_mb,
                "peak_reserved_mb": peak_reserved_mb,
                "error": None if res.success else str(getattr(res, "error", res.status_message)),
            }
        )

    del handler
    torch.cuda.empty_cache()
    return results


def main() -> None:
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    out = {}
    if target in ("all", "turbo"):
        out["turbo"] = run_model("acestep-v15-turbo", steps=8, guidance_scale=1.0)
    if target in ("all", "sft"):
        out["sft"] = run_model("acestep-v15-sft", steps=50, guidance_scale=7.0)
    results_file = OUT_DIR / f"results-{target}.json"
    results_file.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
