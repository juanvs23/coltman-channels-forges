#!/usr/bin/env python3
"""Deterministic idempotent batch scheduler for tools/social-hub/ (cron / systemd-ready).

Scans all `channels/*/*/social-bundle/manifest.json` whose episode `publication.json` has
an uploaded YouTube `long.video_id`, skips items already recorded in `queue.json` as
`drafted`/`scheduled`/`published`, and either prints the queue (`--dry-run`, default)
or processes them sequentially with `--pause-s` spacing (`--run`).

Stops immediately on 2FA/checkpoint/login errors so an account is never hammered.

Usage:
  python3 tools/social-hub/batch.py --platform facebook_reels [--dry-run | --run] [--limit 3] [--pause-s 45]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
META_PAGES = ROOT / "tools" / "youtube-multi" / "config" / "tokens" / "meta_pages.json"

sys.path.insert(0, str(HERE))
import ledger as qmod  # noqa: E402


def _load_page_ids() -> dict[str, str]:
    if not META_PAGES.exists():
        return {}
    raw = json.loads(META_PAGES.read_text(encoding="utf-8"))
    return {k: str(v.get("page_id") or "") for k, v in raw.items() if isinstance(v, dict)}


def collect_pending(platform: str) -> list[dict]:
    page_ids = _load_page_ids()
    done = qmod.load_queue()
    pending: list[dict] = []
    for mp in sorted((ROOT / "channels").glob("*/*/social-bundle/manifest.json")):
        ep_dir = mp.parent.parent
        pub_path = ep_dir / "publication.json"
        if not pub_path.exists():
            continue
        pub = json.loads(pub_path.read_text(encoding="utf-8"))
        if not (pub.get("long") or {}).get("video_id"):
            continue
        data = json.loads(mp.read_text(encoding="utf-8"))
        ch = str(data.get("channel") or ep_dir.parent.name)
        ep = str(data.get("episode") or ep_dir.name)
        pub_shorts = pub.get("shorts") or []
        now = dt.datetime.now(dt.timezone.utc)
        for s in (data.get("shorts") or []):
            idx = int(s.get("index", 0))
            key = qmod.make_key(ch, ep, idx, platform)
            if done.get(key, {}).get("status") in {"drafted", "scheduled", "published"}:
                continue
            # Only schedule Shorts whose publish_at is at least 30 min in the future
            pa = ""
            if 1 <= idx <= len(pub_shorts):
                pa = str(pub_shorts[idx - 1].get("publish_at") or "")
            if not pa:
                continue
            ts = dt.datetime.fromisoformat(pa.replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=dt.timezone.utc)
            if ts <= now + dt.timedelta(minutes=30):
                continue
            pending.append({
                "key": key,
                "channel": ch,
                "episode": ep,
                "short": idx,
                "publish_at": pa,
                "manifest": mp,
                "page_id": page_ids.get(ch, ""),
            })
    return pending


def main() -> int:
    ap = argparse.ArgumentParser(description="Batch queue runner for tools/social-hub/.")
    ap.add_argument("--platform", default="facebook_reels")
    ap.add_argument("--run", action="store_true", help="Execute live auto-scheduling (default is --dry-run)")
    ap.add_argument("--limit", type=int, default=0, help="Max items to process (0 = all)")
    ap.add_argument("--pause-min", type=float, default=35.0, help="Min random pause seconds between uploads")
    ap.add_argument("--pause-max", type=float, default=90.0, help="Max random pause seconds between uploads")
    args = ap.parse_args()

    pending = collect_pending(args.platform)
    if args.limit > 0:
        pending = pending[: args.limit]

    print(f"=== SOCIAL-HUB BATCH [{args.platform}] — {len(pending)} pending item(s) ===")
    for i, item in enumerate(pending, 1):
        print(f"  {i:02d}. {item['key']} (page_id={item['page_id'] or 'none'})")

    if not args.run or not pending:
        print("[DRY-RUN] Pass --run to execute sequentially with --auto-schedule.")
        return 0

    for i, item in enumerate(pending, 1):
        cmd = [
            "uv", "run", "--with", "playwright", "--with", "pyyaml",
            "python3", str(HERE / "post.py"), str(item["manifest"]),
            "--platform", args.platform, "--short", str(item["short"]),
            "--auto-schedule",
        ]
        if item["page_id"]:
            cmd += ["--page-id", item["page_id"]]
        print(f"\n[{i}/{len(pending)}] RUN {item['key']}...", flush=True)
        res = subprocess.run(cmd, text=True)
        if res.returncode != 0:
            print(f"STOPPED batch after rc={res.returncode} on {item['key']} (account safety).")
            return res.returncode
        if i < len(pending):
            wait_s = random.uniform(args.pause_min, max(args.pause_min, args.pause_max))
            print(f"Sleeping {wait_s:.1f}s (random {args.pause_min:.0f}-{args.pause_max:.0f}s) before next Reel...", flush=True)
            time.sleep(wait_s)

    print("\nBATCH COMPLETE.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
