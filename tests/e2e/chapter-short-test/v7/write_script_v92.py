#!/usr/bin/env python3
"""Restore content + airy spacing for the v9.2 cut (short-v9-style amendment).

Operator amendment on v9 (2026-12-15/16): "the 10-min cut feels cramped;
give segments more air" — restore ~15–20 of the 22 lines cut in v9 and raise
inter-line pauses, target delivered 13–15 min at the recalibrated
articulation 152 (segmenter-formula estimate ~12.5–14 min).

Method: start from segmented-v9.yaml's source (segmented-v7.yaml) and keep
every line EXCEPT five that stay cut {12, 25, 36, 61, 73} — the most redundant
restatements (castle-door fear formula, rumor mechanism, meta bridge,
vanity-motif gloss, documented-residue restatement). 17 of the 22 v9 cuts are
restored at their original positions/intents (text, emotion ramp, music,
visual, claims verbatim from v7; `orig_line` records the v7 index). Ramp
validation refuses to write if any adjacent seam exceeds the profile
max_step 0.25 (restored seams return to v7-valid adjacencies; the five
remaining cuts were already seam-valid in v9).

PAUSE BAND (operator-directed, TEST-SCOPED exception for this short's feel —
the global segmenter craft band and profile policy are NOT changed here):
ordinary lines 1400 ms, beat lines (v7 pause >= 1000 ms) 1600 ms,
shot-group boundary lines (last line of a shot group, incl. the final line)
2000 ms. All inside the amended 1200–1800 / 1800–2200 bands.

Estimate (segmenter formula, articulation 152): 1788 words / 152 x 60
= 705.8 s speech + 114.2 s pauses = 820.0 s = 13.67 min.
Expected delivered ≈ estimate (v9 precedent: 599.9 s estimate → 599.3 s
delivered; join drops only the trailing pause from the audio, the
composition total still spans it).

Also writes the restored-only segmented subset (evidence/prologo-v92/
segmented-restored.yaml) used to render ONLY the restored lines' fragments
(kept lines reuse the v9 fragments read-only).
"""
import copy
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "segmented-v7.yaml"
OUT_SEG = HERE.parent / "segmented-v92.yaml"
OUT_LINES = HERE.parent / "lines-v92.yaml"
EV = HERE.parent / "evidence" / "prologo-v92"
RESTORED_SEG = EV / "segmented-restored.yaml"

REMAIN_CUT = {12, 25, 36, 61, 73}  # of the 22 lines v9 cut; the other 17 are restored
PAUSE_ORDINARY_MS = 1400
PAUSE_BEAT_MS = 1600
PAUSE_BOUNDARY_MS = 2000
ARTICULATION_WPM = 152


def intensity(line):
    emo = line.get("emotion")
    return (emo["emotion"], float(emo["intensity"])) if emo else (None, 0.0)


def main() -> int:
    data = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    lines = data["lines"]
    assert len(lines) == 80

    kept = []
    for idx, line in enumerate(lines, 1):
        if idx in REMAIN_CUT:
            continue
        new = copy.deepcopy(line)
        new["orig_line"] = idx
        kept.append(new)

    # Airy spacing (test-scoped pause band; see docstring).
    for pos, line in enumerate(kept):
        next_shot = kept[pos + 1]["visual"]["shot"] if pos + 1 < len(kept) else None
        if next_shot is None or next_shot != line["visual"]["shot"]:
            line["pause_after_ms"] = PAUSE_BOUNDARY_MS
        elif lines[line["orig_line"] - 1]["pause_after_ms"] >= 1000:
            line["pause_after_ms"] = PAUSE_BEAT_MS
        else:
            line["pause_after_ms"] = PAUSE_ORDINARY_MS

    # Ramp validation over all kept seams (refuse to write on a >0.25 jump).
    worst = (0.0, None)
    for a, b in zip(kept, kept[1:]):
        _, ia = intensity(a)
        _, ib = intensity(b)
        delta = abs(ib - ia)
        if delta > worst[0]:
            worst = (delta, (a["orig_line"], b["orig_line"]))
        if delta > 0.25:
            raise SystemExit(f"ramp break at seam orig {a['orig_line']}->{b['orig_line']}: delta {delta:.2f} > 0.25")
    for a, b in zip(kept, kept[1:]):
        ea, ia = intensity(a)
        eb, ib = intensity(b)
        if ea and eb and ea != eb and min(ia, ib) > 0.15:
            raise SystemExit(f"axis switch without bridge at orig {a['orig_line']}->{b['orig_line']}")

    words = sum(len(line["text"].split()) for line in kept)
    pauses_s = sum(line["pause_after_ms"] for line in kept) / 1000.0
    speech_s = words / ARTICULATION_WPM * 60
    total_s = speech_s + pauses_s

    v9_cut = {11, 12, 13, 16, 21, 25, 26, 31, 32, 36, 37, 41, 46, 47, 57, 59, 61, 65, 71, 72, 73, 79}
    restored = [l for l in kept if l["orig_line"] in v9_cut]

    out = {
        "episode": "pasado-oscuro/bathory-sell-first-v92",
        "note": (
            "v9.2 amendment (operator: the 10-min v9 cut feels cramped — restore "
            "content and give segments air). 17 of the 22 lines cut in v9 restored "
            "at original positions/intents from segmented-v7.yaml; only orig "
            f"{sorted(REMAIN_CUT)} stay cut. Texts/intents/claims verbatim (orig_line "
            "recorded); pauses raised test-scoped: ordinary 1400 ms, beat lines "
            "1600 ms, shot-group boundaries 2000 ms (global craft band/profile "
            "policy unchanged). Estimate at articulation 152: "
            f"{words} words / 152 x 60 = {speech_s:.1f} s speech + {pauses_s:.1f} s "
            f"pauses = {total_s:.1f} s = {total_s / 60:.2f} min; expected delivered "
            "≈ estimate (v9 precedent). Audio: v9 fragments reused for kept lines, "
            "restored lines re-rendered (IndexTTS), joined with the new pauses."
        ),
        "source_index": data["source_index"],
        "lines": kept,
    }
    OUT_SEG.write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=4096), encoding="utf-8")
    OUT_LINES.write_text("".join(line["text"] + "\n" for line in kept), encoding="utf-8")

    EV.mkdir(parents=True, exist_ok=True)
    RESTORED_SEG.write_text(yaml.safe_dump({
        "episode": "pasado-oscuro/bathory-sell-first-v92-restored-only",
        "note": "restored-lines subset of segmented-v92 (orig lines cut in v9, restored in v9.2); rendered alone so kept lines reuse v9 fragments",
        "source_index": data["source_index"],
        "lines": restored,
    }, allow_unicode=True, sort_keys=False, width=4096), encoding="utf-8")

    print(f"kept={len(kept)} lines (restored {len(restored)}: {[l['orig_line'] for l in restored]})")
    print(f"words={words} pauses={pauses_s:.1f}s mean_pause={pauses_s * 1000 / len(kept):.0f}ms speech={speech_s:.1f}s total={total_s:.1f}s = {total_s / 60:.2f} min at {ARTICULATION_WPM} wpm")
    print(f"max adjacent ramp delta={worst[0]:.2f} at orig {worst[1]} (profile max_step 0.25)")
    # Anchor indices for the v9.2 builder cards (orig -> v9.2 line number).
    pos = {l["orig_line"]: i + 1 for i, l in enumerate(kept)}
    print("date anchors orig->v92:", {o: pos[o] for o in (1, 38, 40, 45, 53, 60, 74)})
    print("question anchors orig->v92:", {o: pos[o] for o in (3, 35, 62, 77)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
