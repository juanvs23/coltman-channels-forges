# tools/social-hub/ — Zero-API, Expandable Mini-SaaS Publisher

Replicates the core workflow of a social scheduler **locally at `$0`**, with **zero Meta Developer App, zero Graph API, and zero Business Verification**.

## How it scales
- **Platform rules:** `workers/platforms.yaml` (limits, AI flags, forbidden URLs/words).
- **Browser drivers:** `tools/social-hub/drivers.yaml` (`facebook_reels` + `tiktok` active; commented templates for `instagram_reels`, `threads`, `x`).
- **Idempotent ledger:** `tools/social-hub/ledger.py` (`queue.json`, gitignored) prevents duplicate posts.

## Usage
```bash
# 1. One-time manual login per platform (shared or per-channel via --account)
uv run --with playwright --with pyyaml python3 tools/social-hub/auth_setup.py facebook_reels
uv run --with playwright --with pyyaml python3 tools/social-hub/auth_setup.py tiktok --account en-contexto

# 2. Dry-run policy check
python3 tools/social-hub/post.py <social-bundle/manifest.json> --platform tiktok --short 1 --dry-run

# 3. Assisted upload (stops before Publish/Schedule for human confirmation)
uv run --with playwright --with pyyaml python3 tools/social-hub/post.py <social-bundle/manifest.json> --platform facebook_reels --short 1
```
