#!/usr/bin/env python3
"""Fresh ACE cues per (type, mood) consecutive group for the Báthory chapter
(render R3). Caption family check against v4 cues.json: v4 captions carry
another episode's ble (bell/letter/valley) scene colour, so NO v4 cue is
reused; every group here gets a fresh cue. suspenso-v1 (generic suspense-dark
caption, 60 s) is likewise not reused as a span-length cue — groups exceed
60 s and music_mix would loop it; fresh generation at span length avoids the
in-group loop seam except where the 180 s cap binds (noted in cues.json).

Same proven local path as ACE-Step-1.5 background-tests/genera_suspenso.py:
pt backend + CPU offload, checkpoints from ACESTEP_CHECKPOINTS_DIR.
Duration = ceil(group span)+2 s, cap 180 s. Seeds stable per group.

Run: ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python gen_cues_bathory.py
Writes evidence/render/cues/, cues-raw/, cues.json.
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
ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get("ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")

# Base caption/bpm/key per cue type from workers/music.md cue-type table;
# scene colour folded in per group from its writer mood (English rendering).
TYPE_BASE = {
    "neutral-bed": (72, "C major", "neutral ambient background bed, soft sustained pads, low activity, unobtrusive under narration, instrumental, no vocals"),
    "tension": (84, "D minor", "cinematic tension underscore, pulsing low strings and muted percussion, rising pressure, sparse and urgent, instrumental, no vocals"),
    "suspense-dark": (70, "D minor", "dark cinematic suspense underscore, low string drone, sparse piano notes, slow ominous pulse, tense atmosphere, instrumental background music, no vocals, minimal, slow build"),
    "calm-resolve": (66, "D major", "calm reflective cinematic underscore, soft piano and warm sustained strings, resolved and quiet, instrumental, no vocals, slow settling decay"),
}
COLOUR = [
    "winter notary table in a village house, a sheet of paper no one can produce, cold light",
    "border castle on a hill at dawn, muddy roads, cooking smoke below, a household waking before sunrise",
    "great lady's castle at dusk above its village and fields, authority held without witnesses",
    "peasant girls arriving with bundles at a castle yard at dawn, seen from far away, uneasy hope",
    "notaries riding through winter villages with declaration sheets, a table set up in a great house",
    "winter night at a castle, armed men entering the yard, hushed dread, no violence shown",
    "winter road to a tribunal town, papers travelling, cold January light",
    "cold tribunal hall in January, two doors, high window, a sealed act on the table",
    "a witness seated at a declaration table beside an empty chair, a number repeated by hearsay",
    "village kitchen by firelight, hands kneading dough, low conversation, a road beyond the door",
    "old printed page of moralising history by a high window, black ink on yellowed paper, a century late",
    "silent castle at dusk above a village, one high window unlit, a closed door, stillness after everything",
]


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
    print(f"{len(groups)} (type,mood) groups")
    for i, g in enumerate(groups):
        print(f"  group{i} {g['type']} mood={g['mood']!r} span={g['end']-g['start']:.1f}s")
    cues_dir = EV / "cues"
    cues_dir.mkdir(parents=True, exist_ok=True)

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

    meta = []
    # resume: keep existing cues.json entries whose file exists
    existing = {}
    cj = EV / "cues.json"
    if cj.is_file():
        for e in json.loads(cj.read_text(encoding="utf-8")):
            if (cues_dir / e["file"]).is_file():
                existing[e["group"]] = e
    for i, g in enumerate(groups):
        if i in existing:
            meta.append(existing[i])
            print(f"cue{i} {g['type']} RESUMED (existing file)")
            continue
        bpm, keyscale, base = TYPE_BASE[g["type"]]
        caption = f"{base}, {COLOUR[i]}"
        span = g["end"] - g["start"]
        duration = min(int(-(-span // 1)) + 2, 180)
        seed = 7201 + i
        save_dir = EV / "cues-raw" / f"cue{i}-{g['type']}"
        save_dir.mkdir(parents=True, exist_ok=True)
        params = GenerationParams(task_type="text2music", thinking=False, caption=caption,
                                  lyrics="[Instrumental]", bpm=bpm, keyscale=keyscale,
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
        dst = cues_dir / f"cue{i}-{g['type']}.wav"
        shutil.copy2(src, dst)
        wall = round(time.time() - t0, 1)
        logger.info(f"cue{i} {g['type']} OK ({wall}s) -> {dst}")
        meta.append({"group": i, "type": g["type"], "mood": g["mood"],
                     "span_s": [round(g["start"], 3), round(g["end"], 3)],
                     "caption": caption, "bpm": bpm, "keyscale": keyscale, "seed": seed,
                     "duration_param_s": duration, "cap_180_applied": (int(-(-span // 1)) + 2) > 180,
                     "file": dst.name, "generated_from": str(src), "gen_wall_s": wall})
        cj.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    cj.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {cj} ({len(meta)} cues)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
