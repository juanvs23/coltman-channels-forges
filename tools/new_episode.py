#!/usr/bin/env python3
"""Factory episode scaffolder: clones `templates/episode/` into a ready episode folder.

Verifies the channel foundation is READY (`channel_status.py`), creates:
  - script/shorts-scripts.yaml
  - assets/breakdown.yaml
  - publication.json  (long + 3 Shorts staggered +2/+4/+6 days)
Never overwrites an existing episode folder.

Usage:
  python3 tools/new_episode.py <channel_id> <episode_slug> <publish_at_iso> \
      [--dest-root <dir>] [--skip-channel-check]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TPL_DIR = ROOT / "templates" / "episode"


def _iso_utc(ts: dt.datetime) -> str:
    return ts.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold a new episode from templates/episode/.")
    ap.add_argument("channel_id")
    ap.add_argument("episode_slug")
    ap.add_argument("publish_at", help="ISO-8601 long-form publish date (e.g. 2027-02-01T00:00:00Z)")
    ap.add_argument("--dest-root", default="", help="Optional root override (for tests)")
    ap.add_argument("--skip-channel-check", action="store_true")
    args = ap.parse_args()

    if not args.skip_channel_check:
        chk = subprocess.run([sys.executable, str(ROOT / "tools" / "channel_status.py"), args.channel_id],
                             text=True, capture_output=True)
        if chk.returncode != 0:
            sys.stdout.write(chk.stdout)
            sys.stderr.write(chk.stderr)
            raise SystemExit(f"REFUSED: channel '{args.channel_id}' is not READY. Fix foundation first.")

    base_dt = dt.datetime.fromisoformat(args.publish_at.replace("Z", "+00:00"))
    if base_dt.tzinfo is None:
        base_dt = base_dt.replace(tzinfo=dt.timezone.utc)

    dest_root = Path(args.dest_root).resolve() if args.dest_root else (ROOT / "channels" / args.channel_id)
    ep_dir = dest_root / args.episode_slug
    if ep_dir.exists():
        raise SystemExit(f"REFUSED: episode folder already exists: {ep_dir}")

    (ep_dir / "script").mkdir(parents=True)
    (ep_dir / "assets").mkdir(parents=True)
    (ep_dir / "renders").mkdir(parents=True)
    (ep_dir / "thumbnail").mkdir(parents=True)
    (ep_dir / "shorts").mkdir(parents=True)

    # 1. shorts-scripts.yaml
    ss_txt = (TPL_DIR / "shorts-scripts.example.yaml").read_text(encoding="utf-8")
    ss_txt = ss_txt.replace("channel: example-channel", f"channel: {args.channel_id}")
    ss_txt = ss_txt.replace("episode: example-episode", f"episode: {args.episode_slug}")
    (ep_dir / "script" / "shorts-scripts.yaml").write_text(ss_txt, encoding="utf-8")

    # 2. breakdown.yaml
    bd_txt = (TPL_DIR / "breakdown.example.yaml").read_text(encoding="utf-8")
    bd_txt = bd_txt.replace("<channel-id>", args.channel_id)
    (ep_dir / "assets" / "breakdown.yaml").write_text(bd_txt, encoding="utf-8")

    # 3. canvas-timeline.yaml (only for persistent-canvas channels)
    profile_path = ROOT / "channels" / args.channel_id / "profile.yaml"
    visual_model = "persistent-scene"
    if profile_path.exists():
        profile = yaml.safe_load(profile_path.read_text(encoding="utf-8")) or {}
        visual_model = (profile.get("image") or {}).get("visual_model") or "persistent-scene"
    wrote_canvas = False
    if visual_model == "persistent-canvas":
        ct_tpl = TPL_DIR / "canvas-timeline.example.yaml"
        if ct_tpl.exists():
            (ep_dir / "assets" / "canvas-timeline.yaml").write_text(ct_tpl.read_text(encoding="utf-8"), encoding="utf-8")
            wrote_canvas = True

    # 4. publication.json with staggered +2/+4/+6d Shorts
    pub = json.loads((TPL_DIR / "publication.example.json").read_text(encoding="utf-8"))
    pub.pop("_comment", None)
    pub["channel"] = args.channel_id
    pub["channel_alias"] = args.channel_id
    pub["long"]["publish_at"] = _iso_utc(base_dt)
    for i, s in enumerate(pub.get("shorts") or [], 1):
        s["publish_at"] = _iso_utc(base_dt + dt.timedelta(days=2 * i))
    (ep_dir / "publication.json").write_text(json.dumps(pub, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"OK new_episode -> {ep_dir}")
    print(f"  - script/shorts-scripts.yaml")
    print(f"  - assets/breakdown.yaml")
    if wrote_canvas:
        print(f"  - assets/canvas-timeline.yaml (persistent-canvas)")
    print(f"  - publication.json (long={_iso_utc(base_dt)}, shorts=+2/+4/+6d)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
