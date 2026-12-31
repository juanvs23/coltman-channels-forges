#!/usr/bin/env python3
"""Keyless editorial photo/media fetcher (Wikimedia Commons + Openverse).

Strictly for real people, landmarks, headquarters, and iconic archival photos
where HTML/SVG caricatures would hurt credibility. Enforces commercial-safe
licenses (Public Domain, CC0, CC BY, CC BY-SA — refuses NC/ND/unknown) and
appends full attribution to `<out-dir>/CREDITS.md`.

Zero API keys, zero third-party dependencies (Python stdlib only).

Usage:
    python3 tools/editorial_media.py "<query>" --out <episode>/media [--limit 3] [--source wikimedia|openverse|all] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = "channel-studio-editorial-media/1.0 (https://github.com/juanvs23/coltman-channels-forges)"
ALLOWED_TOKENS = ("public domain", "pd-", "pd ", "pdm", "cc0", "cc-by", "cc by", "usgov", "government work")
REJECT_TOKENS = ("nc", "noncommercial", "non-commercial", "nd", "noderivs", "fair use", "copyrighted")


def _get_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _is_commercial_safe(license_text: str) -> bool:
    low = (license_text or "").strip().lower()
    if not low:
        return False
    if any(tok in low for tok in REJECT_TOKENS):
        return False
    if re.match(r"^by(?:-sa)?(?:\s+\d|\s*$)", low):
        return True
    return any(tok in low for tok in ALLOWED_TOKENS)


def _slug(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:64] or "asset"


def search_wikimedia(query: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": "6",
        "gsrlimit": str(max(10, limit * 3)),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1600",
    })
    data = _get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = list((data.get("query") or {}).get("pages", {}).values())
    out = []
    for pg in pages:
        infos = pg.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = str(ii.get("mime") or "")
        if not mime.startswith("image/"):
            continue
        meta = ii.get("extmetadata") or {}
        lic = str((meta.get("LicenseShortName") or {}).get("value") or "")
        if not _is_commercial_safe(lic):
            continue
        artist = re.sub(r"<[^>]+>", "", str((meta.get("Artist") or {}).get("value") or "Unknown")).strip()
        w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
        if w < 600:
            continue
        out.append({
            "source": "wikimedia",
            "title": str(pg.get("title") or "").removeprefix("File:"),
            "url": ii.get("thumburl") or ii.get("url"),
            "page_url": ii.get("descriptionurl") or "",
            "author": artist[:120],
            "license": lic,
            "width": w,
            "height": h,
        })
        if len(out) >= limit:
            break
    return out


def search_openverse(query: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode({
        "q": query,
        "license_type": "commercial",
        "page_size": str(max(10, limit * 2)),
    })
    data = _get_json(f"https://api.openverse.org/v1/images/?{params}")
    out = []
    for it in data.get("results") or []:
        lic = f"{it.get('license') or ''} {it.get('license_version') or ''}".strip()
        if not _is_commercial_safe(lic):
            continue
        w, h = int(it.get("width") or 0), int(it.get("height") or 0)
        if w and w < 600:
            continue
        out.append({
            "source": "openverse",
            "title": str(it.get("title") or query),
            "url": it.get("url"),
            "page_url": it.get("foreign_landing_url") or "",
            "author": str(it.get("creator") or "Unknown")[:120],
            "license": lic.upper(),
            "width": w,
            "height": h,
        })
        if len(out) >= limit:
            break
    return out


def download_and_credit(item: dict, out_dir: Path, query: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(urllib.parse.urlparse(item["url"]).path).suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    fname = f"{_slug(query)}-{_slug(item['title'])[:32]}{ext}"
    dst = out_dir / fname
    req = urllib.request.Request(item["url"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        dst.write_bytes(resp.read())

    credits = out_dir / "CREDITS.md"
    if not credits.exists():
        credits.write_text("# Editorial Media Credits\n\n| File | Source | License | Author | Page URL |\n|---|---|---|---|---|\n", encoding="utf-8")
    row = f"| `{fname}` | {item['source']} | {item['license']} | {item['author']} | {item['page_url']} |\n"
    with credits.open("a", encoding="utf-8") as fh:
        fh.write(row)
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description="Keyless commercial-safe editorial media fetcher.")
    ap.add_argument("query", help="Search query (e.g. 'Jensen Huang portrait')")
    ap.add_argument("--out", required=True, help="Output folder (e.g. channels/<ch>/<ep>/media)")
    ap.add_argument("--limit", type=int, default=3, help="Max results to fetch")
    ap.add_argument("--source", choices=("openverse", "wikimedia", "all"), default="all")
    ap.add_argument("--dry-run", action="store_true", help="List candidates without downloading")
    args = ap.parse_args()

    items: list[dict] = []
    if args.source in ("openverse", "all"):
        try:
            items.extend(search_openverse(args.query, args.limit))
        except Exception as exc:
            print(f"[warn] openverse failed: {exc}", file=sys.stderr)
    if args.source in ("wikimedia", "all") and len(items) < args.limit:
        try:
            items.extend(search_wikimedia(args.query, args.limit - len(items)))
        except Exception as exc:
            print(f"[warn] wikimedia failed: {exc}", file=sys.stderr)

    if not items:
        print(f"No commercial-safe results for {args.query!r}", file=sys.stderr)
        return 1

    out_dir = Path(args.out)
    for it in items[: args.limit]:
        if args.dry_run:
            print(f"[DRY] {it['source']} | {it['license']} | {it['width']}x{it['height']} | {it['title']} | {it['page_url']}")
        else:
            p = download_and_credit(it, out_dir, args.query)
            print(f"SAVED {p} ({it['source']} | {it['license']} | {it['author']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
