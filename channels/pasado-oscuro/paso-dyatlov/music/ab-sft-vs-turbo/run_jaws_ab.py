#!/usr/bin/env python3
"""Low-bass horror A/B: acestep-v15-turbo vs acestep-v15-sft (semitone ostinato)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
OUT_DIR = Path(__file__).resolve().parent

PROMPT = {
    "id": "jaws-low-bass",
    "caption": (
        "Instrumental orchestral horror suspense cue, strictly low-register bass focus, "
        "no bright highs, no soaring melodies, no vocals, no drums. Centered on a "
        "menacing solo contrabass and low cello unison playing a slow, ominous two-note "
        "alternating minor-second semitone ostinato (E1 to F1, deep 40-110 Hz sub-bass "
        "resonance), gradually accelerating from 56 BPM toward 84 BPM like an approaching "
        "predator. Sparse contrabassoon and bass trombone dark growl doubling the lowest "
        "beats, occasional muted distant timpani pulse, very faint sul ponticello string "
        "cluster far in the background during swells only. Heavy close-miked low-end weight, "
        "rolled-off treble above 5 kHz, dry dark hall acoustics, relentless primal dread."
    ),
    "bpm": 62,
    "keyscale": "E minor",
}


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
    t0 = time.time()
    params = GenerationParams(
        task_type="text2music",
        caption=PROMPT["caption"],
        lyrics="[Instrumental]",
        instrumental=True,
        bpm=PROMPT["bpm"],
        keyscale=PROMPT["keyscale"],
        duration=30.0,
        inference_steps=steps,
        guidance_scale=guidance_scale,
        seed=77,
        thinking=False,
    )
    cfg = GenerationConfig(
        batch_size=1,
        use_random_seed=False,
        seeds=[77],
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
    dst = None
    if res.success and res.audios:
        src = res.audios[0].get("path")
        if src and Path(src).exists():
            dst_p = model_out / f"{PROMPT['id']}.wav"
            Path(src).rename(dst_p)
            dst = str(dst_p)

    del handler
    torch.cuda.empty_cache()
    return {
        "model": model_name,
        "steps": steps,
        "guidance_scale": guidance_scale,
        "init_s": init_s,
        "elapsed_s": elapsed_s,
        "peak_allocated_mb": peak_mb,
        "peak_reserved_mb": peak_reserved_mb,
        "success": bool(res.success),
        "path": dst,
        "error": None if res.success else str(getattr(res, "error", res.status_message)),
    }


def main() -> None:
    target = sys.argv[1]
    if target == "turbo":
        out = run_model("acestep-v15-turbo", steps=8, guidance_scale=1.0)
    else:
        out = run_model("acestep-v15-sft", steps=50, guidance_scale=7.0)
    (OUT_DIR / f"results-jaws-{target}.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
