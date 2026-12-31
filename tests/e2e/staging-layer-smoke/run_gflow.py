#!/usr/bin/env python3
"""
Deterministic GFlow image generation runner for staging-layer-smoke.

Reads compiled-prompts.json, generates JPGs for each prompt item,
and writes a manifest. Skips existing JPGs > 20KB.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # channel-studio root
COMPILED_JSON = Path(__file__).parent / "evidence" / "assets" / "generated" / "compiled-prompts.json"
EVIDENCE_DIR = Path(__file__).parent / "evidence"
MANIFEST_PATH = EVIDENCE_DIR / "gflow-manifest.json"
GFLOW_SCRIPT = ROOT / "tools" / "gflow" / "run.sh"

def main() -> int:
    if not COMPILED_JSON.exists():
        print(f"FAIL: {COMPILED_JSON} not found. Run compile_visual_prompts.py first.")
        return 1
    if not GFLOW_SCRIPT.exists():
        print(f"FAIL: {GFLOW_SCRIPT} not found")
        return 1

    data = json.loads(COMPILED_JSON.read_text(encoding="utf-8"))
    prompts = data.get("prompts", [])
    if not prompts:
        print("FAIL: no prompts in compiled-prompts.json")
        return 1

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {
        "channel": data.get("channel"),
        "episode": data.get("episode"),
        "staging_model": data.get("staging_model"),
        "style": data.get("style"),
        "plates": [],
    }

    for item in prompts:
        pid = item["id"]
        prompt_text = item["prompt"]
        gen_mode = item["generation_mode"]
        ref_image = item.get("reference_image")
        out_file = EVIDENCE_DIR / f"{pid}.jpg"

        # Skip if already exists and > 20KB
        if out_file.exists() and out_file.stat().st_size > 20480:
            print(f"SKIP {pid}: already exists ({out_file.stat().st_size} bytes)")
            manifest["plates"].append({
                "id": pid,
                "scene": item.get("scene"),
                "generation_mode": gen_mode,
                "reference_image": ref_image,
                "output": str(out_file.relative_to(ROOT)),
                "status": "skipped_existing",
            })
            continue

        # Build command
        if gen_mode == "i2i" and ref_image:
            ref_path = ROOT / ref_image
            if not ref_path.exists():
                print(f"WARN {pid}: reference image {ref_path} not found, falling back to t2i")
                gen_mode = "t2i"
                ref_image = None

        if gen_mode == "i2i" and ref_image:
            ref_path = ROOT / ref_image
            cmd = [
                str(GFLOW_SCRIPT), "image", "i2i", prompt_text,
                "--ref", str(ref_path),
                "--provider", "flow",
                "--model", "nano21",
                "--aspect", "16:9",
                "--project-name", "staging-layer-smoke",
                "--out-file", str(out_file),
            ]
        else:
            cmd = [
                str(GFLOW_SCRIPT), "image", "t2i", prompt_text,
                "--provider", "flow",
                "--model", "nano21",
                "--aspect", "16:9",
                "--project-name", "staging-layer-smoke",
                "--out-file", str(out_file),
            ]

        print(f"GEN  {pid} [{gen_mode}] -> {out_file.name}")
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)

        if result.returncode != 0:
            print(f"FAIL {pid}: exit {result.returncode}")
            print(result.stderr[:500])
            manifest["plates"].append({
                "id": pid,
                "scene": item.get("scene"),
                "generation_mode": gen_mode,
                "reference_image": ref_image,
                "output": str(out_file.relative_to(ROOT)),
                "status": "failed",
                "error": result.stderr[:500],
            })
            continue

        if out_file.exists() and out_file.stat().st_size > 20480:
            print(f"OK   {pid} ({out_file.stat().st_size} bytes)")
            manifest["plates"].append({
                "id": pid,
                "scene": item.get("scene"),
                "generation_mode": gen_mode,
                "reference_image": ref_image,
                "output": str(out_file.relative_to(ROOT)),
                "status": "generated",
            })
        else:
            print(f"FAIL {pid}: output missing or too small")
            manifest["plates"].append({
                "id": pid,
                "scene": item.get("scene"),
                "generation_mode": gen_mode,
                "reference_image": ref_image,
                "output": str(out_file.relative_to(ROOT)) if out_file.exists() else None,
                "status": "failed",
                "error": "output missing or too small",
            })

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nManifest written to {MANIFEST_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())