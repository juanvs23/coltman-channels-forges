"""Stage-check helper for the bathory-chapter-video S1 act scripts.

Not a unittest (scripts are evidence, not fixtures): a read-only analyst over a
segmented.yaml that prints, per file:

  1. size math on the segmenter formula — speech words / 152 × 60 plus the sum
     of `pause_after_ms` (the binding chapter-scale estimate, channels
     pasado-oscuro `narrator.articulation_wpm`);
  2. the emotion ramp check the segmenter craft defines (agents/segmenter
     SKILL.md § ramp validation): adjacent |Δ| ≤ max_step (0.25, null = 0),
     channel caps angry ≤ 0.4 / sad ≤ 0.3, and every axis-family switch
     (non-null axis to a different non-null axis) bridged with min side ≤ 0.15;
  3. the top repetition pairs the lint would judge, with the pair threshold
     max(4, ceil(sentences/12)), so the writer can see the margin before the
     lint does;
  4. a digits sweep over narration texts (dates live in banner/ticker only).

Usage: python3 stage_checks.py <segmented.yaml> [...]
Exit 0 when every file is ramp-valid and digit-free (repetition margin is
reported, not judged — tools/narration_lint.py owns that verdict).
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from narration_lint import _fold, _stem, sentences  # noqa: E402
from narration_lint import STOPWORDS, NUMERAL_WORDS, WORD_TOKEN  # noqa: E402

ARTICULATION_WPM = 152
MAX_STEP = 0.25
CAPS = {"angry": 0.4, "sad": 0.3}
BRIDGE_LOW = 0.15
DIGIT = re.compile(r"\d")


def effective(line: dict) -> tuple[str | None, float]:
    emotion = line.get("emotion")
    if not emotion:
        return None, 0.0
    return str(emotion.get("emotion")), float(emotion.get("intensity", 0.0))


def ramp_report(lines: list) -> tuple[float, list]:
    seq = [(i, effective(line)) for i, line in enumerate(lines, 1)
           if line.get("voice") == "narration"]
    violations: list = []
    max_delta = 0.0
    for (prev_n, (prev_axis, prev_v)), (n, (axis, v)) in zip(seq, seq[1:]):
        delta = abs(v - prev_v)
        max_delta = max(max_delta, delta)
        if delta > MAX_STEP + 1e-9:
            violations.append(
                f"lines {prev_n}->{n}: delta {delta:.2f} > {MAX_STEP} "
                f"({prev_axis} {prev_v} -> {axis} {v})")
        for a, value in ((prev_axis, prev_v), (axis, v)):
            cap = CAPS.get(a)
            if cap is not None and value > cap + 1e-9:
                violations.append(f"line {n}: {a} {value} over cap {cap}")
        if (prev_axis and axis and prev_axis != axis
                and min(prev_v, v) > BRIDGE_LOW + 1e-9):
            violations.append(
                f"lines {prev_n}->{n}: axis switch {prev_axis} {prev_v} -> "
                f"{axis} {v} not bridged (min side {min(prev_v, v):.2f} > {BRIDGE_LOW})")
    return max_delta, violations


def repetition_margin(lines: list) -> list:
    entries: list = []
    for number, line in enumerate(lines, 1):
        entries.extend((number, s) for s in sentences(str(line.get("text", ""))))
    tokenised = [(n, WORD_TOKEN.findall(s)) for n, s in entries]
    proper = {_stem(_fold(w)) for _, words in tokenised for w in words[1:]
              if w[:1].isupper() and w.isalpha()}
    pair_hits: dict = {}
    for index, (_, words) in enumerate(tokenised):
        stems = set()
        for word in words:
            if word.isdigit():
                continue
            folded = _fold(word)
            stem = _stem(folded)
            if folded in STOPWORDS or folded in NUMERAL_WORDS or stem in proper:
                continue
            stems.add(stem)
        stems = sorted(stems)
        for a in range(len(stems)):
            for b in range(a + 1, len(stems)):
                pair_hits.setdefault((stems[a], stems[b]), []).append(index)
    threshold = max(4, math.ceil(len(entries) / 12))
    ranked = sorted(pair_hits.items(), key=lambda kv: -len(kv[1]))
    out = [f"sentences={len(entries)} pair_threshold={threshold}"]
    for pair, hits in ranked[:10]:
        flag = "  <-- OVER" if len(hits) >= threshold else ""
        out.append(f"  {pair[0]}/{pair[1]}: {len(hits)} sentences{flag}")
    return out


def main(argv: list) -> int:
    ok = True
    for path in argv:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        lines = data.get("lines", [])
        words = sum(len(str(l.get("text", "")).split()) for l in lines)
        pauses_ms = sum(int(l.get("pause_after_ms") or 0) for l in lines)
        speech_s = words / ARTICULATION_WPM * 60
        estimate_s = speech_s + pauses_ms / 1000
        max_delta, violations = ramp_report(lines)
        digits = [i for i, l in enumerate(lines, 1) if DIGIT.search(str(l.get("text", "")))]
        print(f"== {path}")
        print(f"  lines={len(lines)} words={words}")
        print(f"  speech={words}/{ARTICULATION_WPM}*60={speech_s:.1f}s "
              f"pauses={pauses_ms/1000:.1f}s "
              f"estimate={estimate_s:.1f}s={estimate_s/60:.2f}min")
        print(f"  ramp: max_adjacent_delta={max_delta:.2f} violations={violations}")
        if digits:
            ok = False
            print(f"  DIGITS in narration texts at lines {digits}")
        for row in repetition_margin(lines):
            print(f"  rep {row}")
        if violations:
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))