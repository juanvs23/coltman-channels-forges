#!/usr/bin/env python3
"""R7 measurements for the Báthory render pass.

- ASR coverage: whole-file transcribe narration.wav (faster-whisper small,
  es, CPU int8) then word-level coverage vs the lines texts (normalized
  accents/case, spelled numbers as scripted), plus per-act spans.
- Per-act wpm from the combined fragments manifest.
- Mix loudness (ffmpeg loudnorm) + narration duration vs mixing total.
- F0 spot-check (librosa pyin): escalation peak line vs neighbours.

Run with the index-tts venv python:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_render.py
Writes evidence/render/measurements.json. Device/time are recorded.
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
EV = HERE / "evidence" / "render"
ACT_RANGES = [(1, 10), (11, 34), (35, 55), (56, 83), (84, 102), (103, 126),
              (127, 145), (146, 163), (164, 187), (188, 202), (203, 203)]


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
    err = proc.stderr
    stats = json.loads(err[err.rfind("{", 0, err.rfind("}")):err.rfind("}") + 1])
    return {k: float(stats[k]) for k in ("input_i", "input_tp", "input_lra")}


def duration_s(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def main() -> int:
    from faster_whisper import WhisperModel

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = manifest["fragments"]
    import yaml
    lines = yaml.safe_load((HERE / "segmented.yaml").read_text(encoding="utf-8"))["lines"]

    # per-act wpm + spans
    acts = []
    cursor = 0.0
    spans = []
    for f in frags:
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((cursor, cursor + d))
        cursor += d
    for ai, (a, b) in enumerate(ACT_RANGES, 1):
        chunk = frags[a - 1:b]
        words = sum(len(norm_words(f["text"])) for f in chunk)
        speech = sum(f["duration_s"] for f in chunk)
        acts.append({"act": ai, "lines": [a, b], "words": words,
                     "speech_s": round(speech, 3), "wpm_speech": round(words / speech * 60, 1) if speech else 0})

    # F0 spot-check: escalation peak = line with angry 0.40 (find) + neighbours
    peak_idx = None
    for i, l in enumerate(lines):
        em = l.get("emotion") or {}
        val = em.get("intensity") if isinstance(em, dict) else None
        if val == 0.4:
            peak_idx = i
            break
    f0 = {}
    if peak_idx is not None:
        import librosa
        for label, idx in [("before", peak_idx - 1), ("peak", peak_idx), ("after", peak_idx + 1)]:
            if 0 <= idx < len(frags):
                path = EV / "fragments" / frags[idx]["file"]
                y, sr = librosa.load(str(path), sr=22050, mono=True)
                f0arr, voiced, _ = librosa.pyin(y, fmin=50, fmax=300, sr=sr)
                vals = f0arr[voiced] if f0arr is not None else np.array([])
                vals = vals[~np.isnan(vals)] if vals.size else vals
                f0[label] = {"line": idx + 1,
                             "median_hz": round(float(np.median(vals)), 1) if vals.size else None,
                             "mean_hz": round(float(np.mean(vals)), 1) if vals.size else None,
                             "p90_hz": round(float(np.percentile(vals, 90)), 1) if vals.size else None}

    # whole-file ASR
    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, info = model.transcribe(str(EV / "narration.wav"), language="es",
                                  beam_size=5, vad_filter=True)
    heard_segments = [{"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()} for s in segs]
    heard_words = norm_words(" ".join(s["text"] for s in heard_segments))
    asr_wall = round(time.time() - t0, 1)

    per_line_cov = []
    for i, (f, line) in enumerate(zip(frags, lines)):
        st, en = spans[i]
        local = norm_words(" ".join(s["text"] for s in heard_segments if s["end"] > st and s["start"] < en))
        per_line_cov.append({"line": i + 1, "coverage": round(coverage(norm_words(line["text"]), local), 3)})
    all_exp = norm_words(" ".join(l["text"] for l in lines))
    whole_cov = coverage(all_exp, heard_words)
    covs = [r["coverage"] for r in per_line_cov]

    loud = loudnorm_measure(EV / "mezcla.wav")
    out = {
        "asr": {"model": "small", "language": "es", "device": "cpu-int8",
                "wall_s": asr_wall, "segments": len(heard_segments),
                "whole_coverage": round(whole_cov, 4),
                "coverage_mean": round(float(np.mean(covs)), 4),
                "coverage_min": round(float(np.min(covs)), 4),
                "per_line": per_line_cov,
                "heard_text": " ".join(s["text"] for s in heard_segments)},
        "acts_wpm": acts,
        "narration_duration_s": round(duration_s(EV / "narration.wav"), 3),
        "mezcla_duration_s": round(duration_s(EV / "mezcla.wav"), 3),
        "mix_loudness": {"integrated_lufs_I-18measure": loud["input_i"],
                         "true_peak_dbtp": loud["input_tp"], "lra": loud["input_lra"]},
        "f0_spotcheck": {"peak_line_index": (peak_idx + 1) if peak_idx is not None else None, "lines": f0},
        "manifest_span_total_s": round(cursor, 3),
    }
    (EV / "measurements.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ASR wall {asr_wall}s whole_cov={whole_cov:.4f} mean={out['asr']['coverage_mean']} min={out['asr']['coverage_min']} "
          f"mix {loud['input_i']} LUFS TP {loud['input_tp']} F0={f0}")
    for a in acts:
        print(f"act{a['act']:02d} lines {a['lines']} words {a['words']} speech {a['speech_s']}s wpm {a['wpm_speech']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
