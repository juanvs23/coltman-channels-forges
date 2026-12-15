#!/usr/bin/env python3
"""Intent-chain mini measurements (T6): per-line wpm + ASR coverage from the
fragments manifest (faster-whisper `small`, es, CPU int8 — same fallback law
as the earlier minis), per-group mix spans, and the final concatenated mix's
duration/LUFS/true-peak (ffmpeg loudnorm). Duck depth is reported per group
only as the nominal dial (12 dB); a window-averaged regression estimate
would need the per-group stems kept — seg*/mix* files are in evidence/.

Run with the index-tts venv python:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure.py
"""

import json
import re
import subprocess
import unicodedata
import wave
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(expected, heard):
    exp, hrd = norm_words(expected), norm_words(heard)
    if not exp:
        return 0.0, 0.0
    inter = sum((Counter(exp) & Counter(hrd)).values())
    tail_exp = exp[-5:]
    tail = sum((Counter(tail_exp) & Counter(hrd)).values())
    return inter / len(exp), tail / len(tail_exp)


def read_wav(path):
    with wave.open(str(path)) as w:
        sr, n, ch, width = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    return sr, x.reshape(-1, ch), ch


def loudnorm_measure(path):
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path),
         "-af", "loudnorm=I=-18:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    err = proc.stderr
    stats = json.loads(err[err.rfind("{", 0, err.rfind("}")):err.rfind("}") + 1])
    return {k: float(stats[k]) for k in ("input_i", "input_tp", "input_lra")}


def main():
    from faster_whisper import WhisperModel

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = manifest["fragments"]
    model = WhisperModel("small", device="cpu", compute_type="int8")
    rows, cursor = [], 0.0
    for f in frags:
        wav_path = EV / "fragments" / f["file"]
        sr, x, _ = read_wav(wav_path)
        words = len(norm_words(f["text"]))
        segs, _ = model.transcribe(str(wav_path), language="es", beam_size=5, vad_filter=True)
        heard = " ".join(s.text.strip() for s in segs)
        cov, tail = coverage(f["text"], heard)
        wpm = words / f["duration_s"] * 60 if f["duration_s"] else 0.0
        rows.append({
            "index": f["index"], "words": words, "duration_s": f["duration_s"],
            "wpm_manifest": round(wpm, 1), "pause_after_ms": f["pause_after_ms"],
            "start_s": round(cursor, 3), "peak": int(round(float(np.max(np.abs(x))) * 32768)),
            "coverage": round(cov, 3), "tail_last5": round(tail, 3), "heard": heard,
        })
        cursor += f["duration_s"] + f["pause_after_ms"] / 1000.0
        print(f"L{f['index'] + 1} {f['duration_s']:6.3f}s {words}w {wpm:6.1f}wpm cov={cov:.2f} tail={tail:.2f}")

    mix_sr, mix_x, mix_ch = read_wav(EV / "episodio-mini-mezcla.wav")
    narr_sr, narr_x, _ = read_wav(EV / "narration.wav")
    loud = loudnorm_measure(EV / "episodio-mini-mezcla.wav")
    mix_block = {
        "duration_s": round(len(mix_x) / mix_sr, 3),
        "narration_duration_s": round(len(narr_x) / narr_sr, 3),
        "duration_diff_s": round(len(mix_x) / mix_sr - len(narr_x) / narr_sr, 3),
        "sample_rate": mix_sr, "channels": mix_ch,
        "integrated_lufs": loud["input_i"], "true_peak_dbtp": loud["input_tp"],
        "loudness_range_lu": loud["input_lra"],
    }
    print(f"MIX {mix_block['duration_s']}s {mix_sr}Hz {mix_ch}ch "
          f"{loud['input_i']} LUFS TP {loud['input_tp']} dBTP")
    (EV / "measurements.json").write_text(
        json.dumps({"lines": rows, "mix": mix_block}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
