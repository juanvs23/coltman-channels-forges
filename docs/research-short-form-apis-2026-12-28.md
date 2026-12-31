# Short-Form Publishing APIs — Facebook, Instagram & TikTok (Funnel to YouTube)

**Date:** 2026-12-28  
**Scope:** Official APIs only (no headless/unofficial scrapers that risk account bans), checked against current 2025–2026 Meta Graph API and TikTok Content Posting API documentation.  
**Context:** `channel-studio` already exports a universal `9:16` `85–88 s` (`≤ 90 s`) Short (`AGENTS.md §8`) and declares synthetic authorship (`uses_ai: true`).

---

## 1. Executive Comparison Matrix

| Dimension | Facebook Reels API | Instagram Reels API | TikTok Content Posting API |
| --- | --- | --- | --- |
| **API Host** | `graph.facebook.com` + `rupload.facebook.com` | `graph.facebook.com` (or `graph.instagram.com`) | `open.tiktokapis.com` |
| **Main Endpoint** | `POST /{page_id}/video_reels` (3-phase resumable) | `POST /{ig_user_id}/media` → poll → `media_publish` | `POST /v2/post/publish/video/init/` (`FILE_UPLOAD` or `PULL_FROM_URL`) |
| **Account Requirement** | Facebook **Page** + `CREATE_CONTENT` task | IG **Professional** (Business/Creator) linked to FB Page | TikTok Creator/Business + Developer App |
| **Auth / Scopes** | `pages_show_list`, `pages_read_engagement`, `pages_manage_posts` | `instagram_business_basic`, `instagram_business_content_publish` *(or legacy FB Login scopes)* | Login Kit OAuth + `video.publish` |
| **Local File Upload (no public URL)?** | **Yes** (`rupload.facebook.com`, binary push) | **Yes** with `upload_type=resumable` + **Facebook Login for Business** (requires `Authorization: OAuth <TOKEN>`, **not** `Bearer`!) | **Yes** (`source: FILE_UPLOAD`, chunked push) |
| **Max Duration (API)** | **`3–90 s`** strict (`video_reels` cap!) | `5–90 s` standard Reels target | Up to `10 min` (our `85–88 s` clears **`> 60 s`** Creator Rewards!) |
| **Daily API Quota** | `30` API-published posts / 24 h / Page | `100` API-published posts / 24 h (max `400` containers/24 h) | `~15` posts/day/creator; `6 req/min` on init |
| **Native Scheduling** | Yes (`video_state=SCHEDULED`, `10 min – 29 d`) | **No** (publish now only → schedule locally via cron/timer!) | **No** (publish now or draft/inbox) |
| **AI Disclosure Param** | `is_ai_generated=true` (finish phase) | `is_ai_generated=true` (Meta "AI info" label) | `post_info.is_aigc: true` ("AI-generated" label) |
| **Biggest Catch / Trap** | Hard `90 s` cap on API (even though mobile app allows longer) | `video_url` needs public URL; `rupload` requires `OAuth` header + suffers occasional Meta 500s | **Unaudited apps are forced to `SELF_ONLY` (private) on private accounts only (max 5 users/day)** until passing a strict UX compliance audit! |

---

## 2. Exact Technical Flows

### A. Facebook Reels (Meta Graph API)
- **3-phase flow:**
  1. `POST /{page_id}/video_reels` with `upload_phase=start` → returns `video_id` and `upload_url` (`rupload.facebook.com`).
  2. Binary `POST` to `rupload.facebook.com` with `Authorization: OAuth <PAGE_TOKEN>`, `offset: 0`, `file_size: <bytes>`.
  3. `POST /{page_id}/video_reels` with `upload_phase=finish`, `video_id`, `video_state=PUBLISHED` (or `SCHEDULED` + `scheduled_publish_time`), `description`, **`is_ai_generated=true`**.
- **Video spec:** MP4/MOV, `9:16`, `1080×1920` recommended (min width `540 px`), `≤ 30 fps`, **`3–90 s`**.
- **Funnel link behavior:** Facebook **supports clickable URLs inside the Reel description / pinned comment**, making it the **highest-frictionless funnel** to YouTube long-form — though raw outbound links in the caption sometimes trim organic reach slightly compared to placing the link in the **first comment** right after publishing.

### B. Instagram Reels (Meta Graph API)
- **3-step container state machine:**
  1. `POST /{ig_user_id}/media` (`media_type=REELS`, `caption`, `share_to_feed=true`, plus either `video_url=<public_url>` **or** `upload_type=resumable` → push bytes to `rupload.facebook.com` using **`Authorization: OAuth <TOKEN>`**).
  2. Poll `GET /{ig_container_id}?fields=status_code` every `5–10 s` until `FINISHED` (containers expire after `24 h`).
  3. `POST /{ig_user_id}/media_publish` (`creation_id={ig_container_id}`).
- **Quota check:** `GET /{ig_user_id}/content_publishing_limit?fields=quota_usage,config`.
- **Important Meta note:** Facebook Login for Business is required for `rupload` (resumable push without public hosting). Expect occasional `500 / ProcessingFailedError` from `rupload.facebook.com` — wrap uploads in an idempotent retry.
- **Funnel link behavior:** **Captions and comments on Instagram Reels are NOT clickable.** Use the **bio link** (one clean landing page per channel pointing to the latest YouTube episode) + spoken pointer in the last `5 s` (*"el capítulo completo está en el link del perfil / en YouTube como El Umbral"*) + optional **ManyChat/Meta keyword DM automation** later once volume justifies it.

### C. TikTok (Content Posting API v2)
- **Direct Post flow:**
  1. `POST https://open.tiktokapis.com/v2/post/publish/creator_info/query/` (mandatory pre-flight to read allowed `privacy_level` values and account limits).
  2. `POST https://open.tiktokapis.com/v2/post/publish/video/init/` with `post_info`:
     - `title` (caption + hashtags, max `2,200` chars)
     - `privacy_level` (`PUBLIC_TO_EVERYONE` only after audit!)
     - **`is_aigc: true`** (mandatory for synthetic audio/imagery to avoid For You feed suppression!)
     - `source_info`: `source: "FILE_UPLOAD"`, `video_size`, `chunk_size`, `total_chunk_count` (direct upload, no public URL needed).
  3. `PUT` binary chunks to the returned `upload_url`, then poll `/v2/post/publish/status/fetch/`.
- **Critical Audit Gate:**
  - **Before audit:** every upload is forced to **`SELF_ONLY` (private)**, target accounts must be private, max `5` users/24 h.
  - **Passing audit:** TikTok reviews a **demo video of your app UI** proving: no pre-selected privacy default, explicit `is_aigc` toggle, explicit commercial disclosure toggles, dynamic creator-info dropdown, no unauthorized watermarks/links burned into video.
  - **Zero-wait alternative until audited:** upload to the **Creator Inbox (`video.upload` scope)** or keep a lightweight manual batch upload — takes ~30 s/Short in TikTok desktop Studio while audit runs.
- **Funnel link behavior:** **Captions/comments are NOT clickable.** Funnel works through: (1) **Link in bio** (unlocked at `1,000` followers on Personal or Business account — note Business accounts lose some trending music rights, irrelevant for our original ACE-Step audio!), (2) **YouTube account button** directly on TikTok profile (no 1k gate in most regions), and (3) **consistent channel name search prompt** in the last `5 s` (*"búscalo completo en YouTube como El Umbral"*).

---

## 3. Meta App Review — What You Actually Need for Your Own Channels
- Create **one** Meta Developer App (type: *Business*) + **Meta Business Portfolio** holding all channel Pages and linked IG Professional accounts.
- **Shortcut for your own Pages/IGs (zero public App Review needed initially?):** while in **Development Mode**, Page/IG admins added as **App Developers/Testers** can call `video_reels` and `media_publish` immediately! Posts created by a Tester/Admin may need **Live Mode** (`pages_manage_posts` + `instagram_business_content_publish` Standard/Advanced Access) so posts are visible to the public — double-check visibility from an incognito browser on the very first smoke post.
- **Long-lived tokens:** exchange short-lived user token (`1 h`) → long-lived user token (`60 d`) → **non-expiring System User Token** inside Business Manager (recommended so automation never silently breaks every 60 days!).

---

## 4. Recommended Self-Contained Rollout in `channel-studio`

1. **Single export fits all 4 platforms (`AGENTS.md §8`):** `9:16`, `1080×1920`, `30 fps`, H.264/AAC (or H.265 where verified — **note: stick to H.264 MP4 for Meta/TikTok upload compatibility!**), **`85–88 s`** (`≤ 90 s` clears FB Reels API; `> 60 s` clears TikTok Creator Rewards; clears YT Shorts & IG Reels).
2. **Stage 1 (Fastest ROI, 1 day):** **Facebook Reels + Instagram Reels** via a single `tools/publish_meta.py` socket (`workers/meta.md`), using **System User Token** stored in gitignored `config/tokens/` (never in repo/catalogs), with **`is_ai_generated=true`** always on.
3. **Stage 2 (No-wait TikTok):** publish to **TikTok** using `video.upload` (Inbox draft) immediately, and submit **Direct Post audit** only if manual clicking (3 Shorts/episode = ~90 s/week) becomes real friction.
4. **Stage 3 (Funnel copy per platform inside `publication.json`):**
   - **YouTube Shorts:** manual native *Related video* link to the long episode.
   - **Facebook Reels:** full episode YouTube URL in the **first comment** (or caption), plus short hook CTA.
   - **Instagram Reels:** *"Video completo en el link del perfil"* + single landing link per channel pointing to latest episode / playlist.
   - **TikTok:** YouTube profile button + *"Búscalo en YouTube: <nombre del canal>"* spoken/on-screen pointer in the last `5 s`.

> **Important guardrail:** keep `H.264` MP4 (`yuv420p`, `aac 48kHz`) for Meta/TikTok Shorts even though YouTube accepts `H.265 NVENC` — Meta's `rupload` transcoder is markedly more reliable with H.264.
