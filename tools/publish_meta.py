#!/usr/bin/env python3
"""M7.2 — Thin Meta Graph API publisher for Facebook Reels & Instagram Reels.

Reads `<episode>/social-bundle/manifest.json` produced by `tools/export_social_bundle.py`
and publishes one or all Shorts (<= 90s H.264 MP4) with `is_ai_generated=true`.

Usage:
  python3 tools/publish_meta.py <social-bundle/manifest.json> \
      [--platform fb|ig|both] [--index 1] [--publish-at ISO8601] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v22.0")
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"
TOKENS_FILE = Path(__file__).resolve().parent / "youtube-multi" / "config" / "tokens" / "meta_pages.json"


def _post_form(url: str, data: dict, timeout: int = 30) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", "ignore")[:400]
        raise RuntimeError(f"POST {url.split('?')[0]} failed HTTP {e.code}: {err_body}") from e


def _resolve_page_token(system_user_token: str, page_id: str) -> str:
    tok_q = urllib.parse.quote(system_user_token)
    data = _get_json(f"{GRAPH_BASE}/me/accounts?fields=id,access_token&access_token={tok_q}")
    for row in data.get("data", []):
        if str(row.get("id")) == str(page_id) and row.get("access_token"):
            return str(row["access_token"])
    return system_user_token


def _get_json(url: str, timeout: int = 20) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _rupload_binary(upload_url: str, token: str, mp4_path: Path, retries: int = 2) -> dict:
    raw = mp4_path.read_bytes()
    headers = {
        # Meta rupload strictly requires "OAuth <TOKEN>", NOT "Bearer"
        "Authorization": f"OAuth {token}",
        "offset": "0",
        "file_size": str(len(raw)),
        "Content-Type": "application/octet-stream",
    }
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(upload_url, data=raw, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:200]}"
            if e.code >= 500 and attempt < retries:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(last_err) from e
    raise RuntimeError(str(last_err))


def publish_fb_reel(creds: dict, mp4_path: Path, copy: dict, publish_at: int | None, dry_run: bool) -> dict:
    page_id = creds["page_id"]
    if dry_run:
        return {
            "platform": "facebook_reels",
            "mode": "DRY_RUN",
            "file": mp4_path.name,
            "is_ai_generated": True,
            "scheduled_publish_time": publish_at,
            "first_comment": copy.get("first_comment", ""),
        }
    token = _resolve_page_token(creds["system_user_token"], page_id)
    # Phase 1: start
    start = _post_form(f"{GRAPH_BASE}/{page_id}/video_reels", {
        "upload_phase": "start",
        "access_token": token,
    })
    vid_id = start["video_id"]
    upload_url = start["upload_url"]
    # Phase 2: binary push
    _rupload_binary(upload_url, token, mp4_path)
    # Phase 3: finish
    finish_data = {
        "upload_phase": "finish",
        "access_token": token,
        "video_id": vid_id,
        "description": copy.get("caption", ""),
        "is_ai_generated": "true",
        "video_state": "SCHEDULED" if publish_at else "PUBLISHED",
    }
    if publish_at:
        finish_data["scheduled_publish_time"] = str(publish_at)
    fin = _post_form(f"{GRAPH_BASE}/{page_id}/video_reels", finish_data)
    # Post clickable YouTube URL as first comment (only on immediate publish)
    fc = copy.get("first_comment", "").strip()
    if fc and not publish_at and "URL_VIDEO_LARGO" not in fc:
        try:
            _post_form(f"{GRAPH_BASE}/{vid_id}/comments", {"message": fc, "access_token": token})
        except Exception as exc:
            fin["first_comment_warning"] = str(exc)
    return {"platform": "facebook_reels", "video_id": vid_id, "result": fin}


def publish_ig_reel(creds: dict, mp4_path: Path, copy: dict, dry_run: bool) -> dict:
    ig_id = creds["ig_user_id"]
    token = creds["system_user_token"]
    if dry_run:
        return {
            "platform": "instagram_reels",
            "mode": "DRY_RUN",
            "file": mp4_path.name,
            "is_ai_generated": True,
        }
    # Step 1: create resumable container
    cont = _post_form(f"{GRAPH_BASE}/{ig_id}/media", {
        "media_type": "REELS",
        "upload_type": "resumable",
        "caption": copy.get("caption", ""),
        "share_to_feed": "true",
        "is_ai_generated": "true",
        "access_token": token,
    })
    cid = cont["id"]
    upload_url = cont["uri"]
    _rupload_binary(upload_url, token, mp4_path)
    # Step 2: poll status
    for _ in range(24):
        st = _get_json(f"{GRAPH_BASE}/{cid}?fields=status_code&access_token={urllib.parse.quote(token)}")
        code = st.get("status_code", "")
        if code == "FINISHED":
            break
        if code in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"IG container {cid} failed: {code}")
        time.sleep(6)
    # Step 3: publish
    pub = _post_form(f"{GRAPH_BASE}/{ig_id}/media_publish", {
        "creation_id": cid,
        "access_token": token,
    })
    return {"platform": "instagram_reels", "container_id": cid, "result": pub}


def main() -> int:
    ap = argparse.ArgumentParser(description="Publish social-bundle Shorts to Facebook & Instagram Reels.")
    ap.add_argument("manifest_json")
    ap.add_argument("--platform", choices=("fb", "ig", "both"), default="both")
    ap.add_argument("--index", type=int, default=0, help="Publish only Short N (1-based); 0 = all")
    ap.add_argument("--publish-at", default="", help="ISO-8601 future timestamp (FB native schedule only)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    man_path = Path(args.manifest_json).resolve()
    bundle_dir = man_path.parent
    man = json.loads(man_path.read_text(encoding="utf-8"))
    cid = man["channel"]
    shorts = man.get("shorts") or []
    if args.index:
        shorts = [s for s in shorts if int(s.get("index", 0)) == args.index]
    if not shorts:
        raise SystemExit("FAIL: no matching Shorts found in manifest")

    pub_ts = None
    if args.publish_at:
        parsed = dt.datetime.fromisoformat(args.publish_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        pub_ts = int(parsed.timestamp())

    creds = {"page_id": "<MISSING>", "ig_user_id": "<MISSING>", "system_user_token": "<MISSING>"}
    if TOKENS_FILE.exists():
        all_creds = json.loads(TOKENS_FILE.read_text(encoding="utf-8"))
        creds = all_creds.get(cid, creds)
    elif not args.dry_run:
        raise SystemExit(
            f"REFUSED: missing {TOKENS_FILE}. Copy meta_pages.example.json and fill real Meta credentials."
        )

    if not args.dry_run and (not creds.get("system_user_token") or "<MISSING>" in str(creds.get("system_user_token"))):
        raise SystemExit(f"REFUSED: missing Meta credentials for channel '{cid}' in {TOKENS_FILE}")

    for s in shorts:
        mp4 = bundle_dir / s["h264_file"]
        if not mp4.exists():
            raise SystemExit(f"FAIL: missing H.264 file {mp4}")
        if float(s.get("duration_s", 0.0)) > 90.0:
            raise SystemExit(f"FAIL: {mp4.name} exceeds 90s Facebook Reels API cap")
        plats = s.get("platforms") or {}
        if args.platform in ("fb", "both"):
            res = publish_fb_reel(creds, mp4, plats.get("facebook_reels") or {}, pub_ts, args.dry_run)
            print(json.dumps(res, ensure_ascii=False))
        if args.platform in ("ig", "both"):
            res = publish_ig_reel(creds, mp4, plats.get("instagram_reels") or {}, args.dry_run)
            print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
