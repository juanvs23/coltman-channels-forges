#!/usr/bin/env python3
"""Sub-80 Hz energy check — is cand-b's low F0 tail a real sub-bass subharmonic
or a pyin octave error on clean audio?

Measures the fraction of STFT energy below 80 Hz vs the F0 region (80-300 Hz)
for every fragment and the joined render. A pyin octave error shows a normal
sub-80 Hz fraction; a genuine sub-bass rumble/subharmonic shows an elevated one.

Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python diagnose_subeq.py
"""
import json
import sys
from pathlib import Path

EV = Path(__file__).resolve().parent / "evidence"


def band_energy(path):
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    tot = S.sum() + 1e-12
    sub = S[freqs < 80].sum() / tot
    lo = S[(freqs >= 80) & (freqs < 300)].sum() / tot
    mid = S[(freqs >= 300) & (freqs < 3000)].sum() / tot
    return {
        "sub80_frac": round(float(sub), 4),
        "f0region_frac": round(float(lo), 4),
        "mid_frac": round(float(mid), 4),
        "sub80_over_f0region": round(float(sub / (lo + 1e-12)), 3),
    }


def main():
    rows = {}
    for x in "abc":
        rows[f"cand-{x}"] = {}
        for i in range(3):
            rows[f"cand-{x}"][f"line{i}"] = band_energy(
                EV / "renders" / f"cand-{x}" / f"line-{i:04d}.wav"
            )
        rows[f"cand-{x}"]["joined"] = band_energy(EV / "renders" / f"cand-{x}.wav")
    (EV / "diagnose-subeq.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    sys.exit(main())