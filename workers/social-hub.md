# social-hub — Zero-API multi-platform browser publishing socket

**Tool:** `tools/social-hub/` (`drivers.yaml`, `auth_setup.py`, `post.py`, `ledger.py`)
**Status:** active `$0` mini-SaaS alternative to Graph API / Business Verification / paid schedulers.

## Contract
- Consumes `<episode>/social-bundle/manifest.json` + declarative policy in `workers/platforms.yaml`.
- Requires **zero Developer Apps, zero API keys, zero Business Verification**.
- Stores per-platform manual sessions at `tools/social-hub/.auth/<platform>.json` (`chmod 600`, gitignored).
- Enforces idempotency via `ledger.py` (`pending | drafted | scheduled | published | failed`).
- Human-in-the-loop: always visible Chromium (`headless=False`), halts on login/2FA/CAPTCHA, stops before final Publish/Schedule click.
- Expanding to a new network = 1 block in `workers/platforms.yaml` + 1 block in `tools/social-hub/drivers.yaml`.
- Fully replaceable by official APIs or SaaS schedulers (`Upload-Post`, `Metricool`, `Buffer`) without touching `catalogs/` or `agents/`.

## Smoke
```bash
python3 tools/social-hub/post.py channels/en-contexto/fed-tasas-trump-dic-2026/social-bundle/manifest.json --platform facebook_reels --short 1 --dry-run
python3 tools/social-hub/post.py channels/en-contexto/fed-tasas-trump-dic-2026/social-bundle/manifest.json --platform tiktok --short 1 --dry-run
```
