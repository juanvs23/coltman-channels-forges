#!/usr/bin/env python3
"""Measurements for the Báthory short test.

- ASR coverage: whole-file transcribe of the short narration (faster-whisper
  `small`, es, CPU int8 —the measure_render.py law), word coverage mapped
  per line by manifest spans (sample = every line of the short file);
- per-group wpm from the fragments manifest;
- mix loudness (ffmpeg loudnorm) and narration/mix durations.

Run with the IndexTTS venv python:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_short.py
Writes evidence/measurements-short.json.
"""

import json
import re
import subprocess
import time
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(exp_words, hrd_words):
    if not exp_words:
        return 0.0
    inter = sum((Counter(exp_words) & Counter(hrd_words)).values())
    return inter / len(exp_words)


def loudnorm_measure(path):
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path),
                           "-af", "loudnorm=I=-18:TP=-1:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True)
    stats = json.loads(proc.stderr[proc.stderr.rfind("{", 0, proc.stderr.rfind("}")):proc.stderr.rfind("}") + 1])
    return {k: float(stats[k]) for k in ("input_i", "input_tp", "input_lra")}


def duration_s(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def main() -> int:
    from faster_whisper import WhisperModel
    import yaml

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = manifest["fragments"]
    lines = yaml.safe_load((HERE / "segmented-short.yaml").read_text(encoding="utf-8"))["lines"]

    spans, cursor = [], 0.0
    for f in frags:
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((cursor, cursor + d))
        cursor += d

    # per-music-group wpm (groups by consecutive type+mood, as mixed)
    groups, gi = [], 0
    for f, line in zip(frags, lines):
        key = (line["music"]["type"], line["music"].get("mood"))
        if not groups or groups[-1]["key"] != key:
            groups.append({"key": key, "lines": [], "words": 0, "speech_s": 0.0})
        groups[-1]["lines"].append(line["orig_line"])
        groups[-1]["words"] += len(norm_words(f["text"]))
        groups[-1]["speech_s"] += f["duration_s"]
    for g in groups:
        g["wpm_speech"] = round(g["words"] / g["speech_s"] * 60, 1) if g["speech_s"] else 0
        del g["key"]

    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _info = model.transcribe(str(EV / "narration.wav"), language="es",
                                   beam_size=5, vad_filter=True)
    heard_segments = [{"start": round(s.start, 3), "end": round(s.end, 3),
                       "text": s.text.strip()} for s in segs]
    heard_words = norm_words(" ".join(s["text"] for s in heard_segments))
    asr_wall = round(time.time() - t0, 1)

    per_line_cov = []
    for i, (f, line) in enumerate(zip(frags, lines)):
        st, en = spans[i]
        local = norm_words(" ".join(s["text"] for s in heard_segments
                                     if s["end"] > st and s["start"] < en))
        per_line_cov.append({"n": i + 1, "orig_line": line["orig_line"],
                             "coverage": round(coverage(norm_words(line["text"]), local), 3)})
    whole_cov = coverage(norm_words(" ".join(l["text"] for l in lines)), heard_words)
    covs = [r["coverage"] for r in per_line_cov]

    loud = loudnorm_measure(EV / "mezcla-corto.wav")
    out = {
        "asr": {"model": "small", "language": "es", "device": "cpu-int8", "wall_s": asr_wall,
                "segments": len(heard_segments), "whole_coverage": round(whole_cov, 4),
                "coverage_mean": round(float(np.mean(covs)), 4),
                "coverage_min": round(float(np.min(covs)), 4), "per_line": per_line_cov},
        "groups_wpm": groups,
        "narration_duration_s": round(duration_s(EV / "narration.wav"), 3),
        "mix_duration_s": round(duration_s(EV / "mezcla-corto.wav"), 3),
        "mix_loudness": {"integrated_lufs_I-18measure": loud["input_i"],
                         "true_peak_dbtp": loud["input_tp"], "lra": loud["input_lra"]},
        "manifest_span_total_s": round(cursor, 3),
    }
    (EV / "measurements-short.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ASR wall {asr_wall}s whole_cov={whole_cov:.4f} mean={out['asr']['coverage_mean']} "
          f"min={out['asr']['coverage_min']} mix {loud['input_i']} LUFS TP {loud['input_tp']}")
    for g in groups:
        print(f"group lines {g['lines'][0]}-{g['lines'][-1]} words {g['words']} "
              f"speech {g['speech_s']:.1f}s wpm {g['wpm_speech']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
