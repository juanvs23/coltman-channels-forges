#!/usr/bin/env python3
"""Pull the take-field for the v3 feminine dark/grave pass from a running qwen host.

Reads designs.json (the briefs, the single source of truth) and, for EACH brief,
makes `candidates_per_brief` SEPARATE POST /design calls (each candidates:1). The
host passes no seed to generate_voice_design, so every call is an independent
draw — that is the variance this pass measures instead of trusting n=1 (v2's risk).
Separate calls (not one candidates:N call) are used so each take is unambiguously
its own generation.

For each take it saves:
    evidence/takes/<slug>/take-<i>.wav      the raw design preview (audio_b64 decoded)
    evidence/takes/<slug>/take-<i>.recipe.json

It never loads the model itself — the host is started separately (standalone
qwen_host.py) and warmed; this script is only the HTTP client + decoder.

Run: /mnt/1TB/IA/qwen-tts/.venv/bin/python run-designs.py --port <port>
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"


def post(port: int, path: str, payload: dict, timeout: int = 600) -> dict:
    url = f"http://127.0.0.1:{port}{path}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--briefs", default=None, help="comma-separated slugs to run (default: all)")
    ap.add_argument("--force", action="store_true", help="regenerate takes that already exist")
    args = ap.parse_args()

    spec = json.loads((HERE / "designs.json").read_text())
    only = set(args.briefs.split(",")) if args.briefs else None
    n_per = int(spec.get("candidates_per_brief", 5))
    preview = spec["preview_text"]
    language = spec.get("language", "Spanish")

    manifest = []
    for brief in spec["briefs"]:
        slug = brief["slug"]
        if only and slug not in only:
            continue
        outdir = EV / "takes" / slug
        outdir.mkdir(parents=True, exist_ok=True)
        for i in range(n_per):
            wav_path = outdir / f"take-{i}.wav"
            if not args.force and wav_path.exists() and wav_path.stat().st_size > 100_000:
                manifest.append({"slug": slug, "lever": brief["lever"], "take": i,
                                 "wav": str(wav_path.relative_to(HERE)), "skipped": "exists"})
                print(json.dumps({"slug": slug, "take": i, "skipped": "exists"}), flush=True)
                continue
            payload = {
                "description": brief["description"],
                "language": language,
                "candidates": 1,
                "preview_text": preview,
            }
            t0 = time.time()
            resp = post(args.port, "/design", payload)
            dt = time.time() - t0
            cand = resp["candidates"][0]
            wav = base64.b64decode(cand["audio_b64"])
            wav_path = outdir / f"take-{i}.wav"
            wav_path.write_bytes(wav)
            (outdir / f"take-{i}.recipe.json").write_text(json.dumps(cand["recipe"], indent=1, ensure_ascii=False))
            rec = {
                "slug": slug,
                "lever": brief["lever"],
                "take": i,
                "wav": str(wav_path.relative_to(HERE)),
                "sample_rate": cand["sample_rate"],
                "bytes": len(wav),
                "seconds": round(dt, 1),
            }
            manifest.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)

    (EV / "takes-manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(f"WROTE {EV / 'takes-manifest.json'} ({len(manifest)} takes)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())