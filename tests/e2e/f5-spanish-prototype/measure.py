#!/usr/bin/env python3
"""Shared pace-benchmark measurement for tts-model-prototype-f5 (T3).

Adapted from tests/e2e/pacing-diagnosis/evidence/pace.py: speech span is the
first-to-last 20 ms window above an energy floor. This version thresholds
window RMS at -50 dBFS (the benchmark protocol) instead of pace.py's fixed
0.01 amplitude. articulation wpm = expected words / speech seconds * 60.

ASR (coverage + last-5 tail): faster-whisper `small` on CPU, language forced
to Spanish, beam 5. Word comparison normalises case, accents and punctuation
and counts multiset intersection, so word order is not credited twice.

Usage:
  python3 measure.py [--lines lines.yaml] [--evidence evidence]
                     [--out evidence/measurements.json] [--model small]
  python3 measure.py --ref <wav>   # transcribe a reference clip (es)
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
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return sr, x


def speech_seconds(path, thresh_db=-50.0):
    sr, x = read_wav_mono(path)
    win = max(1, int(0.02 * sr))
    thresh = 10 ** (thresh_db / 20.0)
    rms = np.array(
        [np.sqrt(np.mean(x[i : i + win] ** 2)) for i in range(0, len(x) - win, win)]
    )
    above = np.flatnonzero(rms > thresh)
    if len(above) == 0:
        return sr, 0.0
    span = (above[-1] - above[0] + 1) * 0.02
    return sr, float(span)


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
    jobs = []
    for speed in ("0.75", "0.85", "1"):
        for lid in sorted(lines):
            jobs.append((f"f5-l{lid[1]}-s{speed}", "f5-spanish", float(speed), lid))
    for lid in sorted(lines):
        jobs.append((f"chatterbox-L{lid[1]}", "chatterbox", None, lid))

    rows = []
    for stem, engine, speed, lid in jobs:
        wav = ev / f"{stem}.wav"
        if not wav.exists():
            print(f"MISSING {wav}", file=sys.stderr)
            continue
        sr, speech_s = speech_seconds(wav)
        words = len(norm_words(lines[lid]))
        heard = transcribe(model, wav)
        cov, tail, _ = coverage(lines[lid], heard)
        wpm = words / speech_s * 60 if speech_s > 0 else 0.0
        rows.append(
            {
                "file": wav.name,
                "engine": engine,
                "speed": speed,
                "line": lid,
                "words": words,
                "sample_rate": sr,
                "speech_s": round(speech_s, 3),
                "articulation_wpm": round(wpm, 1),
                "coverage": round(cov, 3),
                "tail_last5": round(tail, 3),
                "heard": heard,
            }
        )
        print(
            f"{wav.name:24s} {speech_s:6.2f} s  {wpm:6.1f} wpm  cov={cov:.2f} tail={tail:.2f}"
        )

    out = Path(args.out) if args.out else ev / "measurements.json"
    out.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nwrote {out} ({len(rows)} renders)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
