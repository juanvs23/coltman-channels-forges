#!/usr/bin/env python3
"""Take-field measurement for the v3 pass: centroid + F0 + register flag per take.

Scans evidence/takes/<slug>/take-*.wav and reports, for every raw Qwen design
preview: spectral centroid (the darkness target, ~1800 Hz), pyin F0 median (the
grave-but-female target, 150-185 Hz), robust span, voiced ratio, and the
operator register flag. This is the selection instrument — the take closest to
centroid 1800 with F0 in 150-185 and a clearly-female read is the one promoted.

Same F0/centroid method as measure.py (librosa pyin 50-400 Hz @ 22050 Hz mono,
robust span = p90-p10 of voiced frames >= 80 Hz, spectral centroid). No ASR here
(coverage is only meaningful on the narrated test lines, measured in measure.py).

Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure-takes.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"

# Operator register bands (v2-defined, carried for the flag). The v3 target band
# (150-185) straddles LOW-MID and SWEET-SPOT; both are reported honestly.
BANDS = [
    (0, 150, "MASCULINE-READING"),
    (150, 170, "LOW-MID (borderline)"),
    (170, 250, "SWEET-SPOT"),
    (250, 280, "HIGH-MID (borderline)"),
    (280, 10**9, "SHRILL"),
]

TARGET_CENTROID = 1800.0
TARGET_F0_LO, TARGET_F0_HI = 150.0, 185.0


def flag(hz):
    if hz is None:
        return None
    for lo, hi, name in BANDS:
        if lo <= hz < hi:
            return name
    return None


def stats(path):
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
    v = f0[voiced] if f0 is not None else np.array([])
    v = v[~np.isnan(v)] if len(v) else v
    v80 = v[v >= 80]
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    med = round(float(np.median(v)), 1) if len(v) else None
    dur = round(float(len(y) / sr), 1)
    return {
        "f0_median_hz": med,
        "f0_p10_hz": round(float(np.percentile(v, 10)), 1) if len(v) else None,
        "f0_p90_hz": round(float(np.percentile(v, 90)), 1) if len(v) else None,
        "robust_span_st_80hz": (
            round(12 * np.log2(np.percentile(v80, 90) / np.percentile(v80, 10)), 2) if len(v80) else None
        ),
        "voiced_ratio": round(float(voiced.mean()), 3) if len(voiced) else None,
        "spectral_centroid_mean_hz": round(cent, 0),
        "centroid_gap_vs_1800": round(cent - TARGET_CENTROID, 0),
        "f0_in_target_band": bool(med is not None and TARGET_F0_LO <= med <= TARGET_F0_HI),
        "duration_s": dur,
        "register_flag": flag(med),
    }


def main() -> int:
    takes_root = EV / "takes"
    out = {"target": {"centroid_hz": TARGET_CENTROID, "f0_band_hz": [TARGET_F0_LO, TARGET_F0_HI]}, "by_slug": {}}
    all_rows = []
    for slugdir in sorted(takes_root.iterdir()):
        if not slugdir.is_dir():
            continue
        slug = slugdir.name
        rows = []
        for wav in sorted(slugdir.glob("take-*.wav")):
            st = stats(wav)
            st["take"] = wav.stem
            rows.append(st)
            all_rows.append({**st, "slug": slug, "take": wav.stem})
        out["by_slug"][slug] = rows
        for st in rows:
            print(
                f"{slug}/{st['take']:<8} centroid={st['spectral_centroid_mean_hz']:>6.0f} "
                f"(gap {st['centroid_gap_vs_1800']:>+6.0f})  F0={st['f0_median_hz']:>6} "
                f"[{'IN' if st['f0_in_target_band'] else 'out'} 150-185]  {st['register_flag']}",
                flush=True,
            )

    # Rank every take by |centroid - 1800| among those with F0 in the target band.
    in_band = [r for r in all_rows if r["f0_in_target_band"]]
    in_band.sort(key=lambda r: abs(r["centroid_gap_vs_1800"]))
    out["ranking_f0_in_band_by_centroid_closest"] = in_band
    out["darkest_female_centroid_achieved"] = (
        min((r["spectral_centroid_mean_hz"] for r in all_rows if r["f0_in_target_band"]), default=None)
    )
    (EV / "takes-measured.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"\nWROTE {EV / 'takes-measured.json'}", flush=True)
    if in_band:
        best = in_band[0]
        print(
            f"CLOSEST-TO-1800 (F0 in band): {best['slug']}/{best['take']} "
            f"centroid={best['spectral_centroid_mean_hz']:.0f} F0={best['f0_median_hz']}",
            flush=True,
        )
    else:
        print("NO TAKE has F0 in the 150-185 target band — see takes-measured.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())