#!/usr/bin/env python3
"""ASR intelligibility spot on an example G mix, scored like the B/E/F spots.

Transcribes the whole 90 s mix (evidence/ejemplos/G-epica-estridente.wav) with
faster-whisper `small`, language `es`, then scores word coverage against the
script words of lines 1–12 (segmented.yaml) using a token-level
difflib.SequenceMatcher(autojunk=False) alignment — the same metric that
reproduces example B's documented 207/217 = 95.4%, E's 214/217 = 98.6% and
F's 212/217 = 97.7% at duck 8. Falls back to CPU int8 via the IndexTTS venv
the same way (CUDA unavailable there: libcublas.so.12 missing for ctranslate2 —
stated honestly).

G is the loudest/most present bed so far (raw −12.78 LUFS, first-5 s RMS
−25.27 dBFS after gain) — this spot checks that the strident peaks and the
emotional lead do not cost intelligibility below the 90% floor at duck 8.

Run with the IndexTTS venv:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python \
    asr_g.py --mix evidence/ejemplos/G-epica-estridente.wav \
      --out evidence/ejemplos/asr-G.txt
"""
import argparse
import difflib
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm(s: str) -> list[str]:
    s = s.lower()
    s = re.sub(r"[.,;:¿?¡!()«»\"'’‘—–\-]", "", s)
    return [t for t in s.split() if t]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mix", default=str(HERE / "evidence/ejemplos/G-epica-estridente.wav"))
    ap.add_argument("--seg", default=str(HERE / "segmented.yaml"))
    ap.add_argument("--out", default=str(HERE / "evidence/ejemplos/asr-G.txt"))
    ap.add_argument("--lines", type=int, default=12)
    args = ap.parse_args()

    import yaml

    from faster_whisper import WhisperModel

    seg = yaml.safe_load(Path(args.seg).read_text(encoding="utf-8"))
    ref = norm(" ".join(l["text"] for l in seg["lines"][:args.lines]))

    device = "cpu"
    heard_text = ""
    dur = None
    info = None
    for dev, comp in (("cuda", "int8"), ("cpu", "int8")):
        try:
            model = WhisperModel("small", device=dev, compute_type=comp)
            segs, info = model.transcribe(args.mix, language="es", beam_size=5)
            heard_text = "".join(s.text for s in segs)
            dur = info.duration
            device = dev
            break
        except Exception as e:  # noqa: BLE001
            print(f"[{dev}] failed ({e}); trying next device", file=sys.stderr)
    if device == "cpu" and not heard_text and dur is None:
        print("both cuda and cpu transcription failed", file=sys.stderr)
        return 1
    dur = info.duration
    heard = norm(heard_text)

    sm = difflib.SequenceMatcher(None, ref, heard, autojunk=False)
    matched = set()
    for blk in sm.get_matching_blocks():
        matched.update(range(blk.a, blk.a + blk.size))
    miss_idx = [i for i in range(len(ref)) if i not in matched]
    miss = Counter(ref[i] for i in miss_idx)
    cov = len(ref) - len(miss_idx)
    pct = round(100 * cov / len(ref), 1)

    header = (f"device={device} compute_type=int8 model=small lang=es "
              f"dur={dur:.1f}s\nCOVERAGE {cov}/{len(ref)} = {pct}%\n"
              f"MISSING {dict(miss)}\n")
    text = header + "\nTRANSCRIPT:\n" + heard_text.strip() + "\n"
    Path(args.out).write_text(text, encoding="utf-8")
    print(header.replace("\nMISSING", "  MISSING").rstrip())
    print(f"asr-G.txt -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())