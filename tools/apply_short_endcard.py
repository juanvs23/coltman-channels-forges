#!/usr/bin/env python3
"""Overlay a channel's 9:16 'VE A YOUTUBE' end-card PNG onto the last 5.5 s of a Short.

Usage:
  python3 tools/apply_short_endcard.py <channel_id> <input_short.mp4> <output_short.mp4> [--seconds 5.5]
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _probe_duration(mp4: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(mp4),
    ], text=True).strip()
    return float(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Apply channel 9:16 end-card overlay to the final N seconds.")
    ap.add_argument("channel_id")
    ap.add_argument("input_mp4")
    ap.add_argument("output_mp4")
    ap.add_argument("--seconds", type=float, default=5.5)
    args = ap.parse_args()

    inp = Path(args.input_mp4).resolve()
    out = Path(args.output_mp4).resolve()
    card = ROOT / "channels" / args.channel_id / "templates" / "components" / "short-endcard-1080x1920.png"
    if not inp.exists():
        raise SystemExit(f"FAIL: missing input video {inp}")
    if not card.exists():
        raise SystemExit(f"FAIL: missing end-card {card} (run tools/build_short_endcard.py --all)")

    dur = _probe_duration(inp)
    start_t = max(0.0, dur - args.seconds)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(inp), "-i", str(card),
        "-filter_complex", f"[0:v][1:v]overlay=0:0:enable='gte(t,{start_t:.3f})'[v]",
        "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    print(f"OK apply_short_endcard [{args.channel_id}] ({start_t:.2f}s->{dur:.2f}s) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
