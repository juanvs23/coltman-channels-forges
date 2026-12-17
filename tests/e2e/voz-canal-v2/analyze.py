#!/usr/bin/env python3
"""T1/T3 measurements for the voice-music-catalog pass.

Reference narrator samples (opening 0-180 s, mid 900-1080 s, late
2010-2190 s, outro last 60 s of the 3351 s reference MP3) against the
current channel voice (`prologo-limpio.wav`, storyteller_grave clone).
Same metrics, same code, both files.

Method (stated so the numbers can be re-derived):
- F0: librosa.pyin, fmin 50 Hz, fmax 400 Hz, sr 22050. Median/p10/p90 of
  voiced frames; range = p90-p10 in semitones; voiced ratio = voiced
  frames / all frames.
- Pace/pause: faster-whisper `small`, es, CPU int8, word_timestamps,
  vad_filter off. words = ASR word count. global wpm = words / window
  seconds. speech_sec = (last word end - first word start) minus every
  inter-word gap > 0.25 s. articulation wpm = words / speech_sec.
  Pause stats = inter-word gaps > 0.20 s (median/p90/max/count).
- Loudness: ffmpeg loudnorm integrated (LUFS-I) + LRA; RMS dB in 5 s
  windows (mean/std) as the dynamics read.
- Brightness proxy: librosa spectral centroid, mean over frames.
- Music read (reference only): librosa beat_track tempo per window and
  a Krumhansl-Schmuckler chroma key estimate. The bed is mixed under
  narration, so tempo/key carry LOW confidence (see README).

Run with the IndexTTS venv (librosa + faster-whisper live there):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python analyze.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
SAMPLES = {
    "ref-open (0-180s)": EV / "ref-samples/ref-open.wav",
    "ref-mid (900-1080s)": EV / "ref-samples/ref-mid.wav",
    "ref-late (2010-2190s)": EV / "ref-samples/ref-late.wav",
    "ref-outro (3291-3351s)": EV / "ref-samples/ref-outro.wav",
    "current voice (prologo-limpio.wav)": HERE.parent / "prueba-prologo/evidence/prologo-limpio.wav",
}

KS_MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
KS_MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def key_estimate(chroma_mean):
    import numpy as np

    best = None
    for mode, prof in (("major", KS_MAJOR), ("minor", KS_MINOR)):
        p = np.array(prof, dtype=float)
        p = (p - p.mean()) / (p.std() + 1e-9)
        for rot in range(12):
            t = np.roll(p, rot)
            c = float(np.corrcoef(chroma_mean, t)[0, 1])
            if best is None or c > best[1]:
                best = (f"{NAMES[rot]} {mode}", c)
    return best


def loudnorm(path):
    out = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    m = re.search(r"\{\s*\".*?\}", out, re.S)
    if not m:
        return {}
    d = json.loads(m.group(0))
    return {"input_i": float(d["input_i"]), "input_tp": float(d["input_tp"]),
            "input_lra": float(d["input_lra"])}


def main():
    import librosa
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    results = {}
    for label, path in SAMPLES.items():
        y, sr = librosa.load(str(path), sr=22050, mono=True)
        dur = len(y) / sr
        f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
        v = f0[voiced] if f0 is not None else np.array([])
        v = v[~np.isnan(v)] if len(v) else v
        cents = librosa.feature.spectral_centroid(y=y, sr=sr)
        # RMS dynamics, 5 s windows
        w = 5 * sr
        rms_db = [20 * np.log10(np.sqrt(np.mean(y[i:i + w] ** 2)) + 1e-12)
                  for i in range(0, len(y) - w + 1, w)]
        # ASR words
        segs, _info = model.transcribe(str(path), language="es",
                                       word_timestamps=True, vad_filter=False)
        words = []
        for s in segs:
            for wd in (s.words or []):
                words.append((wd.start, wd.end, wd.word.strip()))
        gaps = [words[i + 1][0] - words[i][1] for i in range(len(words) - 1)]
        long_gaps = [g for g in gaps if g > 0.25]
        speech_sec = (words[-1][1] - words[0][0] - sum(long_gaps)) if words else 0.0
        pauses = sorted(g for g in gaps if g > 0.20)
        tempo = None
        key = None
        if label.startswith("ref"):
            t_est = librosa.beat.beat_track(y=y, sr=sr, hop_length=512)
            tempo = float(np.atleast_1d(t_est[0])[0])
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=4096)
            key = key_estimate(chroma.mean(axis=1))
        r = {
            "duration_s": round(dur, 1),
            "f0_median_hz": round(float(np.median(v)), 1) if len(v) else None,
            "f0_p10_hz": round(float(np.percentile(v, 10)), 1) if len(v) else None,
            "f0_p90_hz": round(float(np.percentile(v, 90)), 1) if len(v) else None,
            "f0_range_semitones_p90_p10": round(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2) if len(v) else None,
            "voiced_ratio": round(float(np.mean(voiced)) if voiced is not None else 0, 3),
            "spectral_centroid_mean_hz": round(float(np.mean(cents)), 0),
            "rms_db_5s_mean": round(float(np.mean(rms_db)), 1),
            "rms_db_5s_std": round(float(np.std(rms_db)), 2),
            "loudnorm": loudnorm(path),
            "words_asr": len(words),
            "wpm_global": round(len(words) / dur * 60, 1),
            "speech_sec": round(speech_sec, 1),
            "wpm_articulation": round(len(words) / speech_sec * 60, 1) if speech_sec else None,
            "pauses_gt_0.2s": {
                "count": len(pauses),
                "median_s": round(float(np.median(pauses)), 2) if pauses else None,
                "p90_s": round(float(np.percentile(pauses, 90)), 2) if pauses else None,
                "max_s": round(max(pauses), 2) if pauses else None,
            },
        }
        if tempo is not None:
            r["tempo_bpm_est_LOWconf"] = round(tempo, 1)
            r["key_est_LOWconf"] = f"{key[0]} (r={key[1]:.2f})"
        results[label] = r
        print(json.dumps({label: r}, ensure_ascii=False), flush=True)
    (EV / "analysis-t1.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print("WROTE", EV / "analysis-t1.json")


if __name__ == "__main__":
    sys.exit(main())
