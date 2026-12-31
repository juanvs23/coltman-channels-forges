#!/usr/bin/env python3
"""Run a JSON prompt list serially via tools/gflow/run.sh image t2i.

Writes PNGs directly to <outdir>/<id>.png using --out-file and logs
model, duration, and status to <outdir>/generation-log.jsonl.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GFLOW = ROOT / "tools" / "gflow" / "run.sh"


def main(argv: list[str]) -> int:
    if len(argv) < 2 or len(argv) > 3:
        print("Usage: run_prompts.py <prompts.json> <outdir> [model_override]", file=sys.stderr)
        return 2
    prompts_path = Path(argv[0]).resolve()
    outdir = Path(argv[1]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    model_override = argv[2] if len(argv) == 3 else None

    items = json.loads(prompts_path.read_text(encoding="utf-8"))
    log_path = outdir / "generation-log.jsonl"
    ok = 0
    skipped = 0
    failed = 0

    for idx, it in enumerate(items, start=1):
        img_id = it["id"]
        target_jpg = outdir / f"{img_id}.jpg"
        target_png = outdir / f"{img_id}.png"
        existing = next((p for p in (target_jpg, target_png) if p.exists() and p.stat().st_size > 0), None)
        if existing is not None:
            print(f"[{idx}/{len(items)}] SKIP {img_id} ({existing.name} exists)", flush=True)
            skipped += 1
            continue
        model = model_override or it.get("model", "nano2-lite")
        aspect = it.get("aspect", "16:9")
        prompt = it["prompt"]
        target = target_jpg
        cmd = [
            str(GFLOW),
            "image",
            "t2i",
            prompt,
            "--model",
            model,
            "--aspect",
            aspect,
            "-n",
            "1",
            "--out-file",
            str(target),
        ]
        print(f"[{idx}/{len(items)}] GEN {img_id} ({model}, {aspect})", flush=True)
        t0 = time.monotonic()
        res = subprocess.run(cmd, cwd=ROOT)
        dt = round(time.monotonic() - t0, 2)
        actual = next((p for p in (target_jpg, target_png) if p.exists() and p.stat().st_size > 0), None)
        exists = actual is not None
        size = actual.stat().st_size if actual is not None else 0
        record = {
            "id": img_id,
            "line": it.get("line"),
            "category": it.get("category"),
            "model": model,
            "aspect": aspect,
            "seed_plan": it.get("seed"),
            "file": actual.name if actual is not None else None,
            "rc": res.returncode,
            "elapsed_s": dt,
            "bytes": size,
            "ok": res.returncode == 0 and exists,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        if record["ok"]:
            print(f"    OK {actual.name} ({size} bytes, {dt}s)", flush=True)
            ok += 1
        else:
            print(f"    FAIL {img_id} rc={res.returncode} exists={exists} ({dt}s)", flush=True)
            failed += 1
        if idx < len(items):
            time.sleep(2.0)

    print(f"DONE ok={ok} skipped={skipped} failed={failed} total={len(items)}", flush=True)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
