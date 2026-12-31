#!/usr/bin/env python3
"""Context-aware semantic emotion linter for segmented.yaml (all channels).

Checks:
  1. Valid closed axis (`happy`, `angry`, `sad`, `afraid`, `disgusted`,
     `melancholic`, `surprised`, `calm`) and intensity within `[0, max_intensity]`.
  2. Per-speaker ramp continuity: adjacent lines of the same speaker differ by
     at most `max_step` (default 0.25), and axis-family switches pass through a
     low/neutral bridge (`min(prev, curr) <= 0.15`).
  3. Perspective-aware gate (never naive keyword banning): when a line marked
     `happy` mentions death/tragedy/collapse lexicon, it requires a non-empty
     `emotion_context` explaining the perspective/framing (e.g. victims relieved
     after a villain's death). If present, it passes cleanly.

Usage:
    python3 tools/emotion_lint.py <segmented.yaml> [--max-step 0.25] [--max-intensity 0.60]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

AXES = ("happy", "angry", "sad", "afraid", "disgusted", "melancholic", "surprised", "calm")
BRIDGE_MAX = 0.15
# Same-family transitions allowed directly within `max_step` (no jarring valence shift).
COMPATIBLE_PAIRS = frozenset({
    frozenset({"happy", "surprised"}),
    frozenset({"sad", "melancholic"}),
    frozenset({"sad", "calm"}),
    frozenset({"afraid", "calm"}),
    frozenset({"happy", "calm"}),
    frozenset({"surprised", "calm"}),
})
LOSS_LEXICON_RE = re.compile(
    r"\b(?:muert\w*|muri\w*|fallec\w*|tragedi\w*|víctim\w*|victim\w*|derrumb\w*|colaps\w*|fatal\w*|mat[aeo]\w*|aplast\w*|llor\w*|duelo)\b",
    re.IGNORECASE,
)


def _speaker_key(line: dict[str, Any]) -> str:
    if line.get("voice") == "dialogue":
        return f"dialogue:{line.get('speaker') or 'unknown'}"
    return "narration"


def _extract_emotion(raw: Any) -> tuple[str | None, float, str | None]:
    if raw is None:
        return None, 0.0, None
    if not isinstance(raw, dict):
        return None, 0.0, f"malformed emotion {raw!r}; expected {{emotion, intensity}} or null"
    if set(raw) != {"emotion", "intensity"}:
        return None, 0.0, f"emotion must have exactly keys ['emotion', 'intensity'], got {sorted(raw)}"
    axis = raw["emotion"]
    intensity = raw["intensity"]
    if axis not in AXES:
        return None, 0.0, f"unknown axis {axis!r}; allowed: {', '.join(AXES)}"
    if isinstance(intensity, bool) or not isinstance(intensity, (int, float)) or not 0.0 <= float(intensity) <= 1.0:
        return None, 0.0, f"intensity must be numeric in 0..1, got {intensity!r}"
    return axis, float(intensity), None


def lint_emotions(
    doc: dict[str, Any],
    *,
    max_step: float = 0.25,
    max_intensity: float = 0.60,
    bridge_max: float = BRIDGE_MAX,
) -> list[str]:
    lines = doc.get("lines") or []
    errors: list[str] = []
    prev_by_speaker: dict[str, tuple[int, str | None, float, int]] = {}

    for idx, line in enumerate(lines, 1):
        num = line.get("n", idx)
        axis, intensity, parse_err = _extract_emotion(line.get("emotion"))
        if parse_err:
            errors.append(f"line {num}: {parse_err}")
            continue

        if intensity > max_intensity + 1e-9:
            errors.append(f"line {num}: intensity {intensity:.2f} exceeds ceiling {max_intensity:.2f}")

        # Perspective-aware check: happy + loss lexicon needs explicit emotion_context
        text = str(line.get("text") or "")
        ctx = str(line.get("emotion_context") or "").strip()
        if axis == "happy" and intensity > 0.0 and LOSS_LEXICON_RE.search(text) and not ctx:
            errors.append(
                f"line {num}: `happy` ({intensity:.2f}) on loss/tragedy text requires explicit "
                f"`emotion_context` explaining the perspective (e.g. relief for victims vs grief for family)"
            )

        # Per-speaker ramp and axis-family bridge checks.
        # A real pause (>= 850 ms) after the previous line provides an auditory reset,
        # so switching emotion families no longer forces flattening down to 0.15.
        pause_ms = int(line.get("pause_after_ms") or 0)
        sk = _speaker_key(line)
        if sk in prev_by_speaker:
            p_num, p_axis, p_int, p_pause_ms = prev_by_speaker[sk]
            delta = abs(intensity - p_int)
            if delta > max_step + 1e-9:
                errors.append(
                    f"line {num} ({sk}): ramp delta {delta:.2f} from line {p_num} "
                    f"({p_axis} {p_int:.2f} -> {axis} {intensity:.2f}) exceeds max_step {max_step:.2f}"
                )
            if (
                p_axis is not None
                and axis is not None
                and p_axis != axis
                and frozenset({p_axis, axis}) not in COMPATIBLE_PAIRS
                and min(p_int, intensity) > bridge_max + 1e-9
                and p_pause_ms < 850
            ):
                errors.append(
                    f"line {num} ({sk}): axis switch {p_axis} ({p_int:.2f}) -> {axis} ({intensity:.2f}) "
                    f"from line {p_num} lacks neutral/low bridge (min <= {bridge_max:.2f}) or pause >= 850ms"
                )
        prev_by_speaker[sk] = (int(num), axis, intensity, pause_ms)

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate contextual per-line emotions in segmented.yaml.")
    parser.add_argument("segmented", help="Path to segmented.yaml")
    parser.add_argument("--max-step", type=float, default=0.25)
    parser.add_argument("--max-intensity", type=float, default=0.60)
    args = parser.parse_args(argv)

    path = Path(args.segmented)
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    errors = lint_emotions(doc, max_step=args.max_step, max_intensity=args.max_intensity)
    for err in errors:
        print(err)
    print(f"{len(errors)} emotion violation(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
