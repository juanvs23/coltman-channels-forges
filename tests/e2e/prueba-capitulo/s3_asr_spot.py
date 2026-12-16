#!/usr/bin/env python3
"""S3 (bathory-chapter-video) — ASR coverage spot on a sampled span of the
full-chapter narration, scored with the SAME metric the prologue spots use
(token-level difflib.SequenceMatcher(autojunk=False) alignment of normalised
words; the metric that reproduces prueba-prologo's documented 97.6% whole
coverage and the 95.4-98.6% music-duck spots).

Transcribes a `--start`..`--end` second window of the narration wav with
faster-whisper `small`, language `es`, then scores word coverage against the
script words of chapter lines `--lines-from`..`--lines-to`
(segmented-capitulo.yaml). The caller sizes the window so the scored lines
sit fully inside it.

Device: cuda int8 attempted first, cpu int8 fallback — exactly the prologue
precedent (CUDA fails in the IndexTTS venv: libcublas.so.12 missing for
ctranslate2; the device actually used is reported honestly in the output).

Run with the IndexTTS venv:
    /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python \
        s3_asr_spot.py --wav evidence/narration-capitulo.wav \
        --start 0 --end 180 --lines-from 1 --lines-to 23 \
        --out evidence/s3/asr-spot-1.txt
"""
from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def norm(s: str) -> list[str]:
    s = s.lower()
    s = re.sub(r"[.,;:¿?¡!()«»\"'’‘—–\-]", "", s)
    return [t for t in s.split() if t]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--wav", required=True)
    ap.add_argument("--seg", default=str(HERE / "segmented-capitulo.yaml"))
    ap.add_argument("--start", type=float, required=True, help="window start, seconds")
    ap.add_argument("--end", type=float, required=True, help="window end, seconds")
    ap.add_argument("--lines-from", type=int, required=True, help="first scored chapter line (1-based)")
    ap.add_argument("--lines-to", type=int, required=True, help="last scored chapter line (1-based)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    seg = yaml.safe_load(Path(args.seg).read_text(encoding="utf-8"))
    lines = seg["lines"]
    if not (1 <= args.lines_from <= args.lines_to <= len(lines)):
        print(f"line range {args.lines_from}-{args.lines_to} outside 1-{len(lines)}", file=sys.stderr)
        return 2
    ref = norm(" ".join(l["text"] for l in lines[args.lines_from - 1:args.lines_to]))

    # exact window extraction (pcm s16le mono 16k is plenty for whisper)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        window_path = tmp.name
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.wav,
         "-ss", f"{args.start:.3f}", "-to", f"{args.end:.3f}",
         "-ar", "16000", "-ac", "1", window_path],
        check=True,
    )

    from faster_whisper import WhisperModel

    device = "cpu"
    heard_text = ""
    info = None
    for dev, comp in (("cuda", "int8"), ("cpu", "int8")):
        try:
            model = WhisperModel("small", device=dev, compute_type=comp)
            segs, info = model.transcribe(window_path, language="es", beam_size=5)
            heard_text = "".join(s.text for s in segs)
            device = dev
            break
        except Exception as e:  # noqa: BLE001
            print(f"[{dev}] failed ({e}); trying next device", file=sys.stderr)
    if info is None:
        print("both cuda and cpu transcription failed", file=sys.stderr)
        return 1

    heard = norm(heard_text)
    sm = difflib.SequenceMatcher(None, ref, heard, autojunk=False)
    matched = set()
    for blk in sm.get_matching_blocks():
        matched.update(range(blk.a, blk.a + blk.size))
    miss_idx = [i for i in range(len(ref)) if i not in matched]
    miss = Counter(ref[i] for i in miss_idx)
    cov = len(ref) - len(miss_idx)
    pct = round(100 * cov / len(ref), 1)

    header = (f"device={device} compute_type=int8 model=small lang=es\n"
              f"window={args.start:.1f}-{args.end:.1f}s of {args.wav}\n"
              f"scored lines {args.lines_from}-{args.lines_to} ({len(ref)} words)\n"
              f"COVERAGE {cov}/{len(ref)} = {pct}%\n"
              f"MISSING {dict(miss)}\n")
    text = header + "\nTRANSCRIPT:\n" + heard_text.strip() + "\n"
    Path(args.out).write_text(text, encoding="utf-8")
    print(header.replace("\nMISSING", "  MISSING").rstrip())
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())