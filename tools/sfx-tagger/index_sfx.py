#!/usr/bin/env python3
"""Self-contained AST (527 AudioSet classes) + CLAP (text<->audio embeddings) SFX indexer.

Indexes any folder(s) of real audio files WITHOUT copying/duplicating the media.
Models and caches stay strictly inside `tools/sfx-tagger/models/` (repo self-contained).

Outputs:
  - catalogs/sfx/sfx-library-index.json       (AST top-5 labels, duration, RMS/peak, band energy)
  - tools/sfx-tagger/cache/clap-embeds.npz    (L2-normalized CLAP audio embeddings + keys)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
CACHE_DIR = HERE / "cache"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

os.environ.setdefault("HF_HOME", str(MODELS_DIR))
os.environ.setdefault("TORCH_HOME", str(MODELS_DIR / "torch"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from transformers import (  # noqa: E402
    ASTFeatureExtractor,
    ASTForAudioClassification,
    ClapModel,
    ClapProcessor,
)

AST_MODEL = "MIT/ast-finetuned-audioset-10-10-0.4593"
CLAP_MODEL = "laion/clap-htsat-unfused"
AUDIO_EXTS = {".mp3", ".wav", ".ogg", ".flac", ".m4a"}


def decode_mono(path: Path, sr: int, max_s: float = 10.0) -> tuple[np.ndarray, float]:
    """Decode audio via ffmpeg to mono float32 at ``sr`` Hz; return (cropped_samples, full_dur_s)."""
    dur_res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=False,
    )
    try:
        full_dur = float(dur_res.stdout.strip())
    except ValueError:
        full_dur = 0.0

    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path),
        "-t", str(max_s), "-ar", str(sr), "-ac", "1", "-f", "f32le", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=False)
    if res.returncode != 0 or not res.stdout:
        return np.zeros(0, dtype=np.float32), full_dur
    arr = np.frombuffer(res.stdout, dtype=np.float32).copy()
    if full_dur <= 0.0:
        full_dur = len(arr) / float(sr)
    return arr, full_dur


def band_profile(samples: np.ndarray, sr: int) -> dict[str, float]:
    if len(samples) < 256:
        return {"rms_db": -120.0, "peak": 0.0, "low_pct": 0.0, "mid_pct": 0.0, "high_pct": 0.0}
    rms = float(np.sqrt(np.mean(samples * samples)))
    peak = float(np.max(np.abs(samples)))
    rms_db = 20.0 * math.log10(max(rms, 1e-12))
    # Whole-clip power spectrum band shares: low <250 Hz, mid 250-2500 Hz, high >2500 Hz
    spec = np.abs(np.fft.rfft(samples)) ** 2
    freqs = np.fft.rfftfreq(len(samples), d=1.0 / sr)
    total = float(np.sum(spec)) + 1e-12
    low = float(np.sum(spec[freqs < 250.0])) / total * 100.0
    mid = float(np.sum(spec[(freqs >= 250.0) & (freqs < 2500.0)])) / total * 100.0
    high = float(np.sum(spec[freqs >= 2500.0])) / total * 100.0
    return {
        "rms_db": round(rms_db, 1),
        "peak": round(peak, 3),
        "low_pct": round(low, 1),
        "mid_pct": round(mid, 1),
        "high_pct": round(high, 1),
    }


def collect_files(specs: list[str]) -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    for spec in specs:
        if "=" in spec:
            source, raw_dir = spec.split("=", 1)
        else:
            raw_dir = spec
            source = Path(spec).name
        d = Path(raw_dir)
        if not d.is_dir():
            print(f"WARN: skipping missing dir {d}", file=sys.stderr)
            continue
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.suffix.lower() in AUDIO_EXTS and "candidates" not in p.parts:
                found.append((source, p))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Index SFX folders with AST + CLAP.")
    parser.add_argument(
        "--source", action="append", required=True,
        help="SOURCE=DIR (repeatable), e.g. mixkit=/path/to/SFX",
    )
    parser.add_argument(
        "--out-json",
        default=str(HERE.parents[1] / "catalogs" / "sfx" / "sfx-library-index.json"),
    )
    parser.add_argument(
        "--out-embeds",
        default=str(CACHE_DIR / "clap-embeds.npz"),
    )
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()

    files = collect_files(args.source)
    if not files:
        print("No audio files found.", file=sys.stderr)
        return 1
    print(f"Found {len(files)} audio files. Loading AST + CLAP...", flush=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device} | HF_HOME: {MODELS_DIR}", flush=True)

    t0 = time.time()
    ast_ext = ASTFeatureExtractor.from_pretrained(AST_MODEL)
    ast_mod = ASTForAudioClassification.from_pretrained(AST_MODEL).to(device).eval()
    clap_proc = ClapProcessor.from_pretrained(CLAP_MODEL)
    clap_mod = ClapModel.from_pretrained(CLAP_MODEL).to(device).eval()
    id2label = ast_mod.config.id2label
    print(f"Models loaded in {time.time() - t0:.1f}s", flush=True)

    entries: list[dict] = []
    embeds: list[np.ndarray] = []
    embed_keys: list[str] = []

    bs = max(1, args.batch_size)
    t_start = time.time()
    for start in range(0, len(files), bs):
        chunk = files[start : start + bs]
        wavs_16k: list[np.ndarray] = []
        wavs_48k: list[np.ndarray] = []
        meta_chunk: list[tuple[str, str, Path, float, dict]] = []

        for source, path in chunk:
            w48, full_dur = decode_mono(path, sr=48000, max_s=10.0)
            if len(w48) < 480:
                continue
            w16 = w48[::3]  # 48 kHz -> 16 kHz cleanly for AST
            bprof = band_profile(w48, 48000)
            cat = path.name.split("__")[0] if "__" in path.name else source
            key = f"{source}:{path.name}"
            wavs_48k.append(w48)
            wavs_16k.append(w16)
            meta_chunk.append((key, source, path, full_dur, {**bprof, "category": cat}))

        if not meta_chunk:
            continue

        with torch.no_grad():
            # AST batch (16 kHz)
            ast_in = ast_ext(wavs_16k, sampling_rate=16000, return_tensors="pt")
            ast_logits = ast_mod(**{k: v.to(device) for k, v in ast_in.items()}).logits
            ast_probs = torch.sigmoid(ast_logits).cpu().numpy()

            # CLAP batch (48 kHz)
            clap_in = clap_proc(audio=wavs_48k, sampling_rate=48000, return_tensors="pt")
            clap_emb = clap_mod.get_audio_features(**{k: v.to(device) for k, v in clap_in.items()})
            if not isinstance(clap_emb, torch.Tensor):
                clap_emb = clap_emb.pooler_output
            clap_emb = torch.nn.functional.normalize(clap_emb.float(), dim=-1).cpu().numpy()

        for i, (key, source, path, full_dur, extra) in enumerate(meta_chunk):
            probs = ast_probs[i]
            top_idx = np.argsort(probs)[::-1][:5]
            ast_top5 = [
                {"label": str(id2label[int(j)]), "score": round(float(probs[j]), 4)}
                for j in top_idx
            ]
            entries.append(
                {
                    "key": key,
                    "source": source,
                    "file": path.name,
                    "path": str(path),
                    "category": extra["category"],
                    "duration_s": round(full_dur, 2),
                    "rms_db": extra["rms_db"],
                    "peak": extra["peak"],
                    "low_pct": extra["low_pct"],
                    "mid_pct": extra["mid_pct"],
                    "high_pct": extra["high_pct"],
                    "ast_top5": ast_top5,
                    "ear_verified": False,
                }
            )
            embeds.append(clap_emb[i].astype(np.float16))
            embed_keys.append(key)

        done = min(start + bs, len(files))
        if done % 64 == 0 or done == len(files):
            el = time.time() - t_start
            print(f"Indexed {done}/{len(files)} ({el:.1f}s)", flush=True)

    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(
        json.dumps(
            {
                "models": {"ast": AST_MODEL, "clap": CLAP_MODEL},
                "count": len(entries),
                "entries": entries,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    out_embeds = Path(args.out_embeds)
    out_embeds.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        str(out_embeds),
        keys=np.array(embed_keys),
        embeddings=np.stack(embeds, axis=0),
    )
    print(f"DONE: {len(entries)} SFX indexed -> {out_json} & {out_embeds} ({time.time() - t_start:.1f}s)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
