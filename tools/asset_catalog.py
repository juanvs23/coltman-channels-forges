#!/usr/bin/env python3
"""Minimal sha256-deduplicated asset catalog adapter (music, sfx, image).

Two operations only (lookup before generating, register after generating/approving):
  - lookup(kind, query, index_path) -> matching entries (never guesses)
  - register(kind, file_path, meta, index_path) -> adds or reuses existing sha256 entry

Stdlib only. Default index: catalogs/assets/index.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "catalogs" / "assets" / "index.json"
VALID_KINDS = ("music", "sfx", "image")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_index(index_path: Path) -> list[dict[str, Any]]:
    if not index_path.exists():
        return []
    data = json.loads(index_path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{index_path}: expected JSON list")
    return data


def _save_index(index_path: Path, entries: list[dict[str, Any]]) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def register(
    kind: str,
    file_path: Path,
    *,
    tags: list[str] | None = None,
    channel: str | None = None,
    source: str | None = None,
    license_name: str | None = None,
    index_path: Path = DEFAULT_INDEX,
) -> tuple[dict[str, Any], bool]:
    """Register an asset by sha256. Returns (entry, created_bool)."""
    if kind not in VALID_KINDS:
        raise ValueError(f"unsupported kind {kind!r}; expected {VALID_KINDS}")
    resolved = file_path.resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"asset not found: {file_path}")
    digest = sha256_file(resolved)
    entries = _load_index(index_path)

    for entry in entries:
        if entry.get("kind") == kind and entry.get("sha256") == digest:
            # Merge new tags / used_in without duplicating the record
            if tags:
                merged = sorted(set(entry.get("tags", [])) | {t.strip().lower() for t in tags if t.strip()})
                entry["tags"] = merged
            if channel and channel not in entry.get("used_in", []):
                entry.setdefault("used_in", []).append(channel)
            _save_index(index_path, entries)
            return entry, False

    try:
        rel_path = str(resolved.relative_to(ROOT.resolve()))
    except ValueError:
        rel_path = str(resolved)

    new_entry: dict[str, Any] = {
        "kind": kind,
        "name": resolved.stem,
        "path": rel_path,
        "sha256": digest,
        "size_bytes": resolved.stat().st_size,
        "tags": sorted({t.strip().lower() for t in (tags or []) if t.strip()}),
        "source": source or "local",
        "license": license_name or "project-owned",
        "used_in": [channel] if channel else [],
    }
    entries.append(new_entry)
    _save_index(index_path, entries)
    return new_entry, True


def lookup(
    kind: str,
    query: str = "",
    *,
    index_path: Path = DEFAULT_INDEX,
) -> list[dict[str, Any]]:
    """Find registered assets matching kind and all whitespace-separated query tokens."""
    if kind not in VALID_KINDS:
        raise ValueError(f"unsupported kind {kind!r}; expected {VALID_KINDS}")
    tokens = [t.lower() for t in query.split() if t.strip()]
    out: list[dict[str, Any]] = []
    for entry in _load_index(index_path):
        if entry.get("kind") != kind:
            continue
        haystack = " ".join([
            str(entry.get("name", "")),
            str(entry.get("path", "")),
            " ".join(entry.get("tags", [])),
            " ".join(entry.get("used_in", [])),
        ]).lower()
        if all(tok in haystack for tok in tokens):
            out.append(entry)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Minimal sha256 asset catalog adapter")
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX, help="JSON index path")
    sub = parser.add_subparsers(dest="cmd", required=True)

    lk = sub.add_parser("lookup", help="search registered assets before generating")
    lk.add_argument("kind", choices=VALID_KINDS)
    lk.add_argument("query", nargs="?", default="")

    reg = sub.add_parser("register", help="register an asset file (dedupes by sha256)")
    reg.add_argument("kind", choices=VALID_KINDS)
    reg.add_argument("file", type=Path)
    reg.add_argument("--tags", default="", help="comma-separated tags")
    reg.add_argument("--channel", default=None)
    reg.add_argument("--source", default=None)
    reg.add_argument("--license", dest="license_name", default=None)

    args = parser.parse_args(argv)
    if args.cmd == "lookup":
        hits = lookup(args.kind, args.query, index_path=args.index)
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return 0
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    entry, created = register(
        args.kind,
        args.file,
        tags=tags,
        channel=args.channel,
        source=args.source,
        license_name=args.license_name,
        index_path=args.index,
    )
    print(json.dumps({"created": created, "entry": entry}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
