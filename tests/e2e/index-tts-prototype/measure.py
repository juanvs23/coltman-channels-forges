#!/usr/bin/env python3
"""Shared pace-benchmark measurement for tts-model-prototype-index (T4).

Adapted from tests/e2e/cosy-spanish-prototype/measure.py (same −50 dBFS
speech span, same articulation wpm, same ASR coverage/tail law), extended
with the IndexTTS pause inventory and F0 statistics this feature asks for:

- pause inventory: runs of 20 ms windows below −45 dBFS, inside the speech
  span, of >= 150 ms -> count / total seconds / median seconds
- F0: librosa.pyin on the trimmed speech (fallback: librosa.yin if pyin
  raises; the method actually used is recorded per row and in the summary)

Requires the engine venv (librosa + faster-whisper are installed there):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure.py

Usage:
  python3 measure.py [--lines lines.yaml] [--evidence evidence]
                     [--out evidence/measurements.json] [--model small]
  python3 measure.py --ref <wav>    # transcribe a reference clip (es)
"""
import argparse
import json
import re
import sys
import unicodedata
import wave
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load_lines(path):
    try:
        import yaml

        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        return {ln["id"]: ln["text"] for ln in data["lines"]}
    except ImportError:
        lines, cur = {}, None
        for raw in Path(path).read_text(encoding="utf-8").splitlines():
            m = re.search(r"id:\s*(\S+)", raw)
            if m:
                cur = m.group(1)
            m = re.search(r'text:\s*"(.*)"', raw)
            if m and cur:
                lines[cur] = m.group(1)
        return lines


def read_wav_mono(path):
    with wave.open(str(path)) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return sr, x


def window_rms_db(x, sr, win_s=0.02):
    win = max(1, int(win_s * sr))
    n = len(x) // win
    if n == 0:
        return np.array([])
    frames = x[: n * win].reshape(n, win)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    with np.errstate(divide="ignore"):
        return 20 * np.log10(np.where(rms > 0, rms, 1e-12))


def speech_span_db(rms_db, thresh_db=-50.0, win_s=0.02):
    above = np.flatnonzero(rms_db > thresh_db)
    if len(above) == 0:
        return 0.0, 0, -1
    return float((above[-1] - above[0] + 1) * win_s), int(above[0]), int(above[-1])


def pause_inventory(rms_db, first, last, thresh_db=-45.0, min_s=0.15, win_s=0.02):
    pauses = []
    run = 0
    for i in range(first, last + 1):
        if rms_db[i] < thresh_db:
            run += 1
        else:
            if run * win_s >= min_s:
                pauses.append(run * win_s)
            run = 0
    if run * win_s >= min_s:
        pauses.append(run * win_s)
    return {
        "count": len(pauses),
        "total_s": round(float(sum(pauses)), 3),
        "median_s": round(float(np.median(pauses)), 3) if pauses else 0.0,
        "durations_s": [round(float(p), 2) for p in pauses],
    }


def f0_stats(x, sr, first_samp, last_samp):
    """librosa pyin on the trimmed span; yin fallback. Returns (dict, method)."""
    import librosa

    seg = x[first_samp:last_samp].astype(np.float32)
    if len(seg) < sr // 2:
        return {"median_hz": 0.0, "std_hz": 0.0, "voiced_frac": 0.0}, "none"
    try:
        f0, voiced, _prob = librosa.pyin(
            seg, fmin=50.0, fmax=400.0, sr=sr, frame_length=2048, hop_length=256
        )
        method = "pyin"
        values = f0[voiced] if f0 is not None else np.array([])
        values = values[~np.isnan(values)]
    except Exception:
        f0 = librosa.yin(seg, fmin=50.0, fmax=400.0, sr=sr,
                         frame_length=2048, hop_length=256)
        method = "yin"
        values = f0[~np.isnan(f0)]
    if len(values) == 0:
        return {"median_hz": 0.0, "std_hz": 0.0, "voiced_frac": 0.0}, method
    return {
        "median_hz": round(float(np.median(values)), 1),
        "std_hz": round(float(np.std(values)), 1),
        "voiced_frac": round(len(values) / max(1, len(f0)), 3),
    }, method


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(expected, heard):
    exp, hrd = norm_words(expected), norm_words(heard)
    if not exp:
        return 0.0, 0.0, hrd
    inter = sum((Counter(exp) & Counter(hrd)).values())
    tail_exp = exp[-5:]
    tail = sum((Counter(tail_exp) & Counter(hrd)).values())
    return inter / len(exp), tail / len(tail_exp), hrd


def transcribe(model, path):
    segs, _info = model.transcribe(str(path), language="es", beam_size=5, vad_filter=True)
    return " ".join(s.text.strip() for s in segs)


def line_of(wav_name):
    m = re.search(r"-l([123])-", wav_name)
    return f"L{m.group(1)}" if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", default=str(HERE / "lines.yaml"))
    ap.add_argument("--evidence", default=str(HERE / "evidence"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--model", default="small")
    ap.add_argument("--ref", default=None, help="transcribe this wav and exit (es)")
    args = ap.parse_args()

    from faster_whisper import WhisperModel

    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    if args.ref:
        print(transcribe(model, args.ref))
        return 0

    lines = load_lines(args.lines)
    ev = Path(args.evidence)
    wavs = sorted(p for p in ev.glob("index-*.wav") if line_of(p.name))

    rows = []
    f0_methods = set()
    for wav in wavs:
        lid = line_of(wav.name)
        sr, x = read_wav_mono(wav)
        rms_db = window_rms_db(x, sr)
        speech_s, first, last = speech_span_db(rms_db)
        pauses = pause_inventory(rms_db, first, last)
        win = max(1, int(0.02 * sr))
        f0, method = f0_stats(x, sr, first * win, (last + 1) * win)
        f0_methods.add(method)
        words = len(norm_words(lines[lid]))
        heard = transcribe(model, wav)
        cov, tail, _ = coverage(lines[lid], heard)
        wpm = words / speech_s * 60 if speech_s > 0 else 0.0
        rows.append(
            {
                "file": wav.name,
                "line": lid,
                "words": words,
                "sample_rate": sr,
                "file_s": round(len(x) / sr, 3),
                "speech_s": round(speech_s, 3),
                "articulation_wpm": round(wpm, 1),
                "pause_count": pauses["count"],
                "pause_total_s": pauses["total_s"],
                "pause_median_s": pauses["median_s"],
                "pause_durations_s": pauses["durations_s"],
                "f0_median_hz": f0["median_hz"],
                "f0_std_hz": f0["std_hz"],
                "f0_voiced_frac": f0["voiced_frac"],
                "f0_method": method,
                "coverage": round(cov, 3),
                "tail_last5": round(tail, 3),
                "heard": heard,
            }
        )
        print(
            f"{wav.name:26s} {speech_s:6.2f} s  {wpm:6.1f} wpm  "
            f"pauses={pauses['count']}x{pauses['total_s']:.2f}s "
            f"F0={f0['median_hz']:.0f}+-{f0['std_hz']:.0f}Hz  "
            f"cov={cov:.2f} tail={tail:.2f}  ({method})"
        )

    out = Path(args.out) if args.out else ev / "measurements.json"
    payload = {"f0_methods": sorted(f0_methods), "rows": rows}
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nwrote {out} ({len(rows)} renders, f0_methods={sorted(f0_methods)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
