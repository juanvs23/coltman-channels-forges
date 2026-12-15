#!/usr/bin/env python3
"""Fresh ACE cues per scene moment for the v4 episode (music-voice-fixes-v4 T3).

V3 reused cached cues by type across moments; the operator heard the
music not fitting the moments. V4 generates one FRESH cue per scene
group (consecutive lines sharing a writer `music.type`), with the
caption derived from that group's scene content + writer mood through
the `workers/music.md` cue-type translation table, at a duration
covering the group span (ceil + 2 s margin, so `music_mix.py` never
has to loop inside a group).

Same proven local path as ACE-Step-1.5's background-test
`genera_suspenso.py`: pt backend + CPU offload for the 8 GB card,
checkpoints from ACESTEP_CHECKPOINTS_DIR. Run with the ACE venv:

  ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
    /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python gen_cues_v4.py

Writes (gitignored evidence): cues-raw/<group>/ generations,
cues/cue<i>-<type>.wav copies, and cues.json (group -> caption, bpm,
key, seed, duration param, source path). Seeds are stable per group
so a re-run is auditable (ACE audio is not claimed deterministic).
Loudness matching across cues happens separately, before ducking
(measure with ffmpeg loudnorm; see the v4 README addendum).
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
EV4 = HERE / "evidence" / "v4"
ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get(
    "ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")

# Cue-type rows from workers/music.md (caption style / bpm / key), with
# each group's scene colour + writer mood folded into the caption.
# Group order follows segmented-v3.yaml music types: neutral-bed
# (hook+context) / tension (escalation) / suspense-dark (reveal) /
# calm-resolve (closure).
CUPS = [
    {
        "type": "neutral-bed", "bpm": 72, "keyscale": "C major", "seed": 7101,
        "caption": ("neutral ambient background bed, soft sustained pads, low activity, "
                    "unobtrusive under narration, quiet night around an old church tower, "
                    "contained waiting mood, instrumental, no vocals"),
        "scene": "hook+context: the bell without its striker at night; waiting in the archive",
    },
    {
        "type": "tension", "bpm": 84, "keyscale": "D minor", "seed": 7102,
        "caption": ("cinematic tension underscore, pulsing low strings and muted percussion, "
                    "rising pressure, sparse and urgent, lamps going out one by one in a "
                    "dark village, instrumental, no vocals"),
        "scene": "escalation: the sound before midnight, lamps out without wind, rope moving alone",
    },
    {
        "type": "suspense-dark", "bpm": 70, "keyscale": "D minor", "seed": 7103,
        "caption": ("dark cinematic suspense underscore, low string drone, sparse piano notes, "
                    "slow ominous pulse, tense atmosphere, hushed discovery at dawn, a sealed "
                    "letter hidden in old wood, instrumental background music, no vocals, "
                    "minimal, slow build"),
        "scene": "reveal: a sealed letter in the beam at dawn, written in the crossed-out line's ink",
    },
    {
        "type": "calm-resolve", "bpm": 66, "keyscale": "D major", "seed": 7104,
        "caption": ("calm reflective cinematic underscore, soft piano and warm sustained "
                    "strings, resolved and quiet, a valley asleep again under a clear quiet "
                    "sky, residual stillness, instrumental, no vocals"),
        "scene": "closure: the letter buried by the tower, the valley asleep, three slow knocks in winter",
    },
]


def group_spans() -> list[dict]:
    """Consecutive-line groups by music.type over the v4 manifest spans."""
    import yaml

    manifest = json.loads((EV4 / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load((HERE / "segmented-v3.yaml").read_text(encoding="utf-8"))["lines"]
    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"], line["music"].get("mood")))
        t += dur
    groups: list[dict] = []
    for start, end, cue_type, mood in spans:
        if groups and groups[-1]["type"] == cue_type:
            groups[-1]["end"] = end
            groups[-1]["moods"].append(mood)
        else:
            groups.append({"start": start, "end": end, "type": cue_type, "moods": [mood]})
    return groups


def main() -> int:
    sys.path.insert(0, str(ACE_ROOT))
    from loguru import logger

    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    groups = group_spans()
    if [g["type"] for g in groups] != [c["type"] for c in CUPS]:
        raise SystemExit(f"group types {[g['type'] for g in groups]} != caption table "
                         f"{[c['type'] for c in CUPS]} — fix the table, never guess a cue")
    cues_dir = EV4 / "cues"
    cues_dir.mkdir(parents=True, exist_ok=True)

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

    meta = []
    for i, (g, cup) in enumerate(zip(groups, CUPS)):
        span = g["end"] - g["start"]
        duration = int(-(-span // 1)) + 2  # ceil(span) + 2 s margin: no in-group loop seam
        if duration > 180:
            raise SystemExit(f"group {i} needs {duration}s > 180s ACE attempt cap")
        save_dir = EV4 / "cues-raw" / f"cue{i}-{cup['type']}"
        save_dir.mkdir(parents=True, exist_ok=True)
        params = GenerationParams(
            task_type="text2music",
            thinking=False,
            caption=cup["caption"],
            lyrics="[Instrumental]",
            bpm=cup["bpm"],
            keyscale=cup["keyscale"],
            timesignature="4",
            vocal_language="en",
            duration=duration,
            inference_steps=8,
            guidance_scale=1.0,
            seed=cup["seed"],
        )
        t0 = time.time()
        result = generate_music(dit, llm, params=params,
                                config=GenerationConfig(batch_size=1, audio_format="wav"),
                                save_dir=str(save_dir))
        if not result.success:
            logger.error(f"cue{i} FAILED ({time.time() - t0:.1f}s): {result.status_message}")
            return 1
        src = result.audios[0].get("path") if result.audios else None
        if not src or not Path(src).exists():
            logger.error(f"cue{i}: generation reported success but no audio at {src!r}")
            return 1
        dst = cues_dir / f"cue{i}-{cup['type']}.wav"
        shutil.copy2(src, dst)
        logger.info(f"cue{i} {cup['type']} OK ({time.time() - t0:.1f}s) -> {dst}")
        meta.append({
            "group": i, "type": cup["type"], "span_s": [round(g["start"], 3), round(g["end"], 3)],
            "moods": g["moods"], "scene": cup["scene"], "caption": cup["caption"],
            "bpm": cup["bpm"], "keyscale": cup["keyscale"], "seed": cup["seed"],
            "duration_param_s": duration, "file": dst.name, "generated_from": str(src),
        })

    (EV4 / "cues.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                   encoding="utf-8")
    logger.info(f"wrote {EV4 / 'cues.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
