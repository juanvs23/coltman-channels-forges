#!/usr/bin/env python3
"""S3 (bathory-chapter-video) — cut the four act-batch line subsets out of the
merged chapter and generate their guions for the voice socket.

The chapter narration reuses the approved prologue (lines 1-23); only chapter
lines 24-226 (acts 1-3 + epilogue) are rendered fresh, in four act batches:

    acto1   chapter lines  24- 74  (51 lines)
    acto2   chapter lines  75-125  (51 lines)
    acto3   chapter lines 126-175  (50 lines)
    epilogo chapter lines 176-226  (51 lines)

For each batch this writes `evidence/s3/segmented-<act>-subset.yaml` (the
chapter's own lines, verbatim — `episode` kept so the guion title stays
`pasado-oscuro/prueba-capitulo`) and runs `tools/guion.py <subset>
pasado-oscuro` on it, writing `evidence/s3/guion-<act>.yaml`. A non-zero
guion exit is a hard failure (a refused line never renders silently).

Usage:
    python3 s3_extract_guions.py            # from this directory
"""
from __future__ import annotations

import copy
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE / "evidence" / "s3"

BATCHES = [("acto1", 24, 74), ("acto2", 75, 125), ("acto3", 126, 175), ("epilogo", 176, 226)]


def main() -> int:
    chapter_path = HERE / "segmented-capitulo.yaml"
    chapter = yaml.safe_load(chapter_path.read_text(encoding="utf-8"))
    lines = chapter["lines"]
    if len(lines) != 226:
        print(f"REFUSED: chapter has {len(lines)} lines, expected 226", file=sys.stderr)
        return 1

    EV.mkdir(parents=True, exist_ok=True)
    for act, first, last in BATCHES:
        subset = {"episode": chapter["episode"], "lines": copy.deepcopy(lines[first - 1:last])}
        subset_path = EV / f"segmented-{act}-subset.yaml"
        subset_path.write_text(
            yaml.safe_dump(subset, sort_keys=False, allow_unicode=True, width=10_000),
            encoding="utf-8",
        )
        guion_path = EV / f"guion-{act}.yaml"
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "guion.py"), str(subset_path), "pasado-oscuro"],
            capture_output=True, text=True,
        )
        if proc.returncode != 0:
            print(f"REFUSED: guion for {act} exited {proc.returncode}:\n{proc.stderr}", file=sys.stderr)
            return 1
        guion_path.write_text(proc.stdout, encoding="utf-8")
        n = sum(1 for line in proc.stdout.splitlines() if line.startswith("- voice:"))
        if n != last - first + 1:
            print(f"REFUSED: {act} guion has {n} lines, expected {last - first + 1}", file=sys.stderr)
            return 1
        print(f"{act}: chapter lines {first}-{last} -> {n} lines -> {guion_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())