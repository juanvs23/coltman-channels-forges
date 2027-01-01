# tools/meta-suite/ — Assisted Meta Business Suite Reel Uploader

Mirrors the `tools/gflow/` socket pattern for publishing **public / scheduled Facebook Reels**
without hitting Meta's Graph API *Development Mode* / *Business Verification* wall.

- **One-time login:** `python3 tools/meta-suite/auth_setup.py` (visible browser; saves `.auth/state.json` `mode 600`, gitignored).
- **Dry-run check:** `python3 tools/meta-suite/post_reel.py <social-bundle/manifest.json> --short 1 --dry-run`
- **Assisted upload:** `uv run --with playwright python3 tools/meta-suite/post_reel.py <social-bundle/manifest.json> --short 1 [--page-id <ID>]`
  - Opens visible Chromium, loads the H.264 MP4 + `caption` (validated: 0 URLs, 0 mention of `YouTube`).
  - **Stops before Publish/Schedule** so the operator reviews the AI toggle and clicks confirm, then pastes the printed `first_comment`.
  - Never uses headless stealth, never bypasses CAPTCHAs or 2FA.
