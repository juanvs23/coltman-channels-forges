#!/usr/bin/env python3
"""Trim the v8 prologue script to a true ~10 min (short-v9-style T2).

Source: segmented-v7.yaml (verified as the v8 source: v8 reused the v7
script and narration read-only, per the short-test README v8 addendum).
Method: cut WHOLE lines only — kept lines keep text, intent (emotion
ramp values, music type+mood, visual shot/banner/ticker), pause and
claims verbatim; each kept line records `orig_line` (its 1-based index
in segmented-v7.yaml) so the cut map stays auditable. No new prose.

Cut set (22 lines, 511 words): redundant castle-fear restatements in
context (11-13), arrival/mechanism details (16, 21), rumor-mechanism
restatements (25-26), bath-reception restatements (31-32), meta bridge
lines (36-37), the hearsay-majority restatement (41), raid-mechanism
details (46-47, kept: the living-girl account 48 and torture-routine
50), the enclosed-untried restatement (57), bath-absence restatements
(59, 61), hypothesis restatements (65, 71 record-books, 72 bath-motif
repeat, 73 documented-residue restatement), and the closing-loop
restatement (79).

Arc preserved: hook legend (1-6) -> vampiresa peak (23-28) -> bath
legend peak (29-30, basin still) -> documents/numbers (38-44, 45-52)
-> register/numbers moment (66-70, c-650 + numbers infographic beat)
-> open-question close (75-78) + CTA (80).

Ramp validation: max adjacent |delta intensity| over kept lines is
0.25 (angry 0.25 at orig 34 -> null bridge at orig 35), <= the profile
max_step 0.25; every axis switch passes through the same null/low
bridge as in v7. NO intensity adjustments were needed at any cut seam
(verified by the script below before writing; it refuses to write if
any seam exceeds 0.25).

Estimate (segmenter formula, recalibrated articulation 152):
1394 speech words / 152 x 60 = 550.3 s + 49.6 s authored pauses
= 599.9 s = 10.00 min (target 9.5-10.5 met).
"""
import copy
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SRC = HERE.parent / "segmented-v7.yaml"
OUT_SEG = HERE.parent / "segmented-v9.yaml"
OUT_LINES = HERE.parent / "lines-v9.yaml"

CUT = {11, 12, 13, 16, 21, 25, 26, 31, 32, 36, 37, 41, 46, 47, 57, 59, 61, 65, 71, 72, 73, 79}
ARTICULATION_WPM = 152


def intensity(line):
    emo = line.get("emotion")
    return (emo["emotion"], float(emo["intensity"])) if emo else (None, 0.0)


def main() -> int:
    data = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    lines = data["lines"]
    assert len(lines) == 80, len(lines)

    kept = []
    for idx, line in enumerate(lines, 1):
        if idx in CUT:
            continue
        new = copy.deepcopy(line)
        new["orig_line"] = idx
        kept.append(new)

    # Ramp validation over kept seams (refuse to write on a >0.25 jump).
    worst = (0.0, None)
    for a, b in zip(kept, kept[1:]):
        _, ia = intensity(a)
        _, ib = intensity(b)
        delta = abs(ib - ia)
        if delta > worst[0]:
            worst = (delta, (a["orig_line"], b["orig_line"]))
        if delta > 0.25:
            raise SystemExit(f"ramp break at cut seam orig {a['orig_line']}->{b['orig_line']}: delta {delta:.2f} > 0.25")
    # Axis switches must pass a null/low bridge (<=0.15 on one side), as in v7.
    for a, b in zip(kept, kept[1:]):
        ea, ia = intensity(a)
        eb, ib = intensity(b)
        if ea and eb and ea != eb and min(ia, ib) > 0.15:
            raise SystemExit(f"axis switch without bridge at orig {a['orig_line']}->{b['orig_line']}")

    words = sum(len(line["text"].split()) for line in kept)
    pauses_s = sum(line["pause_after_ms"] for line in kept) / 1000.0
    speech_s = words / ARTICULATION_WPM * 60
    total_s = speech_s + pauses_s

    out = {
        "episode": "pasado-oscuro/bathory-sell-first-v9",
        "note": (
            "true-10-min trim of segmented-v7.yaml (the v8 source; v8 reused v7 "
            "script+narration read-only). 22 whole lines cut (511 words), kept lines "
            "verbatim (text/intent/pause/claims) with orig_line recording the v7 "
            "index; no intensity adjustments needed (max seam delta 0.25 at the "
            "null bridge orig 34->35). Estimate at recalibrated articulation 152: "
            f"{words} words / 152 x 60 = {speech_s:.1f} s speech + {pauses_s:.1f} s "
            f"authored pauses = {total_s:.1f} s = {total_s / 60:.2f} min. Arc kept: "
            "hook legend -> vampiresa peak -> bath legend -> documents/numbers -> "
            "register moment (c-650) -> open-question close."
        ),
        "source_index": data["source_index"],
        "lines": kept,
    }
    OUT_SEG.write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=4096), encoding="utf-8")
    OUT_LINES.write_text("".join(line["text"] + "\n" for line in kept), encoding="utf-8")
    print(f"kept={len(kept)} lines (cut {len(CUT)}: {sorted(CUT)})")
    print(f"words={words} pauses={pauses_s:.1f}s speech={speech_s:.1f}s total={total_s:.1f}s = {total_s / 60:.2f} min at {ARTICULATION_WPM} wpm")
    print(f"max adjacent ramp delta={worst[0]:.2f} at orig {worst[1]} (profile max_step 0.25)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
