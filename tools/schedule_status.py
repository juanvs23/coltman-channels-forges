#!/usr/bin/env python3
"""Live schedule, published log & backlog summary derived from real manifests.

Never maintains a duplicate manual log — reads directly from:
  - channels/<id>/profile.yaml        (publication.schedule, status)
  - channels/<id>/*/publication.json  (uploaded/scheduled videos & shorts)
  - channels/<id>/backlog.yaml        (planned future episode ideas)

Usage:
  python3 tools/schedule_status.py           # active channels only
  python3 tools/schedule_status.py --all     # include inactive channels
  python3 tools/schedule_status.py <id>      # detailed view for one channel
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parent.parent
DAY_MAP = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
MIN_GAP_DAYS = 7  # AGENTS.md §9: >= 7 days between long-form videos


def _load_yaml(p: Path) -> dict:
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _is_inactive(prof: dict) -> bool:
    return str(prof.get("status", "active")).strip().lower() in {"inactive", "paused", "archived"}


def _parse_iso(val: str | None) -> dt.datetime | None:
    if not val or str(val).strip().upper() == "TBD":
        return None
    try:
        parsed = dt.datetime.fromisoformat(str(val).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def _next_slot(sched: dict, after_utc: dt.datetime) -> str:
    days = [DAY_MAP[d.lower()[:3]] for d in (sched.get("days") or []) if d.lower()[:3] in DAY_MAP]
    slots = sched.get("slots") or []
    tz_name = sched.get("timezone") or "UTC"
    if not days or not slots:
        return "NO_SCHEDULE"
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = dt.timezone.utc
    hh, mm = (int(x) for x in str(slots[0]).split(":")[:2])
    start_local = after_utc.astimezone(tz).date()
    for offset in range(0, 21):
        cand_date = start_local + dt.timedelta(days=offset)
        if cand_date.weekday() in days:
            cand_dt = dt.datetime(cand_date.year, cand_date.month, cand_date.day, hh, mm, tzinfo=tz)
            if cand_dt.astimezone(dt.timezone.utc) >= after_utc:
                return cand_dt.isoformat()
    return "NONE_FOUND"


def collect_channel(cid: str) -> dict:
    ch = ROOT / "channels" / cid
    prof = _load_yaml(ch / "profile.yaml")
    sched = ((prof.get("publication") or {}).get("schedule")) or {}
    backlog = _load_yaml(ch / "backlog.yaml")
    b_items = backlog.get("items") or []

    uploaded_longs = []
    pending_longs = []
    for pj in sorted(ch.glob("*/publication.json")):
        try:
            data = json.loads(pj.read_text(encoding="utf-8"))
        except Exception:
            continue
        long_it = data.get("long") or {}
        if not long_it:
            continue
        pub_dt = _parse_iso(long_it.get("publish_at"))
        shorts = data.get("shorts") or []
        entry = {
            "episode": pj.parent.name,
            "video_id": long_it.get("video_id") or "",
            "publish_at": long_it.get("publish_at") or "TBD",
            "publish_dt": pub_dt,
            "shorts_uploaded": sum(1 for s in shorts if s.get("video_id")),
            "shorts_total": len(shorts),
            "title": long_it.get("title") or pj.parent.name,
        }
        if entry["video_id"]:
            uploaded_longs.append(entry)
        else:
            pending_longs.append(entry)

    uploaded_longs.sort(key=lambda e: e["publish_dt"] or dt.datetime.min.replace(tzinfo=dt.timezone.utc))
    last_long = uploaded_longs[-1] if uploaded_longs else None

    min_gap_days = int(sched.get("min_gap_days", MIN_GAP_DAYS))
    now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=int(sched.get("review_buffer_hours", 24)))
    if last_long and last_long["publish_dt"]:
        earliest = max(now, last_long["publish_dt"] + dt.timedelta(days=min_gap_days))
    else:
        earliest = now
    next_free = _next_slot(sched, earliest)

    return {
        "id": cid,
        "inactive": _is_inactive(prof),
        "sched": sched,
        "min_gap_days": min_gap_days,
        "uploaded": uploaded_longs,
        "pending": pending_longs,
        "last_long": last_long,
        "next_free": next_free,
        "backlog_total": len(b_items),
        "backlog_approved": sum(1 for i in b_items if str(i.get("status", "")).lower() == "approved"),
        "backlog_items": b_items,
    }


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] not in ("--all", "--active"):
        cid = args[0]
        if not (ROOT / "channels" / cid / "profile.yaml").exists():
            print(f"MISSING channel profile: channels/{cid}/profile.yaml", file=sys.stderr)
            return 1
        info = collect_channel(cid)
        s = info["sched"]
        print(f"SCHEDULE & LOG: {cid}" + (" [INACTIVE]" if info["inactive"] else ""))
        print(f"  Cadence : days={s.get('days')} slots={s.get('slots')} tz={s.get('timezone')} min_gap_days={info['min_gap_days']}")
        if s.get("slot_roles"):
            print(f"  Roles   : {s['slot_roles']}")
        print(f"  Next free slot: {info['next_free']}")
        print(f"  Uploaded longs ({len(info['uploaded'])}):")
        for e in info["uploaded"]:
            print(f"    - {e['publish_at']}  {e['video_id']:12s}  [{e['shorts_uploaded']}/{e['shorts_total']} shorts]  {e['episode']}")
        if info["pending"]:
            print(f"  Pending/draft ({len(info['pending'])}):")
            for e in info["pending"]:
                print(f"    - {e['publish_at']:20s}  {e['episode']}  ({e['shorts_total']} shorts planned)")
        print(f"  Backlog ({info['backlog_approved']} approved / {info['backlog_total']} total):")
        for b in info["backlog_items"]:
            print(f"    - [{b.get('status', 'idea')}] {b.get('topic', '?')}")
        return 0

    show_all = "--all" in args
    cids = sorted(
        d.name for d in (ROOT / "channels").iterdir()
        if d.is_dir() and (d / "profile.yaml").exists()
    )
    hidden = []
    print(f"{'CHANNEL':22s} {'GAP':>4s} {'LAST LONG':12s} {'UP':>3s} {'PEND':>4s} {'BKLG':>5s} {'NEXT FREE SLOT':26s}")
    print("-" * 86)
    for cid in cids:
        info = collect_channel(cid)
        if info["inactive"] and not show_all:
            hidden.append(cid)
            continue
        last_d = info["last_long"]["publish_at"][:10] if info["last_long"] else "none"
        b_str = f"{info['backlog_approved']}/{info['backlog_total']}"
        gap_s = f"{info['min_gap_days']}d"
        print(f"{cid:22s} {gap_s:>4s} {last_d:12s} {len(info['uploaded']):3d} {len(info['pending']):4d} {b_str:>5s} {info['next_free']:26s}")
    if hidden:
        print("-" * 86)
        print(f"Inactive (hidden): {', '.join(hidden)}  (--all to inspect)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
