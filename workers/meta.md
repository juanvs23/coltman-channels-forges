# meta — Facebook Reels & Instagram Reels publishing socket

**Tool:** `tools/publish_meta.py` (stdlib Python, zero third-party SDK)
**Status:** thin socket — consumes `<episode>/social-bundle/manifest.json` produced by `tools/export_social_bundle.py`.

## Credentials (gitignored, NEVER committed)
File: `tools/youtube-multi/config/tokens/meta_pages.json` (copy from `meta_pages.example.json`):
```json
{
  "desde-el-inmaterium": {
    "page_id": "<FACEBOOK_PAGE_ID>",
    "ig_user_id": "<INSTAGRAM_BUSINESS_USER_ID>",
    "system_user_token": "<NON_EXPIRING_SYSTEM_USER_TOKEN>"
  }
}
```

## Hard rules enforced by code
- **MP4 format:** expects `H.264 1080×1920 +faststart` (`≤ 90 s` strict FB Reels API cap).
- **AI disclosure:** ALWAYS sends `is_ai_generated=true` on both Facebook Reels and Instagram Reels.
- **Auth header on `rupload.facebook.com`:** ALWAYS `Authorization: OAuth <TOKEN>` (Meta rejects `Bearer` on `rupload`).
- **FB funnel link:** posts clickable YouTube URL in `first_comment` right after publish (keeps caption organic reach clean).
- **IG scheduling:** Meta IG Graph API has no native `SCHEDULED` mode — invoke via local cron/timer at publish time.
- **Safe default:** `--dry-run` validates files, durations, tokens presence, and prints exact payloads without calling Meta.

## Smoke
```bash
python3 tools/publish_meta.py channels/pasado-oscuro/paso-dyatlov/social-bundle/manifest.json --dry-run
```
