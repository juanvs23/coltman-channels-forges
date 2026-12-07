"""channels narration_lint — the breathing and hook guards, as code.

Usage:
    python3 tools/narration_lint.py <segmented.yaml> [--ceiling 22] [--long-line 12]

Three checks on the segmenter's lines, each of which the crafts state and none of
which could be tested while it was only a sentence (the 2026-12-07 review):

  ceiling  a sentence of more than 22 words (craft/prose.md: "Sentence ceiling")
  breath   a line of more than 12 words with no comma, semicolon, colon or
           ellipsis inside it: the voice model reads punctuation as breathing, so
           a long line with none is read in one breath
  hook     the first two lines of the `hook` scene carry at least one claim
           (craft/scenes.md: the hook "must carry at least one fact of the brief")

It reads YAML, prints every violation with its line number and exits. It calls no
model and judges nothing about quality: it counts what the crafts say to count
(AGENTS.md §7). The first slice of the PROSE-LINT debt (docs/roadmap.md).

Exit codes: 0 clean · 1 violations · 2 the file is unreadable.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
INNER_MARK = re.compile(r"[,;:…]")


def sentences(text: str) -> list[str]:
    return [part for part in SENTENCE_END.split(text.strip()) if part.strip()]


def lint(segmented: dict, ceiling: int = 22, long_line: int = 12) -> list[str]:
    lines = segmented.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("the file has no `lines`")
    found: list[str] = []
    for number, line in enumerate(lines, 1):
        text = str(line.get("text", ""))
        for sentence in sentences(text):
            words = len(sentence.split())
            if words > ceiling:
                found.append(f"line {number}: ceiling — a sentence of {words} words (max {ceiling}): {sentence[:60]}…")
        words = len(text.split())
        if words > long_line and not INNER_MARK.search(text.rstrip(".!?… ")):
            found.append(f"line {number}: breath — {words} words and no mark inside: {text[:60]}…")
    hook = [line for line in lines if line.get("scene") == "hook"][:2]
    if hook and not any(line.get("claims") for line in hook):
        found.append("hook: none of the first two lines carries a claim")
    return found


def main(argv: list[str]) -> int:
    args, ceiling, long_line, i = [], 22, 12, 0
    while i < len(argv):
        if argv[i] in ("--ceiling", "--long-line") and i + 1 < len(argv):
            value = int(argv[i + 1])
            ceiling, long_line = (value, long_line) if argv[i] == "--ceiling" else (ceiling, value)
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        data = yaml.safe_load(Path(args[0]).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("the root is not a mapping")
        found = lint(data, ceiling, long_line)
    except (OSError, yaml.YAMLError, ValueError) as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    for item in found:
        print(item)
    by = {kind: sum(1 for f in found if f" {kind} " in f or f.startswith(kind)) for kind in ("ceiling", "breath", "hook")}
    print(f"{len(found)} violation(s): ceiling {by['ceiling']}, breath {by['breath']}, hook {by['hook']}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
