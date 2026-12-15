#!/usr/bin/env python3
"""Prologue-only v6 music (myth-first-v6, narrowed scope): regenerate EVERY
cue used in the prologue short with intense medieval captions (frame drums /
taiko low hits, hurdy-gurdy edge, dissonant low strings, male-choir drone,
ominous pulse — strong from the first second; NO soft/calm/soothing/resolve
language anywhere, final question tail stays tense-unresolved).

Same proven local path as ACE-Step-1.5 outputs/background-tests/
genera_suspenso.py and gen_cues_v5.py: pt backend + CPU offload, checkpoints
from ACESTEP_CHECKPOINTS_DIR. Duration = ceil(group span)+2 s, cap 180 s
(music_mix loops inside longer groups). Seeds 8601-8608 recorded in
cues-prologo.json. Each generated cue is then loudness-matched pre-duck to
-18 LUFS (constant gain, ceiling -1.0 dBTP) into evidence/prologo-v6/
cues-matched/ (raw generations kept in cues-raw/).

Run: ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python gen_cues_prologo.py
Requires evidence/prologo-v6/fragments/manifest.json (narration spans).
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
    os.environ.pop(k, None)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE.parent / "evidence" / "prologo-v6"
ACE_ROOT = Path("/mnt/1TB/IA/ACE-Step-1.5")
CHECKPOINT_DIR = os.environ.get(
    "ACESTEP_CHECKPOINTS_DIR", "/mnt/1TB/IA/ACE-Step-1.5/checkpoints")

BASE = ("intense medieval cinematic underscore, frame drums and taiko low hits, "
        "hurdy-gurdy edge, dissonant low strings, male choir drone, ominous pulse, "
        "strong and urgent from the first second, dark relentless atmosphere, "
        "instrumental background music, no vocals")
COLOUR = [
    "moonlit stone castle window at night, a woven legend whispered in village kitchens, red drape in candlelight",
    "gothic castle on a hill under full moon, fog over the valley, a great lady silhouette watching from a high window",
    "candlelit great hall of a stone castle, servants moving in fearful silence, a portrait of power growing in retelling",
    "village girls with bundles crossing a castle courtyard at dawn, a great door closing, mothers watching from the road",
    "winter village kitchen around a hearth fire, whispering neighbours, a rumour swelling with every retelling",
    "old manuscript on a wooden table by candlelight, a printed legend taking terrible shape, ink and shadow",
    "ancient library shelves, leather-bound books and quills, centuries of retelling, a legend hardening into an icon",
    "silent stone castle at dusk above a sleeping village, one dark window, an unresolved question hanging in cold air",
]
BPM = [88, 92, 96, 100, 104, 98, 92, 84]
SEED = [8601, 8602, 8603, 8604, 8605, 8606, 8607, 8608]
TARGET_LUFS = -18.0
CEILING_DBTP = -1.0


def group_spans() -> list[dict]:
    import yaml

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load((HERE / "segmented-prologo-v6.yaml").read_text(encoding="utf-8"))["lines"]
    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"], line["music"].get("mood")))
        t += dur
    groups: list[dict] = []
    for start, end, cue_type, mood in spans:
        if groups and (groups[-1]["type"], groups[-1]["mood"]) == (cue_type, mood):
            groups[-1]["end"] = end
        else:
            groups.append({"start": start, "end": end, "type": cue_type, "mood": mood})
    return groups


def loudnorm_measure(path: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    for opening in range(len(r.stderr) - 1, -1, -1):
        if r.stderr[opening] == "{":
            try:
                stats = json.loads(r.stderr[opening:r.stderr.rfind("}") + 1])
            except json.JSONDecodeError:
                continue
            if "input_i" in stats and "input_tp" in stats:
                return {"lufs": float(stats["input_i"]), "true_peak_dbtp": float(stats["input_tp"])}
    raise SystemExit(f"loudnorm printed no stats for {path}")


def rms_db(path: Path, head_only_s: float | None = None) -> float:
    cmd = ["ffmpeg", "-hide_banner", "-i", str(path)]
    if head_only_s:
        cmd += ["-t", str(head_only_s)]
    cmd += ["-af", "astats=metadata=1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    hits = re.findall(r"RMS level dB:\s+(-?\d+\.\d+|-inf)", r.stderr)
    if not hits:
        raise SystemExit(f"astats printed no RMS for {path}")
    return float(hits[-1])


def match_cue(src: Path, dst: Path) -> dict:
    """Constant gain toward TARGET_LUFS pre-duck; ceiling wins if it binds."""
    before = loudnorm_measure(src)
    gain = TARGET_LUFS - before["lufs"]
    if before["true_peak_dbtp"] + gain > CEILING_DBTP:
        gain = CEILING_DBTP - before["true_peak_dbtp"]
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                        "-af", f"volume={gain:.2f}dB", "-c:a", "pcm_s16le", str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"match failed for {src}: {r.stderr[-1000:]}")
    after = loudnorm_measure(dst)
    return {"loudness_before": before, "rms_before_db": rms_db(src),
            "rms_first5s_before_db": rms_db(src, 5),
            "applied_gain_db": round(gain, 2),
            "loudness_after": after, "rms_after_db": rms_db(dst),
            "rms_first5s_after_db": rms_db(dst, 5)}


def main() -> int:
    sys.path.insert(0, str(ACE_ROOT))
    from loguru import logger

    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    groups = group_spans()
    assert len(groups) == len(SEED), f"expected {len(SEED)} music groups, got {len(groups)}: {groups}"
    cues_dir = EV / "cues"
    matched_dir = EV / "cues-matched"
    for d in (cues_dir, matched_dir):
        d.mkdir(parents=True, exist_ok=True)
    meta_path = EV / "cues-prologo.json"
    existing = {}
    if meta_path.is_file():
        for e in json.loads(meta_path.read_text(encoding="utf-8")):
            if (cues_dir / e["file"]).is_file() and (matched_dir / e["matched_file"]).is_file():
                existing[e["group"]] = e

    todo = [i for i in range(len(groups)) if i not in existing]
    dit = llm = None
    if todo:
        dit = AceStepHandler()
        msg, ok = dit.initialize_service(project_root=str(ACE_ROOT), config_path="acestep-v15-turbo",
                                         device="auto", offload_to_cpu=True)
        if not ok:
            logger.error(f"DiT init failed: {msg}")
            return 1
        logger.info(f"DiT ready: {msg}")
        llm = LLMHandler()
        msg, ok = llm.initialize(checkpoint_dir=CHECKPOINT_DIR, lm_model_path="acestep-5Hz-lm-0.6B",
                                 backend="pt", device="auto", offload_to_cpu=True, dtype=None)
        if not ok:
            logger.error(f"LLM init failed: {msg}")
            return 1
        logger.info(f"LLM ready: {msg}")

    meta = [existing[i] for i in sorted(existing)]
    for i in todo:
        g = groups[i]
        caption = f"{BASE}, {COLOUR[i]}"
        span = g["end"] - g["start"]
        duration = min(math.ceil(span) + 2, 180)
        seed = SEED[i]
        save_dir = EV / "cues-raw" / f"cue{i}-intense"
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
        dst = cues_dir / f"cue{i}-intense.wav"
        shutil.copy2(src, dst)
        wall = round(time.time() - t0, 1)
        logger.info(f"cue{i} intense OK ({wall}s) -> {dst}")
        match = match_cue(dst, matched_dir / dst.name)
        meta.append({"group": i, "type": g["type"], "mood": g["mood"],
                     "span_s": [round(g["start"], 3), round(g["end"], 3)],
                     "caption": caption, "bpm": BPM[i], "keyscale": "D minor", "seed": seed,
                     "duration_param_s": duration, "cap_180_applied": (math.ceil(span) + 2) > 180,
                     "file": dst.name, "matched_file": dst.name,
                     "generated_from": str(src), "gen_wall_s": wall, **match})
        meta.sort(key=lambda e: e["group"])
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {meta_path} ({len(meta)} cues)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
