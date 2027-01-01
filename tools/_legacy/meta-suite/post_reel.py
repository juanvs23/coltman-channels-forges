#!/usr/bin/env python3
"""Assisted visible Meta Business Suite Reel uploader (mirrors tools/gflow/ socket pattern).

Reads `<episode>/social-bundle/manifest.json` produced by `tools/export_social_bundle.py`,
validates the Facebook Reels payload (H.264 MP4 exists, 0 URLs & 0 'youtube' in caption),
opens a visible Chromium window using your saved admin session, fills the Reel draft, and
STOPS before final Publish/Schedule so you review & click confirm (prints `first_comment`).

Never runs headless stealth, never solves CAPTCHAs, never stores passwords.

Usage:
  python3 tools/meta-suite/post_reel.py <social-bundle/manifest.json> --short <1|2|3> \
      [--page-id <FACEBOOK_PAGE_ID>] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE_FILE = HERE / ".auth" / "state.json"
URL_RE = re.compile(r"https?://|youtu\.be/|www\.", re.IGNORECASE)


def load_reel_payload(manifest_path: Path, short_idx: int) -> dict:
    if not manifest_path.exists():
        raise SystemExit(f"FAIL: missing manifest {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    shorts = data.get("shorts") or []
    item = next((s for s in shorts if int(s.get("index", 0)) == short_idx), None)
    if item is None:
        raise SystemExit(f"FAIL: short index {short_idx} not found in {manifest_path} (available: {[s.get('index') for s in shorts]})")

    mp4 = manifest_path.parent / str(item["h264_file"])
    if not mp4.exists():
        raise SystemExit(f"FAIL: missing H.264 Short file: {mp4}")

    fb = (item.get("platforms") or {}).get("facebook_reels") or {}
    caption = str(fb.get("caption") or "").strip()
    first_comment = str(fb.get("first_comment") or "").strip()
    if not caption:
        raise SystemExit(f"FAIL: empty facebook_reels.caption for short {short_idx}")
    if URL_RE.search(caption):
        raise SystemExit("REFUSE: facebook_reels.caption contains a URL (put link in first_comment only)")
    if re.search(r"\byoutube\b", caption, re.IGNORECASE):
        raise SystemExit("REFUSE: facebook_reels.caption mentions 'YouTube' (organic reach guardrail)")

    return {
        "channel": data.get("channel"),
        "episode": data.get("episode"),
        "mp4": mp4,
        "duration_s": item.get("duration_s"),
        "caption": caption,
        "first_comment": first_comment,
    }


def _click_first_visible(page, patterns: list[str]) -> bool:
    for pat in patterns:
        loc = page.get_by_role("button", name=re.compile(pat, re.IGNORECASE))
        if loc.count() > 0 and loc.first.is_visible():
            loc.first.click()
            return True
    for pat in patterns:
        loc = page.get_by_text(re.compile(pat, re.IGNORECASE))
        if loc.count() > 0 and loc.first.is_visible():
            loc.first.click()
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Assisted Meta Business Suite Reel uploader.")
    ap.add_argument("manifest_json")
    ap.add_argument("--short", type=int, required=True, help="Short index (1, 2, or 3)")
    ap.add_argument("--page-id", default="", help="Optional Facebook Page asset_id")
    ap.add_argument("--dry-run", action="store_true", help="Validate payload only (do not open browser)")
    args = ap.parse_args()

    payload = load_reel_payload(Path(args.manifest_json).resolve(), args.short)

    print(f"=== META SUITE REEL [{payload['channel']} / {payload['episode']} · s{args.short}] ===")
    print(f"  MP4:           {payload['mp4']} ({payload['duration_s']}s)")
    print(f"  CAPTION:\n{payload['caption']}\n")
    print(f"  FIRST COMMENT: {payload['first_comment']}\n")

    if args.dry_run:
        print("[DRY-RUN] OK — payload validated against Facebook Reels policy.")
        return 0

    if not STATE_FILE.exists():
        raise SystemExit(
            f"FAIL: missing saved session {STATE_FILE}\n"
            "Run once first: python3 tools/meta-suite/auth_setup.py"
        )

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Missing playwright Python package. Run with:\n"
            "  uv run --with playwright python3 tools/meta-suite/post_reel.py ..."
        ) from exc

    target_url = "https://business.facebook.com/latest/reels_composer"
    if args.page_id.strip():
        target_url += f"?asset_id={args.page_id.strip()}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(storage_state=str(STATE_FILE))
        page = context.new_page()
        try:
            print(f"-> Opening {target_url}")
            page.goto(target_url, timeout=60_000)
            page.wait_for_timeout(4000)

            if any(tok in page.url.lower() for tok in ("login", "checkpoint", "two_step")):
                raise SystemExit(
                    "STOPPED: Meta requested login/checkpoint/2FA.\n"
                    "Complete it manually or re-run tools/meta-suite/auth_setup.py."
                )

            # Fallback navigation if direct reels_composer redirects to home
            if "reels_composer" not in page.url.lower():
                _click_first_visible(page, [r"^(crear reel|create reel)$", r"(crear reel|create reel)"])
                page.wait_for_timeout(2500)

            # Upload video via file input
            file_inputs = page.locator("input[type='file']")
            if file_inputs.count() == 0:
                print("WARN: file input not visible yet — click 'Agregar video / Add video' manually if needed.")
            else:
                file_inputs.first.set_input_files(str(payload["mp4"]))
                print(f"-> Uploaded {payload['mp4'].name}; waiting for Meta composer...")
                page.wait_for_timeout(6000)

            # Try to fill caption box (supports ES & EN labels)
            filled = False
            for sel in (
                "div[role='textbox'][aria-label*='descri' i]",
                "div[role='textbox'][aria-label*='caption' i]",
                "div[role='textbox'][contenteditable='true']",
            ):
                box = page.locator(sel)
                if box.count() > 0 and box.first.is_visible():
                    box.first.click()
                    page.keyboard.insert_text(payload["caption"])
                    filled = True
                    print("-> Caption inserted.")
                    break
            if not filled:
                print("WARN: caption textbox not auto-detected — paste the caption printed above.")

            print("\n=== HUMAN-IN-THE-LOOP CHECK ===")
            print("1. Verify the uploaded Reel, AI label toggle, and schedule time in the browser.")
            print("2. Click Schedule / Publish yourself.")
            print(f"3. After it publishes, paste this as FIRST COMMENT:\n   {payload['first_comment']}")
            input("\nPress [Enter] here to close the browser window...")
        finally:
            browser.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
