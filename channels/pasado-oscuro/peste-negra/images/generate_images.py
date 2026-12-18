#!/usr/bin/env python3
"""Peste Negra stills — one PNG per visual intent, via the coltman image socket.

Run AFTER the music (GPU exclusive):
    python3 generate_images.py --smoke     # 3-still smoke batch (lines 1,100,200)
    python3 generate_images.py             # full batch (228 stills)
    python3 generate_images.py --only 42   # re-roll one line

Prompt per call = shot + style PROMPT (technique, from the catalog) + style
ANCHOR (law). Model: moss-dmd-int8 (production entry, 8 steps, CFG 3.0 per
entry, 1280x720 default box). Seed = 6100 + line index (fresh series;
MOSS is seed-deterministic — a reused series would reproduce defects
byte-for-byte). Auditable either way. The service owns the lifecycle:
start --model -> generate x N (one at a time, exit 4 = server down,
never auto-retry) -> stop.

Shots are Spanish (channel language); MOSS's encoder is Qwen3.5-9B
(multilingual). Style is dark-fantasy-animated DESATURATED (the current
catalog version — commit 2fcdb0f — which the operator chose for this
episode, 2026-12-18). The operator's test-stills smoke (test-stills/)
validated this style before the full batch.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent            # the episode's images/
EP = HERE.parent                                  # channels/pasado-oscuro/peste-negra
# Repo root by marker walk-up, not by depth: a parents[N] index breaks
# silently when the episode folder moves.
ROOT = next(p for p in (EP, *EP.parents) if (p / "AGENTS.md").is_file())
CHAPTER = EP / "segmented-capitulo.yaml"
STYLE = ROOT / "catalogs" / "styles" / "dark-fantasy-animated.yaml"
COLTMAN = "/mnt/1TB/IA/coltman-images-service/bin/coltman-images"
MODEL = "moss-dmd-int8"
SMOKE_LINES = [1, 100, 200]                       # 1-based, three acts


def build_prompt(shot: str, style: dict) -> str:
    """shot + style technique + anchor law (workers/images.md translation)."""
    return f"{shot}, {style['prompt'].strip()}, {style['anchor'].strip()}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="only the 3 smoke lines")
    ap.add_argument("--only", type=int, default=None, help="re-roll one 1-based line")
    args = ap.parse_args()

    lines = yaml.safe_load(CHAPTER.read_text())["lines"]
    style = yaml.safe_load(STYLE.read_text())
    HERE.mkdir(parents=True, exist_ok=True)
    manifest_path = HERE / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}

    todo = []
    for i, line in enumerate(lines):
        n = i + 1
        if args.only is not None:
            if n != args.only:
                continue
        elif args.smoke and n not in SMOKE_LINES:
            continue
        shot = (line.get("visual") or {}).get("shot")
        if not shot:
            continue
        todo.append((n, shot))

    if not todo:
        sys.exit("nothing to generate")

    # Lifecycle: start (model), generate one at a time, stop.
    print(f"starting coltman ({MODEL}) ...", flush=True)
    r = subprocess.run([COLTMAN, "start", "--model", MODEL],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        sys.exit(f"coltman start failed: {r.stderr[-400:]}")

    results = {}
    try:
        for n, shot in todo:
            seed = 6100 + n
            prompt = build_prompt(shot, style)
            out = HERE / f"line-{n:03d}.png"
            t0 = time.time()
            g = subprocess.run(
                [COLTMAN, "generate", "--prompt", prompt, "--seed", str(seed),
                 "--width", "1280", "--height", "720", "--steps", "8",
                 "--out", str(out), "--json"],
                capture_output=True, text=True, timeout=300)
            wall = time.time() - t0
            if g.returncode == 4:
                sys.exit(f"server down at line {n} (exit 4) — restart and re-run --only {n}")
            if g.returncode != 0:
                results[str(n)] = {"ok": False, "shot": shot, "seed": seed,
                                   "error": g.stderr[-300:]}
                print(f"line {n}: FAILED exit={g.returncode} {g.stderr[-150:]}", flush=True)
                continue
            try:
                resp = json.loads(g.stdout)
            except json.JSONDecodeError:
                resp = {"raw": g.stdout[-300:]}
            results[str(n)] = {"ok": True, "shot": shot, "seed": seed, "prompt": prompt,
                               "file": out.name, "wall_s": round(wall, 1),
                               "service": {k: resp.get(k) for k in
                                           ("seed", "width", "height", "steps",
                                            "model", "render_s", "upscale")}}
            print(f"line {n:>3}: {wall:5.1f}s  seed={seed}  {out.name}", flush=True)
        manifest.update(results)
        manifest_path.write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    finally:
        s = subprocess.run([COLTMAN, "stop"], capture_output=True, text=True, timeout=60)
        print("coltman stop:", s.returncode, flush=True)
    ok = sum(1 for v in results.values() if v.get("ok"))
    print(f"DONE {ok}/{len(results)} stills — manifest: {manifest_path}")


if __name__ == "__main__":
    main()
