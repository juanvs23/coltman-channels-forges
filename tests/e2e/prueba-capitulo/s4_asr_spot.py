#!/usr/bin/env python3
"""S4 step 4b — ASR intelligibility spots on the chapter bed at the -4 dB
music gain: the voice must stay clear under the bed (that is the whole point
of the -4 dB rule).

Two representative spans of evidence/musica-capitulo.wav (the full-chapter
bed: narration with each group's direction-G cue ducked 8 dB underneath at
-4 dB bed gain — the bed IS mixed under the narration in the deliverable, so
the spots measure the delivered audio directly):

  spot 1 — act 3 tension span  (group 71, the 650-register debunk run)
  spot 2 — epilogue span       (group 81, the legend-growth run)

Each span is transcribed with faster-whisper `small`, language `es`, beam 5
(CUDA attempted first, CPU int8 fallback — device stated honestly), then
scored against the script words of the span's lines with the same
token-level difflib.SequenceMatcher(autojunk=False) alignment the prologue
and S3 spots use. Floor: coverage >= 0.90.

Run with the IndexTTS venv:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python s4_asr_spot.py
"""

import argparse
import difflib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
S4 = EV / "s4"
BED = EV / "musica-capitulo.wav"
SEGMENTED = HERE / "segmented-capitulo.yaml"
GROUPS = json.loads((S4 / "groups.json").read_text(encoding="utf-8"))["groups"]
SPOTS = [(1, 71), (2, 81)]  # (spot number, group id) — act 3 tension + epilogue
FLOOR = 0.90


def norm(s: str) -> list:
    s = s.lower()
    s = re.sub(r"[.,;:¿?¡!()«»\"'’‘—–\-]", "", s)
    return [t for t in s.split() if t]


def extract_span(src: Path, start: float, end: float, dst: Path) -> None:
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                        "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
                        "-c", "copy", str(dst)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"span extraction failed: {r.stderr}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bed", default=str(BED))
    args = ap.parse_args()
    bed = Path(args.bed)

    from faster_whisper import WhisperModel

    lines = yaml.safe_load(SEGMENTED.read_text(encoding="utf-8"))["lines"]
    results = []
    for spot, gid in SPOTS:
        g = GROUPS[gid]
        first, last = g["first_line"], g["last_line"]
        ref = norm(" ".join(l["text"] for l in lines[first - 1:last]))
        span_wav = S4 / f"asr-spot-{spot}-span.wav"
        extract_span(bed, g["start"], g["end"], span_wav)

        device, heard_text, info = "cpu", "", None
        for dev, comp in (("cuda", "int8"), ("cpu", "int8")):
            try:
                model = WhisperModel("small", device=dev, compute_type=comp)
                segs, info = model.transcribe(str(span_wav), language="es",
                                              beam_size=5)
                heard_text = "".join(s.text for s in segs)
                device = dev
                break
            except Exception as e:  # noqa: BLE001
                print(f"[{dev}] failed ({e}); trying next device",
                      file=sys.stderr)
        if not heard_text and info is None:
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
        verdict = "PASS" if cov / len(ref) >= FLOOR else "BELOW FLOOR"

        header = (f"SPOT {spot} — group {gid} {g['type']} lines {first}-{last} "
                  f"({g['start']:.3f}-{g['end']:.3f}s, {g['end'] - g['start']:.1f}s)\n"
                  f"device={device} compute_type=int8 model=small lang=es "
                  f"span_dur={info.duration:.1f}s\n"
                  f"COVERAGE {cov}/{len(ref)} = {pct}% (floor {FLOOR * 100:.0f}%) "
                  f"-> {verdict}\n"
                  f"MISSING {dict(miss)}\n")
        text = header + "\nTRANSCRIPT:\n" + heard_text.strip() + "\n"
        out = S4 / f"asr-spot-{spot}.txt"
        out.write_text(text, encoding="utf-8")
        print(header)
        print(f"asr-spot-{spot}.txt -> {out}\n")
        results.append({"spot": spot, "group": gid, "type": g["type"],
                        "lines": [first, last],
                        "span_s": [round(g["start"], 3), round(g["end"], 3)],
                        "device": device, "coverage": f"{cov}/{len(ref)}",
                        "coverage_pct": pct, "verdict": verdict,
                        "missing": dict(miss)})

    (S4 / "asr-spots.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    ok = all(r["verdict"] == "PASS" for r in results)
    print("SPOTS:", "ALL PASS" if ok else "FAILURE — see reports")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())