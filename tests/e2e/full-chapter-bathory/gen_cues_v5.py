#!/usr/bin/env python3
"""v5 opening cues (chapter-v5-polish T2): regenerate ONLY the opening
music groups (0 hook, 1-2 opening context — the neutral-bed/calm-type beds
the operator scored as calling to calm) with medieval-intrigue captions.
Later groups keep their v1 cues read-only from evidence/render/cues/.

Same proven local path as ACE-Step-1.5 background-tests/genera_suspenso.py:
pt backend + CPU offload, checkpoints from ACESTEP_CHECKPOINTS_DIR.
Duration = ceil(group span)+2 s, cap 180 s (music_mix loops the remainder
inside groups 1-2). Seeds 7501-7503, recorded in cues-v5.json.
Captions carry no calm/resolve/soothing language: low strings drone,
frame drums, hurdy-gurdy edge, ominous pulse, strong from the first second.

Run: ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python gen_cues_v5.py
Writes evidence/v5/cues/, cues-raw/, cues-v5.json.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(k, None)

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence" / "render"
V5 = HERE / "evidence" / "v5"
ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get("ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")

OPENING_GROUPS = [0, 1, 2]  # hook + opening context (neutral-bed in v1)
BASE = ("medieval intrigue cinematic underscore, low strings drone, frame drums, "
        "hurdy-gurdy edge, ominous pulse, strong and urgent from the first second, "
        "dark atmosphere, instrumental background music, no vocals")
COLOUR = {
    0: "winter notary table in a village house, a sheet of paper no one can produce, cold light",
    1: ("border castle on a hill at dawn, muddy roads, cooking smoke below, "
        "a household waking before sunrise, drums approaching"),
    2: ("great lady's castle at dusk above its village and fields, authority held "
        "without witnesses, hurdy-gurdy edge sharpening"),
}
BPM = {0: 72, 1: 76, 2: 80}
SEED = {0: 7501, 1: 7502, 2: 7503}


def group_spans() -> list[dict]:
    import yaml

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load((HERE / "segmented.yaml").read_text(encoding="utf-8"))["lines"]
    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"], line["music"].get("mood")))
        t += dur
    groups: list[dict] = []
    for start, end, cue_type, mood in spans:
        key = (cue_type, mood)
        if groups and (groups[-1]["type"], groups[-1]["mood"]) == key:
            groups[-1]["end"] = end
        else:
            groups.append({"start": start, "end": end, "type": cue_type, "mood": mood})
    return groups


def main() -> int:
    sys.path.insert(0, str(ACE_ROOT))
    from loguru import logger

    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    groups = group_spans()
    cues_dir = V5 / "cues"
    cues_dir.mkdir(parents=True, exist_ok=True)
    meta_path = V5 / "cues-v5.json"
    existing = {}
    if meta_path.is_file():
        for e in json.loads(meta_path.read_text(encoding="utf-8")):
            if (cues_dir / e["file"]).is_file():
                existing[e["group"]] = e

    todo = [i for i in OPENING_GROUPS if i not in existing]
    if todo:
        dit = AceStepHandler()
        msg, ok = dit.initialize_service(project_root=str(ACE_ROOT), config_path="acestep-v15-turbo",
                                         device="auto", offload_to_cpu=True)
        if not ok:
            logger.error(f"DiT init failed: {msg}")
            return 1
        llm = LLMHandler()
        msg, ok = llm.initialize(checkpoint_dir=CHECKPOINT_DIR, lm_model_path="acestep-5Hz-lm-0.6B",
                                 backend="pt", device="auto", offload_to_cpu=True, dtype=None)
        if not ok:
            logger.error(f"LLM init failed: {msg}")
            return 1

    meta = [existing[i] for i in OPENING_GROUPS if i in existing]
    for i in todo:
        g = groups[i]
        caption = f"{BASE}, {COLOUR[i]}"
        span = g["end"] - g["start"]
        duration = min(int(-(-span // 1)) + 2, 180)
        seed = SEED[i]
        save_dir = V5 / "cues-raw" / f"cue{i}-medieval-intrigue"
        save_dir.mkdir(parents=True, exist_ok=True)
        params = GenerationParams(task_type="text2music", thinking=False, caption=caption,
                                  lyrics="[Instrumental]", bpm=BPM[i], keyscale="D minor",
                                  timesignature="4", vocal_language="en", duration=duration,
                                  inference_steps=8, guidance_scale=1.0, seed=seed)
        t0 = time.time()
        result = generate_music(dit, llm, params=params,
                                config=GenerationConfig(batch_size=1, audio_format="wav"),
                                save_dir=str(save_dir))
        if not result.success:
            logger.error(f"cue{i} FAILED ({time.time()-t0:.1f}s): {result.status_message}")
            return 1
        src = result.audios[0].get("path") if result.audios else None
        if not src or not Path(src).exists():
            logger.error(f"cue{i}: no audio at {src!r}")
            return 1
        dst = cues_dir / f"cue{i}-medieval-intrigue.wav"
        shutil.copy2(src, dst)
        wall = round(time.time() - t0, 1)
        logger.info(f"cue{i} medieval-intrigue OK ({wall}s) -> {dst}")
        meta.append({"group": i, "v1_type": g["type"], "mood": g["mood"],
                     "span_s": [round(g["start"], 3), round(g["end"], 3)],
                     "caption": caption, "bpm": BPM[i], "keyscale": "D minor", "seed": seed,
                     "duration_param_s": duration, "cap_180_applied": (int(-(-span // 1)) + 2) > 180,
                     "file": dst.name, "generated_from": str(src), "gen_wall_s": wall})
        meta.sort(key=lambda e: e["group"])
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {meta_path} ({len(meta)} cues)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
