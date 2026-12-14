#!/usr/bin/env python3
"""Render grid for the IndexTTS-2.5 prototype (tts-model-prototype-index, T2/T3).

Loads IndexTTS2 once from the upstream clone and the checkpoint dir in
voice-forge, then renders cells sequentially. Every cell is one
``tts.infer(...)`` call; the exact kwargs are appended to
``evidence/render-log.txt`` (gitignored) before the call runs.

Naming scheme (documented in README.md):
  neutral:  index-l<1|2|3>-d<0.8|1|1.3|1.6>.wav
  emotion:  index-l<1|2|3>-d1-e<0.3|1>.wav   (sad vector 0.8, alpha varies)

Usage:
  venv/bin/python render.py                 # full 12-cell grid (no L3 yet)
  venv/bin/python render.py --smoke         # one neutral L1 cell only
  venv/bin/python render.py --line L3 --duration-factor 0.8 \
      [--emo-alpha 1.0]                     # single extra cell (e.g. L3 best)
"""
import argparse
import datetime
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
MODELS = Path("/mnt/1TB/IA/voice-forge/models/IndexTTS-2.5")
REPO = Path("/mnt/1TB/IA/voice-forge/engines/index-tts/index-tts")
REF = EVIDENCE / "ref10.wav"

EMO_VECTORS = {
    "sad": [0.0, 0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0],     # happy angry sad ...
    "angry": [0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "happy": [0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
}
SAD_VECTOR = EMO_VECTORS["sad"]
SEED = 1986


def load_lines():
    try:
        import yaml

        data = yaml.safe_load((HERE / "lines.yaml").read_text(encoding="utf-8"))
        return {ln["id"]: ln["text"] for ln in data["lines"]}
    except ImportError:
        return {}


def log(msg):
    line = f"{datetime.datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with open(EVIDENCE / "render-log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--line", default=None)
    ap.add_argument("--duration-factor", type=float, default=1.0)
    ap.add_argument("--emo-alpha", type=float, default=None,
                    help="if set, render with the --emo vector (0.8) at this alpha")
    ap.add_argument("--emo", default="sad", choices=sorted(EMO_VECTORS),
                    help="emotion vector for --emo-alpha / --batch-emotions")
    ap.add_argument("--batch-emotions", action="store_true",
                    help="angry+happy at alpha {0.3,1.0} x L1,L2, duration 1.0, one load")
    args = ap.parse_args()

    # Upstream aux-model download routing: need_proxy() may pick ModelScope,
    # which crawled at ~150-700 kB/s here. Force the HF path (env override
    # documented in indextts/utils/network_detection.py).
    import os

    os.environ.setdefault("USE_MODELSCOPE", "false")
    sys.path.insert(0, str(REPO))
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    import torch
    from indextts.infer_v2_5 import IndexTTS2

    lines = load_lines()
    if not lines:
        print("lines.yaml not parsed (yaml missing in venv)", file=sys.stderr)
        return 2

    use_bf16 = args.device.startswith("cuda")
    log(f"LOAD IndexTTS2 cfg={MODELS}/config.yaml model_dir={MODELS} "
        f"use_bf16={use_bf16} device={args.device} ref={REF}")
    t0 = time.time()
    tts = IndexTTS2(cfg_path=str(MODELS / "config.yaml"), model_dir=str(MODELS),
                    use_bf16=use_bf16, device=args.device)
    log(f"LOAD_DONE seconds={time.time() - t0:.1f} low_vram={getattr(tts, 'low_vram', '?')}")

    cells = []  # (out_name, line_id, duration_factor, emo_vector|None, emo_alpha|None)
    if args.smoke:
        cells = [("index-l1-d1", "L1", 1.0, None, None)]
    elif args.batch_emotions:
        for emo in ("angry", "happy"):
            for alpha in (0.3, 1.0):
                for lid in ("L1", "L2"):
                    name = f"index-{lid.lower()}-d1-{emo}{alpha:g}"
                    cells.append((name, lid, 1.0, EMO_VECTORS[emo], alpha))
    elif args.line:
        if args.emo_alpha is not None:
            tag = f"{int(args.emo_alpha * 10) / 10:g}"
            suffix = f"e{tag}" if args.emo == "sad" else f"{args.emo}{tag}"
            name = f"index-{args.line.lower()}-d{args.duration_factor:g}-{suffix}"
            cells = [(name, args.line, args.duration_factor, EMO_VECTORS[args.emo], args.emo_alpha)]
        else:
            name = f"index-{args.line.lower()}-d{args.duration_factor:g}"
            cells = [(name, args.line, args.duration_factor, None, None)]
    else:
        for df in (0.8, 1.0, 1.3, 1.6):
            for lid in ("L1", "L2"):
                cells.append((f"index-{lid.lower()}-d{df:g}", lid, df, None, None))
        for alpha in (0.3, 1.0):
            for lid in ("L1", "L2"):
                cells.append((f"index-{lid.lower()}-d1-e{alpha:g}", lid, 1.0, SAD_VECTOR, alpha))

    failures = 0
    for name, lid, df, emo_vector, emo_alpha in cells:
        out = EVIDENCE / f"{name}.wav"
        kwargs = dict(
            spk_audio_prompt=str(REF),
            text=lines[lid],
            output_path=str(out),
            lang="ES",
            duration_factor=df,
            verbose=True,
        )
        if emo_vector is not None:
            kwargs["emo_vector"] = emo_vector
            kwargs["emo_alpha"] = emo_alpha
        log(f"CELL {name}.wav line={lid} kwargs={kwargs!r}")
        try:
            torch.manual_seed(SEED)
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(SEED)
            t1 = time.time()
            tts.infer(**kwargs)
            log(f"DONE {name}.wav seconds={time.time() - t1:.1f} bytes={out.stat().st_size if out.exists() else 0}")
        except Exception as exc:  # recorded failure, keep going (T3 check)
            failures += 1
            log(f"FAIL {name}.wav line={lid} error={type(exc).__name__}: {exc}")

    log(f"GRID_DONE cells={len(cells)} failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
