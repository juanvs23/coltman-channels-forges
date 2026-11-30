"""channels measure — the montage law's measurement, as a file.

Usage:
    python3 tools/measure.py <project-dir> <video>      # analyse an existing render
    python3 tools/measure.py <project-dir> --render     # gate, render, sample VRAM, analyse

`craft/montage.md` says every render records its numbers. This is the tool that
writes them: `shots`, `mean_shot_s`, `longest_shot_s`, `caption_groups`,
`hook_at_frame_0`, `render_s`, `vram_peak`. A montage that is not measured is
a montage that cannot learn —and a craft that cannot learn is an instinct.

What it reads and nothing else: the composition's own `data-start` /
`data-duration`, the file `ffprobe` reports, and `nvidia-smi` when it renders.
No model, no network.

`vram_peak` is null when analysing an existing file: the peak is a measurement
of a run, not a property of a video. Refusing to backfill it is the point.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ELEMENT = re.compile(
    r'<(div|section|h1|h2|p|img)\b([^>]*\bdata-start="([\d.]+)"[^>]*\bdata-duration="([\d.]+)"[^>]*)>',
    re.S,
)
TRACK_KIND = re.compile(r'data-track-kind="([^"]+)"')


def _timed(path: Path) -> list[dict]:
    """Every timed element in one file, with its track kind."""
    found = []
    for match in ELEMENT.finditer(path.read_text(encoding="utf-8")):
        attrs, start, duration = match.group(2), float(match.group(3)), float(match.group(4))
        kind = TRACK_KIND.search(attrs)
        found.append({
            "file": path.name,
            "start": start,
            "duration": duration,
            "track_kind": kind.group(1) if kind else None,
        })
    return found


def _host_kinds(project: Path) -> dict[str, str]:
    """The track kind a sub-composition file inherits from the host that mounts it.

    The convention: `data-track-kind` sits on the HOST in the root, and the
    elements inside the mounted file inherit it. An element that declares its
    own kind keeps it. This map is file name -> kind.
    """
    root = project / "index.html"
    if not root.is_file():
        return {}
    mapping: dict[str, str] = {}
    text = root.read_text(encoding="utf-8")
    for match in re.finditer(
        r'data-composition-id="[^"]+"[^>]*?data-track-kind="([^"]+)"[^>]*?'
        r'data-composition-src="([^"]+)"', text, re.S):
        mapping[Path(match.group(2)).name] = match.group(1)
    # and the reverse attribute order, because HTML does not promise one
    for match in re.finditer(
        r'data-composition-src="([^"]+)"[^>]*?data-track-kind="([^"]+)"', text, re.S):
        mapping.setdefault(Path(match.group(1)).name, match.group(2))
    return mapping


def plan(project: Path) -> dict:
    """Only what the root actually mounts is part of the video.

    A composition folder accumulates superseded scenes —scaffold leftovers from
    an earlier cut— and a measurement that counts them describes a film that
    does not exist. So: read the root, follow `data-composition-src`, and parse
    those files and nothing else.
    """
    root = project / "index.html"
    if not root.is_file():
        return {"elements": 0, "shots": 0, "shot_durations": [],
                "caption_groups": 0, "hook_at_frame_0": False}
    text = root.read_text(encoding="utf-8")
    inherited: dict[str, str] = {}
    mounted: list[Path] = [root]
    for match in re.finditer(
        r'data-composition-src="([^"]+)"[^>]*?data-track-kind="([^"]+)"', text, re.S):
        rel, kind = match.group(1), match.group(2)
        inherited[Path(rel).name] = kind
        mounted.append(project / rel)
    for match in re.finditer(
        r'data-track-kind="([^"]+)"[^>]*?data-composition-src="([^"]+)"', text, re.S):
        inherited.setdefault(Path(match.group(2)).name, match.group(1))
        mounted.append(project / match.group(2))

    elements: list[dict] = []
    for path in mounted:
        if not path.is_file():
            continue
        file_kind = inherited.get(path.name)
        for element in _timed(path):
            element["track_kind"] = element["track_kind"] or file_kind
            elements.append(element)

    shots = [e for e in elements if e["track_kind"] == "graphics" and e["duration"] > 1.0]
    captions = [e for e in elements if e["track_kind"] == "captions"]
    return {
        "elements": len(elements),
        "mounted_files": [p.name for p in mounted if p.is_file()],
        "shots": len(shots),
        "shot_durations": sorted(round(e["duration"], 3) for e in shots),
        "caption_groups": len(captions),
        "hook_at_frame_0": any(e["start"] <= 0.3 for e in elements),
    }


def probe(video: Path) -> dict:
    raw = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_name,width,height,r_frame_rate",
         "-of", "json", str(video)],
        capture_output=True, text=True).stdout
    data = json.loads(raw)
    stream = (data.get("streams") or [{}])[0]
    return {
        "duration_s": round(float(data["format"]["duration"]), 3),
        "size_bytes": int(data["format"]["size"]),
        "codec": stream.get("codec_name"),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "fps": stream.get("r_frame_rate"),
    }


class VramSampler(threading.Thread):
    """Samples the card while the render runs. Daemon, so it never blocks exit."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.samples: list[int] = []
        self._stop = threading.Event()

    def run(self) -> None:
        while not self._stop.is_set():
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu", "memory.used", "--format=csv,noheader,nounits"],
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


def render_and_measure(project: Path, out_name: str) -> tuple[Path, dict]:
    cli = None
    for candidate in [
        Path.home() / ".config/opencode/skills/hyperframes/scripts/plugin-cli.mjs",
        Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs",
        Path.home() / ".agents/skills/hyperframes/scripts/plugin-cli.mjs",
    ]:
        if candidate.is_file():
            cli = candidate
            break
    if cli is None:
        raise SystemExit("no HyperFrames checker/CLI found; set one up or analyse an existing file")

    started = time.monotonic()
    sampler = VramSampler()
    sampler.start()
    subprocess.run(["node", str(cli), "render", "--workers", "6", "-o", out_name],
                   cwd=str(project), capture_output=True, text=True)
    render_s = round(time.monotonic() - started, 1)
    sampler.stop()
    return project / out_name, {"render_s": render_s, "vram_peak": sampler.peak,
                                "vram_samples": len(sampler.samples)}


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    project = Path(argv[1]).resolve()
    video = project / argv[2] if not argv[2].startswith("--") else None
    measured: dict = {}

    if video is None:
        out_name = argv[2] if len(argv) > 2 else "measure-render.mp4"
        video, measured = render_and_measure(project, out_name)

    if not video.is_file():
        raise SystemExit(f"no video at {video}")

    record = {"video": video.name, **plan(project), **probe(video), **measured}
    dest = project / "measurements"
    dest.mkdir(exist_ok=True)
    path = dest / f"{video.stem}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = {
        "video": record["video"],
        "duration_s": record["duration_s"],
        "size_bytes": record["size_bytes"],
        "shots": record["shots"],
        "longest_hold_s": max(record["shot_durations"]) if record["shot_durations"] else None,
        "caption_groups": record["caption_groups"],
        "hook_at_frame_0": record["hook_at_frame_0"],
    }
    # render_s and vram_peak exist only when this tool ran the render
    if "render_s" in record:
        summary["render_s"] = record["render_s"]
        summary["vram_peak"] = record["vram_peak"]
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"# written: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))