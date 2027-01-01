#!/usr/bin/env python3
"""One-time manual browser login capture per platform (ZERO API keys / Developer Apps).

Usage:
  uv run --with playwright python3 tools/social-hub/auth_setup.py <platform>
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DRIVERS_YAML = HERE / "drivers.yaml"
AUTH_DIR = HERE / ".auth"


def main() -> int:
    ap = argparse.ArgumentParser(description="Capture logged-in browser state for a social platform.")
    ap.add_argument("platform", help="Driver key in drivers.yaml (e.g. facebook_reels, tiktok)")
    ap.add_argument("--account", default="", help="Optional per-channel account ID (saves <platform>__<account>.json)")
    args = ap.parse_args()

    drivers = (yaml.safe_load(DRIVERS_YAML.read_text(encoding="utf-8")) or {}).get("drivers") or {}
    if args.platform not in drivers:
        raise SystemExit(f"FAIL: unknown platform '{args.platform}'. Available: {sorted(drivers)}")

    cfg = drivers[args.platform]
    stem = f"{args.platform}__{args.account.strip()}" if args.account.strip() else args.platform
    state_file = AUTH_DIR / f"{stem}.json"

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Missing playwright package. Run:\n"
            f"  uv run --with playwright python3 tools/social-hub/auth_setup.py {args.platform}"
        ) from exc

    AUTH_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(AUTH_DIR, 0o700)

    with sync_playwright() as p:
        launch_kw = {"headless": False}
        if Path("/usr/bin/google-chrome").exists():
            launch_kw["channel"] = "chrome"
        browser = p.chromium.launch(**launch_kw)
        context = browser.new_context()
        page = context.new_page()
        page.goto(cfg["login_url"], timeout=60_000)
        print(f"\n[{cfg['label']}]")
        print("1. Log in manually in the opened Chromium window.")
        print("2. Complete any 2FA / captcha yourself.")
        print("3. Confirm you see the authenticated dashboard.")
        input("\nPress [Enter] here when logged in to save session state...")
        context.storage_state(path=str(state_file))
        os.chmod(state_file, 0o600)
        browser.close()

    print(f"OK saved session -> {state_file} (mode 600, gitignored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
