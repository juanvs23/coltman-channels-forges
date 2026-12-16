#!/usr/bin/env python3
"""S3 (bathory-chapter-video) — merge the four act fragment manifests into ONE
chapter-order manifest for `voice-forge join`, and report per-act wpm.

The chapter narration reuses the approved prologue (lines 1-23,
`../prueba-prologo/evidence/prologo-limpio.wav`); only lines 24-226 (acts
1-3 + epilogue) are rendered fresh here, in four act batches. This script:

  1. copies the 203 fresh fragments into `evidence/s3/fragments/` renamed in
     chapter order (line-0000.wav == chapter line 24 ... line-0202.wav ==
     chapter line 226);
  2. writes `evidence/s3/manifest-capitulo-nuevos.json` with each fragment's
     `pause_after_ms` taken from `segmented-capitulo.yaml` lines 24-226 —
     including the three internal act-boundary pauses (chapter lines 74, 125,
     175 carry 2000 ms) — so a single `voice-forge join` places every authored
     pause in one mastered pass;
  3. prints per-act words-per-minute of the rendered (trimmed) speech.

The prologue->act 1 boundary (chapter line 23, pause 2000 ms) is NOT in this
manifest: the prologue wav ends dry and the 2000 ms gap is inserted at the
final assembly (see README § assembly). `join` never places a pause after the
last fragment, so chapter line 226's trailing 1200 ms is not materialised —
the same rule the approved prologue join followed ("no trailing pause after
line 23", prueba-prologo README).

Usage:
    python3 s3_combine_manifest.py            # from this directory
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence" / "s3"
OUT_DIR = EV / "fragments"
OUT_MANIFEST = EV / "manifest-capitulo-nuevos.json"

# act batch -> (first chapter line, last chapter line), 1-based inclusive
BATCHES = [("acto1", 24, 74), ("acto2", 75, 125), ("acto3", 126, 175), ("epilogo", 176, 226)]
CHAPTER_FIRST_NEW_LINE = 24  # chapter line index of fragments/line-0000.wav


def words(text: str) -> int:
    return len(text.split())


def main() -> int:
    chapter = yaml.safe_load((HERE / "segmented-capitulo.yaml").read_text(encoding="utf-8"))
    chapter_lines = chapter["lines"]
    assert len(chapter_lines) == 226, f"chapter has {len(chapter_lines)} lines, expected 226"

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    fragments = []
    per_act = {}
    chapter_index = CHAPTER_FIRST_NEW_LINE  # 1-based chapter line number
    for act, first, last in BATCHES:
        src_manifest_path = EV / f"fragments-{act}" / "manifest.json"
        src = json.loads(src_manifest_path.read_text(encoding="utf-8"))
        src_frags = src["fragments"]
        assert len(src_frags) == last - first + 1, f"{act}: manifest has {len(src_frags)} fragments"
        act_words = 0
        act_speech_s = 0.0
        for i, frag in enumerate(src_frags):
            chapter_line = first + i
            # cross-check the fragment text against the chapter source of truth
            chapter_text = chapter_lines[chapter_line - 1]["text"]
            if frag["text"].strip() != chapter_text.strip():
                print(f"REFUSED: {act} fragment {i} text differs from chapter line {chapter_line}:\n"
                      f"  manifest: {frag['text']!r}\n  chapter:  {chapter_text!r}", file=sys.stderr)
                return 1
            pause = chapter_lines[chapter_line - 1]["pause_after_ms"]
            if pause != frag["pause_after_ms"]:
                print(f"REFUSED: {act} fragment {i} pause {frag['pause_after_ms']} != chapter {pause}",
                      file=sys.stderr)
                return 1
            dst_name = f"line-{chapter_index - CHAPTER_FIRST_NEW_LINE:04d}.wav"
            shutil.copy2(EV / f"fragments-{act}" / frag["file"], OUT_DIR / dst_name)
            fragments.append({
                "index": len(fragments),
                "voice": frag["voice"],
                "text": frag["text"],
                # join resolves `file` against the manifest's parent directory
                "file": f"fragments/{dst_name}",
                "duration_s": frag["duration_s"],
                "pause_after_ms": pause,
                "trimmed_ms": frag.get("trimmed_ms"),
                "chapter_line": chapter_line,
                "act": act,
            })
            act_words += words(chapter_text)
            act_speech_s += float(frag["duration_s"])
            chapter_index += 1
        per_act[act] = {
            "chapter_lines": f"{first}-{last}",
            "lines": len(src_frags),
            "words": act_words,
            "speech_s": round(act_speech_s, 3),
            "wpm": round(act_words / act_speech_s * 60.0, 1) if act_speech_s else None,
        }

    # prologue (reused, approved) wpm from the prologue fragments manifest
    pro_manifest = json.loads((HERE.parent / "prueba-prologo" / "evidence" / "fragments" / "manifest.json")
                              .read_text(encoding="utf-8"))
    pro_speech_s = sum(float(f["duration_s"]) for f in pro_manifest["fragments"])
    pro_words = sum(words(f["text"]) for f in pro_manifest["fragments"])

    report = {
        "title": chapter["episode"],
        "note": ("203 fresh fragments (chapter lines 24-226) in chapter order; "
                 "pauses from segmented-capitulo.yaml incl. internal boundaries "
                 "(lines 74/125/175 = 2000 ms). Prologue lines 1-23 reused from "
                 "prologo-limpio.wav; its 2000 ms boundary gap is inserted at "
                 "assembly, not here. join places no pause after the last "
                 "fragment (chapter line 226 trailing 1200 ms not materialised)."),
        "fragments": fragments,
        "per_act_wpm": per_act,
        "prologue_reused": {
            "chapter_lines": "1-23",
            "lines": len(pro_manifest["fragments"]),
            "words": pro_words,
            "speech_s": round(pro_speech_s, 3),
            "wpm": round(pro_words / pro_speech_s * 60.0, 1) if pro_speech_s else None,
            "source": "../prueba-prologo/evidence/prologo-limpio.wav",
        },
    }
    OUT_MANIFEST.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"combined manifest: {OUT_MANIFEST} ({len(fragments)} fragments)")
    print(f"{'act':10} {'lines':>6} {'words':>7} {'speech s':>9} {'wpm':>6}")
    for act, stats in [("prologue (reused)", None)] + [(a, per_act[a]) for a, _, _ in BATCHES]:
        if stats is None:
            stats = report["prologue_reused"]
        print(f"{act:18} {stats['lines']:>6} {stats['words']:>7} {stats['speech_s']:>9.1f} {stats['wpm']:>6.1f}")
    total_words = report["prologue_reused"]["words"] + sum(s["words"] for s in per_act.values())
    total_speech = report["prologue_reused"]["speech_s"] + sum(s["speech_s"] for s in per_act.values())
    print(f"{'total':18} {226:>6} {total_words:>7} {total_speech:>9.1f} {total_words / total_speech * 60:>6.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())