#!/usr/bin/env python3
"""Generate character casting sheets (`nano3`) from a Staging `breakdown.yaml`.

Reads `cast:` entries with `kind: character` and a declared `ref:` path whose file
does not exist yet. Generates each sheet once in `t2i` using `nano3` (highest visual
fidelity for face/wardrobe/faction) so subsequent episode scenes can run cheaply on
`nano21` in `i2i` mode via `tools/gflow_batch.py`.

  - Episode-only character:   <episode>/assets/characters/<id>.jpg
  - Series-recurring canon:   channels/<id>/assets/characters/<id>.jpg

Usage:
  python3 tools/gflow_cast_sheets.py <channel_id> <breakdown.yaml> [--model nano3] [--dry-run]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GFLOW = ROOT / "tools" / "gflow" / "run.sh"
HARD_NEG = "no text, no captions, no letters, no watermark, no logos, no UI chrome"


def _load_style(channel_id: str) -> tuple[str, str]:
    lc_path = ROOT / "channels" / channel_id / "layout-contract.yaml"
    prof_path = ROOT / "channels" / channel_id / "profile.yaml"
    lc = yaml.safe_load(lc_path.read_text(encoding="utf-8")) if lc_path.exists() else {}
    prof = yaml.safe_load(prof_path.read_text(encoding="utf-8")) if prof_path.exists() else {}
    style_name = lc.get("default_style") or (prof.get("image") or {}).get("default_style") or ""
    if not style_name:
        return "", ""
    sp = ROOT / "catalogs" / "styles" / f"{style_name}.yaml"
    if not sp.exists():
        return "", ""
    sd = yaml.safe_load(sp.read_text(encoding="utf-8")) or {}
    return " ".join(str(sd.get("prompt", "")).split()), " ".join(str(sd.get("anchor", "")).split())


def build_sheet_prompt(cid: str, meta: dict, style_prompt: str, anchor: str) -> str:
    bits = [f"Character reference portrait of {cid}, medium shot, centered on clean neutral studio backdrop"]
    if meta.get("fidelity"):
        bits.append(f"visual fidelity: {meta['fidelity']}")
    if meta.get("faction"):
        bits.append(f"faction: {meta['faction']}")
    if meta.get("era_context"):
        bits.append(f"era/social context: {meta['era_context']}")
    if meta.get("traits"):
        bits.append(str(meta["traits"]))
    if style_prompt:
        bits.append(style_prompt)
    if anchor:
        bits.append(anchor)
    bits.append(HARD_NEG)
    return ". ".join(bits)


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate missing cast character sheets with nano3.")
    ap.add_argument("channel_id")
    ap.add_argument("breakdown_yaml")
    ap.add_argument("--model", default="nano3")
    ap.add_argument("--aspect", default="1:1")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    bd_path = Path(args.breakdown_yaml).resolve()
    if not bd_path.exists():
        raise SystemExit(f"FAIL: missing {bd_path}")
    bd = yaml.safe_load(bd_path.read_text(encoding="utf-8")) or {}
    cast = bd.get("cast") or {}
    style_prompt, anchor = _load_style(args.channel_id)

    pending = 0
    for cid, meta in cast.items():
        if not isinstance(meta, dict) or meta.get("kind") != "character":
            continue
        ref_rel = meta.get("ref")
        if not ref_rel:
            continue
        out_path = Path(ref_rel) if Path(ref_rel).is_absolute() else (ROOT / str(ref_rel))
        if out_path.exists() and out_path.stat().st_size > 20_480:
            print(f"SKIP {cid}: already exists ({out_path.stat().st_size // 1024} KB)")
            continue
        pending += 1
        prompt = build_sheet_prompt(cid, meta, style_prompt, anchor)
        if args.dry_run:
            print(f"DRY  [{args.model}] {cid} -> {out_path}")
            continue
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(GFLOW), "image", "t2i", prompt,
            "--provider", "flow",
            "--model", args.model,
            "--aspect", args.aspect,
            "--project-name", f"{args.channel_id}-cast",
            "--out-file", str(out_path),
        ]
        ts = time.time()
        print(f"GEN  [{args.model}] cast sheet {cid} -> {out_path}...", flush=True)
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out_path.exists() or out_path.stat().st_size < 10_000:
            print(f"FAIL {cid} rc={res.returncode}\n{res.stderr[-400:]}", file=sys.stderr)
            return res.returncode or 1
        print(f"OK   [{args.model}] {cid} ({out_path.stat().st_size // 1024} KB, {time.time()-ts:.1f}s)")
    if pending == 0:
        print("OK gflow_cast_sheets: nothing pending (all declared character refs exist or are null).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
