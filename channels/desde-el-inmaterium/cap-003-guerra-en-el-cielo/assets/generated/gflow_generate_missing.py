#!/usr/bin/env python3
"""Deterministic Google Flow batch generator reading compiled-prompts.json.

Saves quota per workers/google-flow.md:
- Uses `nano21` (400/day shared pool) for scenes & bulk — reserves `nano3` (150/day) for thumbnails/cutouts.
- Skips already-existing plates cleanly on resume.
- Logs model + status per image to gflow-manifest.json.

Usage:
  python3 gflow_generate_missing.py [id1 id2 ...]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "desde-el-inmaterium" / "cap-003-guerra-en-el-cielo"
GEN = EP / "assets" / "generated"
COMPILED = GEN / "compiled-prompts.json"
MANIFEST = GEN / "gflow-manifest.json"
GFLOW = ROOT / "tools" / "gflow" / "run.sh"
STYLE_REF = ROOT / "channels" / "desde-el-inmaterium" / "branding" / "inquisidor-biblioteca-v1.jpg"


def main() -> int:
    data = json.loads(COMPILED.read_text(encoding="utf-8"))
    only = set(sys.argv[1:])
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}

    prompts = data["prompts"]
    t0 = time.time()
    for item in prompts:
        pid = item["id"]
        if only and pid not in only:
            continue
        out_jpg = GEN / f"{pid}.jpg"
        if out_jpg.exists() and out_jpg.stat().st_size > 40_000 and not only:
            print(f"SKIP {pid}.jpg ({out_jpg.stat().st_size // 1024} KB)", flush=True)
            continue

        model = "nano21"
        ts = time.time()
        print(f"GFLOW [{model}] {pid}...", flush=True)
        cmd = [
            str(GFLOW), "image", "i2i", item["prompt"],
            "--ref", str(STYLE_REF),
            "--provider", "flow",
            "--model", model,
            "--aspect", "16:9",
            "--project-name", "desde-el-inmaterium-cap003",
            "--out-file", str(out_jpg),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        dt = time.time() - ts
        if res.returncode != 0 or not out_jpg.exists() or out_jpg.stat().st_size < 10_000:
            print(f"FAIL {pid} rc={res.returncode} ({dt:.1f}s)\n{res.stderr[-400:]}\n{res.stdout[-400:]}", file=sys.stderr)
            manifest[pid] = {"model": model, "status": "failed", "rc": res.returncode}
            MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return res.returncode or 1

        sz = out_jpg.stat().st_size // 1024
        manifest[pid] = {"model": model, "status": "ok", "file": out_jpg.name, "kb": sz, "render_s": round(dt, 1)}
        MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"OK   {pid}.jpg ({sz} KB, {dt:.1f}s)", flush=True)
        time.sleep(2.5)  # gentle pacing

    print(f"DONE in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
