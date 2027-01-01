#!/usr/bin/env python3
"""One-time manual login capture for Meta Business Suite (visible browser, chmod 600).

Usage:
  python3 tools/meta-suite/auth_setup.py
"""
from __future__ import annotations

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTH_DIR = HERE / ".auth"
STATE_FILE = AUTH_DIR / "state.json"


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Missing playwright Python package. Install with:\n"
            "  uv run --with playwright python3 tools/meta-suite/auth_setup.py\n"
            "  (or: python3 -m pip install playwright && playwright install chromium)"
        ) from exc

    AUTH_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(AUTH_DIR, 0o700)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto("https://business.facebook.com", timeout=60_000)
        print("\n1. Log in manually to Meta Business Suite in the opened browser window.")
        print("2. Complete any 2FA / security prompt yourself.")
        print("3. Confirm you see your Business Suite dashboard.")
        input("\nPress [Enter] here when logged in to save session state...")
        context.storage_state(path=str(STATE_FILE))
        os.chmod(STATE_FILE, 0o600)
        browser.close()

    print(f"OK saved session state -> {STATE_FILE} (mode 600, gitignored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
