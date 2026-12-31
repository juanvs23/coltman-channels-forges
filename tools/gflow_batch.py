#!/usr/bin/env python3
"""Global mode-aware Google Flow batch image generator reading `compiled-prompts.json`.

Strictly honors the Staging Layer contract emitted by `tools/compile_visual_prompts.py`:
  - `generation_mode == "i2i"` + non-null `reference_image` -> `gflow image i2i --ref <path>`
  - `generation_mode == "t2i"` (or null `reference_image`)    -> `gflow image t2i`
  - NEVER hardcodes any host portrait or STYLE_REF.

Usage:
  python3 tools/gflow_batch.py <compiled-prompts.json> <out_dir> \
      [--model nano21] [--aspect 16:9] [--project-name <name>] [--only id1,id2] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GFLOW = ROOT / "tools" / "gflow" / "run.sh"


def build_gflow_cmd(item: dict, out_file: Path, model: str, aspect: str, project_name: str) -> tuple[list[str], str]:
    gen_mode = item.get("generation_mode") or "t2i"
    ref_rel = item.get("reference_image")
    prompt = item["prompt"]
    if gen_mode == "i2i" and ref_rel:
        ref_path = Path(ref_rel) if Path(ref_rel).is_absolute() else (ROOT / ref_rel)
        if not ref_path.exists():
            raise SystemExit(f"REFUSE: {item['id']} declares missing reference_image: {ref_path}")
        return [
            str(GFLOW), "image", "i2i", prompt,
            "--ref", str(ref_path),
            "--provider", "flow",
            "--model", model,
            "--aspect", aspect,
            "--project-name", project_name,
            "--out-file", str(out_file),
        ], "i2i"
    return [
        str(GFLOW), "image", "t2i", prompt,
        "--provider", "flow",
        "--model", model,
        "--aspect", aspect,
        "--project-name", project_name,
        "--out-file", str(out_file),
    ], "t2i"


def main() -> int:
    ap = argparse.ArgumentParser(description="Mode-aware Google Flow batch generator.")
    ap.add_argument("compiled_json")
    ap.add_argument("out_dir")
    ap.add_argument("--model", default="nano21")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--project-name", default="")
    ap.add_argument("--only", default="", help="Comma-separated plate IDs to regenerate")
    ap.add_argument("--pace-s", type=float, default=2.5)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    comp_path = Path(args.compiled_json).resolve()
    out_dir = Path(args.out_dir).resolve()
    if not comp_path.exists():
        raise SystemExit(f"FAIL: missing {comp_path}")
    data = json.loads(comp_path.read_text(encoding="utf-8"))
    prompts = data.get("prompts") or []
    if not prompts:
        raise SystemExit(f"FAIL: no prompts in {comp_path}")

    only = {x.strip() for x in args.only.split(",") if x.strip()}
    proj = args.project_name or f"{data.get('channel', 'ch')}-{data.get('episode', 'ep')}"
    manifest_path = out_dir / "gflow-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    out_dir.mkdir(parents=True, exist_ok=True)
    for item in prompts:
        pid = item["id"]
        if only and pid not in only:
            continue
        out_jpg = out_dir / f"{pid}.jpg"
        if out_jpg.exists() and out_jpg.stat().st_size > 20_480 and not only:
            print(f"SKIP {pid}.jpg ({out_jpg.stat().st_size // 1024} KB)", flush=True)
            continue

        cmd, mode = build_gflow_cmd(item, out_jpg, args.model, args.aspect, proj)
        if args.dry_run:
            print(f"DRY  [{mode}/{args.model}] {pid} -> {out_jpg.name}", flush=True)
            continue

        ts = time.time()
        print(f"GEN  [{mode}/{args.model}] {pid}...", flush=True)
        res = subprocess.run(cmd, capture_output=True, text=True)
        elapsed = round(time.time() - ts, 1)
        if res.returncode != 0 or not out_jpg.exists() or out_jpg.stat().st_size < 10_000:
            print(f"FAIL {pid} rc={res.returncode} ({elapsed}s)\n{res.stderr[-400:]}", file=sys.stderr)
            manifest[pid] = {"mode": mode, "model": args.model, "status": "failed", "rc": res.returncode}
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return res.returncode or 1

        kb = out_jpg.stat().st_size // 1024
        manifest[pid] = {"mode": mode, "model": args.model, "status": "ok", "file": out_jpg.name, "kb": kb, "render_s": elapsed}
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"OK   [{mode}/{args.model}] {pid}.jpg ({kb} KB, {elapsed}s)", flush=True)
        if args.pace_s > 0:
            time.sleep(args.pace_s)

    print("DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
