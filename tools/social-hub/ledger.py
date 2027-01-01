#!/usr/bin/env python3
"""Minimal idempotent queue ledger for tools/social-hub/ (prevents duplicate posts).

Tracks key `<channel>/<episode>/s<idx>/<platform>` with status:
  pending | drafted | scheduled | published | failed
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

DEFAULT_QUEUE = Path(__file__).resolve().parent / "queue.json"
VALID_STATUSES = {"pending", "drafted", "scheduled", "published", "failed"}


def make_key(channel: str, episode: str, short_idx: int, platform: str) -> str:
    return f"{channel}/{episode}/s{short_idx}/{platform}"


def load_queue(path: Path = DEFAULT_QUEUE) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_queue(data: dict, path: Path = DEFAULT_QUEUE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def get_entry(key: str, path: Path = DEFAULT_QUEUE) -> dict | None:
    return load_queue(path).get(key)


def set_status(key: str, status: str, note: str = "", url: str = "", path: Path = DEFAULT_QUEUE) -> dict:
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{status}' (allowed: {sorted(VALID_STATUSES)})")
    data = load_queue(path)
    entry = {
        "status": status,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": note,
        "url": url,
    }
    data[key] = entry
    save_queue(data, path)
    return entry
