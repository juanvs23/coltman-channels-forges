"""channels measure — the montage law's measurement, as a file.

Usage:
    python3 tools/measure.py <project-dir> <video>      # analyse an existing render
    python3 tools/measure.py <project-dir> --render     # gate, render, sample VRAM, analyse

`craft/montage.md` says every render records its numbers. This writes them:
`shots`, `mean_shot_s`, `longest_shot_s`, `caption_groups`, `hook_at_frame_0`,
`render_s`, `vram_peak`. A montage that is not measured cannot learn, and a
craft that cannot learn is an instinct.

Three rules the tool obeys, each learned from a wrong number:

1. **Only what the root mounts is part of the film.** A composition folder
   keeps superseded scenes from an earlier cut; measuring them describes a movie
   that does not exist. Follow `data-composition-src` from `index.html`.
2. **A host is a container, not a shot.** A 300 s span is the length of the
   piece, not a held frame. An element that mounts a sub-composition is excluded
   from the shot and caption counts.
3. **`vram_peak` is null when analysing an existing file.** A peak is a
   measurement of a run, not a property of a video. Refusing to backfill it is
   the point.

No model, no network. It reads the composition, `ffprobe`, and `nvidia-smi`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

# one timed element: <tag ...data-start="N" ...data-duration="M"...>
TIMED = re.compile(
    r'<(\w+)\b([^>]*\bdata-start="([\d.]+)"[^>]*\bdata-duration="([\d.]+)"[^>]*)>', re.S)
TRACK_KIND = re.compile(r'data-track-kind="([^"]+)"')
MOUNTS = re.compile(r'data-composition-src="([^"]+)"')


def _attrs(blob: str, pattern: re.Pattern) -> str | None:
    m = pattern.search(blob)
    return m.group(1) if m else None


def _timed(path: Path) -> list[dict]:
    out = []
    for m in TIMED.finditer(path.read_text(encoding="utf-8")):
        attrs = m.group(2)
        out.append({
            "file": path.name,
            "start": float(m.group(3)),
            "duration": float(m.group(4)),
            "track_kind": _attrs(attrs, TRACK_KIND),
            "mounts": _attrs(attrs, MOUNTS),
        })
    return out


def _mounted(project: Path) -> list[tuple[Path, str | None]]:
    """index.html plus every file it mounts, with the kind each host declares."""
    root = project / "index.html"
    if not root.is_file():
        return []
    text = root.read_text(encoding="utf-8")
    pairs: list[tuple[Path, str | None]] = [(root, None)]
    for m in re.finditer(r'<div\b([^>]*\bdata-composition-src="([^"]+)"[^>]*)>', text, re.S):
        kind = _attrs(m.group(1), TRACK_KIND)
        pairs.append((project / m.group(2), kind))
    return pairs


def plan(project: Path) -> dict:
    elements: list[dict] = []
    for path, host_kind in _mounted(project):
        if not path.is_file():
            continue
        for e in _timed(path):
            e["track_kind"] = e["track_kind"] or host_kind
            elements.append(e)

    # a host is a container: excluded from both counts
    shots = [e for e in elements
             if e["track_kind"] == "graphics" and not e["mounts"] and e["duration"] > 1.0]
    captions = [e for e in elements
                if e["track_kind"] == "captions" and not e["mounts"]]
    durations = [e["duration"] for e in shots]
    return {
        "mounted_files": [p.name for p, _ in _mounted(project) if p.is_file()],
        "elements": len(elements),
        "shots": len(shots),
        "shot_durations": sorted(round(d, 3) for d in durations),
        "mean_shot_s": round(sum(durations) / len(durations), 2) if durations else None,
        "longest_shot_s": max(durations) if durations else None,
        "caption_groups": len(captions),
        "hook_at_frame_0": any(e["start"] <= 0.3 and not e["mounts"] for e in elements),
    }


def probe(video: Path) -> dict:
    raw = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_name,width,height,r_frame_rate",
         "-of", "json", str(video)], capture_output=True, text=True).stdout
    data = json.loads(raw)
    s = (data.get("streams") or [{}])[0]
    return {"duration_s": round(float(data["format"]["duration"]), 3),
            "size_bytes": int(data["format"]["size"]), "codec": s.get("codec_name"),
            "width": s.get("width"), "height": s.get("height"), "fps": s.get("r_frame_rate")}


def _find_cli() -> str | None:
    import os
    env = os.environ.get("HYPERFRAMES_CLI")
    if env:
        return env
    for c in (Path.home() / ".config/opencode/skills/hyperframes/scripts/plugin-cli.mjs",
              Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs",
              Path.home() / ".agents/skills/hyperframes/scripts/plugin-cli.mjs"):
        if c.is_file():
            return str(c)
    return "hyperframes" if subprocess.run(["which", "hyperframes"],
                                           capture_output=True).returncode == 0 else None


class VramSampler(threading.Thread):
    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.samples: list[int] = []
        self._stop = threading.Event()

    def run(self) -> None:
        while not self._stop.is_set():
            out = subprocess.run(["nvidia-smi", "--query-gpu", "memory.used",
                                  "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True).stdout.strip()
            if out.isdigit():
                self.samples.append(int(out))
            time.sleep(1.0)

    def stop(self) -> None:
        self._stop.set()
        self.join(timeout=3)

    @property
    def peak(self) -> int | None:
        return max(self.samples) if self.samples else None


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    project = Path(argv[1]).resolve()
    measured: dict = {}
    if argv[2] == "--render":
        cli = _find_cli()
        if not cli:
            print("no HyperFrames CLI found; set HYPERFRAMES_CLI", file=sys.stderr)
            return 1
        out = argv[3] if len(argv) > 3 else "measure-render.mp4"
        video = project / out
        started, sampler = time.monotonic(), VramSampler()
        sampler.start()
        subprocess.run(["node", cli, "render", "--workers", "6", "-o", out]
                       if cli != "hyperframes" else
                       ["hyperframes", "render", "--workers", "6", "-o", out],
                       cwd=str(project), capture_output=True, text=True)
        sampler.stop()
        measured = {"render_s": round(time.monotonic() - started, 1),
                    "vram_peak_mib": sampler.peak, "vram_samples": len(sampler.samples)}
    else:
        video = project / argv[2]
    if not video.is_file():
        raise SystemExit(f"no video at {video}")

    record = {"video": video.name, **plan(project), **probe(video), **measured}
    dest = project / "measurements"
    dest.mkdir(exist_ok=True)
    path = dest / f"{video.stem}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = {"video": record["video"], "duration_s": record["duration_s"],
               "shots": record["shots"], "mean_shot_s": record["mean_shot_s"],
               "longest_shot_s": record["longest_shot_s"],
               "caption_groups": record["caption_groups"],
               "hook_at_frame_0": record["hook_at_frame_0"]}
    if "render_s" in record:
        summary["render_s"] = record["render_s"]
        summary["vram_peak_mib"] = record["vram_peak_mib"]
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"# mounted: {record['mounted_files']}")
    print(f"# written: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))