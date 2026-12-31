# agent-sprite-forge — real audit (evidence-backed)

**Date:** 2026-12-28  
**Scope:** investigative audit + local real run (no paid API keys, no global installs).  
**Rule:** zero memory claims; facts below come from cloned source, command output saved under `evidence/`, and the measured google-flow note in `workers/google-flow.md`.

## Evidence layout (rule 11)

- `tests/e2e/agent-sprite-forge/.gitignore` → `evidence/` (gitignored)
- `evidence/repo/` — cloned source (gitignored)
- `evidence/runs/doctor-noexec.json` / `.stderr` / `.exit` — `forge_doctor.py --json --no-exec`
- `evidence/runs/resolve-image2.json` / `resolve-video2.json` — `route_media.py resolve --kind {image,video}` (real output)
- `evidence/runs/pixel-reduce-char.stdout` / `.exit` — real deterministic run (rejected: no clean grid)
- `evidence/runs/pixel-reduce-char-forced/` — real forced deterministic run + `pixel-reduce-qa.json` (lossy)

## Source (cloned, inspected)

- Repo: `https://github.com/0x0funky/agent-sprite-forge.git`
- Cloned to: `tests/e2e/agent-sprite-forge/evidence/repo/` (`--depth 1`)
- Commit (HEAD): `76e432ef1901038731ef4404508fe63ab9468342`
- Commit date (iso): `2026-12-28 21:37:57 +0800`
- Commit subject: `ASF 1.1.3: eight small repairs, sent in by five people`
- License: `MIT` (`LICENSE`, "Copyright (c) 2026 0x0funky", MIT permission notice)

## What it is (literal README claims)

README (`README.md`, 246 lines) describes it as:

> "Agent Sprite Forge" / "Agent skills that turn a request into 2D game art: characters, moves, maps, and whole games you can play in the browser." (README lines 1-10)

> "For Claude Code, Codex, Grok and Antigravity. <a href=\"#one-ai-subscription-is-enough\">One AI subscription is enough</a>, and you need no API key." (README line 16)

> "**2. Open a new session** and say what you want. The agent paints with the Codex, Antigravity or Grok CLI you are signed in to; [API keys](./docs/routes-and-keys.md#setting-api-keys) are optional." (README line 102)

> "1. **You say what you want.** ... 2. **An AI draws it**, the one you already have. You approve the first picture before anything is built on it. 3. **Tools measure and mend**: background, pixel grid, size, colours, timing, feet that must not slide. Only the bad drawing is painted again. 4. **You get files for your engine**: PNG frames and sheets with timing, Aseprite, Godot 4, WebM and MP4 for the web, Tiled and LDtk for maps, one HTML file for a playable page." (README "How it works")

## What it actually does (code/doc audit)

- **Type:** agent-skill toolkit / orchestration pipeline (not a single local image generator). It ships skills (`generate2dmedia`, `generate2dsprite`, `generate2dmap`, `video2dsprite`, `codeart2d`) with Python scripts.
- **Generation backend:** routes image/video requests through `skills/generate2dmedia/scripts/route_media.py` (real code). Order (docs/routes-and-keys.md): (1) **API** keys (OpenAI, Google Gemini, xAI, BytePlus/Seedream-Seedance, fal.ai) — "The key is your consent, so there is no per-call question"; (2) **Local CLI** signed-in Codex/Antigravity/Grok (uses subscription quota, never an API key); (3) **codeart2d** fallback only when no route exists / asked.
- **Image models/providers declared (capabilities/routes docs):** OpenAI GPT Image (`gpt-image-*`), Google Gemini image models, xAI Grok Imagine, BytePlus Seedream (edit/generate), fal.ai reference edits (Nano Banana 2/Pro, Seedream 5, GPT Image 2); video: xAI, BytePlus Seedance, fal.ai (Kling v3, Veo 3.1, Luma, MiniMax, Wan, Vidu, LTX). (See `docs/routes-and-keys.md`, `skills/generate2dmedia/references/capabilities.json`.)
- **Transparency/alpha:** the router supports `transparent` requests; `capabilities.json` records per-model `transparent_bg` (`native` / `i2i_only` / `none`). Code (`media_providers.py`) enforces: if requested transparent and model lacks native transparent bg → refuses ("has no native transparent background; prompt a flat key colour and key it"). This is model-dependent, not a guaranteed local alpha matte.
- **Animation:** sprite-sheet/frame/motion pipeline (frame assembly, timing, pixel reduce/grid, engine export, video2dsprite, etc.). Not a single "generate animated sprite from text locally" model; it orchestrates AI-generated frames/clips plus deterministic post-processing.
- **Local deterministic tooling present (real, runnable):** pixel reduce/grid/quantize, palette/matte, sheet QC, engine export, codeart2d (SVG rasterization needs `resvg-py` extra). These process images locally; they do not generate the art from scratch.

## Dependencies / install / cost / limits (evidence)

- Python deps (repo): `requirements.txt` = `numpy>=1.26`, `Pillow>=10.1`, `scipy>=1.11`; `requirements-codeart.txt` adds `resvg-py>=0.5,<0.6`; dev adds pytest/PyYAML/jsonschema. (Exact files read.)
- No API key required *only if* a supported signed-in local CLI route is available (Codex/Antigravity/Grok). Otherwise API keys or no-route fallback.
- Cost/limits (docs): "Every call, paid or local, is a line in `<project>/.forge/ledger.jsonl` with its estimate..." "There is no cap unless you set one: `--budget-usd`, `--max-calls`, `FORGE_MAX_PAID_REQUESTS`, and `FORGE_SESSION_IMAGES` / `FORGE_SESSION_VIDEOS` for the local routes." (docs/routes-and-keys.md). So default = **no hard spending cap** unless configured.
- Local CLI route uses subscription quota (not API key) but is still external/service-backed; not offline local inference.
- Video clips "published without audio"; moderation refusal / outcomes that may have cost money are not retried on another route (routes-and-keys.md).

## Real runs (no paid API keys, no global installs)

Environment: Python 3.14.10 (`/usr/bin/python3`), Pillow 12.3.0, numpy 2.4.6, scipy 1.18.1 (satisfy requirements). No venv/global install performed.

### Run A — doctor (no-exec)

Command: `python3 skills/generate2dmedia/scripts/forge_doctor.py --json --no-exec`  
Exit: 0. Overall: `OK`. Key checks (from saved JSON):
- `python.version OK`; deps numpy/Pillow/scipy OK; `deps.resvg-py MISSING` (codeart2d SVG render only).
- `ffmpeg UNKNOWN` (found on PATH; version not read with `--no-exec`).
- `media.api.{openai,gemini,xai,byteplus,fal} MISSING` (no keys configured).
- `cli.codex MISSING`, `cli.grok MISSING`, `cli.agy OK` (`version not read at ~/.local/bin/agy`).
- `route.antigravity-cli:image_gen UNKNOWN` ("PRESENT: no proof for this version").

### Run B — route resolve (real)

Command: `python3 skills/generate2dmedia/scripts/route_media.py resolve --kind image`  
Real JSON output (saved `evidence/runs/resolve-image2.json`):
```json
{"status":"ok","kind":"image","route":"local:antigravity-cli","label":"Antigravity (local CLI)","order":["api:openai","api:gemini","api:xai","api:byteplus","api:fal","local:codex-cli","local:antigravity-cli","local:grok-cli"],"available":["local:antigravity-cli"],"skipped":["api:openai: no OPENAI_API_KEY in the environment or the user config file","api:gemini: no GOOGLE_API_KEY or GEMINI_API_KEY in the environment or the user config file","api:xai: no XAI_API_KEY in the environment or the user config file","api:byteplus: no ARK_API_KEY in the environment or the user config file","api:fal: no FAL_KEY in the environment or the user config file","local:codex-cli: Codex CLI is not installed (not found on PATH)","local:grok-cli: Grok Build CLI is not installed (not found on PATH or in $GROK_HOME/bin)"]}
```

Command: `python3 skills/generate2dmedia/scripts/route_media.py resolve --kind video`  
Real JSON output (`evidence/runs/resolve-video2.json`):
```json
{"status":"no-route","fallback":"codeart2d","kind":"video","requested":"auto","skipped":["api:xai: no XAI_API_KEY in the environment or the user config file","api:byteplus: no ARK_API_KEY in the environment or the user config file","api:fal: no FAL_KEY in the environment or the user config file","local:grok-acp: Grok Build CLI is not installed (not found on PATH or in $GROK_HOME/bin)"]}
```

### Run C — deterministic local processing on real RGBA asset (no API/quota)

Asset (real, existing): `channels/el-umbral/el-silbon/shorts/s1/layers-test/char-silbon.png` — `PNG image data, 1530 x 2720, 8-bit/color RGBA, non-interlaced` (6689472 bytes; Pillow: `(1530, 2720) RGBA`). This is the kind of nano3 RGBA layer our google-flow note measured.

Command (real): `python3 repo/skills/generate2dsprite/scripts/pixel_reduce.py --input .../char-silbon.png --output-dir runs/pixel-reduce-char --upscale 4 --max-period 16`  
Result (exit 1, captured): 
`error: no clean grid in char-silbon.png: best period 2 phase (1, 1), score 0.045 (needs >= 0.5), uniformity 0.886 (needs >= 0.9); it is not a scaled pixel-art image. Use --force (best with --period N) to reduce it anyway; the result is lossy`

Forced run (real, produced output): `... pixel_reduce.py --input .../char-silbon.png --output-dir runs/pixel-reduce-char-forced --period 10 --force --colors 32 --upscale 4`  
Output JSON: `{"status":"warn","output":"runs/pixel-reduce-char-forced","metadata":"runs/pixel-reduce-char-forced/pixel-reduce-qa.json","palette":"runs/pixel-reduce-char-forced/palette.json","images":[{"file":"char-silbon.png","period":10,"logical_size":[152,271],"forced":true}]}` (exit 0).  
QA (real, from `pixel-reduce-qa.json`): status `warn`; `grid_clean` warn (period 10, phase [7,9], score 0.006, uniformity 0.272, has_grid false); detected best period 2 score 0.045; `reconstruction_mismatch` warn (0.069218, threshold 0.05); `lost_visible_px` pass (0). `notProven`: "Fractional grids ... not detected"; "grid was forced (--force): the reduction is lossy".

**What this proves:** local deterministic post-processing works on our RGBA asset but (honestly) is a grid-reduction/pixelization tool, not a semantic sprite generator/segmenter and not an alpha generator. No paid API was used.

### Not executed (and why)

- No live image/video generation call (would use external service/quota: Antigravity CLI is present but no proof/auth confirmed by doctor; API keys absent). Task allowed "sin pagar APIs"; a quota-backed generation was not run to avoid unapproved spend/quota use.

## Comparison vs our measured google-flow finding (`workers/google-flow.md`)

Source of truth for "our finding": `workers/google-flow.md` (read 2026-12-28). Literal measured notes used:

> "`gflow capabilities`: video credits balance is readable; image quotas are per-model daily and NOT readable by CLI. Confirm in Flow UI when in doubt."  
> "Nano Banana 3 | BELUGA_THINKING_MED | `nano3` | 150/day | 14 | reserve for hard/hero/consistency shots"  
> "Nano Banana 2.1 | NARWHAL | `nano21` | 400/day (shared with 2 Lite) | 10 | bulk (alt, more refs)" / "Nano Banana 2 Lite | HARBOR_SEAL | `nano2-lite` | 400/day (shared with 2.1) | 3 | bulk default"  
> "Shared pool: nano2.1 + nano2-lite = **400/day combined** (not 400 each). nano3 = **150/day** separate."  
> "Layered 2.5D transparency rule (measured 2026-12-28 on `El Silbón` test Short):"  
> "- `nano2` (`NARWHAL` / Nano Banana 2.1): returns flat **`JPEG RGB`** (`768×1376`, solid white background even when asked for alpha) — **no native transparency**. Use for **backgrounds and full scenes** (`400/day` shared pool)."  
> "- `nano3` (`BELUGA_THINKING_MED` / Nano Banana 3): returns true **native `PNG RGBA`** (`1530×2720`, `66–70%` transparent alpha pixels verified) when prompted explicitly with **`pure transparent alpha background, NO scenery, NO ground, NO fog, NO checkerboard pattern`**. Do **not** ask for chroma green (`#00FF00`) — a chroma-green prompt returned a flat `.jpg`. Use `nano3` for **characters, props and 2.5D foreground layers** (`150/day` pool), composed over `nano2` backgrounds with parallax/mist/lighting in HyperFrames/HTML."

| Dimension | Our measured google-flow (this project) | agent-sprite-forge (audited 76e432e, 2026-12-28) |
|---|---|---|
| Primary purpose | Google Flow socket for image/video generation via `gflow` (MOSS fallback; assets for our channel pipeline). | Agent-skill pipeline to turn requests into 2D game art (characters/moves/maps/playable HTML) + engine exports. |
| Where generation runs | Google Flow UI session via `gflow` CLI (unofficial automation). No API key; uses user's Google session. | External AI models via (a) API keys (OpenAI/Gemini/xAI/BytePlus/fal) or (b) signed-in local CLIs (Codex/Antigravity/Grok). No built-in local image model. |
| Local/offline generation | No (remote Flow). | No for generation (remote API/CLI services). Yes for deterministic post-processing (pixel reduce/matte/sheet/export/codeart). |
| Transparency / alpha (measured vs declared) | **Measured:** nano3 (`BELUGA_THINKING_MED`) = true native PNG RGBA 1530x2720, 66-70% alpha pixels verified (prompted correctly); nano2 (`NARWHAL`) = flat JPEG RGB 768x1376, no native transparency even when asked. | **Declared/model-dependent:** router requests `transparent_bg` only where capability says native/i2i_only; otherwise refuses and tells to key a flat color. Actual alpha depends on chosen provider/model (e.g. GPT Image native per capabilities; many others none). No measured guarantee for our Flow/Nano Banana path. |
| Quotas / limits | **Measured/UI-reported:** nano3 150/day; nano2.1+nano2-lite 400/day shared; not readable by CLI. | No Flow quotas. Limits/cost depend on provider/CLI subscription; ledger tracks calls; **no cap unless set** (`--budget-usd/--max-calls` etc.). |
| Cost | Images count against Flow daily quota (no Veo credits noted for images); video spends Flow credits. No API key. | API routes = paid API usage (keys). Local CLI routes = subscription quota. "No API key" claim holds only with signed-in CLI; not free of external service. |
| Fit for our 2.5D layered Short flow | **Direct fit (measured):** nano2 for RGB backgrounds + nano3 for native RGBA character/prop layers (66-70% alpha) → compose in HyperFrames. Already validated on `el-silbon` asset. | **Indirect/uncertain fit:** could generate sprite assets via other providers/CLIs, but does not provide our measured Flow nano2/nano3 RGBA workflow, quota model, or gflow socket; adds a different pipeline. |
| Reproducible real run here (no paid API) | n/a in this audit (google-flow is our existing worker; measured note already recorded). | Yes: doctor/resolve + deterministic pixel_reduce on real RGBA asset (see runs). No live generation executed. |

## Verdict

**Descartar (for this project's 2.5D layered/alpha asset need). Condicional (only as an external sprite-pipeline reference/toolkit) — not adopt.**

### Why (evidence-based)
- It solves a **different problem** (agent-driven 2D game-art/sprite pipeline + engine exports) than our measured need (reliable native-RGBA layer generation via Google Flow nano2/nano3 with known quotas/behavior).
- It is **not local generation** and not Google Flow/Nano Banana: it depends on external AI providers/CLIs. On this machine, real resolve shows image -> `local:antigravity-cli` only, video -> `no-route`.
- Its transparency is **model-capability dependent** (native/i2i_only/none per provider), not the measured nano3-native-RGBA guarantee we already validated (66-70% alpha). It cannot replace the measured `workers/google-flow.md` rule.
- Default spend has **no cap unless configured** (ledger exists, but cap is opt-in) — operational risk if wired carelessly.
- Real deterministic processing worked on our RGBA asset but confirmed limits (no clean pixel grid; forced reduction lossy) — useful as processing, not as our missing alpha/layer generator.

### Pros
- MIT license; clear docs; recent commit (`76e432ef...`, 2026-12-28 21:37:57 +0800).
- Concrete route/doctor/ledger design; capability gating for transparent bg / refs / video constraints.
- Useful deterministic post-processing tools (pixel reduce/matte/sheet/export) that run locally on real RGBA assets (demonstrated).
- Could be a reference for sprite-sheet/export workflows if we ever need game-engine sprite packaging.

### Cons / risks
- Not a drop-in for our Flow nano2/nano3 layered-RGBA workflow; different backends/quotas/behavior.
- External-service dependency (API keys or signed-in CLIs / subscription quota); no offline generation.
- "No API key" is conditional on CLI subscription; still not local/free compute.
- No spending cap by default.
- Alpha/transparency is not guaranteed; depends on model and can be refused.
- Some local extras missing (`resvg-py`); generation path not verified here (would consume quota/service).

## Bottom line

Keep `workers/google-flow.md` as the source of truth for this channel's measured layered 2.5D image routing (nano2 RGB backgrounds 400/day shared + nano3 native RGBA 150/day, 66-70% alpha). Do **not** adopt agent-sprite-forge as a replacement for that socket. At most, reuse specific deterministic post-process ideas later, behind an explicit decision, with caps on. No `catalogs/`, `agents/`, `workers/`, or channel profile files were modified by this audit.
