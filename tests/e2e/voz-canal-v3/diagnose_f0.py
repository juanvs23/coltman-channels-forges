#!/usr/bin/env python3
"""Per-fragment F0 diagnosis — is a wide joined-render span real or an artifact?

For each candidate, computes F0 median / p10 / p90 / span (pyin 50-400 Hz) and
centroid on each of the 3 rendered fragments AND the joined render. A joined
span far above every fragment's span (or a p10 that drops to the low zone only
in the joined file) flags a pyin octave error or a sub-bass glitch localized to
one fragment, not a genuine contour.

Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python diagnose_f0.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"


def stats(path):
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
    v = f0[voiced] if f0 is not None else np.array([])
    v = v[~np.isnan(v)] if len(v) else v
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    if not len(v):
        return {"f0_median_hz": None, "f0_p10_hz": None, "f0_p90_hz": None,
                "f0_span_st": None, "f0_span_robust_st": None, "voiced_ratio": 0.0,
                "centroid_hz": round(cent)}
    # Robust span: p90-p10 of voiced frames >= 80 Hz. These renders sit at a
    # 160-186 Hz median and carry negligible sub-80 Hz energy (see
    # diagnose_subeq.py), so any voiced frame below 80 Hz is a pyin octave
    # error, not real pitch; excluding it yields a contamination-free contour.
    vr = v[v >= 80]
    if len(vr) >= 10:
        robust = round(12 * np.log2(np.percentile(vr, 90) / np.percentile(vr, 10)), 2)
    else:
        robust = None
    return {
        "f0_median_hz": round(float(np.median(v)), 1),
        "f0_p10_hz": round(float(np.percentile(v, 10)), 1),
        "f0_p90_hz": round(float(np.percentile(v, 90)), 1),
        "f0_span_st": round(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2),
        "f0_span_robust_st": robust,
        "voiced_ratio": round(float(voiced.mean()), 3),
        "centroid_hz": round(cent),
    }


def main():
    out = {}
    for x in "abc":
        entry = {"fragments": [], "joined": stats(EV / "renders" / f"cand-{x}.wav")}
        for i in range(3):
            entry["fragments"].append(
                {"line": i, **stats(EV / "renders" / f"cand-{x}" / f"line-{i:04d}.wav")}
            )
        spans = [f["f0_span_st"] for f in entry["fragments"] if f["f0_span_st"]]
        entry["max_fragment_span_st"] = max(spans) if spans else None
        entry["joined_span_exceeds_max_fragment"] = bool(
            entry["joined"]["f0_span_st"] and entry["max_fragment_span_st"]
            and entry["joined"]["f0_span_st"] > entry["max_fragment_span_st"] + 1.0
        )
        robust = [f["f0_span_robust_st"] for f in entry["fragments"] if f["f0_span_robust_st"]]
        entry["max_fragment_span_robust_st"] = max(robust) if robust else None
        out[f"cand-{x}"] = entry
        print(json.dumps({f"cand-{x}": entry}, ensure_ascii=False), flush=True)
    (EV / "diagnose-f0.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("WROTE", EV / "diagnose-f0.json")


if __name__ == "__main__":
    sys.exit(main())