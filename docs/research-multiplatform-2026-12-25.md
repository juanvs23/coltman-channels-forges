# Multi-Platform Social Publishing Research (2026-12-25)

Scope: creating and operating channel accounts across **YouTube, Facebook Reels, Instagram Reels, TikTok, Threads, and X** from `channel-studio` (`M7`).

## 1. Account Creation

None of the six platforms offers an official API to create brand accounts (all gate signup behind human verification, phone/email checks, and anti-bot challenges). Accounts are created **once manually per channel** (consistent `@handle`, email, avatar, banner, bio, phone verification). Automation starts at **publishing, scheduling, and analytics**.

## 2. Official Publishing API Matrix (2025–2026)

| Platform | Status / Cost | Media Upload | Duration / Spec Cap | Hard Gotcha |
| --- | --- | --- | --- | --- |
| **YouTube Shorts** | Built (`tools/publish_episode.py`, `yt-studio` MCP). Free. | Direct resumable upload | `≤ 180 s` (9:16 or 1:1) | `> 60 s` with Content ID claim = globally blocked. Set `containsSyntheticMedia` via `uses_ai: true`. |
| **Facebook Reels** | Meta Graph API (`POST /{page_id}/video_reels`). Free. | 3-phase binary upload | API: **`3–90 s`**, 9:16, `.mp4`, 1080×1920 | Max `30/day/Page`. Requires Page Access Token (`CREATE_CONTENT`) chained via short→long→`/me/accounts` (non-expiring). |
| **Instagram Reels** | Instagram Graph API (`/{ig-user-id}/media` → poll → `media_publish`). Free. | **Public HTTPS URL only** (no direct local binary) | API: `3 s–15 min`, `≤ 300 MB`; **discovery `≤ 3 min`** | Needs IG Professional (Business/Creator) linked to a FB Page. Scopes: `instagram_business_basic`, `instagram_business_content_publish`. |
| **Threads** | Threads API (`graph.threads.net/v1.0/`). Free. | **Public HTTPS URL only** | `≤ 300 s`, `≤ 1 GB`, `≤ 500 chars` | Separate OAuth (60-day long-lived token refresh). Scopes: `threads_basic`, `threads_content_publish`. Max `250 posts/24 h`. |
| **TikTok** | Content Posting API (`Direct Post`). Free. | Direct chunked/pull upload | App: `10–60 min`; **Creator Rewards `> 60 s`** | **Unaudited apps = `SELF_ONLY` (private) on private accounts only** (`403` on public accounts). Requires official TikTok API Audit for public posting. Rate: `6 init/min`, `~15 posts/day/creator`. |
| **X (Twitter)** | X API v2 (`/2/media/upload` + `POST /2/tweets`). **Paid.** | Chunked media upload | Standard: `20 min` (`8 GB`); Premium: `125 min` | **No free tier.** Pay-per-use credits: **`$0.015`/post**, **`$0.20`/post with URL**, `$0.005` media metadata. Keep URLs out of main post to avoid 13× cost spike. |

## 3. Universal Video Target (`AGENTS.md` §8)

Target **`85–88 s` (`≤ 90 s` max)**, `1080×1920` (9:16), H.264/HEVC `4:2:0`, AAC `48 kHz`, `faststart` (`moov` at front), `≤ 300 MB`. One single export satisfies every API cap, monetizes TikTok (`> 60 s`), and stays inside IG/YT non-follower discovery (`≤ 180 s`).

## 4. Build vs Adopt (`Postiz` vs Direct Adapters)

- **Self-hosted `Postiz`** (open-source Docker scheduler) provides UI, calendar, OAuth token refresh, and multi-platform connectors under one roof — **but** still requires your own developer credentials and inherits **X pay-per-use credits**, **Meta App Review/scopes**, and **TikTok audit** (unless using a pre-audited cloud plan).
- **Direct Python adapters** (`tools/publishers/`) avoid Docker maintenance and fit `channel-studio`'s thin-socket architecture (`workers/publish.md`), **but** require writing OAuth refresh + a temporary HTTPS staging URL (e.g. Cloudflare R2 / S3 presigned URL) for IG Reels and Threads.

## 5. Recommended Phased Plan (`M7`)

1. **M7.1 — Multi-platform export bundle ($0, zero external approvals):** export one ready-to-post folder per episode (`85–88 s` MP4s + platform-specific captions/hashtags/AI-disclosure text) alongside existing YouTube API publishing (`publish_episode.py`). Manual upload takes ~1–2 min/video on TikTok/IG/FB/X/Threads until channels prove traction.
2. **M7.2 — Meta + X automation (when cadence >15 Shorts/mo):** evaluate **self-hosted Postiz** vs thin Python adapters for **Facebook Reels**, **Instagram Reels**, **Threads** (1 Meta Developer App + temporary HTTPS object store) and **X** (pay-per-use credits, no links in main tweet).
3. **M7.3 — TikTok public posting:** either submit `Direct Post` for official TikTok API Audit or route TikTok alone through an already-audited scheduler.

## 6. Sources Checked (2026-12-25)

- Meta Instagram Graph API & Threads API publishing flows (2025–2026 docs/guides).
- Meta Facebook Reels Publishing API (`/{page_id}/video_reels`, token chaining, `30/24 h` limit).
- TikTok Content Posting API (`unaudited_client_can_only_post_to_private_accounts`, `SELF_ONLY`, `6 init/min`).
- X API v2 pay-per-use pricing (no free tier; `$0.015` text / `$0.20` with URL).
- Postiz open-source (`github.com/gitroomhq/postiz-app`).
