"""prose-lint — brief-vs-text invariant checker (first slice).

Usage:
    python3 tools/prose-lint.py <text-or-yaml> <brief.md>

Checks a produced text against the brief's exact material:
- name/figure corruption (near-miss token in text vs brief token)
- status shifts from unknown/not-recorded to asserted fact ("no consta" -> "no hubo")

Exit codes: 0 clean · 1 findings · 2 unreadable
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import yaml

WORD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+")
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)?\b")


def _fold(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(ch) != "Mn")


def _lev(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a or not b:
        return len(a) or len(b)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _read_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        data = yaml.safe_load(raw)
        if isinstance(data, dict) and isinstance(data.get("lines"), list):
            return "\n".join(str(line.get("text", "")) for line in data["lines"])
        if isinstance(data, dict) and isinstance(data.get("scenes"), list):
            return "\n".join(str(s.get("narration", "")) for s in data["scenes"])
        if isinstance(data, list):
            return "\n".join(str(x) for x in data)
    return raw


def _brief_tokens(brief: str) -> set[str]:
    return {_fold(m.group()) for m in WORD.finditer(brief)}


def _brief_numbers(brief: str) -> set[str]:
    return {m.group() for m in NUMBER.finditer(brief)}


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def lint_text(text: str, brief: str) -> list[str]:
    findings: list[str] = []
    brief_tokens = _brief_tokens(brief)
    brief_numbers = _brief_numbers(brief)

    # 1) near-miss token corruption (same-length, 1-edit, same prefix) — conservative
    seen = set()
    for m in WORD.finditer(text):
        tok = m.group()
        ft = _fold(tok)
        if ft in brief_tokens or len(ft) < 5 or ft in seen:
            continue
        seen.add(ft)
        for bt in brief_tokens:
            if len(bt) != len(ft) or len(bt) < 5:
                continue
            if ft[:3] != bt[:3]:
                continue
            d = _lev(ft, bt)
            if d == 1:
                findings.append(f"name/figure: {tok!r} is not in brief but is close to brief token {bt!r} (edit distance {d})")
                break

    # 2) status shift: brief marks unknown/not-recorded, text asserts absence/fact
    brief_fold = _fold(brief)
    text_sentences = _sentences(text)
    if "no consta" in brief_fold:
        for sent in text_sentences:
            sf = _fold(sent)
            if "no hubo" in sf and "queja" in sf:
                findings.append(f"status: {sent!r} asserts absence as fact but brief states unknown ('no consta una sola queja')")
            elif "no existio" in sf and "queja" in sf:
                findings.append(f"status: {sent!r} asserts absence as fact but brief states unknown ('no consta...')")

    # dedupe while preserving order
    out = []
    for f in findings:
        if f not in out:
            out.append(f)
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        text = _read_text(Path(argv[0]))
        brief = Path(argv[1]).read_text(encoding="utf-8")
        findings = lint_text(text, brief)
    except Exception as e:
        print(f"UNREADABLE: {e}", file=sys.stderr)
        return 2
    for f in findings:
        print(f)
    print(f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
