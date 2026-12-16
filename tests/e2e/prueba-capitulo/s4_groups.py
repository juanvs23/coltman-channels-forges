#!/usr/bin/env python3
"""S4 step 1 — detect the chapter's music groups and their exact narration spans.

A group = consecutive chapter lines sharing the same writer music.type (the
cue-per-moment rule, docs/locutor-norms.md §11: "consecutive lines sharing a
writer music.type"). Moods ride into each group's caption as colour; they
never split a group (every line in this chapter carries a unique mood phrase,
so a (type,mood) key would explode 226 lines into ~220 one-line groups).

Spans are computed, never guessed:
  - lines 1-23 (the approved prologue region): fragment durations + authored
    pauses from ../prueba-prologo/evidence/fragments/manifest.json (the
    approved join placed no trailing pause after line 23), the region end is
    anchored to the measured prologo-limpio.wav duration, then the chapter's
    authored 2000 ms prologue->act 1 boundary gap.
  - lines 24-226: evidence/s3/manifest-capitulo-nuevos.json (duration_s +
    pause_after_ms; the three internal 2000 ms act-boundary pauses are inside
    those spans), anchored at prologue_end + 2.000 s.

Groups are contiguous by construction: every group except the last ends where
the next group's first line starts (so the prologue->act 1 gap rides with the
group that owns line 23), and the last group ends at the measured narration
end. Output: evidence/s4/groups.json + a printed table.
"""

import json
import subprocess
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
S4 = EV / "s4"
PROLOGUE_MANIFEST = (HERE.parent / "prueba-prologo" / "evidence" / "fragments" / "manifest.json")
CHAPTER_MANIFEST = EV / "s3" / "manifest-capitulo-nuevos.json"
NARRATION = EV / "narration-capitulo.wav"
PROLOGUE_WAV = HERE.parent / "prueba-prologo" / "evidence" / "prologo-limpio.wav"
SEGMENTED = HERE / "segmented-capitulo.yaml"
BOUNDARY_GAP_S = 2.0  # the authored prologue -> act 1 gap (silence-2000ms.wav)


def wav_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffprobe failed on {path}: {r.stderr}")
    return float(r.stdout.strip())


def main() -> int:
    lines = yaml.safe_load(SEGMENTED.read_text(encoding="utf-8"))["lines"]
    prologue_frags = json.loads(PROLOGUE_MANIFEST.read_text(encoding="utf-8"))["fragments"]
    chapter_frags = json.loads(CHAPTER_MANIFEST.read_text(encoding="utf-8"))["fragments"]
    assert len(lines) == 226, len(lines)
    assert len(prologue_frags) == 23, len(prologue_frags)
    assert len(chapter_frags) == 203, len(chapter_frags)
    # Cross-check the fresh manifest against the source of truth (text + pause).
    for frag, line in zip(chapter_frags, lines[23:]):
        assert frag["text"] == line["text"], frag["chapter_line"]
        assert frag["pause_after_ms"] == line["pause_after_ms"], frag["chapter_line"]
        assert frag["chapter_line"] == 24 + frag["index"], frag

    prologue_end = wav_duration(PROLOGUE_WAV)  # 177.694292 s, the region anchor
    total_narration = wav_duration(NARRATION)

    # Per-line spans on the chapter narration timeline.
    spans: list[tuple[float, float, str, str]] = []  # (start, end, type, mood)
    t = 0.0
    for frag, line in zip(prologue_frags, lines[:23]):
        spans.append((t, t + frag["duration_s"] + frag["pause_after_ms"] / 1000.0,
                      line["music"]["type"], line["music"].get("mood")))
        t += frag["duration_s"] + frag["pause_after_ms"] / 1000.0
    # Line 23's audio ends dry at the prologue region end; re-anchor (the
    # manifest rounds durations to ms).
    spans[22] = (spans[22][0], prologue_end, spans[22][2], spans[22][3])
    t = prologue_end + BOUNDARY_GAP_S
    for frag, line in zip(chapter_frags, lines[23:]):
        spans.append((t, t + frag["duration_s"] + frag["pause_after_ms"] / 1000.0,
                      line["music"]["type"], line["music"].get("mood")))
        t += frag["duration_s"] + frag["pause_after_ms"] / 1000.0
    # The join placed no pause after the last fragment: re-anchor the final
    # span end to the measured narration duration.
    spans[-1] = (spans[-1][0], total_narration, spans[-1][2], spans[-1][3])

    # Groups: consecutive lines of the same type.
    groups: list[dict] = []
    for i, (start, end, ctype, mood) in enumerate(spans):
        if groups and groups[-1]["type"] == ctype:
            groups[-1]["end"] = end
            groups[-1]["last_line"] = i + 1
            groups[-1]["moods"].append(mood)
        else:
            groups.append({"id": len(groups), "start": start, "end": end,
                           "first_line": i + 1, "last_line": i + 1,
                           "type": ctype, "moods": [mood]})
    # Contiguity: every group except the last ends where the next starts (this
    # carries the prologue->act 1 gap inside the group owning line 23).
    for g, nxt in zip(groups, groups[1:]):
        g["end"] = nxt["start"]
    assert abs(spans[-1][1] - total_narration) < 1e-6
    for a, b in zip(groups, groups[1:]):
        assert abs(a["end"] - b["start"]) < 1e-9, (a, b)

    out = {"total_narration_s": total_narration,
           "prologue_region_end_s": prologue_end,
           "boundary_gap_s": BOUNDARY_GAP_S,
           "group_count": len(groups),
           "groups": groups}
    S4.mkdir(parents=True, exist_ok=True)
    (S4 / "groups.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")

    print(f"narration {total_narration:.6f}s · {len(groups)} groups")
    print(f"{'id':>3} {'lines':>9} {'start':>9} {'end':>9} {'span':>7}  type")
    for g in groups:
        print(f"{g['id']:>3} {g['first_line']:>4}-{g['last_line']:<4} "
              f"{g['start']:>9.3f} {g['end']:>9.3f} {g['end'] - g['start']:>7.1f}  {g['type']}")
    print("type counts:", dict(Counter(g["type"] for g in groups)))
    print("span max:", round(max(g["end"] - g["start"] for g in groups), 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())