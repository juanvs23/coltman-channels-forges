#!/usr/bin/env python3
"""Quick re-verification of the T1 reference character (opening window).

Re-runs the T1 method (librosa pyin F0 50-400 Hz, spectral centroid) on the
first 180 s of the reference MP3 and prints the numbers next to the values
recorded in tests/e2e/voz-canal-v2/evidence/analysis-t1.json (ref-open).
Cheap sanity check so the v3 comparison table cites a re-verified anchor,
not only a remembered one. Full four-window T1 analysis is NOT repeated.

Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python reverify_ref.py
"""
import json
import sys
from pathlib import Path

REF = Path(
    "/home/juanvs23/Documentos/El Ej\u00e9rcito Maya que Obedec\u00eda a una "
    "Cruz la Rebeli\u00f3n que M\u00e9xico OLVID\u00d3 - Guerra Brutal.mp3"
)
HERE = Path(__file__).resolve().parent


def main():
    import librosa
    import numpy as np

    y, sr = librosa.load(str(REF), sr=22050, mono=True, duration=180.0, offset=0.0)
    f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
    v = f0[voiced] if f0 is not None else np.array([])
    v = v[~np.isnan(v)] if len(v) else v
    cent = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
    out = {
        "window": "ref-open 0-180s (re-verification)",
        "f0_median_hz": round(float(np.median(v)), 1),
        "f0_p10_hz": round(float(np.percentile(v, 10)), 1),
        "f0_p90_hz": round(float(np.percentile(v, 90)), 1),
        "f0_range_semitones_p90_p10": round(
            12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2
        ),
        "voiced_ratio": round(float(voiced.mean()), 3),
        "spectral_centroid_mean_hz": round(float(cent), 0),
    }
    prior = {
        "f0_median_hz": 77.6,
        "f0_p10_hz": 61.2,
        "f0_p90_hz": 112.9,
        "f0_range_semitones_p90_p10": 10.6,
        "voiced_ratio": 0.745,
        "spectral_centroid_mean_hz": 2158.0,
    }
    result = {"reverified": out, "t1_recorded": prior}
    (HERE / "evidence" / "reverify-ref.json").write_text(
        json.dumps(result, indent=1, ensure_ascii=False)
    )
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())