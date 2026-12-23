"""Export SRT subtitles from a voice-forge fragments manifest.

Usage:
    python3 tools/fragments_to_srt.py <fragments-manifest.json> [--gap-ms N] [--out subtitles.srt]

Uses authoritative fragment timings (duration_s + pause_after_ms) via montage_timings.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.montage_timings import build_timings  # noqa: E402
import json


def _fmt_ts(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def to_srt(manifest: dict, fallback_gap_ms: int = 0) -> str:
    timings = build_timings(manifest, fallback_gap_ms=fallback_gap_ms)
    blocks = []
    for n, item in enumerate(timings["items"], 1):
        text = str(item.get("text") or "").strip()
        if not text:
            continue
        blocks.append(f"{n}\n{_fmt_ts(item['start_s'])} --> {_fmt_ts(item['end_s'])}\n{text}\n")
    return "\n".join(blocks).rstrip() + "\n"


def main(argv: list[str]) -> int:
    args = []
    fallback_gap_ms = 0
    out = None
    i = 0
    while i < len(argv):
        if argv[i] == "--gap-ms" and i + 1 < len(argv):
            fallback_gap_ms = int(argv[i + 1]); i += 2
        elif argv[i] == "--out" and i + 1 < len(argv):
            out = argv[i + 1]; i += 2
        else:
            args.append(argv[i]); i += 1
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        manifest = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        srt = to_srt(manifest, fallback_gap_ms=fallback_gap_ms)
    except Exception as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    if out:
        Path(out).write_text(srt, encoding="utf-8")
    else:
        sys.stdout.write(srt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
