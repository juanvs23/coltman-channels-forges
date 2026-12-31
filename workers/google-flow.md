# google-flow — image/video generation (Google Flow)

**Tool:** `gflow` (gflow-cli, https://github.com/ffroliva/gflow-cli) · socket via `tools/gflow/run.sh`
**Status:** unofficial (automates Flow UI with user's own Google session).

**What it does:** generate images (Nano Banana/Imagen) and video (Veo/Omni) on
Google Flow; download/manage media. MCP server (`gflow mcp run`) or CLI.

**Auth:** browser login once (`gflow auth login --browser chrome`) into the local
Chrome profile. No secrets in repo.

**Cost/risk:** video spends Flow credits; images count against a daily quota (no
Veo credits). Subject to Google ToS; UI automation can break; content policy may
block some prompts. Prefer dry-run / `--no-spend` for smoke tests.

**Project role:** optional image source (character/protagonist consistency) and/or
video source. MOSS remains the local fallback. Audio stays local. This is a
replaceable socket — catalogs never name the tool.

## Image quotas & routing (UI-reported 2026-12-20; gflow CLI does NOT read image quotas)

`gflow capabilities`: video credits balance is readable; image quotas are per-model daily and NOT readable by CLI. Confirm in Flow UI when in doubt.

| UI name | gflow model | alias | daily quota (UI-reported) | ref cap | notes |
|---|---|---|---:|---:|---|
| Nano Banana 3 | BELUGA_THINKING_MED | `nano3` | 150/day | 14 | reserve for hard/hero/consistency shots |
| Nano Banana 2.1 | NARWHAL | `nano21` | 400/day (shared with 2 Lite) | 10 | bulk (alt, more refs) |
| Nano Banana 2 Lite | HARBOR_SEAL | `nano2-lite` | 400/day (shared with 2.1) | 3 | bulk default (same quota pool as 2.1) |

**Shared pool:** nano2.1 + nano2-lite = **400/day combined** (not 400 each). nano3 = **150/day** separate.

Routing (goal: MOSS = 0): `nano2-lite` (bulk) → `nano2.1` → `nano3` (hero/retry) → MOSS only on exhaustion/failure. Log model per image in manifest. 1 image/scene; no regen unless defect.
- **Layered 2.5D transparency rule (measured 2026-12-28 on `El Silbón` test Short):**
  - `nano2` (`NARWHAL` / Nano Banana 2.1): returns flat **`JPEG RGB`** (`768×1376`, solid white background even when asked for alpha) — **no native transparency**. Use for **backgrounds and full scenes** (`400/day` shared pool).
  - `nano3` (`BELUGA_THINKING_MED` / Nano Banana 3): returns true **native `PNG RGBA`** (`1530×2720`, `66–70%` transparent alpha pixels verified) when prompted explicitly with **`pure transparent alpha background, NO scenery, NO ground, NO fog, NO checkerboard pattern`**. Do **not** ask for chroma green (`#00FF00`) — a chroma-green prompt returned a flat `.jpg`. Use `nano3` for **characters, props and 2.5D foreground layers** (`150/day` pool), composed over `nano2` backgrounds with parallax/mist/lighting in HyperFrames/HTML.
- **Branding de canal (avatar/banner/portada):** usar **nano3** (alta calidad) cuando haya cuota; no usar lite para estos assets.
- **Thumbnails (siempre):** pedirlos siempre a **nano3** (Nano Banana 3). Nunca usar nano2-lite/nano2.1 para thumbnails; son pieza de CTR y deben salir en máxima calidad. Regla transversal a todos los canales.

## Image budget per video (policy)

- **Max 180 generated images per video** (hard budget; target 120–160). A 30-min ep like Peste Negra used 228 — over budget; split into more HTML/text sections.
- Prefer **HTML/text/layout sections** (typographic cards, timelines, maps, quotes, chapter titles, data figures) rendered by HyperFrames for: intros/outros, transitions, lists, dates/stats, "qué pasó/resultado" recap — no generated image needed.
- Use **generated images** for: scene-setting, characters, key dramatic/historical moments. Use **video clips** sparingly (only when motion adds meaning); video spends Veo credits.
- Per-episode plan must list: total images, which scenes are HTML-only, which need image, which (rare) need video.

## Animation without image-generation models (preferred)

- HTML/CSS/SVG animations rendered by HyperFrames (motion, reveals, kinetic text, counters/timelines).
- Blender (5.2.4 LTS installed) for 3D/infographic inserts (maps, objects, data visuals) rendered to clip — operator tool, not wired.
- Reuse/cut motion from existing footage/assets when licensed/owned.
- Avoid depending on per-frame AI image generation for animation.

## Video generation fallback (quality)

- Default: no AI video unless motion is essential. If needed, prefer Flow Veo (credits). 
- If MOSS/Kling path is considered and quality is insufficient: evaluate **NVIDIA Cosmos** as a higher-quality option (future socket) — decision pending; keep as replaceable socket, never name in catalogs.
