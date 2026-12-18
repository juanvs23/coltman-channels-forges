"""Merge the five act scripts into ONE chapter structure — bathory-chapter-video S2.

Reads the approved prologue (tests/e2e/prueba-prologo/segmented.yaml) and the
four S1 act files (segmented-acto{1,2,3}.yaml, segmented-epilogo.yaml) and
writes, next to this script:

  segmented-capitulo.yaml  the master chapter — source of truth for narration
  lines-capitulo.yaml      the plain review index (numbered texts + claims)

Merge rules (structure only — no prose is rewritten):

  * lines are concatenated IN ORDER: prologue -> act 1 -> act 2 -> act 3 ->
    epilogue; every line keeps its act file's scene, text, voice, speaker,
    emotion, music{type,mood}, visual{shot,banner?,ticker?}, claims, gap, cta;
  * the last line of each act (prologue, act 1, act 2, act 3) carries a longer
    boundary pause (2000 ms) at the act transition, marked by a comment at each
    boundary; ordinary line pauses (600-1200 ms) are untouched. The epilogue's
    last line is the chapter end, not a transition, and keeps its pause;
  * source_index merges first-occurrence-wins (prologue first): where a key
    differs across acts the first text is kept (the only two divergent keys,
    c-muerte and c-redada, keep their more-complete superset text);
  * the emitter reproduces the source files' YAML style byte-for-byte: the
    script re-emits every input and refuses to write if any differs.

Usage: python3 merge_chapter.py   (writes the two files; prints the merge log)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
# Repo root by marker walk-up, not by depth: a parents[N] index breaks
# silently when the episode folder moves (this one already moved, to
# channels/pasado-oscuro/bathory-2026-12-18).
ROOT = next(p for p in (HERE, *HERE.parents) if (p / "AGENTS.md").is_file())

SOURCES = [
    ("prologue", ROOT / "tests" / "e2e" / "prueba-prologo" / "segmented.yaml"),
    ("act 1 (context)", HERE / "segmented-acto1.yaml"),
    ("act 2 (runway)", HERE / "segmented-acto2.yaml"),
    ("act 3 (conflict/payoff)", HERE / "segmented-acto3.yaml"),
    ("epilogue (consequences)", HERE / "segmented-epilogo.yaml"),
]
EPISODE = "pasado-oscuro/production-bathory"
CHANNEL = "pasado-oscuro"
BOUNDARY_PAUSE_MS = 2000
ARTICULATION_WPM = 152  # channels/pasado-oscuro narrator.articulation_wpm

HEADER = """\
# =============================================================================
# Master chapter — BATHORY PRODUCTION: the five acts merged into ONE chapter.
# Structural merge only — no prose rewritten here. Each act's prose is the
# production v3 register (direct-staccato, breath-marked), written fresh in
# channels/pasado-oscuro/bathory-2026-12-18/ over the SAVED research (claims + source_index locators,
# scene functions, emotion arcs, declared gaps) — operator rule 2026-12-17:
# the test-pass prose is not reused; only its brief/claims/locators/structure.
#
# Order: prologue -> act 1 (context) -> act 2 (runway) -> act 3
# (conflict/payoff) -> epilogue (consequences).
# Sources (line-for-line unchanged, except the four boundary pauses):
#   tests/e2e/prueba-prologo/segmented.yaml       (approved v3 pure-myth prologue)
#   channels/pasado-oscuro/bathory-2026-12-18/segmented-acto1.yaml       (v3 production)
#   channels/pasado-oscuro/bathory-2026-12-18/segmented-acto2.yaml       (v3 production)
#   channels/pasado-oscuro/bathory-2026-12-18/segmented-acto3.yaml       (v3 production)
#   channels/pasado-oscuro/bathory-2026-12-18/segmented-epilogo.yaml     (v3 production)
# Every line keeps its act file's scene function, emotion, music{type,mood},
# visual{shot,banner?,ticker?}, claims and source_index locator. The only
# change: the four act transitions carry a longer boundary pause (2000 ms,
# marked at each boundary below); ordinary line pauses are untouched.
# Regenerate with: python3 channels/pasado-oscuro/bathory-2026-12-18/merge_chapter.py
# Source of truth for narration; lines-capitulo.yaml is the review index.
# ============================================================================="""


def q(value) -> str:
    """A single-quoted YAML scalar, the style every source file uses."""
    return "'" + str(value).replace("'", "''") + "'"


def num(value) -> str:
    return repr(float(value))


def plain(value) -> str:
    """A plain scalar; refuses anything that would need quoting (closed vocab)."""
    text = str(value)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]*", text):
        raise ValueError(f"value {text!r} is not plain-safe")
    return text


def emit_line(line: dict) -> list[str]:
    out = [
        f"- scene: {plain(line['scene'])}",
        f"  text: {q(line['text'])}",
        f"  voice: {plain(line['voice'])}",
    ]
    speaker = line.get("speaker")
    out.append(f"  speaker: {'null' if speaker is None else q(speaker)}")
    out.append(f"  pause_after_ms: {int(line['pause_after_ms'])}")
    emotion = line.get("emotion")
    if emotion is None:
        out.append("  emotion: null")
    else:
        out.append(f"  emotion: {{emotion: {plain(emotion['emotion'])}, "
                   f"intensity: {num(emotion['intensity'])}}}")
    music = line.get("music")
    if music is None:
        out.append("  music: null")
    else:
        out.append(f"  music: {{type: {plain(music['type'])}, mood: {q(music['mood'])}}}")
    visual = line.get("visual")
    if visual is None:
        out.append("  visual: null")
    else:
        out.append("  visual:")
        out.append(f"    shot: {q(visual['shot'])}")
        banner = visual.get("banner")
        if banner is not None:
            out.append(f"    banner: {{title: {q(banner['title'])}, date: {q(banner['date'])}, "
                       f"key_point: {q(banner['key_point'])}}}")
        ticker = visual.get("ticker")
        if ticker:
            out.append("    ticker:")
            out.extend(f"    - {{date: {q(item['date'])}, text: {q(item['text'])}}}"
                       for item in ticker)
    claims = line.get("claims") or []
    if claims:
        out.append("  claims: [" + ", ".join(plain(c) for c in claims) + "]")
    else:
        out.append("  claims: []")
    gap = line.get("gap")
    out.append(f"  gap: {'null' if gap is None else plain(gap)}")
    cta = line.get("cta")
    out.append(f"  cta: {'null' if cta is None else q(cta)}")
    return out


def emit_body(episode: str, lines: list[dict], source_index: dict,
              header: list[str], boundaries: dict[int, str]) -> str:
    out = list(header)
    out.append(f"episode: {plain(episode)}")
    out.append("lines:")
    for index, line in enumerate(lines):
        if index in boundaries:
            out.append(boundaries[index])
        out.extend(emit_line(line))
    out.append("source_index:")
    for key, value in source_index.items():
        out.append(f"  {plain(key)}: {q(value)}")
    return "\n".join(out) + "\n"


def roundtrip_check(label: str, path: Path, data: dict) -> None:
    """Re-emit one source file and require the body to be byte-identical."""
    body = emit_body(data["episode"], data["lines"],
                     data.get("source_index") or {}, [], {})
    text = path.read_text(encoding="utf-8")
    kept: list[str] = []
    started = False
    for line in text.splitlines():
        if not started and line.startswith("#"):
            continue
        started = True
        kept.append(line)
    if "\n".join(kept) + "\n" != body:
        raise SystemExit(f"REFUSED: emitter does not reproduce {label} ({path}) "
                         "byte-for-byte; fix the emitter before merging")


def maybe_quote(text: str) -> str:
    """Quote a review-index text only when a plain scalar would be ambiguous."""
    needs = (": " in text or text.endswith(":") or " #" in text
             or text != text.strip()
             or text[0] in "-?:,[]{}#&*!|>'\"%@`"
             or re.fullmatch(r"[-+]?[\d.:_]|true|false|null|yes|no|on|off|~",
                             text, re.IGNORECASE) is not None)
    return q(text) if needs else text


def emit_lines_file(lines: list[dict]) -> str:
    note = ("Plain line index of the merged chapter segmented file for review "
            "(same texts, same order). Source of truth for narration is "
            "segmented-capitulo.yaml.")
    out = [f"episode: {EPISODE}", f"channel: {CHANNEL}", f"note: {note}", "lines:"]
    for number, line in enumerate(lines, 1):
        out.append(f"- n: {number}")
        out.append(f"  scene: {plain(line['scene'])}")
        out.append(f"  text: {maybe_quote(line['text'])}")
        claims = line.get("claims") or []
        if claims:
            out.append("  claims:")
            out.extend(f"  - {plain(c)}" for c in claims)
        else:
            out.append("  claims: []")
    return "\n".join(out) + "\n"


def main() -> int:
    acts = []
    for label, path in SOURCES:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("lines"), list):
            raise SystemExit(f"REFUSED: {path} has no `lines`")
        roundtrip_check(label, path, data)
        acts.append((label, data))

    merged: list[dict] = []
    boundaries: dict[int, str] = {}
    for position, (label, data) in enumerate(acts):
        if position > 0:
            start = len(merged)  # 0-based index of the new act's first line
            boundaries[start] = (
                f"# ==== ACT BOUNDARY {position}/4 — {acts[position - 1][0]} -> "
                f"{label}: boundary pause {BOUNDARY_PAUSE_MS} ms on line {start} "
                f"(the line above); {label} starts at line {start + 1} ====")
        merged.extend(data["lines"])

    # The boundary pause rides the LAST line of each act but the epilogue.
    for position in range(len(acts) - 1):
        end = sum(len(data["lines"]) for _, data in acts[:position + 1]) - 1
        merged[end]["pause_after_ms"] = BOUNDARY_PAUSE_MS

    merged_index: dict = {}
    conflicts: list[str] = []
    for label, data in acts:
        for key, value in (data.get("source_index") or {}).items():
            if key not in merged_index:
                merged_index[key] = value
            elif merged_index[key] != value:
                holders = [l for l, d in acts if key in (d.get("source_index") or {})]
                conflicts.append(f"{key} kept from {holders[0]}; "
                                 f"also defined in {', '.join(holders[1:])}")

    segmented = emit_body(EPISODE, merged, merged_index, HEADER.splitlines(), boundaries)
    lines_file = emit_lines_file(merged)

    # Self-verification: reload what we wrote and compare against the acts.
    check = yaml.safe_load(segmented)
    assert [l["text"] for l in check["lines"]] == [l["text"] for l in merged]
    assert len(check["lines"]) == len(merged)
    for wrote, original in zip(check["lines"], merged):
        for key in ("scene", "text", "voice", "speaker", "emotion", "music",
                    "visual", "claims", "gap", "cta"):
            assert wrote.get(key) == original.get(key), (key, wrote, original)
    assert set(check["source_index"]) == set(merged_index)

    check_index = yaml.safe_load(lines_file)
    assert len(check_index["lines"]) == len(merged)
    for wrote, original in zip(check_index["lines"], merged):
        assert wrote["text"] == original["text"]
        assert wrote["scene"] == original["scene"]
        assert (wrote.get("claims") or []) == (original.get("claims") or [])

    (HERE / "segmented-capitulo.yaml").write_text(segmented, encoding="utf-8")
    (HERE / "lines-capitulo.yaml").write_text(lines_file, encoding="utf-8")

    # Merge log.
    words = sum(len(str(l["text"]).split()) for l in merged)
    pauses = sum(int(l["pause_after_ms"]) for l in merged)
    estimate = words / ARTICULATION_WPM * 60 + pauses / 1000
    print(f"merged {len(acts)} acts -> {len(merged)} lines")
    for position, (label, data) in enumerate(acts):
        print(f"  {label}: {len(data['lines'])} lines")
    print(f"words={words} pauses={pauses / 1000:.1f}s "
          f"estimate={estimate:.1f}s={estimate / 60:.2f}min")
    for position in range(len(acts) - 1):
        end = sum(len(data['lines']) for _, data in acts[:position + 1]) - 1
        print(f"  boundary {position + 1}/4: line {end + 1} pause -> {BOUNDARY_PAUSE_MS} ms")
    print(f"source_index: {len(merged_index)} keys, first-occurrence-wins")
    for conflict in conflicts:
        print(f"  conflict kept first: {conflict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())