#!/usr/bin/env python3
"""Slice Paso Dyatlov v3 narration.wav into ~15-22s 48kHz mono MP3 beat clips."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
FRAG_MANIFEST = EP / "audio" / "fragments" / "manifest.json"
NARRATION = EP / "audio" / "narration.wav"
OUT_DIR = EP / "audio" / "beats"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(FRAG_MANIFEST.read_text(encoding="utf-8"))
    frags = data["fragments"]

    # Build exact timeline matching voice-forge join (speech + pause_after_ms).
    cursor = 0.0
    timed = []
    for f in frags:
        start = cursor
        dur = float(f["duration_s"])
        pause_s = float(f.get("pause_after_ms", 0)) / 1000.0
        end = start + dur
        timed.append({**f, "start_s": start, "end_s": end, "pause_s": pause_s})
        cursor = end + pause_s

    # Group consecutive fragments into ~15-22s beats (break on large pause >= 1.1s once >= 12s).
    beats = []
    buf = []
    for f in timed:
        buf.append(f)
        span = buf[-1]["end_s"] - buf[0]["start_s"]
        if span >= 20.0 or (span >= 12.0 and f["pause_s"] >= 1.1) or f["index"] == frags[-1]["index"]:
            b_start = buf[0]["start_s"]
            b_end = buf[-1]["end_s"]
            beats.append(
                {
                    "index": len(beats),
                    "start_s": round(b_start, 3),
                    "end_s": round(b_end, 3),
                    "duration_s": round(b_end - b_start, 3),
                    "gap_after_s": round(buf[-1]["pause_s"], 3),
                    "first_line": buf[0]["index"],
                    "last_line": buf[-1]["index"],
                    "text": " ".join(x["text"] for x in buf),
                    "file": f"beat-{len(beats):03d}.mp3",
                }
            )
            buf = []

    for b in beats:
        dst = OUT_DIR / b["file"]
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-ss",
            f"{b['start_s']:.3f}",
            "-i",
            str(NARRATION),
            "-t",
            f"{b['duration_s']:.3f}",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-codec:a",
            "libmp3lame",
            "-b:a",
            "128k",
            str(dst),
        ]
        subprocess.run(cmd, check=True)

    out_manifest = {
        "title": data.get("title", "paso-dyatlov-v3"),
        "source_duration_s": round(cursor, 3),
        "beats_count": len(beats),
        "sample_rate": 48000,
        "format": "mp3",
        "bitrate": "128k",
        "beats": beats,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(out_manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    durs = [b["duration_s"] for b in beats]
    print(f"OK: {len(beats)} beats, min={min(durs):.2f}s, max={max(durs):.2f}s, avg={sum(durs)/len(durs):.2f}s, timeline={cursor:.1f}s")


if __name__ == "__main__":
    main()
