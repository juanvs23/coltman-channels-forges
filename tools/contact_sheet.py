"""Contact-sheet sampler: sample timestamps from fragment timings for review.

Usage:
    python3 tools/contact_sheet.py <fragments-manifest.json> [--every 60] [--gap-ms N]

Outputs JSON with poster + per-fragment midpoint samples and optional fixed-interval samples.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.montage_timings import build_timings  # noqa: E402


def sample(manifest: dict, every_s: float | None = None, fallback_gap_ms: int = 0) -> dict:
    timings = build_timings(manifest, fallback_gap_ms=fallback_gap_ms)
    items = timings["items"]
    total = timings["total_s"]
    samples = []
    if items:
        mid = (items[0]["start_s"] + items[0]["end_s"]) / 2
        samples.append({"kind": "poster", "t_s": round(mid, 3), "index": items[0]["index"]})
    for item in items:
        t = (item["start_s"] + item["end_s"]) / 2
        samples.append({"kind": "fragment_mid", "t_s": round(t, 3), "index": item.get("index"), "text": (item.get("text") or "")[:80]})
    if every_s and every_s > 0:
        t = 0.0
        while t <= total:
            samples.append({"kind": "interval", "t_s": round(t, 3)})
            t += every_s
    # dedupe by (kind,t_s,index) while preserving order
    seen = set()
    out = []
    for s in samples:
        key = (s["kind"], s["t_s"], s.get("index"))
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
    return {"title": timings.get("title"), "total_s": total, "count": len(out), "samples": out}


def main(argv: list[str]) -> int:
    args = []
    every = None
    fallback_gap_ms = 0
    i = 0
    while i < len(argv):
        if argv[i] == "--every" and i + 1 < len(argv):
            every = float(argv[i + 1]); i += 2
        elif argv[i] == "--gap-ms" and i + 1 < len(argv):
            fallback_gap_ms = int(argv[i + 1]); i += 2
        else:
            args.append(argv[i]); i += 1
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        manifest = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        result = sample(manifest, every_s=every, fallback_gap_ms=fallback_gap_ms)
    except Exception as e:
        print(f"UNREADABLE: {e}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
