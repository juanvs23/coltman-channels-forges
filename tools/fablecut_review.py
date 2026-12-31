#!/usr/bin/env python3
"""Optional FableCut review-gate adapter (workers/fablecut.md).

Prepares a self-contained <episode>/review/ bundle (project.json + hardlinked
./media/ assets, refusing any *-delivery.mp4 H.265 file), collects operator
markers/cuts back into review/feedback.json, or skips the gate immediately.

Stdlib only. Never imports FableCut or launches a browser/server.
"""

from __future__ import annotations

import argparse
import errno
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

MARKER_COLOR_KIND = {
    "red": "bad_beat",
    "orange": "audio",
    "cyan": "trim",
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _is_delivery_file(path: Path) -> bool:
    name = path.name.lower()
    return name.endswith("-delivery.mp4") or name == "delivery.mp4" or "-delivery-" in name


def _probe_duration(path: Path) -> float:
    """Return media duration in seconds via ffprobe, or 0.0 if unavailable."""
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=15,
        ).strip()
        return round(float(out), 3) if out else 0.0
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0.0


def _link_or_copy(src: Path, dst: Path) -> str:
    """Hardlink src -> dst inside the episode folder; copy only if cross-device."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        if dst.is_file() and src.is_file() and os.path.samefile(src, dst):
            return "existing-hardlink"
        dst.unlink()
    try:
        os.link(src, dst)
        return "hardlink"
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        shutil.copy2(src, dst)
        return "copy"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cmd_skip(episode_dir: Path, reason: str = "operator_skip") -> int:
    review_dir = episode_dir / "review"
    payload = {
        "schema_version": 1,
        "status": "skipped",
        "reason": reason,
        "updated_at": _now_iso(),
        "markers": [],
        "clips": [],
    }
    _write_json(review_dir / "feedback.json", payload)
    print(f"OK skipped review gate -> {review_dir / 'feedback.json'}")
    return 0


def _parse_sfx_arg(raw: str) -> tuple[Path, float]:
    """Parse 'path/to/sfx.wav@12.5' or 'path/to/sfx.wav' (default start=0.0)."""
    if "@" in raw:
        p_str, t_str = raw.rsplit("@", 1)
        try:
            return Path(p_str).resolve(), max(0.0, float(t_str))
        except ValueError:
            pass
    return Path(raw).resolve(), 0.0


def cmd_prepare(args: argparse.Namespace) -> int:
    episode_dir = Path(args.episode_dir).resolve()
    if args.skip:
        return cmd_skip(episode_dir, reason=args.reason or "operator_skip")

    scenes = [Path(s).resolve() for s in (args.scene or [])]
    if not scenes and not args.master:
        print("ERROR: --scene (Option A) or --master is required unless --skip is set", file=sys.stderr)
        return 2

    # (media_id, kind, track, source_path, explicit_start_or_None)
    inputs: list[tuple[str, str, str, Path, float | None]] = []
    if scenes:
        for idx, sc in enumerate(scenes, start=1):
            inputs.append((f"m_scene_{idx:02d}", "video", "V1", sc, None))
    elif args.master:
        inputs.append(("m_master", "video", "V1", Path(args.master).resolve(), 0.0))

    if args.voice:
        inputs.append(("m_voice", "audio", "A1", Path(args.voice).resolve(), 0.0))
    if args.music:
        inputs.append(("m_music", "audio", "A2", Path(args.music).resolve(), 0.0))
    for idx, sfx_raw in enumerate(args.sfx or [], start=1):
        sfx_path, sfx_start = _parse_sfx_arg(sfx_raw)
        inputs.append((f"m_sfx_{idx:02d}", "audio", "A3", sfx_path, sfx_start))

    for _, _, _, src, _ in inputs:
        if _is_delivery_file(src):
            print(
                f"REFUSED: {src.name} looks like a final H.265 delivery file. "
                "Reference master/scene clips only (workers/fablecut.md).",
                file=sys.stderr,
            )
            return 2
        if not src.is_file():
            print(f"ERROR: input file not found: {src}", file=sys.stderr)
            return 2

    review_dir = episode_dir / "review"
    media_dir = review_dir / "media"
    media_dir.mkdir(parents=True, exist_ok=True)

    media_items: list[dict] = []
    clips: list[dict] = []
    link_report: dict[str, str] = {}
    media_id_by_name: dict[str, str] = {}
    v1_cursor = 0.0

    for media_id, kind, track, src, explicit_start in inputs:
        dst = media_dir / src.name
        if src.name in media_id_by_name:
            # Reuse existing media entry when the same SFX appears multiple times
            ref_id = media_id_by_name[src.name]
            duration = next((m["duration"] for m in media_items if m["id"] == ref_id), 0.0)
        else:
            link_report[src.name] = _link_or_copy(src, dst)
            duration = _probe_duration(src)
            item: dict = {
                "id": media_id,
                "name": src.name,
                "kind": kind,
                "src": f"/media/{src.name}",
                "duration": duration,
            }
            if kind == "video":
                item["width"] = args.width
                item["height"] = args.height
            media_items.append(item)
            media_id_by_name[src.name] = media_id
            ref_id = media_id

        if explicit_start is None:
            start_s = round(v1_cursor, 3)
            v1_cursor += duration
        else:
            start_s = round(explicit_start, 3)

        clips.append(
            {
                "id": f"c_{media_id}",
                "mediaId": ref_id,
                "kind": kind,
                "track": track,
                "start": start_s,
                "in": 0,
                "duration": duration,
                "name": src.stem,
            }
        )

    # Optional native editable caption/title clips on V2 (Option A)
    if args.captions:
        cap_path = Path(args.captions).resolve()
        if not cap_path.is_file():
            print(f"ERROR: captions file not found: {cap_path}", file=sys.stderr)
            return 2
        cap_rows = json.loads(cap_path.read_text(encoding="utf-8"))
        for idx, row in enumerate(cap_rows, start=1):
            text = str(row.get("text", "")).strip()
            if not text:
                continue
            clips.append(
                {
                    "id": f"c_cap_{idx:03d}",
                    "mediaId": None,
                    "kind": "text",
                    "track": "V2",
                    "start": round(float(row.get("start", 0.0)), 3),
                    "in": 0,
                    "duration": round(float(row.get("duration", 2.0)), 3),
                    "name": f"cap-{idx:03d}",
                    "props": {
                        "text": text,
                        "x": 0,
                        "y": 420,
                        "fontSize": 40,
                        "fill": "#F4F6F8",
                    },
                }
            )

    project = {
        "name": f"{episode_dir.name}-review",
        "width": args.width,
        "height": args.height,
        "fps": args.fps,
        "revision": 0,
        "markers": [],
        "media": media_items,
        "clips": clips,
    }
    _write_json(review_dir / "project.json", project)
    print(f"OK prepared review bundle -> {review_dir / 'project.json'} ({len(media_items)} media, {len(clips)} clips)")
    for fname, mode in link_report.items():
        print(f"  media/{fname}: {mode}")
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    episode_dir = Path(args.episode_dir).resolve()
    if args.skip:
        return cmd_skip(episode_dir, reason="operator_skip")

    review_dir = episode_dir / "review"
    project_path = review_dir / "project.json"
    if not project_path.is_file():
        print(f"ERROR: no review project found at {project_path}", file=sys.stderr)
        return 2

    project = json.loads(project_path.read_text(encoding="utf-8"))
    raw_markers = project.get("markers") or []
    markers = []
    for m in raw_markers:
        color = str(m.get("color", "gold")).lower()
        markers.append(
            {
                "t": m.get("t", 0),
                "color": color,
                "kind": MARKER_COLOR_KIND.get(color, "note"),
                "label": str(m.get("label", "")).strip(),
            }
        )

    clips = [
        {
            "id": c.get("id"),
            "track": c.get("track"),
            "name": c.get("name"),
            "start": c.get("start", 0),
            "in": c.get("in", 0),
            "duration": c.get("duration", 0),
            "disabled": bool(c.get("disabled", False)),
        }
        for c in (project.get("clips") or [])
    ]

    feedback = {
        "schema_version": 1,
        "status": "reviewed",
        "revision": project.get("revision", 0),
        "updated_at": _now_iso(),
        "markers": markers,
        "clips": clips,
    }
    _write_json(review_dir / "feedback.json", feedback)
    print(f"OK collected {len(markers)} marker(s), {len(clips)} clip(s) -> {review_dir / 'feedback.json'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Optional FableCut review-gate adapter (workers/fablecut.md).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_skip = sub.add_parser("skip", help="Bypass the review gate immediately.")
    p_skip.add_argument("episode_dir", help="Episode folder path.")
    p_skip.add_argument("--reason", default="operator_skip", help="Optional skip reason.")

    p_prep = sub.add_parser("prepare", help="Create review/project.json + media hardlinks.")
    p_prep.add_argument("episode_dir", help="Episode folder path.")
    p_prep.add_argument("--scene", action="append", help="Option A: per-scene H.264 clip for V1 (repeatable, sequential).")
    p_prep.add_argument("--master", help="Single H.264 master/draft MP4 for V1 (legacy; never *-delivery.mp4).")
    p_prep.add_argument("--captions", help="Option A: JSON list [{start, duration, text}] for editable V2 text clips.")
    p_prep.add_argument("--voice", help="Optional voice stem WAV (A1).")
    p_prep.add_argument("--music", help="Optional music stem WAV (A2).")
    p_prep.add_argument("--sfx", action="append", help="Optional SFX WAV on A3 as path or path@start_s (repeatable).")
    p_prep.add_argument("--width", type=int, default=1920)
    p_prep.add_argument("--height", type=int, default=1080)
    p_prep.add_argument("--fps", type=int, default=30)
    p_prep.add_argument("--skip", action="store_true", help="Bypass review immediately.")
    p_prep.add_argument("--reason", default="operator_skip")

    p_col = sub.add_parser("collect", help="Read markers/clips from review/project.json.")
    p_col.add_argument("episode_dir", help="Episode folder path.")
    p_col.add_argument("--skip", action="store_true", help="Bypass review immediately.")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "skip":
        return cmd_skip(Path(args.episode_dir).resolve(), reason=args.reason)
    if args.command == "prepare":
        return cmd_prepare(args)
    if args.command == "collect":
        return cmd_collect(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
