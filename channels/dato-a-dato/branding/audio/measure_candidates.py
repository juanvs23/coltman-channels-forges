#!/usr/bin/env python3
"""Measure candidate Qwen VoiceDesign WAVs (F0, span, centroid, voiced ratio, duration).

Run with: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_candidates.py
"""
from __future__ import annotations

import json
from pathlib import Path

import librosa
import numpy as np

HERE = Path(__file__).resolve().parent
TAKES_DIR = HERE / "candidates"


def measure_wav(path: Path) -> dict:
    y, sr = librosa.load(str(path), sr=22050, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
    v = f0[voiced] if f0 is not None else np.array([])
    v = v[~np.isnan(v)] if len(v) else v
    v70 = v[v >= 70]
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    rms = float(np.sqrt(np.mean(y**2)))
    return {
        "duration_s": round(float(len(y) / sr), 2),
        "f0_median_hz": round(float(np.median(v)), 1) if len(v) else None,
        "f0_p10_hz": round(float(np.percentile(v, 10)), 1) if len(v) else None,
        "f0_p90_hz": round(float(np.percentile(v, 90)), 1) if len(v) else None,
        "robust_span_st": (
            round(float(12 * np.log2(np.percentile(v70, 90) / np.percentile(v70, 10))), 2)
            if len(v70)
            else None
        ),
        "voiced_ratio": round(float(voiced.mean()), 3) if len(voiced) else None,
        "centroid_hz": round(cent, 0),
        "rms_dbfs": round(float(20 * np.log10(max(rms, 1e-9))), 1),
    }


def main() -> int:
    spec = json.loads((HERE / "designs.json").read_text(encoding="utf-8"))
    results = {}
    for brief in spec["briefs"]:
        slug = brief["slug"]
        lo, hi = brief["target_f0_hz"]
        mid = 0.5 * (lo + hi)
        rows = []
        slug_dir = TAKES_DIR / slug
        for wav in sorted(slug_dir.glob("take-*.wav")):
            st = measure_wav(wav)
            st["take"] = wav.stem
            st["wav"] = str(wav.relative_to(HERE))
            st["in_band"] = bool(st["f0_median_hz"] is not None and lo <= st["f0_median_hz"] <= hi)
            st["score_dist"] = round(abs((st["f0_median_hz"] or 999) - mid), 1)
            rows.append(st)
            print(
                f"{slug}/{wav.stem}: F0={st['f0_median_hz']}Hz "
                f"(p10={st['f0_p10_hz']} p90={st['f0_p90_hz']}) "
                f"span={st['robust_span_st']}st cent={st['centroid_hz']:.0f}Hz "
                f"voiced={st['voiced_ratio']} dur={st['duration_s']}s "
                f"{'IN' if st['in_band'] else 'out'}",
                flush=True,
            )
        rows.sort(key=lambda r: (not r["in_band"], -(r["voiced_ratio"] or 0), r["score_dist"]))
        results[slug] = rows

    out_path = TAKES_DIR / "measured.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nWROTE {out_path}", flush=True)
    for slug, rows in results.items():
        if rows:
            b = rows[0]
            print(f"RECOMMENDED {slug}: {b['take']} (F0={b['f0_median_hz']}Hz, cent={b['centroid_hz']:.0f}Hz, span={b['robust_span_st']}st, voiced={b['voiced_ratio']}, dur={b['duration_s']}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
