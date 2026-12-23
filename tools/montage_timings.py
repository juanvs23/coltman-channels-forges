"""Compute global montage timings from a voice-forge fragments manifest.

Usage:
    python3 tools/montage_timings.py <fragments-manifest.json> [--gap-ms N]

Reads the manifest produced by `voice-forge render --fragments --trim` and
returns the assembled timeline (each line's start/end in the joined audio).
The per-line `pause_after_ms` is the authored pause and is preserved as the gap
after that line; `--gap-ms` is only a fallback when a line has no pause_after_ms.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def _as_ms(value, default: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        return default
    return value


def build_timings(manifest: dict, fallback_gap_ms: int = 0) -> dict:
    fragments = manifest.get("fragments")
    if not isinstance(fragments, list) or not fragments:
        raise ValueError("manifest has no fragments")
    cursor_s = 0.0
    items = []
    for fragment in fragments:
        duration_s = float(fragment.get("duration_s") or 0.0)
        pause_after_ms = fragment.get("pause_after_ms")
        gap_ms = _as_ms(pause_after_ms, default=fallback_gap_ms)
        start_s = cursor_s
        end_s = start_s + duration_s
        items.append({
            "index": fragment.get("index"),
            "file": fragment.get("file"),
            "voice": fragment.get("voice"),
            "text": fragment.get("text"),
            "start_s": round(start_s, 6),
            "end_s": round(end_s, 6),
            "duration_s": round(duration_s, 6),
            "pause_after_ms": gap_ms,
        })
        cursor_s = end_s + (gap_ms / 1000.0)
    return {
        "title": manifest.get("title"),
        "count": len(items),
        "total_s": round(cursor_s, 6),
        "items": items,
    }


def main(argv: list[str]) -> int:
    args = []
    fallback_gap_ms = 0
    i = 0
    while i < len(argv):
        if argv[i] == "--gap-ms" and i + 1 < len(argv):
            fallback_gap_ms = int(argv[i + 1])
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        manifest = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        result = build_timings(manifest, fallback_gap_ms=fallback_gap_ms)
    except Exception as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
