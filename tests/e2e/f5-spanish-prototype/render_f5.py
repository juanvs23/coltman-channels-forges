#!/usr/bin/env python3
"""Render the F5-Spanish prototype matrix (T1 smoke / T2) in the throwaway venv.

Loads jpgallegoar/F5-Spanish (model_1200000.safetensors + its vocab.txt) on
SWivid's F5TTS_Base architecture via f5-tts 1.2.0's F5TTS API, cloning the
storyteller-grave reference. The reference is pre-clipped to its first 10.2 s
with the matching faster-whisper transcript: F5's own preprocessing clips
references to ~12 s internally, and passing the full 34 s transcript against
the clipped audio would corrupt the duration ratio (hence the speed measure).

One engine at a time; VRAM is sampled with nvidia-smi before the first render
and after each speed batch, appended to evidence/render-log.txt.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import soundfile as sf
import yaml

HERE = Path(__file__).resolve().parent


def vram_line(tag):
    out = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=name,memory.total,memory.used,memory.free",
            "--format=csv",
        ],
        capture_output=True,
        text=True,
    ).stdout.strip().replace("\n", " | ")
    line = f"{tag}: {out}"
    print(line, flush=True)
    with open(HERE / "evidence" / "render-log.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--vocab", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--ref-text", required=True)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--smoke", action="store_true", help="only L1 at speed 1.0")
    args = ap.parse_args()

    from f5_tts.api import F5TTS

    data = yaml.safe_load((HERE / "lines.yaml").read_text(encoding="utf-8"))
    lines = data["lines"]
    ref_text = Path(args.ref_text).read_text(encoding="utf-8").strip()

    vram_line("VRAM before load")
    tts = F5TTS(
        model="F5TTS_Base",
        ckpt_file=args.ckpt,
        vocab_file=args.vocab,
        device=args.device,
    )
    vram_line("VRAM after load")

    jobs = [(lines[0], 1.0)] if args.smoke else [
        (ln, speed) for speed in (0.75, 0.85, 1.0) for ln in lines
    ]
    for ln, speed in jobs:
        out = HERE / "evidence" / f"f5-{ln['id'].lower()}-s{speed:g}.wav"
        if out.exists():
            print(f"skip existing {out.name}", flush=True)
            continue
        seed = 4200 + int(ln["id"][1:])
        print(f"render {out.name} seed={seed}", flush=True)
        wav, sr, _spec = tts.infer(
            ref_file=args.ref,
            ref_text=ref_text,
            gen_text=ln["text"],
            speed=speed,
            seed=seed,
            file_wave=None,
        )
        sf.write(str(out), wav, sr, subtype="PCM_16")
        print(f"wrote {out} sr={sr} samples={len(wav)}", flush=True)
        vram_line(f"VRAM after {out.name}")
    vram_line("VRAM at end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
