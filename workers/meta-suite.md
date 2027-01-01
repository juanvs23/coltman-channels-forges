# meta-suite — Assisted Meta Business Suite Reels socket (LEGACY)

> **LEGACY (2026-12-31):** superseded by `tools/social-hub/` (`workers/social-hub.md`). Preserved at `tools/_legacy/meta-suite/` for reference.

**Tool:** `tools/_legacy/meta-suite/auth_setup.py` + `tools/_legacy/meta-suite/post_reel.py` (Playwright visible browser)
**Status:** active `$0` workaround while Meta Graph API App (`tools/publish_meta.py`) remains in Development Mode (personal RIF cannot pass Business Verification).

## Contract
- Consumes `<episode>/social-bundle/manifest.json` produced by `tools/export_social_bundle.py`.
- Enforces `facebook_reels` policy before opening the browser: H.264 MP4 exists, 0 URLs and 0 mention of `YouTube` in caption.
- Session state lives at `tools/meta-suite/.auth/state.json` (`chmod 600`, gitignored, never committed).
- Human-in-the-loop: always visible (`headless=False`), stops immediately on login/checkpoint/2FA, and stops before final Publish/Schedule click. Prints exact `first_comment` (`Video completo: https://youtu.be/<id>`).
- Replaceable by `tools/publish_meta.py` (Graph API Live Mode) or a SaaS scheduler (`Upload-Post` / `Metricool` / `Buffer`) without touching `catalogs/` or `agents/`.

## Smoke
```bash
python3 tools/meta-suite/post_reel.py channels/en-contexto/fed-tasas-trump-dic-2026/social-bundle/manifest.json --short 1 --dry-run
```
