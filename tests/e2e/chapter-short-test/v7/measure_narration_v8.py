#!/usr/bin/env python3
"""Measurements for the v8 narration test (script+voice only):
ASR coverage whole-file (faster-whisper small, es, CPU int8) mapped per
line by manifest spans; per-line wpm; pause stats; F0 smoothness spot
(librosa pyin, per-fragment median; peaks = angry>=0.36 lines + bridges).
Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_narration_v8.py
Writes evidence/prologo-v8test/measurements-v8test.json.
"""
import json
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
EP = HERE.parent
EV = EP / "evidence" / "prologo-v8test"
WAV = EP / "evidence" / "guion-v8.wav"


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(exp, heard):
    if not exp:
        return 0.0
    return sum((Counter(exp) & Counter(heard)).values()) / len(exp)


def main() -> int:
    from faster_whisper import WhisperModel

    man = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = man["fragments"]
    lines = yaml.safe_load((EP / "segmented-v8.yaml").read_text(encoding="utf-8"))["lines"]
    assert len(frags) == len(lines) == 75

    spans, t = [], 0.0
    for f in frags:
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((t, t + d)); t += d

    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(str(WAV), language="es", beam_size=5, vad_filter=True)
    heard = [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segs]
    wall = round(time.time() - t0, 1)
    heard_words = norm_words(" ".join(s["text"] for s in heard))
    whole = coverage(norm_words(" ".join(l["text"] for l in lines)), heard_words)

    per_line, wpms = [], []
    for i, (f, l) in enumerate(zip(frags, lines)):
        st, en = spans[i]
        local = norm_words(" ".join(s["text"] for s in heard if s["end"] > st and s["start"] < en))
        w = len(norm_words(f["text"]))
        wpm = round(w / f["duration_s"] * 60, 1) if f["duration_s"] else 0
        wpms.append(wpm)
        per_line.append({"n": i + 1, "coverage": round(coverage(norm_words(l["text"]), local), 3),
                         "wpm": wpm, "duration_s": f["duration_s"]})
    covs = [r["coverage"] for r in per_line]

    # F0 spot
    import librosa
    medians = []
    for i in range(len(lines)):
        y, sr = librosa.load(str(EV / "fragments" / f"line-{i:04d}.wav"), sr=16000, mono=True)
        f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
        vals = f0[voiced] if f0 is not None else np.array([])
        vals = vals[~np.isnan(vals)] if len(vals) else np.array([])
        medians.append(round(float(np.median(vals)), 2) if len(vals) else None)
    deltas = [{"pair": [i, i + 1], "df0_hz": round(abs(medians[i] - medians[i - 1]), 2)}
              for i in range(1, len(medians)) if medians[i] is not None and medians[i - 1] is not None]
    peak_idx = [i for i, l in enumerate(lines)
                if (l.get("emotion") or {}).get("emotion") == "angry"
                and (l.get("emotion") or {}).get("intensity", 0) >= 0.36]
    peak_med = [medians[i] for i in peak_idx if medians[i] is not None]
    pauses = [f["pause_after_ms"] for f in frags]

    out = {
        "asr": {"model": "small", "language": "es", "device": "cpu-int8", "wall_s": wall,
                "whole_coverage": round(whole, 4),
                "coverage_mean": round(float(np.mean(covs)), 4),
                "coverage_min": round(float(np.min(covs)), 4),
                "per_line": per_line},
        "wpm": {"mean": round(float(np.mean(wpms)), 1), "min": min(wpms), "max": max(wpms),
                "speech_words": sum(len(norm_words(f["text"])) for f in frags),
                "speech_s": round(sum(f["duration_s"] for f in frags), 3)},
        "pauses_ms": {"n": len(pauses), "total_s": round(sum(pauses) / 1000, 3),
                      "min": min(pauses), "max": max(pauses), "mean": round(float(np.mean(pauses)), 1)},
        "span_total_s": round(t, 3),
        "f0_spot": {"median_f0_per_line": medians,
                    "max_adjacent_df0_hz": round(max(d["df0_hz"] for d in deltas), 2),
                    "top5_deltas": sorted(deltas, key=lambda d: -d["df0_hz"])[:5],
                    "angry_peak_lines": [i + 1 for i in peak_idx],
                    "angry_peak_median_hz": round(float(np.mean(peak_med)), 2) if peak_med else None,
                    "bridge_lines_33_35_median_hz": round(float(np.nanmean(
                        [medians[i] for i in (32, 33, 34) if medians[i] is not None])), 2) if any(medians[i] for i in (32, 33, 34)) else None},
    }
    (EV / "measurements-v8test.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ASR wall {wall}s whole={whole:.4f} mean={out['asr']['coverage_mean']} min={out['asr']['coverage_min']}")
    print(f"wpm mean={out['wpm']['mean']} range {out['wpm']['min']}-{out['wpm']['max']} speech={out['wpm']['speech_words']}w/{out['wpm']['speech_s']}s")
    print(f"F0 maxΔ={out['f0_spot']['max_adjacent_df0_hz']}Hz peaks={out['f0_spot']['angry_peak_lines']} med={out['f0_spot']['angry_peak_median_hz']}Hz bridge={out['f0_spot']['bridge_lines_33_35_median_hz']}Hz")
    print(f"pauses total={out['pauses_ms']['total_s']}s mean={out['pauses_ms']['mean']}ms span={out['span_total_s']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
