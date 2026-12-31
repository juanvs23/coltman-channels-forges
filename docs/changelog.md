# Changelog

Dated, and honest: failures are entries, not footnotes.

## 2026-12-31 · Factory hardening closed (`9/9` gates green), canvas lint & dynamic platform registry

- **Staging layer, anti-leak & visual fidelity (`tools/compile_visual_prompts.py`, `tools/gflow_batch.py`, `tools/gflow_cast_sheets.py`, `channels/*/layout-contract.yaml`):**
  - Fixed host portrait leakage on non-host shots (`host_assets[0]` was previously attached even when `host: false`) and added hard anti-leak refusal (also blocking `style_ref` from pointing to a host portrait).
  - Removed hardcoded `STYLE_REF` via global mode-aware `tools/gflow_batch.py`; added `tools/gflow_cast_sheets.py` (`nano3` one-time character sheets → `nano21` `i2i` scene reuse).
  - Added immutable English `host_traits` lock (`desde-el-inmaterium`), `rules.require_faction: true`, pre-render `rules.require_all_hosts` check (`dato-a-dato`), and `fidelity: canon | partial | era_social` with mandatory `era_context` for `partial`/`era_social`.
  - Verified visually in `tests/e2e/staging-layer-smoke/` (`5/5 PASS`, zero host leakage).
- **Persistent-canvas deterministic gate (`assets/sfx/animation-map.yaml`, `tools/canvas_lint.py`, `templates/episode/canvas-timeline.example.yaml`):**
  - Enforces minimum beat count, `min_animations_per_minute`, `max_seconds_per_beat`, monotonic `at_s` + `line_id` narration anchor, anti-calco lexical overlap (`≤ 0.55` non-stopword overlap between `on_screen_text` and `narration_text`), and animation-to-SFX compatibility + `±0.25 s` sync against `assets/sfx/manifest.json` (`anchor_mode: cue_at_s` for builds such as `riser`).
  - Wired into `tools/layout_lint.py` (Gate #9 for `persistent-canvas`; Gate #6 `min_plates_long` / `max_seconds_per_plate` restricted to `persistent-scene` so canvas episodes get zero false plate-count failures). Added Gate #10 running `emotion_lint.py` and `narration_lint.py --channel <id>` in `--stage pre-render` when `script/segmented.yaml` exists.
  - Updated `tools/new_episode.py` to scaffold `assets/canvas-timeline.yaml` automatically for `persistent-canvas` channels.
  - Added explicit `default_style` and `canvas_rules` to `en-contexto`, `tecnologia-sin-humo`, and `dato-a-dato` `layout-contract.yaml` (removed redundant `min_plates_long` / `max_seconds_per_plate`).
- **Extensible multi-platform registry & zero-hardcode factory tools (`workers/platforms.yaml`, `tools/export_social_bundle.py`, `tools/dispatch_episode.py`, `tools/publish_episode.py`, `tools/build_short_endcard.py`):**
  - `workers/platforms.yaml` is the single declarative source of truth (`youtube`, `facebook_reels`, `instagram_reels`, `tiktok`, `threads`, `x`, commented `rumble` template).
  - Refactored `tools/export_social_bundle.py` to read short-capable platforms, `max_short_s`, `link_policy`, `ai_flag_field`, `max_caption_chars`, `forbid_url_in_caption`, and `forbid_words_in_caption` dynamically from `workers/platforms.yaml` with hard policy validation.
  - Moved the last two channel hardcodes out of Python into `channels/<id>/layout-contract.yaml`: `disclosure_suffix` (`publish_episode.py`, zero-PyYAML regex read safe under `uv run`) and `short_endcard` (`build_short_endcard.py`, dynamic channel discovery).
  - Added `manifest_integrity` gate in `publish_episode.py` (refuses lone-long without `shorts[] >= shorts_expected`), `shorts_script_lint.py`, `build_short_endcard.py` (`6/6` `1080×1920` RGBA end-cards), `apply_short_endcard.py`, and unified `dispatch_episode.py`.
- **Master verification (`tests/test_factory_gates.py`):** expanded to **`ALL 9/9 FACTORY GATES GREEN`** (`py_compile`, `channel_status` 19/19 READY, `shorts_script_lint`, `compile_visual_prompts`, `publish_episode` integrity, `new_episode` scene+canvas & `layout_lint` wiring, `6/6` end-cards, `canvas_lint`, dynamic `export_social_bundle`).
- **Legacy episode audit (`layout_lint.py --stage pre-upload`):** `pasado-oscuro/paso-dyatlov` is `PASS (0 violations)`; `tecnologia-sin-humo/wireguard-vpn` reports only `missing thumbnail (1280x720)`; older pre-v3 episodes remain flagged for optional remediation after deciding which pilot debt to retire.

## 2026-12-27 · Suite green: `humanize` stage, sockets/profile/rubric guards, and origin-scan pruning

- **Dedicated `humanize` stage across all 6 regimes** (`flows/contract.yaml`, all 6 `flows/regimes/*.yaml`, `agents/humanizer/SKILL.md`, `tests/test_flows.py`): promoted `humanizer` from an inline rule to an explicit stage (`write → humanize → retention`, `9 → 10` stages) across all regimes. Renamed `agents/humanizer/SKILL.md`'s `## Inputs (only what is given)` section to `## World`, `## Hard constraints (project contract)` to `## Guard`, and set `stage: humanize`.
- **Sockets guard aligned** (`tests/test_sockets.py`, `workers/music.md`): declared `blender`, `blender-mcp`, `gflow`, `hyperframes-cli`, `hyperframes-registry`, `nano2-lite`, and `nano2.1` in `BANNED`; removed backticks around catalog name `epica-estridente` in `workers/music.md` so it is not misclassified as a tool.
- **Profile schema and guide aligned** (`schemas/profile.schema.json`, `channels/profile.guide.yaml`, `tests/test_profile_shape.py`): closed `format` with `additionalProperties: false` and its 6 declared keys (`one_story_per_chapter`, `arc`, `structure`, `duration_target_min`, `duration_range_min`, `image_budget_max`); documented `narrator.pace_band`, `branding`, `adapters`, and `format` as commented optional blocks in `channels/profile.guide.yaml` and `OPTIONAL_COMMENTED`.
- **Segmenter handoff test updated to match the contextual emotion contract** (`tests/test_oficios.py`): updated the two dialogue-intent assertions to match `AGENTS.md` §9 and `agents/segmenter/SKILL.md` (dialogue may carry its own authored semantic emotion, never narration `music`/`visual` intent).
- **Rubric and origin-residue tests tightened** (`tests/test_laws.py`, `.gitignore`): excluded vendored skill trees (`tools/cinema-skills`, `tools/agent-skills`, `tools/humanizer`) from `test_there_is_exactly_one_rubric`; pruned ignored/runtime directories (`__pycache__`, `.venv`, `models`, `cache`, `node_modules`) in `test_no_live_surface_names_the_origin` so it no longer scans `tools/sfx-tagger/.venv/`; ignored `.cache/`, `*.log`, and `*.stderr` in `.gitignore`.

## 2026-12-25 · Dato vs Dato: voices, electronic beds, SFX, visual spec, and transversal `verifier` / `humanizer` / `facts-dual-writer`

- **New transversal `verify` stage across all 6 regimes** (`agents/verifier/SKILL.md`, `flows/contract.yaml`, all 6 `flows/regimes/*.yaml`, `AGENTS.md` §2/§9): promoted from `fact-verifier` to `verifier`. Audits validity and traceability between `research` and `write`, logs mechanical traceability fixes in `fixes[]`, detects gaps, and routes missing-source fixes back to acquisition + `researcher` (max 1 retry). Reinforced no-memory rule for both `researcher` and `verifier`. Updated `tests/test_flows.py` (`8 stages → 9 stages`, contract change requested by operator; `17/17 OK`).
- **Transversal `humanizer` rule** (`AGENTS.md` §2/§9, `agents/humanizer/SKILL.md`): mandatory `rewrite`-mode pass before delivering or segmenting any script across all regimes without altering facts, claims, locators, gaps, structure, or roles. Added Spanish AI-calque guidance (e.g. *«matiz honesto»* → *«allí está el detalle»*).
- **New alternate dual-voice writer** (`agents/facts-dual-writer/SKILL.md`, listed in `tests/test_oficios.py` `OUTSIDE_FLOW`): supports any two-voice educational contrast (`myth_vs_evidence`, `intuition_vs_mechanism`, `hypothesis_a_vs_b`, `doubt_vs_fact`) while preserving `dramatisation: may_not`; leaves `facts-writer` untouched for single-voice channels.
- **Dato vs Dato audio approved & validated** (`python3 tools/validate.py dato-a-dato` → OK; `brief.py` → `_unresolved_names: []`):
  - Voices: `dato-narradora` (female `DATO`, v2/take-4, ref 218.1 Hz / rendered 212–221 Hz) + `dato-mito` (male `MITO`, v1/take-3, ref 149.0 Hz / rendered 129–139 Hz), cataloged in `catalogs/voices/` and mapped in `workers/voice-slugs.yaml`; 6 extra designed voices banked under `voice-forge` tag `reserve` (`channels/dato-a-dato/branding/audio/voice-bank.md`).
  - Music: both soft-electronic styles approved (`catalogs/music-styles/electronica-downtempo.yaml` default `LRA 7.9`, `electronica-suave-4x4.yaml` secondary `LRA 12.9`; `bed_db: -6`, `music_gain_db: -10.46`, `status: approved`), captions documented in `workers/music.md`.
  - SFX (promoted to factory): 19 bundled Pixabay Content License effects moved to global `assets/sfx/` + `catalogs/sfx/` (`python3 tools/load.py sfx <name>`) + `tools/sfx_mix.py` + `workers/sfx.md` + `tests/test_sfx_mix.py` (`PROVENANCE.md` updated). `channels/dato-a-dato/assets/sfx/` retains only its semantic `sfx-map.yaml` (no duplicate MP3s).
- **Dual-voice & SFX/3D chain alignment** (`tools/narration_lint.py`, `tests/test_narration_lint.py`, `agents/retention/SKILL.md`, `agents/segmenter/SKILL.md`, `agents/assembler/SKILL.md`): added `CONTRAPARTE (id):` and `scene_text()` (`turns[]`) support to word-count/CTA linting and retention; allowed framing counterpart `dialogue` turns to open a contrast scene in `segmenter` (keeping `planning.anchors` intact); added optional `tools/sfx_mix.py` and 3D insert clip steps to `assembler` without naming tools.
- **Dato vs Dato visual/motion spec v2 & 1:1 3D engine benchmark** (`channels/dato-a-dato/branding/visual-motion-spec.md`, `roadmap.md`, `templates/threejs/hf-smoke/renders/three-smoke.mp4`, `sismos-triangulo-de-la-vida/blender/bench_10/`): 3-layer system (`AIRE` constant + `AMBIENTE` thematic cutaway + `MOMENTO`), `145–160 wpm`, `8–12 min` long / `50–70 s` Shorts. Measured 1:1 (`1280×720`, same animated scene): Three.js WebGL2 + `THREE.Box3` in HyperFrames rendered **150 frames in `5.6 s`** (`8.40 s` CLI, `2.8 MB` H.264 MP4, brand hex `L1 = 1`, clean wedge alpha, Intel iGPU ANGLE RPL-P) vs Blender 5.2.4 LTS `EEVEE Standard` **10 frames in `69.40 s`** (`6.95 s/frame` warm, `nvidia-smi 0%`, `7.04 MB` PNGs, hex `L1 = 0`, stipple on alpha, projected `~1,043 s` / `~17.4 min` for 150 frames — **`~186×` slower**). Official decision: **Three.js + `THREE.Box3`** (+ `.glb` CC0, `RoundedBoxGeometry`, Rapier WASM on demand) for all scoped 3D/animation; Blender reserved for extreme modeling/heavy sims; Godot 4 out for now; raw WebGPU discarded. Caught HyperFrames render gotcha: `check`/`snapshot` follow out-of-project symlinks, `render` blocks them (`404` silent blank canvas) — use local copy/hardlink (`ln`) inside `<episode>/assets/vendor/`. Synced Pilot #1 `episode-plan.md`.
- **Transversal context-aware semantic emotion contract (`AGENTS.md` §9, all 6 writers, `agents/segmenter/SKILL.md`, `tools/emotion_lint.py`, `tests/test_emotion_lint.py`):** replaced flat per-scene/channel emotion habits with **per-line event + perspective/context** (`emotion_context`) for both `narration` and `dialogue` speakers (e.g. a villain's death may be relief for victims vs grief for family). `tools/emotion_lint.py` enforces valid closed axes, ceiling (`≤ 0.60`), per-speaker ramp (`max_step ≤ 0.25`, bridge `≤ 0.15`), and requires explicit `emotion_context` before allowing `happy` on loss/tragedy lexicon (never naive keyword banning). Extended the same contextual rule to **background music beds** (no upbeat/bright underscore under loss/tragedy spans; crossfade to sober/muted bed).
- **Universal multi-platform Shorts standard (`AGENTS.md` §8, `docs/roadmap.md` `M7`):** set `85–88 s` (`≤ 90 s` max, self-contained, pointing to channel) across all channels based on verified 2025–2026 platform limits (Facebook Reels API `90 s`, TikTok Creator Rewards `> 60 s`, YouTube/Instagram discovery `≤ 180 s`, Threads `≤ 300 s`, X). Scheduled **`M7`** in `docs/roadmap.md` for multi-platform publishing expansion.
- **Transversal animated visual-kit preview rule (`AGENTS.md` §9) + Dato vs Dato `P0.3` kit:** every channel maintains reusable components under `channels/<id>/templates/components/` with a deterministic `preview.html` featuring a **floating (`position: fixed`) Play/Pause + progress slider dock** (zero GPU) before assembling episodes; shared modules enter `<episode>/composition/assets/` via hardlink/copy (never out-of-project symlinks). Created `dato-a-dato/templates/components/` (`tokens.css`, `components.css`, `svg-kits.js`, `box3-guard.js`, `preview.html`, `README.md`) and reusable `templates/build_pilot_composition.py` (`1920×1080 @ 30 fps`).
- **Dato vs Dato Pilot #1 (`sismos-triangulo-de-la-vida`) dual-voice script, real audio & root fix in `voice-forge` (`--trim`):**
  - Script chain verified green end-to-end (`script.json` → `humanizer` → `retention.json` → `segmented.yaml` → `narration_lint.py` `0 violations` → `guion.py --cast MITO=dato-mito` `1,141` words, `107` lines: `90` `dato-narradora` + `17` `dato-mito`). Fixed 10 spoken/TTS issues (removed `MBIE` acronym from voice, replaced *«colapso en torta»* → *«derrumbe plano, piso sobre piso»*, smoothed forced commas).
  - Rendered real audio via `voice-forge` (`IndexTTS-2.5`) + seamless crossfade-looped `electronica-downtempo` bed + `39` semantic SFX cues (`tools/sfx_mix.py`): `audio/episode-master.wav` (`8:42.00` / `521.92 s`, `-17.90 LUFS`, `TP -2.78 dBTP`, `LRA 3.90 LU`), plus `timings.json`, `subtitles.srt`, and `listen.html`.
  - **Root-cause audio bug fixed for ALL channels:** operator caught an audible artifact right after *«completo.»* (`line-0006.wav`: `1,080 ms` of `-90 dB` silence + `40 ms` `pk=0.263` EOS pop). Scanning all `107` fragments exposed `34/107` affected lines (`28.13 s` dead silence + pops up to `pk=0.619`). Root cause: `voice-forge`'s `FfmpegSilenceTrimmer` only trimmed outer edges, stopping at the EOS pop. Cleaned all `34` fragments (`REMAINING_BAD=0`), re-mixed master (`dato-narradora` true articulation rose `139.8 → 149.4 wpm`), AND patched `/mnt/1TB/IA/voice-forge/src/voiceforge/adapters/secondary/ffmpeg_trimmer.py` (`_strip_trailing_eos_pop`, single `-48 dB` zero-deadband threshold, `math.ceil`) with 4 unit tests in `tests/unit/test_ffmpeg_trimmer.py` (`13/13` pytest passed in `0.51 s`).
  - **Dato vs Dato official voice pair selected via `voice-forge review-audition` (2026-12-25):** recorded in `candidates-v3/dato-mito-v3/ear-labels.json` (`status: completed`): **`DATO` (female)** → `res-f-joven-gruesa-152` (`v3/take-5`, young thick engaging voice), **`MITO` (male)** → `res-m-protagonista-98` (`v3/take-1`, mid-thick protagonist voice), wired through the single entry point `workers/voice-slugs.yaml` (`dato-narradora` / `dato-mito`), **zero EQ**. Prior `dato-narradora` (`v2/take-4`), `dato-mito` (`v1/take-3`), and `dato-mito-v3` (`v3/take-4`) remain untouched in `voice-forge` alongside `res-m-suave-219` (`v3/take-2`) and `res-f-madura-163` (`v3/take-3`). Full Pilot #1 audio re-rendered clean with the patched deadband-free `FfmpegSilenceTrimmer`.
- **Reusable Range-capable audio review tool (`tools/audio_review.py`, `tests/test_audio_review.py`):** replaced `python3 -m http.server` (which lacked `Accept-Ranges: bytes` / HTTP `206`, breaking `<audio>` seeking on large WAVs) with a reusable factory player usable on any episode (`python3 tools/audio_review.py <episode-dir> [--open]`) featuring live `206 Partial Content` seeking, track switcher (`master` / `voice+music` / `voices`), scene & acronym/term jump buttons, `Space` play/pause, per-line category+note persistence (`POST /api/flags` → `audio/review-flags.json`, atomic write), and a **Finalizar revisión** button (`POST /api/finish`) that marks review completion and flags recurring systemic patterns (`>= 2` hits in the same category).
- **Emotion prosody calibration, `prosody-check`, & sober D-minor bed (2026-12-25):**
  - Diagnosed flat Pilot #1 emotions via `infer_v2_5.py` (`emovec = alpha * emo_vec + (1 - alpha) * ref`) and `F0` scan across all 107 lines (`null 1.84 st` vs `happy@0.19 1.97 st`, `+0.13 st` inaudible). Compared against `pasado-oscuro` (`peste-negra` directs `100%` of lines, `med 0.25 / max 0.38`, `85.8 Hz` melancholic vs `99.1 Hz` angry) and ran controlled A/B tests (`0.35–0.50` vs `null`).
  - Operator approved **`happy: 0.40`** baseline for `dato-a-dato` (`160.3 wpm`, `164.6 Hz`, `2.96 st`) with all `107/107` lines directed (`happy: 54`, `calm: 26`, `surprised: 12`, `sad: 9`, `afraid: 6`, `null: 0`). Updated `tools/emotion_lint.py` contract to allow same-family compatible pairs (`happy↔surprised`, `sad↔melancholic`, `*↔calm`) within `max_step ≤ 0.25` while keeping `min ≤ 0.15` bridges mandatory for valence switches (`tests/test_emotion_lint.py`, `3/3 OK`).
  - Added zero-bloat **`voice-forge prosody-check <manifest.json> [--script guion.yaml] [--json]`** (`adapters/primary/prosody_check.py`, `tests/unit/test_prosody_check.py`, `3/3 passed`), measuring `med_f0_hz`, `std_st`, `p90_10_st`, `wpm`, `cps`, `db_std`, `jitter_pct`, `shimmer_pct`, and `zcr` relative to each speaker's baseline with `FLAT_EMOTION` / `EXTREME_PITCH_JUMP` / `HIGH_AROUSAL_ON_SAD` flags.
  - Generated **`electronica-sobria-60s.wav`** (`D minor`, `72 BPM`, `-18.03 LUFS` vs `-17.99 LUFS` `electronica-suave-b` `D major`) for `2.5 s` equal-power crossfades over `L050–L055` and `L083–L089`.
- **Self-contained `AST + CLAP` SFX indexer & permanent Dato vs Dato cast (2026-12-25):**
  - Built `tools/sfx-tagger/` (`index_sfx.py` + `search_sfx.py`; `MIT/ast-finetuned-audioset-10-10-0.4593` + `laion/clap-htsat-unfused`, weights/cache/venv strictly inside `tools/sfx-tagger/`, gitignored). Indexed **778 SFX** (`754` Mixkit from `agentic-channel-system` + `24` bundled, zero duplicated MP3s) in `251.2 s` on RTX 4060 → `catalogs/sfx/sfx-library-index.json` + `tools/sfx-tagger/cache/clap-embeds.npz`.
  - Replaced 4 synthetic foley placeholders in `assets/sfx/` with AST+CLAP-selected real Mixkit recordings (`quake-rumble.mp3` ← `war__461.mp3`, `wood-creak.mp3` ← `church__187.mp3`, `object-crash.mp3` ← `transport__2757.mp3`, `glass-break.mp3` ← `sword__2790.mp3`; kept `fall-whistle.mp3` CLAP `0.627`). Updated `assets/sfx/manifest.json`, `assets/sfx/CREDITS.md`, and `channels/dato-a-dato/assets/sfx/sfx-map.yaml`.
  - Permanent `dato-a-dato` cast locked via `workers/voice-slugs.yaml`: **`DATO`** (`res-f-joven-gruesa-152`, `v3/take-5`) + **`MITO`** (`dato-mito-v3`, `v3/take-4`; re-rendered only the `17` `MITO` lines, `EOS_BAD = 0`, flat gain `+2.15 dB` zero EQ → `-18.19 dB` vs `-18.18 dB`). Remixed `episode-master.wav` (`510.05 s`, `-17.99 LUFS`, `TP -3.16 dBTP`, `LRA 5.00 LU`). Created cel-shaded cutout rig v2 (`templates/components/character-rig.js` + `character-preview.html` + `demo-dialogue.wav`/`demo-lipsync.json`) and documented the host-presence/editorial-logo rule in `channels/dato-a-dato/branding/visual-motion-spec.md` §5.
- **Dato vs Dato Pilot #1 (`sismos-triangulo-de-la-vida`) DELIVERED (ready for private review, 2026-12-25):**
  - Final long-form (`1920×1080 @ 30 fps`, `510.07 s` / `8:30.1`, `47` SFX cues incl. `8` foley-synced events, real 30 fps RMS lip-sync, `character-rig` §5, org badges + neutral *Cruz Roja*, `Three.js + Box3` cutaway, `hyperframes check` `OK: True` with `0` runtime/layout/contrast/craft/audio errors): `renders/pilot-master.mp4` (`139 MB` H.264 8M) → `renders/pilot-delivery.mp4` (**`48 MB` HEVC NVENC `cq 23`**, `aac 48 kHz` stereo).
  - Thumbnail: `thumbnail/thumb-1280x720.png` (`637 KB`, visually verified).
  - SEO & private upload draft: `seo-metadata.md` (exact chapters `00:00`–`07:35`, `uses_ai: true`) + `publication.json` (`privacy: private`, zero auto-upload). *(Flagged pre-existing leftover Warhammer text in `tools/publish_episode.py` line 63 `AI_DISCLOSURE` — override before uploading.)*
  - 3 self-contained vertical Shorts (`1080×1920 @ 30 fps`, HEVC NVENC `cq 23`, `happy: 0.40` base, permanent cast + RMS lip-sync, all `> 60 s` & `≤ 90 s`): `short-1-delivery.mp4` (`84.3 s`, `17.9 MB`), `short-2-delivery.mp4` (`85.4 s`, `18.9 MB`), `short-3-delivery.mp4` (`80.2 s`, `17.4 MB`). Reusable builder: `channels/dato-a-dato/templates/build_short_composition.py`.
- **Dato vs Dato v3 engine promoted (9:16 Shorts + native 16:9 long-form blueprint, 2026-12-25):**
  - Built `channels/dato-a-dato/templates/build_short_audio.py` (outer dead-air trim `rms > 0.015`, tightened `280–460 ms` pauses, RMS-valley `audio/words.json` karaoke timings, contextual bright/sober dual bed, `0.35 s` dry pre-reveal drop, `riser` build, `18` SFX incl. `wood-creak` on adobe; zero voice EQ). `Short 1` trimmed `1.94 s` dead air (`line-0004.wav` trailing blips) → `83.70 s`.
  - Upgraded `templates/build_short_composition.py` to v3 (`cinema-motion.js`, §5 full-screen evidence / `soloM` / `soloD` / `duo`, word-by-word karaoke captions, dedicated props for `L04`/`L06` fixed `ONDA S`/`L07`/`L08` falling hazards/`L09` hero `61%/42%`/`L12` cracking adobe, official `usgs.svg` + `fema.svg` + neutral *Cruz Roja*, 3 scene-mood backdrops). Operator approved **`Short 1 v3`** (`short-1-delivery.mp4`, **`28 MB` HEVC NVENC `cq 23`**, `hyperframes check` `ok: True`, `0` errors).
  - Created native 16:9 blueprint `channels/dato-a-dato/templates/build_short_16x9.py` (`1920×1080 @ 30 fps`, single-row top bar, 3-column logos, 2-column adobe split, side-by-side `61%/42%` cards, split host layouts, flanking `duo` around `01/02/03`, single-line widescreen karaoke bar, `hyperframes check` `ok: True` with `0` runtime/layout/contrast/audio errors or warnings). Promoted in `channels/dato-a-dato/branding/visual-motion-spec.md` §6.
- **Dato vs Dato Pilot #1 v2 + Shorts v3 COMPLETED & SCHEDULED on YouTube (2026-12-25):**
  - Upgraded `templates/build_pilot_composition.py` to native 16:9 v3 (`audio/words.json` 1,141 words, `cinema-motion.js`, official `usgs.svg`/`fema.svg` + neutral *Cruz Roja*, 3-angle `Three.js + Box3` `s5`, mood backdrops, fixed `s7` lower-third overlap, `hyperframes check` `ok: True`, `0` runtime/layout/contrast/audio errors). Rendered `pilot-v2-master.mp4` (`507.6 MB` H.264 8M, `5m 02.9s`) → `pilot-delivery.mp4` (**`129 MB` HEVC NVENC `cq 23`**, `1920×1080 @ 30 fps`, `510.07 s`).
  - Built `templates/build_short_s2_s3_v3.py` and rendered **`Short 2 v3`** (`short-2-delivery.mp4`, **`24.7 MB`**, `82.43 s`, P/S race + `usgs.svg`/ShakeAlert + stairs warning + `11` SFX) and **`Short 3 v3`** (`short-3-delivery.mp4`, **`21.0 MB`**, `77.70 s`, adobe/modern/door-slam + `usgs.svg`/ECA + table shield + `14` SFX).
  - Fixed `tools/publish_episode.py`: removed hardcoded Games Workshop text from non-Warhammer channels (`AI_DISCLOSURE_BY_CHANNEL`) and added automatic thumbnail upload (`yt.thumbnails().set`).
  - Uploaded & scheduled privately (operator-authorized, `uses_ai: true`, `containsSyntheticMedia: true`, `category_id: "27"`): long [`xPmJ3m1GUMc`](https://youtu.be/xPmJ3m1GUMc) (TRUE v3 rebuild replacing deleted private `agOSzI4dogc`, `130 MB` HEVC, `2026-12-26T22:00:00Z`, 5:00 p. m. Panamá, `thumb-1280x720.png`), Short 1 [`cbhTklq1vRI`](https://youtu.be/cbhTklq1vRI) (`2026-12-27T22:00:00Z`), Short 2 [`ot_hIxZr60Y`](https://youtu.be/ot_hIxZr60Y) (`2026-12-28T22:00:00Z`), Short 3 [`uzL_c5wYNDc`](https://youtu.be/uzL_c5wYNDc) (`2026-12-30T22:00:00Z`) — all 3 Short descriptions updated to point to `xPmJ3m1GUMc`.
  - Added standing rules in `channels/dato-a-dato/branding/visual-motion-spec.md` §6 (same v3 tools/style, unique episode props/structure; quick `MITO`/`DATO` close-up greeting; research-backed energetic `happy: 0.45–0.52` base; 3–5 light micro-jokes per episode excluding deaths/tragedies).
  - **Episode #2 (`triangulo-de-las-bermudas`) rendered, approved & SCHEDULED on YouTube (2026-12-25):** verified sources (`verifier` `pass_with_gaps`, `USS Cyclops = 306` NHHC, `Draupner 1995 = 25.6 m`, `Flight 19 = 27` lives, `WWF 2013`), `64`-line script w/ greeting + `5` micro-jokes (tragedy sections `s4–s5` untouched/solemn), `0 emotion violation(s)` across long + 3 Shorts, `voice-forge` synthesis + sober bed crossfade (`s4–s5`) + `23` SFX long / `7` SFX each Short, custom props & `thumb-1280x720.png` (`73 KB`). Rendered via `8M → H.265 NVENC cq 23` (`task-2656`, `9m21s`, exit 0, `ffprobe`-verified `hevc`, `30 fps`, `aac 48 kHz` stereo): `ep2-delivery.mp4` (`124 MB`, `1920×1080`, `497.63 s` / `2.08 Mbps`), `short-1-delivery.mp4` (`12 MB`, `1080×1920`, `78.90 s` / `1.19 Mbps`), `short-2-delivery.mp4` (`9.8 MB`, `1080×1920`, `70.70 s` / `1.15 Mbps`), `short-3-delivery.mp4` (`12 MB`, `1080×1920`, `78.27 s` / `1.22 Mbps`). Uploaded privately (`uses_ai: true`, `containsSyntheticMedia: true`, `category_id: "27"`, `task-2697`, `1m22s`): long [`vknMX7FyWn0`](https://youtu.be/vknMX7FyWn0) (`2027-01-02T22:00:00Z`, `thumb-1280x720.png`), Short 1 [`lXa6KPk2tUs`](https://youtu.be/lXa6KPk2tUs) (`03-ene`), Short 2 [`3h6P-4x6yL4`](https://youtu.be/3h6P-4x6yL4) (`04-ene`), Short 3 [`-a93q3JsoR0`](https://youtu.be/-a93q3JsoR0) (`06-ene`), all `17:00 Panamá`. Synced stale `channels/desde-el-inmaterium/roadmap.md` to reflect scheduled Cap 001/002.
- **Honest test suite baseline (unchanged pre-existing failures):** `240/246` unit tests pass; 6 pre-existing unrelated failures remain (`tools/cinema-skills/**/rubric.md`, `humanizer` missing `## World`/`OUTSIDE_FLOW`, `profile.guide.yaml` & `pasado-oscuro` `format.*` drift, and undeclared worker names in `tests/test_sockets.py` `BANNED`).

## 2026-12-24 · Pasado Oscuro branding: «crónica de expediente» (v3) — diferenciación estructural

- **Aprobado por el operador** (2026-12-24) tras revisión visual. Cabos de identidad cerrados en la misma fecha: `catalogs/styles/dark-fantasy-animated.yaml` ya no exige «authentic medieval era» (el anchor se ata a la época que declare la escena — identidad atemporal); `channels/pasado-oscuro/roadmap.md` actualizado (Peste Negra programada 27-dic, estado real y siguiente punto: llevar la v3 a `build_composition.py`).

- Operator critique of v2: it was still a recolor of Desde el Inmaterium — same overlay skeleton (centered card, lower-third band with left accent bar + framed emblem, top-right data card) with paper colors swapped in. Asked for something structurally different.
- New direction: **crónica de expediente** — the channel brand is no longer a HUD over the scene but a printed chronicle laid on top of it. Palette adds a second paper stock (warm `paper #F0E6D2` = leyenda / ember; archival cool `paper_cool #E2E5DF` = registro / slate), `ember_ink #8E5226` for AA-readable warm text (ember raw 2.9:1 on paper is decoration only), `tape #D9C69A`. Blood only in verdict stamps. No gold.
- Typography swapped for differentiation and provenance: **Cormorant Garamond** (OFL 1.1) + **Special Elite** (Apache 2.0), vendored in `branding/fonts/` (latin + latin-ext woff2, licenses: `OFL-cormorantgaramond.txt`, `LICENSE-specialelite.txt`); Arial kept for UI/caption fallback, Arial Black for covers only. Inmaterium uses Cinzel + IM Fell, so the voices don't share glyphs.
- Components (new geometry, not restyled panels):
  - **Portadilla** (chapter card): a full-frame torn paper page (inset ~3%, `clip-path` deckle, grain, −0.7° rotation, `drop-shadow` on wrapper), running header + rectangular stamp, eyebrow, huge Cormorant title, rule+lozenge ornament, italic epigraph, giant Roman-numeral watermark, folio. Covers the scene instead of floating over it.
  - **Recorte pegado** (lower-third): torn paper strip (−1.2°) with translucent tape, emblem printed as a pasted photo (white margin, border, +3.4° tilt, overlapping the left edge), typewriter eyebrow, serif title/italic sub, oval postmark. No band, no left accent bar, no medallion.
  - **Ficha de evidencia** (data card): ruled index card (+1.4°) with red margin line, metal paperclip SVG, typewriter label, stamped Cormorant numeral, italic note, blood verdict stamp (multiply).
  - **Teletipo** ticker: torn strip, exceptional only (per `docs/marquesinas.md`).
  - **Marcapáginas** (short CTA): taped slip with ribbon bookmark and pasted emblem.
  - **Captions**: Cormorant Garamond 600 with two-layer black shadow (per-word SRT system unchanged).
  - Motion notes in `brand.yaml`: portadilla page slide/turn 240–320 ms, recorte settles with slight rotation, stamp press scale 1.15→1 120 ms; children animated, never `.clip`.
- `brand.yaml` → version 3 (`style: cronica-expediente`), `brand-sheet.html` and `preview-mobile-layout.html` rebuilt with local `@font-face`; visual QA at 1400 px and 420 px (renders in `/tmp/opencode/po-v3-*.png`); contrasted checked (ember_ink 5.0:1, slate 5.0:1, ink_soft 8.2:1). `tools/validate.py pasado-oscuro` → OK.
- Supersedes the v2 entry below for current state (v2 paper emblems and the paper palette remain the emblem assets; component skeleton replaced).

## 2026-12-24 · Pasado Oscuro branding: «crónica en papel» (v2) — diferenciado de Desde el Inmaterium

- Operator critique: the first branding pass (`v1`) inherited Inmaterium's *structure* — same "gold hairline over near-black panel" skeleton (void `#0B0A09` ≈ obsidian `#141210`, gold `#C8A86A` ≈ auric `#D4AF37`, left-border panels 3px vs 4px). Same feel, not just same palette.
- New direction, chosen by operator: **crónica en papel**. Pasado Oscuro's own art already carries a stronger identity — black ink linework, cel-shading, warm amber past ↔ cold slate present — so overlays become paper chronicle clippings instead of imperial gold-on-black:
  - `brand.yaml` v2: paper `#F0E6D2` as every marquesina surface, sepia ink `#14110C` for text/borders (2px) with hard offset print shadow; **no gold**; one accent light per piece — `ember #B87843` (leyenda/past) or `slate #45646D` (registro/present); `blood #7A332C` only for seal marks; void just a scene scrim. Typography: Georgia (titles/values), Courier New (labels/folios/dates), Arial (captions/UI), heavy display only in covers. Components: chapter card as expedition page (Courier header + accent eyebrow + folio, Georgia title, double ink+accent rule), lower-third paper band with 9px accent tab + framed emblem print, ticker of paper clippings, postmark stamp replacing the medallion, data card with accent top band. Assigned by narration/theme, never by era.
  - `logos/emblema-{luz,leyenda,archivo,crimen,guerra}-papel-v1.jpg`: 5 new woodcut/engraving impressions on cream parchment (nano3; ember+slate accents, circular postmark ring, no gold); default `luz` = candle + magnifying glass (searching the light). Paper tone matched across the five. Old gold emblems moved to `logos/generated/legacy-oro/`.
  - `brand-sheet.html` rebuilt around the paper direction (hero with avatar/seal, two lights, palette, typography, marquesinas as real-size 16:9 frames + 2 shorts, covers with the real Bathory thumbnail + split rule, emblem row); `preview-mobile-layout.html` rewritten to the same system. All image references resolve; renders clean at 1400 and 420.
- `channels/pasado-oscuro/profile.yaml`: `branding:` block (`path`, `palette`, `marquesinas`) unchanged and valid — validated `tools/validate.py pasado-oscuro` → OK (7 names, styles/moods checked).
- Note: the `dark-fantasy-animated` style anchor still says "authentic medieval era" — inconsistent with the timeless identity (left untouched here; candidate cleanup).

## 2026-12-24 · Pasado Oscuro: timeless identity + fixed format (profile) + channel description

- `channels/pasado-oscuro/profile.yaml`: the channel is **timeless, not "medieval terror"**. The medieval framing came from the first videos chosen (Bathory, peste-negra); the identity is the FORMAT, which never changes, while the era rotates freely (legends, myths, unsolved crimes, serial killers, wars; past → present). Rewrote IDENTITY+SOUL, added a `format:` block (one story per chapter; prologue → three acts → epilogue; arc *leyenda → resolver el mito → consecuencias*; epilogue = what happened after: was the culprit caught, was the hiding place found, what became of the protagonist), and aligned `narrative.arc` (prologue = legend + hook; epilogue = consequences). Validated (`tools/validate.py pasado-oscuro` OK).
- YouTube channel description (`UC5XoxEZfIXD2g43AUcztMYw`) updated via API: removed the unfilled `[SEMANA]` placeholder (no fixed schedule promised — cadence varies, up to 2 videos/week by choice), added the one-story-per-chapter format + "seek the light" framing, swapped theme *Civilizaciones desaparecidas* → *Leyendas y mitos* and `#CivilizacionesPerdidas` → `#TrueCrime` (they fit the dramatic-story format; lost-civilizations is archaeological content). API gotcha: `brandingSettings.channel.description` **silently ignores a partial update** — you must re-send the full `brandingSettings` object (with `id`) for it to take.

## 2026-12-24 · Export weight pipeline (8M master → H.265 NVENC) + never-publish-directly guard

- Measured render weight on grainy 1080p30 content (Desde el Inmaterium cap-002, 60s segments): `-q looks`/CRF16 ~13.2 Mbps, `-q delivery` ~10.9 Mbps (2.3 GB / 28 min), `--video-bitrate 8M` master ~7.7 Mbps (~1.75 GB / 30 min). Film grain is the driver; a bitrate cap is the deterministic lever.
- Re-codec comparison on the same 8M master (RTX 4060): GPU NVENC `hevc_nvenc` 10 s / 38 MB (cq23, ~31% off master, ~6x realtime) vs CPU `libx265` medium 321 s / 15 MB (but CRF22/QP27 softens grain; at matched grain quality the size gap narrows and CPU stays ~32x slower). Decision: **GPU NVENC** for the transversal pipeline (sustainable speed, faithful grain, YouTube accepts H.265).
- Added `tools/recode_h265_nvenc.sh` (master → H.265 delivery, `hevc_nvenc -preset p6 -tune hq -rc vbr -cq 23`, audio copy, `hvc1`+faststart; serialized one-file-at-a-time). Fixed a `pipefail`+`grep -q` SIGPIPE bug in the encoder-availability check.
- `AGENTS.md` §9: two operator guardrails — the 8M→NVENC export pipeline (transversal, all videos; never `-q looks`/uncapped delivery on grainy content; never lower resolution) and never-publish-directly (private/scheduled for review; `publish_at` never past; ≥7 days between long videos unless the operator says otherwise).
- Researched the synthetic-content disclosure: `status.containsSyntheticMedia` IS settable via `videos.insert`/`videos.update` (since 2024-10-30) but is optional and silent — omitting it ships the video undeclared. `tools/publish_episode.py` now sets it from the manifest's `uses_ai` flag at upload, so publisher uploads carry the disclosure pre-set (no more manual Studio toggle for those). `AGENTS.md` §8 updated; yt-studio MCP tools still don't set it (manual toggle remains for those).
- `tools/publish_episode.py`: added `_check_schedule` guard — refuses a past `publish_at` (which would publish immediately) unless `--force-immediate`; missing `publish_at` stays private; dry-run and future dates pass. Verified across five cases.
- Context: cap-001/cap-002 remakes were uploaded with past `publish_at` and went public immediately; operator confirmed the current videos stay as-is and set these rules for future work.

## 2026-12-23 · Shorts safe-zone rules and contact-sheet sampler

- Added 9:16 Shorts safe-zone derivation rules in `craft/platform.md` (re-authored, not cropped).
- Added `tools/contact_sheet.py` to sample poster/midpoint review timestamps from fragment manifests.
- Added `tests/test_contact_sheet.py`.

## 2026-12-23 · PROSE-LINT first slice (brief-vs-text)

- Added `tools/prose_lint.py` (`tools/prose-lint.py` symlink) first slice: detects same-length 1-edit token corruptions vs brief and `no consta` -> `no hubo` status shifts.
- Added `tests/test_prose_lint.py` with the corrupted run D guard (exactly two findings).
- Debt remains open for full brief-exact-block/name-figure/vocab/length checks.

## 2026-12-23 · SRT sidecar export from fragment timings

- Added `tools/fragments_to_srt.py` to export SRT subtitles from authoritative voice-forge fragment timings.
- Added `tests/test_fragments_to_srt.py`.

## 2026-12-23 · Montage timings from voice-forge fragment manifests

- Added `tools/montage_timings.py` to compute assembled-audio global timings (per-line start/end/total) from a voice-forge fragments manifest.
- Added `tests/test_montage_timings.py`.

## 2026-12-23 · narration_lint checks global rate against delivery band

- `tools/narration_lint.py` now checks a script's global pace (words/min, silences
  included) against the delivery pace band when `--channel` is provided.
- Bands anchored to own/reference measurements (Pasado Oscuro global ~140 wpm,
  delivered ~132-139 wpm; reference MP3 global ~140 wpm; Wainschenker sanity):
  slow 62-126, measured 126-160, brisk 160-185 wpm (no exaggerated speed).
- Adds a per-scene local pace guard (`lint_scene_pace`) that flags moments above
  the exaggerated-speed ceiling (185 wpm) using declared scene grouping.
- Added unit tests for delivery-band and scene-pace checks; narration_lint suite green.

## 2026-12-23 · Docs synced to verified repo state

- Synced documentation to the verified state: `tools/narration_lint.py` exists
  (with `tests/test_narration_lint.py`) and covers breathing/sentence-ceiling,
  hook claim, repetition, chapter floor, and plan/CTA checks; the originally
  specified `tools/prose-lint.py` brief-vs-text invariant checker remains
  unimplemented.
- Corrected Pasado Oscuro upload status per operator confirmation (2026-12-23):
  videos were uploaded; prior chapter-structure notes are kept only as
  historical/unverified context, not current upload status.

## 2026-12-18 · The placement rule generalized: every video and its assets live under their channel

Operator correction (2026-12-18): «se esta violando una regla de orden — cada
video y sus assets deben quedar en el canal correspondiente». The rule
codified this morning bound finished videos; La Peste Negra's assets (guion,
narration, fragments — P2 complete) had been staged in `production/peste-negra/`.
The rule now binds every asset from birth: moved to
`channels/pasado-oscuro/peste-negra/` (no date until publication; it takes the
publication date then). `production/` is removed — episode assets are never
staged outside their channel. Codified in AGENTS.md §5, README and
docs/context.md.

## 2026-12-18 · Bathory & 3 Shorts scheduled on YouTube; ready for La Peste Negra

Operator command («colocalos a la fecha por defecto», «sube los shorts y pasa
a la peste negra»):
- **Full video (Isabel Báthory, `prQfzZ0olvI`)**: scheduled on YouTube for
  **Sunday Dec 20, 2026 at 19:00:00-05:00** (`publish_at: 2026-12-20T19:00:00-05:00`).
- **3 Shorts 9:16 (1080×1920) built and rendered**:
  - Built using HyperFrames with blurred 9:16 background + crisp centered 16:9
    frame + per-line subtitles + hook headline + CTA pointer.
  - HyperFrames check: 0 errors, 0 warnings across all three.
  - Renders: `short-1.mp4` (51.6s, 17.3 MB), `short-2.mp4` (49.5s, 15.2 MB),
    `short-3.mp4` (44.0s, 15.9 MB).
- **Uploaded & Scheduled to YouTube via yt-studio**:
  - Short 1: `oy9G1YJ_qLs` (La vampiresa de Csejte) → **Lunes 21-dic 19:00**
  - Short 2: `DJKpN5n0dbY` (El juicio sin la acusada) → **Miércoles 23-dic 19:00**
  - Short 3: `PxBnQHVvRjg` (El baño de sangre no existe) → **Viernes 25-dic 19:00**
  - Tracked in `channels/pasado-oscuro/bathory-2026-12-18/shorts/shorts-publication.json`.
- Bathory funnel is 100% complete. Transitioning to **La Peste Negra** (pipeline P1-P6).

## 2026-12-18 · The shorts law + the AI-disclosure default — researched, codified

Operator directive (2026-12-18): every video must ship with shorts; research
how many and in what order; uploads go out AI-marked by default. Research
(converging 2026 sources): **3–5 shorts per long video** is the band
(koldflux, pubshr, lumiclip, medialeto; vidozen: 2–3 minimum, ten repeats
itself); Metricool 2026 (799,718 videos): ~5 shorts/month correlates with the
most long-form views (8,789 vs 4,364 for none — correlation, not causation),
and 35+/month falls back to no-shorts levels. **Order: long-form first,
always** — each short's Related video link needs its destination (lumiclip,
vidozen); same-day short-vs-long order is empirically neutral (overseeros:
3,953 uploads, 348 matched channel-months, 173 vs 175, median ratio ~1.00x);
then stagger the shorts over the following days (~1 every 1–2 days, inside
~10 — framewizards: release within ten days; pubshr: never batch, never the
launch hour). Official YouTube (blog.youtube, Jul 2026): the Related Videos
link plus a designed CTA are the funnel's engine. Codified in AGENTS.md §8
(the shorts law + the AI-disclosure default) and workers/publish.md (the two
mandatory post-upload steps). The AI flag itself: the YouTube API carries
`status.containsSyntheticMedia`, but the installed yt-studio tools preserve
it and never set it — no tool exposes it, so bathory (`prQfzZ0olvI`) needs
the Studio toggle by hand, recorded as an honest gap. The bathory shorts
feature: `odd/tasks/shorts-bathory-funnel.md` — 3 shorts (the profile's
declared ratio, inside the researched band), 9:16, private-first, staggered
after the long-form goes public.

## 2026-12-18 · bathory pushed to YouTube — private, `prQfzZ0olvI`

Operator decision («hazlo, súbelo»), the first real push through the documented
seam: `tools/publish.py --mode stage` packaged the episode (private-first,
chapters from the scene starts, schedule proposal dom 2026-12-20 19:00
America/Bogota — a proposal, not a commit), then the yt-studio MCP pushed:
`youtube_upload` (1002.1 MB in 126.4 s, category 27 education, language es,
16 tags, chapters in the description) → **video id `prQfzZ0olvI`**, and
`youtube_set_thumbnail` (1280×720, 913 KB). The `video_id` was written back
into `publication.json` (`status: published`); the URL is
https://youtu.be/prQfzZ0olvI. The video is **PRIVATE** — the public push and
the slot choice stay the operator's (§8 L1). Two honest gaps: the platform's
synthetic-content disclosure is not exposed by the current yt-studio tools
(the profile declares `uses_ai: true`; the description states the AI authorship,
the Studio toggle remains), and no caption track exists yet (the episode's
narration script can seed one). Mobile 9:16 shorts: none exist for this
episode — the profile's `delivery.ratio` shorts are still unbuilt.

## 2026-12-18 · Episodes live under their channel — bathory moved to channels/pasado-oscuro/bathory-2026-12-18

Operator rule (2026-12-18): «todos los videos debe vivir en su canal correspondiente
y el nombre de la carpeta debe indicar el nombre y la fecha de publicacion». The
first finished episode had been rendered into `production/bathory/` — an
undeclared staging area: the README already said `channels/` holds «the assets
a run produced», and the structure map never named `production/` at all. The
episode now lives at `channels/pasado-oscuro/bathory-2026-12-18/` (publication
date set by the operator; the render finished the same morning, 08:58 — no
upload record existed: no `publication.json`, empty run store, no `video_id`).
The four episode scripts resolved the repo root by depth (`parents[1]`), which
the move would break silently; all four now walk up to the `AGENTS.md` marker
instead, and `production-manifest.json`'s absolute paths point at the new
location. Historical records (mix results, generated-file headers, renderer
state) keep their old paths — they record what happened there. The rule is
written into the README, AGENTS.md §5 and the structure map: a finished episode
lives at `channels/<id>/<episode>-<YYYY-MM-DD>/`; `production/` is staging for
work in progress and holds no finished episode. `peste-negra` (a guion, not
yet a video) stays in staging until it has one. Suite 233 OK; both channels
validate.

## 2026-12-17 · Voice v2 candidates pending operator pick; per-channel bed typology wired (voice-music-catalog)

Operator verdict on the current Pasado voice: too calm («se nota que está
hecho con IA»). T1 measured the reference narrator (pyin F0, faster-whisper
pace/pauses, loudnorm, centroid; same code on `prologo-limpio.wav`): pace is
NOT the gap (articulation 173 vs 165–178 wpm); the gaps are pitch zone
(median 94 vs ≈79 Hz), contour width (6.5 vs ≈11 st), brightness (2359 vs
≈2158–2289 Hz) and pause spacing (0.72 vs 0.60–0.62 s median). T2: Ming
designs in this runtime land at 160–188 Hz whatever the brief says (two
attempts measured; attempt 1 archived in the evidence) — candidates were
derived −6 st per the documented `derive --pitch` bound and rendered on the
same 3 prologue lines through IndexTTS: A/B/C medians (rendered) 134/137/
117 Hz, spans 8.2–9.0 st, articulation 172–188 wpm, darker than the
reference. Strict ASR coverage 0.82–0.88 — every loss the same «Csejte»/
spelled-date ASR artifact, no dropped words; below the 0.90 pickability
bar as scored, so **nothing is pickable/adopted this pass**
(`storyteller_grave` unchanged; temporary registrations removed). T3: the
reference bed is a constant-level underscore (−23.4 dBFS every segment;
tempo/key reads LOW confidence on the mix); new `catalogs/music-styles/`
mirroring the image-style pattern — `epica-estridente` APPROVED for Pasado
(G basis, bed −4 dB), `grimdark-industrial` PROPOSED for Inmaterium —
wired as optional `audio.music` in schema/guide/validator/brief and both
profiles; 60 s ACE sample cues at −18 LUFS each. Suite 224 OK.
Evidence: `tests/e2e/voz-canal-v2/README.md`. **Verdict PENDING OPERATOR**
(ear pick of voice candidates + confirmation of the Inmaterium proposal).

## 2026-12-16 · Short v9.2: texts exclusive, content restored, airy pauses (text-exclusivity-v91, amended)

Operator verdict on v9: visual/story/music fine; one fault — banner and
statement showing at once. Texts must be exclusive (one at a time). Mid-pass
amendment: the 10-min cut feels cramped («dale algo más de espacios entre
los segmentos») — restore content and air. Deliverable v9.2 (v9.1 built,
never rendered): 17 of the 22 v9-cut lines restored at original
positions/intents (orig 11, 13, 16, 21, 26, 31, 32, 37, 41, 46, 47, 57, 59,
65, 71, 72, 79; only {12, 25, 36, 61, 73} stay cut) → 75 lines / 1,788
words; pauses raised **test-scoped** to 1400/1600/2000 ms bands (mean
1523 ms; global craft band and profile policy unchanged). Estimate at
articulation 152: 705.8 s speech + 114.2 s pauses = 820.0 s (13.67 min);
delivered upload 820.672 s (13.68 min). Audio: 58 v9 fragments reused,
17 restored lines rendered fresh (IndexTTS), joined with new pauses;
music reuses the 12 (type,mood) v8 tension cues, duck 8 (−17.96 LUFS).
Composition: text-exclusivity scheduler in the builder lineage
(statement → banner chained to its exit → date/question cards at beat if
free, else deferred in-scene, date dropped only if no slot; takeover/
endcard fixed windows registered first; ticker top strip exempt):
former fault measured 5.90 s banner×statement overlap in all 11 scenes,
now **pairwise overlaps = 0 asserted in the builder and re-verified from
audit rows** (5 card shifts, 0 dropped); invariant codified in
`workers/render.md`. HyperFrames check 0 errors; CRF21 upload
`evidence/prologo-v9.2.mp4` (111,208,208 B, 1.08 Mbps, sha256
`07d55aac…1de`); ASR whole 0.9329; F0 max Δ 14.58 Hz. `prologo-v9.mp4`
untouched. **Verdict PENDING OPERATOR.**

## 2026-12-15 · Short v9: true 10 min at measured pace, dark-age animated stills, top bar gone (short-v9-style)

Operator verdict on short v8 (13.7 min delivered on a summarized ~10-min
script; stills near-photorealistic; top progress indicator coexisting with
the ticker). T1: pasado-oscuro rates recalibrated from the stale Chatterbox
measurement to measured IndexTTS-2.5 pace — `articulation_wpm` 198 → 152
(chapter groups 149–165, prologue groups 146–160), `reading_rate_wpm`
155 → 140 (delivered globals ~132/~139; also the reference-MP3 global);
per-channel test lock + two chapter-scale estimate ceilings updated with
the contract reason stated in-code; inmaterium untouched (unmeasured,
not invented); locutor-norms §3/§9 synced. T2: v7 script (= v8 source)
trimmed by 22 whole lines / 511 words to 58 lines / 1,394 words
(`segmented-v9.yaml`, `orig_line` per kept line, no intensity changes —
max seam Δ 0.25); estimate 599.9 s at 152, delivered narration 598.3 s
(speech 152.2 wpm), upload **599.317 s (9.99 min)** — the estimate finally
tells the truth. T3: style diagnosis — v7/v8 scripts passed no style name
(prompt-only service) in the old ink-wash register and moss rendered
near-photo; a one-still test proved moss honors the explicit
dark-fantasy-animated register (cel-shading, ink outlines, hand-painted
animation still), so all 11 stills were regenerated on moss (seeds
8911–8921), same v8 compositions incl. the empty-basin tableau; the v8
eq grade was measured crushing cel flats (scene-05 mean luma 14.2 → 1.9,
subjects vanish) and replaced with contrast 1.05/saturation 1.05
(documented deviation). T4: top indicator element/windows/CSS/JS/audit
deleted completely (`build_composition_v9.py`); grep `progress` = 0 in
built HTML and builder; ticker is the sole top-strip element (audit
progress rows []). T5: IndexTTS fragments (GPU 7535 → 2274 → 876 free →
7535 MiB, nothing killed), mix reuses the 12 v8 tension cues by (type,mood)
group (no new ACE; −17.99 LUFS), HyperFrames check 0 errors, CRF21 upload
`evidence/prologo-v9.mp4` (90,488,102 B, 1.21 Mbps, sha256 `9dae6c85…29c4`);
ASR whole 0.9168, F0 max Δ 16.78 Hz. **Verdict PENDING OPERATOR.**

## 2026-12-15 · Báthory sell-first short v7: legend sold straight, terror music, production-model stills (myth-sell-first-v7)

Operator verdict on prologue v6 (narration good; music still soft;
repeatedly announcing «it's a tale/myth» kills tension —paying off before
selling) + mid-run refinement (invitational turn; settled facts stated
straight, open ending only for genuinely open territory). Craft contract
changed: `craft/scenes.md` § *Sell first, pay off later* replaces the v6
per-line legend framing (prologue narrates straight under LA LEYENDA;
structural banners LA LEYENDA → LOS DOCUMENTOS → LA HIPÓTESIS; payoff —
palatine, conspiracy attributed+disputed, false data named — in
LA HIPÓTESIS; invitational open-question ending with three options
standing); locutor-norms §9 synced; screenwriter points to it; test lock
updated with the contract reason. Short v7 (`tests/e2e/chapter-short-test/
segmented-v7.yaml`, 80 lines / 1,905 words; estimate 10.75 min, delivered
13.69 min at the documented pace gap; ramp-valid, no digits): legend
prologue straight → bridge → documents (Thurzó order, ~300 declarations/
no prior complaint, raid, confessions 36–51 as testimony, Bytča 80/she
absent, bath absent 1610–11 + 1729 settled) → hypothesis payoff (650
second-hand register named false) → invitational close + CTA. Music:
12 fresh ACE HORROR cues (seeds 8701–8712, −18 LUFS pre-duck, duck 8;
objective delta vs v6 after matching +0.36 dB RMS / +0.66 dB first-5s —
timbral step, ear-scored). Images: new stills 01–06 on the production
model `moss-dmd-int8` (scene-05 took three takes — two rejected for an
engraved bath basin), reused era-clean 07–11, stronger grade (contrast
1.22/−0.08/1.00, vignette PI/3.9 vs v5 1.12/−0.06/0.92); all stills are
gothic-ink-wash era (generated before the mid-run default-style switch
to `dark-fantasy-animated` — regen to unify noted, not done). Render:
HyperFrames check 0 errors, CRF21 upload `evidence/prologo-v7.mp4`
(130,682,698 B, 821.205 s, sha256 `3b4bb09f…c866563`); ASR whole coverage
0.9349 at duck 8; F0 spot max Δ 14.58 Hz (prologue peak median 110.3 Hz
→ bridge 92.4 Hz). **Verdict PENDING OPERATOR.**

## 2026-12-15 · Báthory chapter v5 polish: transient overlays, opening intrigue, takeovers, upload encode (chapter-v5-polish)

Operator verdict on the v1 render (narration fine): HTML segments must
show → be seen → disappear; opening music called to calm instead of
intrigue; 720p weight questioned. V5: every HTML text layer transient
(banner gone +7.6 s, statement +6.7 s, marquee bursts at opening/act
transitions/reveal, labelled timeline at intro/dated scenes) and the
progress bars transient too (no always-on element — still + narration
only between windows, proven by thumbnail); full-screen takeovers (early
1610→1614 timeline overview 24–44 s, reveal numbers count-up sequence
1450.9–1470.9 s, stills crossfade out/in). Opening music groups 0–2
regenerated medieval-intrigue via ACE (seeds 7501–7503, −18 LUFS
pre-duck; RMS up 3.7–5.0 dB vs the v1 beds); later groups keep v1
stems. Stills: five era offenders regenerated on the flux2-klein test
model (01 plaque/coats, 05 suits, 09 wrong subject, 10 wall clock, 11
photographic window — two rejected first takes recorded), one caption
strip cropped, uniform chiaroscuro grade on all v5 stills. One
HyperFrames render (master 1,017,792,937 B / 3.604 Mbps, check 0
errors) + ffmpeg CRF 21 upload encode (531,577,100 B / 1.882 Mbps,
−54.8% vs v1 master; PSNR spot 40.0 dB stills / 56.2 dB takeover text).
Narration reused untouched; duration 2259.200 s vs 2259.178 s.
Contract: `workers/render.md` transient rule + takeovers, assembler
craft, locutor-norms note. **Verdict PENDING OPERATOR.**

## 2026-12-15 · Báthory complete chapter script: myth and reality at 30 min (bathory-chapter, script pass only)

Operator `human_choice`: Elizabeth Báthory complete — her border-household
world and the girls who served in it first, then the case, then myth versus
record; comprehension, never justification; violence aftermath-not-act. The
corrected cap2 spine (155 lines, 2,888 words; 17.44 min by today's segmenter
formula, and failing today's 22-word ceiling 48× as stored) was re-spoken in
the plain register and woven with three new movements (border household and
serf jurisdiction; her marriage/widowhood/isolation; the girls arriving and
not returning), the 29 Dec 1610 raid, Bytča aftermath, and the 1729 Turóczi
blood-bath climax. **203 lines, 5,507 words**: segmenter estimate
5,507/198×60 = 1,668.8 s + 164.0 s pauses = **30.55 min binding** (target 30,
range 28–34; reading-rate back-fill 35.53 min shown alongside). Locator
upgrades in `tests/e2e/full-chapter-bathory/brief.md`: Bartosiewicz 2018
(Univ. of Łódź) and the Bledsaw ISU thesis replace Biography/Guinness-class
locators where claims matter; Craft *Infamous Lady* verified to exist and
used only as a primary-source translation locator (its conspiracy thesis
treated as unsupported and asserted nowhere); blood-bath/torture-schooling
motifs excluded as DESCONOCIDO fact; six gaps declared in-script. Emotion arc
ramp-valid (max Δ 0.12 ≤ 0.25, peaks escalation 0.40 / reveal 0.30 / closure
0.26, bridged switches); all lines narration so `guion.py … pasado-oscuro`
exits 0 uncast; lint 0 violations; `tests/test_bathory_chapter_script.py`
locks scale/ramp/intent/facts/claims. Authored in act parts, merged, parts
deleted. **Verdict PENDING OPERATOR**; no renders this pass.

## 2026-12-15 · chapters are 27 minutes and up, governed by SEO: length decided before drafting + first full chapter script (chapter-scale-seo)

Operator rule (v4 addendum): the 1:43 pieces were test scale, approved
for quality and corrected for length —**a chapter runs 27 minutes and
up, governed by the SEO analysis at the moment, and scripts are written
to that target**. Wired end to end this pass (script + governance only;
no renders): oficio `seo` gains the chapter-length analysis in
`topic_options` (live top-video lengths, long-form retention norms,
channel analytics when available; range + chosen `target_duration_min`
+ rationale into the chapter brief before drafting, hard floor bound;
the tail flow's late `seo_package` carries/confirms the recorded
target —stated honestly, the flow YAML is unchanged). The floor lives
at `seo.chapter_floor_min` (schema `[wired]`, hand-checked 1..120;
`pasado-oscuro` declares 27 with dated provenance; guide shows it
optional; `brief.py` carries it in the seo block). Writer contract:
`craft/scenes.md` § *Chapter scale* (act map, open-loop chains, recap
beats, sustained plain register, estimate honesty), screenwriter
requires the brief's target before drafting and checks the back-filled
estimate against it, segmenter reports the measured estimate against
the target and flags under-floor by name, production honours the
recorded target as context only. `narration_lint --channel` refuses
under-floor chapters with the estimate and basis shown (the v3 proof
piece measures 1.4 min against the 27 floor). The two 2026-12-12
doctrine locks were replaced for this stated contract change (what
survives: script total = sum of chapters, no chapter inherits another's
figure, shortfall is declared/confessed, never padded).
**First full chapter script** (`tests/e2e/full-chapter-pasado-oscuro/`):
182 lines, 4,974 words continuing the v3 universe without contradiction,
authored in act parts and merged (parts deleted; merged files are the
source). Estimate math in its brief: speech 4,974/198×60 = 1,507.3 s +
pauses 138.9 s = **27.44 min binding** (inside the 27–32 target range;
reading-rate figure 32.09 min shown alongside —the gap is authored
spacing vs the 155 global rate, and renders next pass measure it).
Lint 0 violations, guion exit 0, `tests/test_chapter_script.py` locks
scale/ramp/intent/continuity. Suite: 213 → 227 tests OK. Rationale: `docs/locutor-norms.md` §12.
Next pass (operator-approved scale): full render chain serialised on GPU
+ delivered-duration measurement.

## 2026-12-15 · music per moment + voice cuts diagnosed at the owner (music-voice-fixes-v4)

Operator verdict on v3 (liked; time/images/rhythm well): (1) the music
did not fit the moments — cues were cache-reused by type across scene
groups with hard-concat seams; (2) the voice sometimes sounded cut,
leaving incomplete phrases. **Diagnosis first** (`diagnose_v4.py` on
the actual v3 takes): the cuts were upstream IndexTTS low-VRAM
segmentation — every line >40 chars split at punctuation into
≤40-char chunks, each rendered independently with its prosody reset,
joined by an inserted 200 ms silence. Measured: 21 predicted joins,
18 unmerged exact-200 ms inserts, 33.0 s of interior near-silence
(chunk tail + 200 ms + next head; mid-sentence commas as 0.4–1.9 s
holes). No clicks (join steps ~0.0001 vs 0.17–0.26 within-speech
baseline — segments decay first, so there was nothing to crossfade);
the voice-forge trimmer (onsets 23–30 ms = its 30 ms margin + fade)
and fragment joins (authored pauses) were exonerated with numbers.
**Fix at the owner** (voice-forge, ff-merged + pushed `ae5497b`):
full-line inference measured at 6982 MiB sampled peak on this 8 GB
card, so the host now renders lines ≤240 chars in one inference
(`low_vram` cleared per call, restored after; `/health` reports
`full_line_max_chars`; longer texts keep segmentation). Same-line
gate on re-render: exact-200 runs 18→0, join-signature runs 32→0,
interior near-silence 33.0 s→13.8 s (sentence pauses only), speech
129.6→94.5 s, coverage .979→.980, tails intact; voice-forge suite
461 passed (2 new host tests). **Music per moment**: four fresh ACE
cues, one per scene group, captioned from scene content + mood
(workers/music.md table), duration = group span (ceil+2 s, no
in-group loop), constant-gain loudness-matched to −18 LUFS before
ducking (−18.0…−18.6 after the −1 dBTP guard), joined with 1 s
acrossfade seams (groups rendered one crossfade long; total still
equals narration exactly — the pattern's hard concat is retired,
`mix_groups.py --crossfade-ms` default 1000). Episode v4 renders at
101.259 s narration / 101.267 s video, mix −18.53 LUFS / −1.0 dBTP,
seam max-step down at every seam (97.3→32.0, 14.7→9.7, 41.5→32.9 dB).
Norm landed in `docs/locutor-norms.md` §11 (full-line budget rule +
cue-per-moment rule). Verdict remains the operator's — **PENDING
OPERATOR**. Channel-local branch, no push.

## 2026-12-15 · plain platform register v3: the shared prose contract learns common words (prose-register-v3)

The operator scored v2 **improved without doubt** and named the remaining
gap: prose still too contrived/formal for platform/social video, rare words
(«badajo») must go, writing must call imagination and expectation. Fixed as
contract, not just as a re-render: `craft/prose.md` gains the
**platform-native register** under the oral laws (which are unchanged) —
common-frequency vocabulary (no archaic/rare words; unavoidable historical
terms glossed in-line in plain words at first use; «badajo» is the canonical
bad example), short spoken sentences under the 22-word ceiling, a hook fact
in the first line, open loops at escalation/reveal boundaries that the
story's own facts pay off, direct address and concrete sensory detail in
moderation, recognizable everyday references anchored to the ticker dates,
the read-aloud test, and formal-clear language without obscenity or
perishable slang. `craft/prose-prompt.md` §7 mirrors it compactly;
`docs/locutor-norms.md` §10 points to the single normative home without a
divergent copy (that file owns pace/spacing/emotion, not vocabulary).
Proven on the pasado-oscuro rewrite (`segmented-v3.yaml`: same arc, facts,
emotion ramp, music types, pauses and shots as v2 by construction; 252
words): wired IndexTTS narration 136.424 s (GPU 323→5584→323 MiB), mix
−17.99 LUFS / −1.79 dBTP from cached cues, 720p render 136.433 s (check
0 errors); ASR coverage mean .961→.979 (common words heard better);
**honest regression: max consecutive-line |ΔF0| 11.23→26.69 Hz**, caused by
the L7 angry-.4 take on the new wording (79.8 wpm, F0 118.92 Hz;
deterministic re-render identical —flagged for the operator's ear, script
not retuned to chase the proxy). Verdict remains the operator's —
**PENDING OPERATOR**, target > v2. Suite: 213 tests OK (one new oficios lock
for the register contract). Inmaterium untouched until v3 is scored.

## 2026-12-15 · emotion ramps + visual layers v2: the operator's 7/10 verdict answered (emotion-visual-v2)

The full-episode v1 verdict (functional 7/10; emotions exaggerated and
abrupt; visual flat) is fixed as contract, not just as a re-render. **Emotion
intent is now an arc**: the writer authors per-line intensities ramped into
and out of peaks (`craft/scenes.md`), axis-family switches pass through a
neutral/low bridge (≤0.15 on one side), and the segmenter validates
consecutive narration-line delta ≤ `narrator.emotion_policy.max_step`
(new optional schema field 0..1, hand-checker-enforced; default 0.25),
flagging violations by name and never clamping. `pasado-oscuro`'s escalation
ceiling drops angry 0.5 → 0.4 and declares `max_step: 0.25` with the verdict
rationale in the profile; the guide aligns. **Visual intent grows**:
`visual: {shot, banner?: {title, date, key_point}, ticker?: [{date, text}]}`,
strict-validated and forwarded verbatim by `tools/guion.py` (exact keys,
non-empty strings; absent stays absent). **Composition v2**: the shared
episode builder pattern (both `full-episode-*` dirs;
`agents/assembler` + `workers/render.md` own the contract) renders ~0.6 s
crossfades, slow Ken Burns per still, the manifest-synced HTML banner with
SVG date medallion, the top ticker (scene items else the episode-level
collected ticker), and inline-SVG corner marks/timeline rule. Proven on the
same 11 pasado lines (`segmented-v2.yaml`, texts identical): narration
121.207 s on the wired IndexTTS path (GPU 323→5584→323 MiB), mix −17.98 LUFS
/ −1.49 dBTP from cached v1 cues, 720p render 121.23 s (check 0 errors);
same-method F0 (librosa pyin) max consecutive-line jump **53.76 Hz → 11.23 Hz**.
Verdict remains the operator's — **PENDING OPERATOR**, target >7/10.
Tests changed for the stated contract reasons (not weakened): the
profile-shape escalation assertion follows the new 0.4 ceiling and adds
`max_step` valid/out-of-range/unknown-key refusals; the oficios visual lock
follows the extended `visual` shape and gains ramp/bridge and
composition-layer locks; `test_guion.py` gains banner/ticker passthrough and
a refusal matrix. Suite: 212 tests OK. Rationale: `docs/locutor-norms.md` §9
(2026-12-15 subsection; §8's escalation row superseded).

## 2026-12-14 · video assembly and full episodes ×2 channels (intent chain T7–T8)

The assembler is now a video assembler: stills per writer visual intent,
narration fragments, per-group music mixes, then a HyperFrames composition
timed by the fragments manifest's exact per-line spans (never guessed),
rendered and verified (ffprobe streams/duration, boundary thumbnails).
`workers/render.md` gained the composition-inputs contract (stills, finished
mix as the single audio track, manifest spans, inlined libraries);
`agents/production` honours writer music/visual intent as manifest input
without re-deciding it. Proven on the T6 mini (5 scenes, 67.1 s, 720p) and on
one complete 11-line episode per channel — `pasado-oscuro` (121.4 s,
storyteller-grave) and `desde-el-inmaterium` (103.3 s, lucia-grave: its
voice-forge ref clip exists, so the expected missing-ref blocker did not
materialise; it declares no `emotion_policy`, and none was invented —
defaults stay a pending operator decision). Evidence:
`tests/e2e/narrator-intent-mini/` (audio T6 + video T7) and
`tests/e2e/full-episode-{pasado-oscuro,desde-el-inmaterium}/` (T8); wavs,
stills and mp4s gitignored, scripts/compositions committed. Ear verdicts
remain the operator's.

## 2026-12-14 · narrator intent chain: the writer authors emotion/music/visual intent, downstream translates

The narration writer is now the single source of per-scene creative intent.
The three fields —`emotion: {emotion, intensity}`, `music: {type, mood}`,
`visual: {shot}`— are defined once in `craft/scenes.md` § *Per-scene creative
intent* and referenced by all five regime writers; writers write intent only
(no music/image prompts, no dB/BPM/sample numbers), and omission is
neutral/absent (backward compatible). The segmenter no longer assigns emotion
by lookup: it transmits writer intent unchanged after validating emotion
against `narrator.emotion_policy` **bounds** (closed eight axes; per-scene
axis/intensity ceilings where declared —`pasado-oscuro`: escalation angry
≤0.5, reveal/closure sad ≤0.3; alpha-extremes >0.6 excluded), applies policy
defaults (scene entry, else `base`, else neutral) only when the writer
omitted, and flags/refuses out-of-policy intent back to the writer instead
of silently rewriting it; dialogue lines carry no narration music/visual
intent. `tools/guion.py` forwards optional `music`/`visual` verbatim beside
`emotion` (strict shape validation, loud refusal, absent ⇒ keys absent;
existing emotion conversion unchanged). The assembler consumes per-scene
cues —consecutive lines grouped by music type, one cue per (type, channel)
cached by type via `workers/music.md`'s new cue-type translation table
(`suspense-dark` measured; `tension`/`calm-resolve`/`neutral-bed`
provisional), each group mixed by `tools/music_mix.py` (single ducking owner
unchanged), one still per visual intent via `workers/images.md`'s new
shot-translation note (brief's style anchor travels, prompt text stays in
the catalog). Rationale and absence semantics: `docs/locutor-norms.md` §9.
Guarded in `tests/test_guion.py` (`TheMusicVisualCase`) and
`tests/test_oficios.py` (writer/segmenter/assembler intent locks; the Point-3
segmenter-assignment lock was replaced because the contract changed —writer
authoritative within bounds, not segmenter lookup).

## 2026-12-14 · emotion policy per channel: segmenter assigns from the profile, guion.py forwards to the voice socket

`narrator.emotion_policy` joins the profile schema (optional; `[wired]`): a `base`
direction and per-scene overrides keyed by the seven existing scene functions
(`craft/scenes.md`), each entry one axis from the closed eight at one intensity
0..1. Absence —of the policy, the base, or a scene entry— is neutral: nothing is
emitted and nothing invented. `pasado-oscuro` declares the conservative measured
defaults (reveal/closure = sad 0.3, the prototype's barely-moving alpha-0.3 cell;
escalation = angry 0.5, mid and capped ≤0.6; everything else neutral; alpha-1.0
extremes avoided —sad's measured ~75 wpm collapse, angry's ~250 Hz F0 spike);
`desde-el-inmaterium` is untouched. The segmenter craft assigns the entry per
narration line, read from the profile directly like the rates (`brief.py` excludes
policy exactly as it excludes rates, pinned in `test_profile_shape.py`);
`tools/guion.py` validates the shorthand strictly and converts it to voice-forge's
`Emotion` mapping shape (`{<axis>: 1.0, intensity}` —intensity is the only dial,
downstream `emo_alpha`), verified against voice-forge's own `parse_dialogue`.
Absent/null emotion emits nothing, so pre-emotion segmented files produce
byte-identical guiones. Rationale: `docs/locutor-norms.md` §8. Ear verdicts on the
directions remain operator-pending (Point 4).

## 2026-12-13 · narration pacing rebased on the reference MP3: faithful pauses, one pause owner

The reference narration (3351 s) was measured: articulation ~179 wpm, global pace ~140 wpm,
phrase-break gaps with a median of 0.57 s concentrated in 0.5–0.8 s, roughly 7 words per
phrase, section transitions carried by music rather than silence. The 179 wpm cannot be
rendered here — this voice articulates at a fixed ~198 wpm in this engine and `tempo`/`speed`
are not pacing levers — so the operator chose faithful pauses: `pasado-oscuro` now declares
`reading_rate_wpm: 155` (was 150) with `articulation_wpm: 198` kept and explained, and the
segmenter writes ordinary `pause_after_ms` values in the 500–800 ms band (target ~600 ms),
splitting lines at sense groups the writer's punctuation already closed. The duration formula
(`speech_s` from `articulation_wpm` plus Σ pauses) is unchanged. Single pause owner resolved:
the voice capability's per-line fragment join (`render --fragments --trim` plus per-line
`join`) is the only mechanism that materialises a gap; the assembler craft and
`workers/voice.md` now say it must not add a second empty segment for the same pause.
`desde-el-inmaterium` is untouched. Still open, upstream in voice-forge: a true articulation
lever. Guarded in `tests/test_oficios.py` and `tests/test_narration_lint.py`; the
`reading_rate_wpm` assertion there changed from 150 to the per-channel truth (155/198 for
`pasado-oscuro`, 150 for `desde-el-inmaterium`) because T1 changed the contract value —
no assertion was weakened.

## 2026-12-12 · say it once: the elegant-variation tic gets a craft rule, a lint guard and a rewritten chapter

The operator heard the classic AI verbal tic in the T9 chapter: one motif
restated in elegant variants —«repetirlo de oído», «a la vista del oído»,
«lo visto de lo oído»— and «con la misma mano» three times. No installed
skill covers Spanish prose tics (the deslop skill is frontend-only, and
AGENTS.md §1 forbids installing crafts as skills), `craft/scenes.md` barred
restatement only at scene level, and `narration_lint.py` had no repetition
check. The project-way fix, in one work unit: the screenwriter craft and
`craft/prose.md`'s oral register now state the law —a conceptual distinction
is stated once, plainly, in concrete words, where it is factual; after that
the text refers (pronoun, plain noun) or is silent; synonymic restatement
is a defect, not style— with one line in `craft/prose-prompt.md`'s
inspection list; and `narration_lint.py` gained a `repetition` guard
counted in its summary: accent-folded, crudely stemmed content words
(stopwords, numeral words, digits and proper names excluded) refuse when a
stem pair shares ≥ max(4, sentences/12) sentences or a content phrase
repeats ≥ max(3, sentences/14) times. Tuned empirically on cap2/T7/T9: cap2
adds no repetition (density scaling; its own «misma mano» ×3 in 166
sentences is a known false negative), the untouched T7 specimen refuses
once, and the pre-rewrite T9 chapter refused twice —the vista/oído stems
sharing 5 sentences and «misma mano» ×3. The T9 chapter was rewritten under
the rule with facts, numbers and names unchanged (636 → 594 words; the
sight/hearsay distinction now stands once, in the notaries' order;
«con la misma mano» once; word-forms vista×1, visto×5, oído×1, oídas×1),
re-segmented verbatim to 41 lines (measured 239.50 s, global 148.8 wpm), and
passes the lint clean. Historical specimens stay untouched as record.
Guarded in `tests/test_narration_lint.py` and `tests/test_oficios.py`; the
lint summary gains the `repetition` count.

## 2026-12-12 · a duration figure belongs to the complete script, never to a chapter

The operator's rule, stated after the T7 specimen audit: a duration figure
belongs to the COMPLETE script —the sum of all its chapters— never to a single
chapter. Trying to make one chapter carry the whole script's duration is
exactly what produces prose padding; a chapter's length is an outcome of its
material, and a short chapter is declared, not filled. Rescoped to match: the
screenwriter's identity no longer hands a chapter "twenty to twenty-seven
minutes" (that band now names the complete script, with no chapter inheriting
it); the segmenter no longer emits a per-chapter `duration_target_min` or a
`shortfall` — a chapter carries `duration_estimate_s` as a measured outcome,
and a script-level total, when a complete script declares one, is the sum of
the chapter estimates at script level; `docs/narration-engine.md`'s unscoped
"length in range" is superseded by the same scope statement, and
`reading_rate_wpm: 150` stays what it was — the global pace the finished piece
(complete script, silences included) is measured against, never a chapter
quota. Guarded in `tests/test_oficios.py`. The cap2 e2e evidence
(`tests/e2e/screenwriter-cap2/`, `tests/e2e/segmenter-cap2/`) still records
`duration_target_min`/`shortfall` against a 22-minute chapter target: it is
historical record, untouched, and this doctrine supersedes its interpretation.

## 2026-12-12 · project truth sync: the schema enforced, the contract tools guarded, the docs caught up

The review's recommended order, landed as work units on `docs-hygiene`. The pending
2026-12-09 block was committed verbatim first. Then one profile-shape truth: the schema
declares what the live profiles and the readers already said — `representation.scope` and
`instruments` on both the image and the narration side, `structure.delivery` declared
[planned] with no reader yet, `image.representation.directives` optional and [planned] —
and the dead `structure.target_duration_min` read left `brief.py`. `tools/validate.py`
hand-checks the schema with the standard library alone (no `jsonschema` dependency):
an undeclared key, a missing required block or an out-of-bounds value is refused by name,
proven on deliberately broken copies in `tests/test_profile_shape.py`. The guide's phantom
guard citation is gone. `store.py`, `probe.py` and `measure.py` gained one contract test
each; CI runs `bash tests/test_gate.sh` right after the canonical suite. Doc sync: the
`research` kind joined the eleventh door kind in `AGENTS.md`, README and `docs/context.md`
list every file in `tools/`, and `workers/README.md` names the chosen voice engine —
Chatterbox behind `storyteller_grave` at its defaults (`workers/voice.md`, 2026-12-08) —
instead of Ming-3. The roadmap's schema debt is closed; `CONTRACT-GUARDS` advances by
contract 1's guard and stays open for the rest. And `narration_lint.py --ctas` refuses a
channel with no `retention.cta` policy by name (exit 2), where it used to die with a raw
`KeyError` traceback.

## 2026-12-09 · the reading rate gets one meaning; the thirteen agents reviewed again

Five independent read-only reviews of the thirteen crafts (claims, not facts: the load-bearing ones
were checked against the text). Confirmed and fixed: the segmenter divided words by the global rate and
then added the silences (counting them twice); production and the assembler still carried `tempo` as the
pace control, rejected by ear on 2026-12-08; the four writers left `Z wpm` free; the schema and the
guide still said `tempo` brings the voice to the rate. Fixed with the operator's two decisions (global
rate plus `articulation_wpm`; the segmenter owns the pause) and two guard tests. The old test that
required production to declare `tempo` was replaced, because the decision it encoded was reversed.
The remaining findings are listed in `docs/agents-review.md` (addendum), unverified or not yet decided.

## 2026-12-08 · the interpretation: Chatterbox at its defaults

The operator's ear picked Chatterbox with `exaggeration` 0.5 and `guidance_scale` 0.5 as the best
interpretation of `storyteller_grave`; the more expressive settings did not sound better and the
measured intonation did not move with them. CosyVoice3 was tried (clone plus an `instruct` template
that really moves the pace, 143 words/min, and the intonation) and rejected by ear: the voice seems to
rise at the end of every word. Nothing measured shows it (final pitch slope and fast rises per second
do not separate it), another reminder that the operator's ear is the only judge of voice quality here.
Emotion stays in the script and the spacing.

## 2026-12-08 · Pasado Oscuro's narrator is `storyteller_grave`

Chosen by the operator's ear among cloned references: Chatterbox cloning `voice_grave_storyteller`
(34 s, a generated voice from an earlier project, no real person behind it) sounds clean; the same
engine cloning the operator's own recording sounded dark and noisy (dark reference, not a fault of
the model or of the harness: trim and join are bit-exact; the master was rebuilt), and Ming sounded
thinner. Measured with it (14 lines): 91 Hz median pitch, 1.9 semitones between the extremes of the
lines, 198 words/min articulation (about 170 with 1.2 s between lines). `catalogs/voices/
storyteller_grave.yaml`, `workers/voice-slugs.yaml` and the channel profile say so; `verify-lines`
is declared in the sockets law. Emotion: Chatterbox's `exaggeration` and `guidance_scale` did not move
the measured intonation (7.0-7.6 semitones across the whole grid), so it is open (see the roadmap).

## 2026-12-08 · the voice engine is Chatterbox, checked line by line

voice-forge now narrates through Chatterbox (`9ee7d97` there) and ships `verify-lines`. The choice
was made by the operator's ear with the operator's own 118 s recording as the clone reference:
clean, where Ming was boxy and Zonos3 had rain-like noise and clipped word endings (and dropped
words on some seeds). The harness (trim, join) was verified bit-exact against the engine's raw
output, so those defects belonged to the engines. 24 kHz native is accepted, joined at 48 kHz.
`docs/locutor-norms.md` still holds the research; `workers/voice.md` no longer says the engine
is unwired.

## 2026-12-08 · the voice receives words, not digits

`tools/spoken.py` spells the numbers of a line the way a Spanish voice must say them, and
`tools/guion.py` sends that form to the voice: the chosen engine (Chatterbox) misread digits in
7 of 9 measured cases (1610 as "2610", 1492 as "142", 1.500 as "500", "siglo XVI" as "siglo
XI", 9:30 as "9 parientas") and read all 9 correctly when they were words. It spells cardinals
and years, thousands separators, decimals, percentages, times, ranges, ordinals 1-20 and Roman
numerals after "siglo" or a capitalised name, with gender agreement guessed from the noun; it
REFUSES instead of guessing (3.5, 12-10-2024, A4, over 999 999 999, an ordinal above 20). The
segmented file keeps the original text for captions. `guion.py` warns on `--tempo` (stretched
narration sounded robotic) and `workers/voice.md` says so. 146 tests pass (19 new + 3).

## 2026-12-08 · the pace has three axes: articulation, spacing, tempo

`docs/locutor-norms.md` rewritten from the operator's model and the evidence for and against it
(pauses explain speaking rate more than articulation does; clear speech slows both; a cut-off is
the rhetorical figure aposiopesis; time-stretch is not narration, confirmed by ear: the stretched
renders sounded robotic). A named scale for the pace in words/min (Wainschenker 2001) and a plan
for voice-forge and for this repository. No code changed in this entry; voice-forge gained
`render --fragments` (`4af67f2`) the same day.

## 2026-12-08 · the silence around a CTA is a narrator's breath

Researched before changing (`docs/locutor-norms.md`, sources ranked official > secondary > rumor):
EC1583 (official) fixes no number; Bailly & Gouvernayre 2012 and Rodero (secondary) bracket it.
`retention.cta.gap_ms` schema range is now 1000-2800 ms (was 0-5000), default 1200 unchanged;
profile comments and `agents/retention/SKILL.md` say it is a breath. Evidence is one reader,
one language: the operator's ear still sets the default. No audio, no code. 125 tests pass.

## 2026-12-08 · `retention` becomes the CTA agent; the writer declares hooks and resolutions

Implemented from the operator's rules, with one research pass behind them (no controlled
study on how many CTAs a video takes; the sources agree on asking after a resolution, never
at the start, and personalised; Google documents end screens in the last 5 to 20 seconds).
The writer's `planning` now declares `hooks` (at least one per chapter, the first the
prologue's, `high`), the `resolutions` that pay them and one `peak`, never the first hook's
(`craft/scenes.md`; checked by `narration_lint.py --plan`); `retention` is rewritten: an end
screen, a subscribe right after the peak, keep-watching CTAs that scale with the length
(one per `keep_watching_every_min`, a ceiling and never a quota), none in the first
`protected_first_s` (15 s), none right before a hook or while one is open, each personalised;
the channel profile carries the policy (`retention.cta`, `narrator.reading_rate_wpm`;
`seo.cta_style` moved there; `open_loops_min` and `max_revisions` removed); the improve loop
is gone from `flows/` and the rubric is the writer's own; the writers no longer write a
`cta` scene. `narration_lint.py --ctas` checks the CTAs. A blind two-run test on chapter 2
(`tests/e2e/cta-cap2/`) found the same three violations in both runs and an honest result:
a 19-minute chapter takes no keep-watching CTA. It also exposed two defects of the checker
(it counted the speaker marks as words: 3176 against 2868) and ambiguities both agents
named, all closed. Also found, not caused by this work: `tools/validate.py` does not enforce
the profile schema, which has drifted from both profiles on 7 keys. Suite: 123 tests.

*Same day, the operator's answers:* the web-design analogy was read right (the hero is the
prologue and a "subscribe" there would be a slap); the subscribe and the end screen as one
closing gesture, like street theatre that passes the hat at the very end and leaves the
notice of the next show, is right: the craft and the checker now require them within 30 s
when the peak is the last scene (125 tests); the community does not exist, so it is not
declared, and creating it soon is the operator's task.

## 2026-12-08 · the roles of the writer and of `retention`, as the operator defines them

The literary **hook** —the point of highest tension, what keeps the listener— is the
**writer's**. `retention` reads the finished script and **writes and places the CTA
phrases** (subscribe, join the community, a "keep watching" nudge), choosing the exact
point and the most useful way to turn a viewer into a subscriber; it does not judge
hooks. Two things done on 2026-12-07 contradicted this and are corrected: the CTA
authorship had been moved from `retention` to the writer in the segmenter (decided by
counting five documents against one, without asking: the repo contradicted itself and
the design was the operator's to state), and `retention` had been run as a judge of the
hook. The segmenter, the assembler and the guard test are back to "retention authors and
places the CTA, the segmenter honours the placement and exempts the CTA text from the
verbatim check". Not yet changed, because they depend on decisions the operator has not
made: the retention craft itself, the improve loop in `flows/tail.yaml`, the rubric's
gates and the channel's `retention` block.

## 2026-12-07 · `retention` ran for the first time

Two blind runs of the craft on the rewritten hook, by agents that read it through the
door and saw only the inputs it allows (`tests/e2e/retention-hook-v3/`). Both returned
`improve` in the craft's format and agree on three things: the waiting man is opened and
dropped, the closing contradiction is implicit, the opening is a header. The `hook`
score came out 0.6 and 0.75 against a floor of 0.7, so a gate on it would pass or fail
the same text by chance (the scale has no anchor). The runs caught a mistake of the
author's: the hook opens on a date, against the channel's prologue mandate "abre en la
escena, no en la fecha"; both can be met with the scene first and the fact in the second
sentence. And by running it they confirmed the craft's defects that the review had only
read: five dimensions against the rubric's eleven, no way to write "cannot be judged"
(both wrote `null`), `addition` against `change`, additions asked for without a source,
an additive law that cannot ask for a reorder, a hook rule retention cannot check
(it cannot see which sentence carries which claim: the linter can), no hook floor in
the profile. Nothing was changed in the craft yet.

## 2026-12-07 · the thirteen agents reviewed, and the hook rewritten

Five independent read-only reviews, each finding with a quote and a `file:line`
(about 85 findings; `docs/agents-review.md`, raw reports in
`docs/review-2026-12-07/`), then the load-bearing ones checked against the files
and the data. **Why the hook was empty:** `craft/dramatisation.md` said "dramatisation
wins the scene and loses the fact" and "a figure with no body holding it stays out",
`craft/scenes.md` banned the forms the facts came in (rule 8, "no thesis", author time)
while its line 119 let the hook state "an absence", the brief said "el material
permitido es atmósfera", and nothing obliged the hook to carry a fact or could see it
did not: the rubric asked only whether a question stayed open. **Fixed:** those rules,
the rubric's `hook` (a claim) and its scope (gated only on the functions a writer
owes), the `screenwriter` guard, the brief; the breathing rules became code,
`tools/narration_lint.py` (it finds the 51 long sentences and 11 unbreathed lines the
reviewer counted by hand), and `tools/guion.py --tempo` carries the pace control to the
voice tool. The chapter-2 hook was rewritten with all four facts of its brief, no
sentence over 22 words and zero linter violations, and renders at 137 wpm with
`tempo 0.82` against the old hook's 194 (`tests/e2e/hook-v3/`): a draft for the
operator's ear. **The reviews also caught the author's own errors:** the segmenter's
"1.86 min short" ignored its 140 s of silence (the chapter is 22.5 min at 150 wpm and
17.9 at the measured 194), "tempo about 0.77" for 190 wpm is 0.79, and a leftover
"retention's CTA". The open findings (the joins, the reading rate, the thumbnail and
the publish gate, the retention loop, the unowned decisions) are listed by weight in
`docs/agents-review.md`. Suite: 97 tests.

## 2026-12-07 · the crafts told the writer not to punctuate for breath

The operator asked which skill owns the punctuation rule and for a review of every
agent. The answer: the **writers**, through the one law they share (`craft/prose.md`);
the segmenter cannot add a comma ("you cut, you do not add"). The review found two
instructions that said the opposite of what was measured: the prose engine
(`craft/prose-prompt.md`) ordered "Breath is not yours to author… a comma, a dash or
an ellipsis does not buy a pause", and the segmenter's skill said the voice
pipeline "does not read punctuation". The project's own record
(`docs/narration-engine.md`) had measured comma 440 ms, period 280, ellipsis 200 and
read it as "punctuation does not control pause"; the measurement was right and the
reading wrong: each mark is a pause of 0.2–0.45 s, only its length is unpredictable.
Fixed: a punctuation rule and a 22-word sentence ceiling in `craft/prose.md` and the
engine, a `breathing` guard in the segmenter that sends a narration back to the
writer (it never cuts inside a sentence), the `tempo` a voice needs (190 wpm read
against a declared 150) declared by production and passed by the assembler, and
leftovers of the CTA fix removed from the segmenter. Three new guards in
`TheHandoffCase` fail on the old text; suite 86. Open and listed in the roadmap: the
reading rate is unanchored (the writers leave `Z wpm` free), and the segmenter and
production both claim the pause between lines.

## 2026-12-07 · the model answers to punctuation; voice-forge gets a real pace control

Measured on one paragraph, 24 renders (`tests/e2e/voice-model/`): no instruction or
structured control moves the pace more than 7% (English freeform and the model's own
structured slow value included); **punctuation does** — a comma or full stop is a
pause of 0.2–0.4 s, 209 wpm with none against 174 with a comma at every breath, and a
new line adds nothing; connected prose with commas gets more silence than the same
idea cut into short sentences, so a slow read needs no telegram. `temperature` 0.4
widened the pitch variability (47.7 against 40.6 Hz); `guidance_scale` did nothing
and `sigma` is ignored. The operator allowed changes to voice-forge, and **0.20.0**
adds `tempo` (`render --tempo`, or per line): the rendered line is time-stretched,
pitch kept, the written silences untouched. A new port and adapter; 301 existing
tests pass plus 7 new; a real 14-line chapter went from 195 to 140 wpm. The
"telegram" the operator heard was the author's own length test (`cortas.wav`), not
the pipeline: the real chapter averages 18.2 words per sentence, and its fault is
the opposite, 26% of sentences of 25 words or more. The writer's craft is not yet
changed; a punctuation rule is proposed in the report.

## 2026-12-07 · why the narration sounds rushed, flat and empty

The operator's complaint, taken apart (`tests/e2e/pacing-diagnosis/`). **Pace:**
the voice speaks at 192–196 wpm, the chapters are designed for 137; `speed` and
"speak slowly" hints do not move it (+0 to +4%), a time-stretch to 0.70 gives
exactly 137. **Silences:** the real render sent each paragraph as one line with no
pause and joined three of them with two 0.9 s gaps, discarding the 140 s of
silence the segmentation wrote; the "6.9 s on short texts" defect that justified
it did not reproduce in two tests, so `workers/voice.md` now says per-line
rendering works. **Emotion:** none was ever sent. **Content:** the brief offered
five documented facts for the hook and the text used one (the year); 2 of 24 hook
lines carry a fact, against 37% for the chapter, and the hook's rule asks for a
number or a contradiction. The sentences run 27–38 words. Retention never ran on
this output. Samples for the operator: `/mnt/1TB/IA/voice-forge/out/pacing-ab/`.
No flow, craft or catalog changed; the fixes are listed in the roadmap.

## 2026-12-07 · emotion and speed in the voice socket, measured

The real chapter-2 render sent no `emotion` and no `speed`, so the flat voice the
operator found was never tried against them. voice-forge composes the axes, the
free-text `hint` and `speed` into one Spanish instruction for the model (read in
its code): `speed` is only a three-state switch (below 0.92 "ritmo lento", above
1.08 "ritmo rápido") and the global `intensity` is not read. `workers/voice.md`
said the channel's `instruct` had no field; it has one, the `hint`. Seven renders
of one paragraph (CUDA, 3.5–4.8 s each) against a repeat of the base as the noise
floor: a hint slows the delivery about 6%, any instruction narrows the pitch
variability 12–19%, loudness does not move, and **`speed` does not control speed**
(0.85 changed nothing, 1.15 was slower). Whether the emotions sound right needs
listening: the WAVs are outside the repository. `tools/guion.py` still emits none
of them. Report and script: `tests/e2e/voice-emotion/`.

## 2026-12-07 · role to voice: the segmenter's lines reach the voice socket

`tools/guion.py` turns the segmenter's roles into the script the voice tool
reads. Narration takes the channel's `narrator.voice` through the adapter table
`workers/voice-slugs.yaml`; dialogue needs an explicit `--cast`, because the
writer declares a character's voice as free text and nothing in the data can
choose it; a voice with no declared slug, a missing silence, an empty text or an
unknown role is refused and prints no script. Verified: the real chapter-2
segmentation (166 lines) keeps every line, text and pause in order, and the voice
tool's own parser accepted it; `tests/test_guion.py` (12 tests) fails on a wrong
slug. Only `lucia_grave` has a slug: `alex_deep` has candidates nobody has heard
against its descriptors, and `iris_warm` has no counterpart. Emotion and speed are
not emitted (a delivery-to-emotion mapping is a listening decision). Nothing
touched a GPU service. Suite: 83 tests.

## 2026-12-07 · the render decision, and the Blender MCP installed

The operator decided: HyperFrames stays primary, fframes is the second option
(`workers/README.md`, *Decision*). The official Blender Lab MCP was installed as
an operator tool under the IA folder of the data disk (server in a venv, add-on
enabled in Blender 5.2.4 LTS): 41 of 41 server tests pass; against a real Blender
38 of 41, the 3 errors being the documentation tools, which fail upstream too, on
Python 3.14 and 3.12 and with two docutils versions. It is not registered in a
harness (operator's step) and it runs arbitrary Python, so it works on copies.
Documentation and tools only; no flow, catalog or craft changed.

## 2026-12-07 · fframes renders the real hook 1.6× to 7× faster than HyperFrames

The first pass measured the repo's own examples and concluded "no GPU gain,
about real time". Both were wrong: that example encodes with `preset slower`, and
Vulkan had picked the Intel iGPU. The second pass built the chapter-2 hook as an
fframes composition from the same stills and narration HyperFrames rendered in
43.8 s: 6–28 s by preset and load (two runs, the second under load average 14),
files 2–4× larger, byte-identical on repeat, `inspect` clean. `duck_under_voice`
drops the bed exactly 12 dB, but a single narration file never releases it in its
own pauses; one track per paragraph releases 8.6–9.7 dB of it. The NVIDIA card
halves CPU load without changing wall time, once forced through
`VK_ICD_FILENAMES`. The narration measures −12.5 LUFS, above the −14 the tool's
guide recommends. Evidence and the script that repeats it:
`tests/e2e/fframes-hook/`. Verdict in `workers/README.md`: a viable second
adapter, unwired; ducking during the voice, motion, captions and quality are
unmeasured.

## 2026-12-07 · the `fframes` spike, first pass (superseded by the entry above it)

Rust 1.100.1 went under `/mnt/1TB/IA/rust-toolchain` and the repo under
`/mnt/1TB/IA/fframes` (v1.4.4), after the operator installed the system
packages. The smallest example renders 30 s of 1080p in 2.5 s; the audio
example renders 47 s in 47 s on the CPU, and its `inspect` and `audio analyze`
work. The GPU backend gave no gain in either. Two environment findings: a
build that enables only the `h264` feature links a prebuilt FFmpeg against x264
build 163 and fails on Nobara's 165 (`undefined symbol: x264_encoder_open_163`)
until FFmpeg is built from source; and a first attempt at that failed silently
because cargo reused the cached package (`cargo clean -p ffmpeg-sys-fframes`).
Ducking under a voice-over, a real composition and determinism are not yet
measured, so the entry stays *watched, not wired*.

## 2026-12-07 · `fframes` is the render candidate the operator meant

The review of the render tools reported that `fffframes` does not exist on
GitHub; the operator meant `fframes` (two f's), `dmtrKovalenko/fframes`. It
exists and is a different tool from HyperFrames: MIT, Rust, v1.4.4 released the
same day, with an agent skill whose CLI has `timeline`, `inspect`, `frame`,
`audio analyze` and `render`, ducking under voice and GPU drawing through
Vulkan. `workers/README.md` records it as watched, not wired, with the
reasons (no Rust toolchain here, the NVMe root is 84% full so the toolchain
goes under `/mnt/1TB`, the skill's `npx skills add` install conflicts with §1,
and its speed claim is unmeasured on this machine) and the spike that would
decide it. `workers/render.md` no longer says the name does not exist.

## 2026-12-07 · the crafts are read against each other, and the sockets against their tools

### What was wrong (found reading the stages, not in a run)

- **The CTA had two authors.** The four writers, the rubric and `retention`
  treat it as a writer's scene (function `cta`) that retention only judges; the
  `segmenter` expected retention to author its text and placement, a field
  retention never emits. The segmenter's e2e had passed on a *simulated*
  retention output, so the gap was never exercised. The writer is the author
  now (retention cannot grade its own text); the segmenter holds the CTA to the
  same verbatim check as every line.
- **`upload` looked for the video in the wrong stage** (`production_manifest`,
  which runs before the video exists) and for `chapters` in an SEO package that
  has none. It reads the assembler's `render_manifest` and derives chapters
  from its scene starts.
- `production` named "the network" as a catalog source; the routing table
  said five rows over six and sent "the script" to the provisional writer.

### What changed

- `agents/segmenter`, `agents/upload`, `agents/production` and the routing table
  in `AGENTS.md` say what the stages actually exchange.
- New `tests/test_oficios.py` (the crafts as valid Agent Skills: frontmatter,
  the four sections, references that exist, every craft run by a flow or
  explained) and `TheHandoffCase`, which fails on the three defects above.
  Measured: against the previous crafts it fails 3, against the fixed ones it
  passes. Suite: 71 tests OK.
- `workers/*.md` rewritten from a read-only review of each tool: the music
  worker named a folder and a port that do not exist (`ACE-Step`/8011; real
  `ACE-Step-1.5`/8001, owned by the wrapper); the images worker quoted a
  timing the service never documents; voice records the role/slug gap. Each
  entry gains a port contract and, where a cheap command exists, a `**Smoke:**`
  line. Watched-not-wired candidates (FableCut, Blender) are in `workers/README.md`;
  HyperFrames is alive at `heygen-com/hyperframes`, and `fffframes` does not
  exist on GitHub. Open joins are the roadmap debt `SOCKET-GAPS`.
- `master` was fast-forwarded on origin by the operator's decision (see
  `odd/tasks/integration.md`).

## 2026-12-07 · the integration map is recorded

`odd/tasks/integration.md` now holds the Feature Branch Chain map: five slices
with their commit boundaries and line counts, three honest `size:exception`
entries, the dependency order, the verification and rollback boundaries, and
the remote steps that stay with the operator. Boundary suites were run in
detached worktrees (32, 54, 61, 61 tests OK; the tip 62). Documentation only;
no remote state changed.

## 2026-12-07 · the documentation stops naming the origin project

### What drifted (found in the review of 2026-12-07, not in a run)

The channel README, the profile guide and both profiles still pointed at the
origin project: the validation command was `uv run python -m
network.tools.validate_profile` (the real one is `python3 tools/validate.py
<id>`), the catalog table listed `src/network/assets/catalogs/...`, and
`research.profile` resolved in `profiles/research/`. The first instruction of
"create a channel" failed. Five crafts and the guide cited `docs/contracts.md`
while the file sat at the root as `docs-contracts.md`. None of the 26 guards
that file names exist in this repository.

### What changed

- Paths and the validation command now name this repository; the stale
  `[not deployed]` on the research catalog is gone (it resolves through the
  door).
- `docs-contracts.md` moved to `docs/contracts.md`; flows, the context, the
  provenance table and `tests/test_flows.py` follow. Historical changelog
  entries keep the old name on purpose.
- `docs/contracts.md` opens with a provenance notice: its guards are the
  origin's, and the five suites that run here are listed.
- New guard `TheOriginResidueCase` in `tests/test_laws.py`: channels, agents,
  crafts, tools, workers, flows and the root docs may not name `src/network`,
  `network.tools`, `profiles/research` or `assets/catalogs`. Measured: an
  injected line fails it naming file and line. The provenance headers under
  `catalogs/`, `PROVENANCE.md`, `docs/contracts.md` and this changelog are
  history and are not scanned.

Suite: 62 tests OK; both channels validate. No behaviour changed.

## 2026-12-07 · project tracking matches current evidence

### Documentation

- The research-layer feature record is marked completed against its existing
  closing commit; its historical verification evidence is unchanged.
- The roadmap records the operator-confirmed public repository and published
  `docs-hygiene` branch without presenting integration preparation as done.
- Resolving all six regimes through the door found no `narration:` declarations
  and only two `content_ceiling` declarations. The context and roadmap counts
  now match; the prose register split, missing declarations and style-ceiling
  validation remain open debts. No source, catalog, flow, craft or remote state
  changed in this documentation unit.

## 2026-12-05 · the README answers for the project on disk

### What drifted (found in the review of 2026-12-05, not in a run)

`README.md` described a smaller project than the one in the repository: it
counted 16 styles (there are 17), 3 voices (4), 5 research regimes (6 —
`current-affairs` had no row in the table), 6 intensity instruments (7), "the
five crafts" (there are 13), and "five regime flows" (6). Its regime table's
Agent column named role labels — `investigator`, `spec-reader`, `lore-keeper`,
`light-researcher`, `imaginador` — as if they were agent files; they are the
regimes' own vocabulary, and no flow declares them.

### Fixed in this unit

- `README.md`: every count corrected, the `current-affairs` row added, the
  column renamed Role label, and the declared actors stated — `oficio:researcher`
  at the research stage of the five evidence regimes, `oficio:storytelling` for
  `fiction-original` (provisional until `imaginador` exists), with the writer
  split by dramatisation declaration. Verified against `flows/regimes/*.yaml`
  and the catalogs before writing, not from memory.
- `PROVENANCE.md`: `catalods/transitions/` corrected to `catalogs/` — the
  provenance record is law here, and a typo in it is a provenance that lies.
- `.gitignore`: `.atl/` ignored, next to `.store/` — global workflow state is
  not evidence of this project.

### Not fixed, and now scheduled here

- No CI runs the canonical check (`python3 -m unittest discover -s tests`).
  This is why a system `libtmux` pytest plugin that breaks every `pytest`
  invocation went unnoticed: the repository's own checks never ran anywhere.
  The fix is a workflow, not a test edit — recorded so the next session does
  not "fix" the tests.

## 2026-12-04 · segmentation and montage enter the flow vocabulary

### The requirement that changed (recorded before any test was edited)

The operator's pipeline redesign added two stages and re-sequenced the tail.
The old vocabulary was `[research, write, retention, seo, produce, publish]`
with `retention → seo → produce → publish`. The new one is
`[research, write, retention, segmentation, produce, montage, seo, publish]`
with `retention → segmentation → produce → montage → seo → publish`: retention
hands its CTAs to the segmenter rather than to seo, `produce` decides the
manifest, `montage` executes it, and `seo` delivers its package to the
publisher. The `decision.improve → write` loop and its `revision_budget:
channel` are untouched.

### Flows

- `flows/contract.yaml` declares the two new stages in `stage_ids` and in
  `produces`. `flows/tail.yaml` routes them with `oficio:segmenter` and
  `oficio:assembler`. All six regime flows resolve — `OK … V1-V5 hold`.
- No gate was invented for either agent: neither owns a dramatisation gate,
  so `dramatisation_gate` was left alone.

### Tests, changed separately and for the stated reason

- `tests/test_flows.py::assert_resolves` expected `"6 stages"`; the graph now
  carries eight. `test_json_carries_the_resolved_graph_and_the_gate` expected
  `len(plan["stages"]) == 6`. Both numbers follow the requirement change, and
  no assertion was weakened — the same graph shape is asserted, with the two
  new stages now also named so the change is covered rather than dropped.

## 2026-12-04 · the assembler and resumable runs

### Tools

- **`tools/store.py` adds SQLite run persistence in `.store/studio.db`.** One
  stdlib-only schema records runs, hashed artifacts, claims, gaps and
  capability calls. The CLI initialises idempotently, lists runs, shows one
  run's execution record, and logs a stage atomically; unknown verbs are
  refused by name. An artifact is committed only from an existing file whose
  computed digest matches any supplied assertion, and a second artifact for
  the same run and stage is refused. `.store/` is ignored as runtime state,
  not evidence. There is no network access and no model call.

### Craft

- **`agents/assembler` is the single plan-and-execute render agent.** The
  operator chose one assembler rather than separate planning and execution
  agents because the second half would otherwise have to re-derive intent at
  render time, where guesses are expensive. Production still decides
  direction, voice, sound and montage; the assembler executes them and invents
  no replacement when a capability cannot serve the manifest.
- **Capabilities, never names.** The assembler asks `workers/` for what a
  socket must answer and names no generation tool, model, endpoint or version.
  Its order is audio, scene track, then montage. Authored silences become
  exact timeline gaps, voices resolve to declared speaker anchors, and heavy
  generation stays serial on the measured 8188 MiB card.
- **The resume contract is the committed store row.** Every completed stage
  records its artifact and SHA-256. An interrupted run verifies committed
  artifacts, resumes from the last committed stage, never re-renders a
  committed stage and never skips an uncommitted one; an orphaned file alone
  proves nothing. Achieved duration is measured against the segmenter's
  achieved duration and any signed difference is declared, never padded or
  trimmed away. No finished video or render measurement is claimed by this
  contract change.

## 2026-12-04 · the speaker frontier verified

### Craft

- **The anchor id is declared and the two-voice axis is verified.**
  `screenwriter` and `canon-writer` now declare `planning.anchors[].id`, and
  `tests/test_speaker_frontier.py` guards the id, its resolution to exactly one
  anchor, and the refusal of an undeclared id. The chapter-2 run at
  `tests/e2e/speaker-frontier-cap2/` measured 4 marked lines becoming 4 routed
  dialogue lines, with 0 unmarked lines. The missing id was a defect found by
  that run, not by reading the contract; its README keeps every measurement
  unchanged and records the pre-fix manual join in a dated addendum.

## 2026-12-04 · the speaker frontier restored

### Craft

- **The speaker mark is restored in the four writers' Output contracts.**
  `screenwriter` and `canon-writer` mark spoken lines `NARRADOR (VO):` /
  `PERSONAJE (id):`, bind the character id to `planning.anchors`, and refuse an
  embedded prose tag as a speaker. `documentary-writer` and `facts-writer`
  declare narration only: every line is `NARRADOR (VO):`, and a `PERSONAJE
  (id):` mark is refused as a dramatised mouth. `storytelling` points its
  `script.json` at the same law.
- **The segmenter now reads the mark instead of guessing a voice.** Its World
  declares both arriving marks and the voice-anchor binding; its Craft maps
  `PERSONAJE (id):` to `voice: dialogue` with `speaker: <id>`, `NARRADOR (VO):`
  to `voice: narration`, and refuses an unmarked line as a defect.
  `tests/test_speaker_frontier.py` guards the four writers, the segmenter's
  reading rule, and the refusal of an embedded tag as speaker.
- **The two-voice axis is still unverified.** This is a contract repair, not a
  measured render result: until a fresh run produces a tagged dialogue line and
  routes it to the second voice, the chapter-2 record remains the pre-fix
  frontier. Its E2E README gained only a dated addendum; no measurement moved.

## 2026-12-04 · the sockets law gets teeth

### Tools

- **`AGENTS.md` §4 was a comment with no enforcement until now.** The law —
  nothing under `catalogs/` or `agents/` may name a tool, a model, an
  endpoint or a version — had no tool and no test behind it: a catalog could
  spell `HyperFrames` or `FLUX` and nothing would refuse it. The operator's
  requirement was that a tool be swappable without friction — adoptable when
  a better one appears, discardable when it stops serving — and swappability
  with no guard is a promise, not a property.
- **`tests/test_sockets.py` — the guard, two assertions in one file.** It
  declares, in one place at the top, every name this project has ever wired:
  the workers' own tools and the discarded history. Then: (A) the list does
  not drift from the workers — every name `workers/` writes in backticks or
  on a `**Tool:**` line must be declared, so a worker naming a new tool fails
  the suite until the name is declared; that is the test before the tool
  enters, and it makes the guard learn instead of being maintained by
  memory. (B) the boundary holds — no declared name appears in any file under
  `catalogs/` or `agents/`, and on failure it prints the offending file, the
  line number and the line. The suite moves 54 → 56 tests, all green.
- **`tools/probe.py` — a candidate is tested before it is registered.** No
  arguments lists the sockets and their entries. `--dry` (the default)
  checks every entry structurally: the call shape, the capability, the auth
  expectation, the cost or limit note and the retire note, reporting per
  entry what is missing by name — no network, no process, no side effect.
  `--live` runs one entry's smoke command, prints the call before making it,
  and reports the observed latency and the outcome; it requires an explicit
  entry name and refuses more than one entry per invocation, because the
  card is one GPU at a measured 8188 MiB and two heavy generators at once is
  a measured impossibility, not a preference. Same refusal idiom and exit
  codes as `load.py` and `validate.py`: an unknown socket or entry is
  refused by name, never guessed.
- **The swap, in three steps** (now in `workers/README.md`): write the
  candidate's entry; probe the socket dry and once live; re-run the suite —
  it fails until the new tool's name is declared in the banned list, which
  is the moment the swap is recorded. **Retiring is deleting the entry:**
  nothing under `catalogs/` or `agents/` moves, because nothing there names
  the tool — that is the whole point of §4, and the guard is what keeps it
  true. A socket may be left empty and the flow declares the gap rather than
  failing silently.
- **The four worker files gained the fields the probe checks** — `**Auth:**`
  and `**Retire:**` per entry, next to the measured prose, which is
  untouched. The measured numbers (the 8188 MiB card, the 480 s music
  budget, the 8-step draft) stay where they were written; the guard and the
  probe read them, they do not carry them.

## 2026-12-04 · two writers retired, and what they left behind

### Craft

- **`agents/facts-writer/` and `agents/canon-writer/` are archived verbatim in
  `docs/archive/` and deleted.** `docs/archive/facts-writer-2026-12-02.md` and
  `docs/archive/canon-writer-2026-12-02.md` hold each agent's complete
  `SKILL.md` — frontmatter included, byte for byte — preceded only by a
  retirement header that says when and why. The convention is new: `docs/archive/`
  is where a retired craft lives, so a later regime change can revive the law
  without a git archaeology dig.
- **Why: the regime moved underneath them.** Both were written on 2026-12-02
  against the silence, when `curious-facts` and `lore-canon` each declared
  `dramatisation: undeclared` and both agents correctly refused to run until the
  operator decided. The operator decided on 2026-12-03: `curious-facts` →
  `may_not`, `lore-canon` → `may`. That decision falsified `facts-writer` at the
  root — a regime that refuses dramatisation does not need the dramatised
  writer's shape, and its gate is now a door onto a room that will never open —
  and it made `canon-writer`'s refusal gate a prohibition against a regime that
  admits what it refuses. `canon-writer` never wrote a line; `facts-writer`
  never wrote a line. Deleting an agent two days old is not a failure to hide:
  it is the honest consequence of a premise the operator withdrew.
- **What was deliberately kept, so this is a handoff and not an obituary.**
  From `facts-writer`: **one artefact per episode** (a second fact entering the
  narration is a defect, not generosity), **clarity before wonder** (the fact
  arrives and the wonder is what it produces, never an adjective added to it),
  the reduction of the seven scene functions to `context`, `closure` and `cta`
  with no `hook`, `escalation`, `reveal` or `turn`, because a verifiable
  artefact is not an enigma, and the facts test — *if the listener could check
  the claim and would fail, the episode failed*. From `canon-writer`: the
  locator shape — work, edition, position and tier (`primary` | `secondary` |
  `tertiary`) — a tier stated with the claim it supports, and a contradiction
  **marked, never merged**. Both headers say plainly what must NOT come back
  with them: the dramatised frame, and the obsolete gate.
- **The consequence, recorded rather than hidden: `curious-facts`, `lore-canon`
  and `current-affairs` now have no writer of their own.** The family is
  `screenwriter` and `documentary-writer`; `current-affairs` only borrows the
  documentary writer provisionally. `flows/regimes/lore-canon.yaml` and
  `flows/regimes/curious-facts.yaml` still name the retired writers, so V1
  refuses them until a writer is decided — that is the flow resolver correctly
  reporting the truth, not a defect introduced here. Roadmap debt
  `REGIME-REGISTRY` stays open and now carries the assignment as its own
  outstanding step.

## 2026-12-04 · two writers restored, and the retirement retracted

### Craft

- **`agents/facts-writer/` and `agents/canon-writer/` are back, byte-exact from
  the archive.** Each `SKILL.md` is the body of its
  `docs/archive/{facts,canon}-writer-2026-12-02.md` file with the retirement
  header removed, and the restoration was verified with `cmp` before anything
  else was touched. The only edits after the restore are the two paragraphs the
  regime files' change requires — no craft text was rewritten to fit.
- **The retirement diagnosis above is retracted. It was wrong.**
  `facts-writer` was never a dramatised writer waiting for permission: its
  Identity carries the artefact *"without a scene built around it"*, states that
  *"the fact carries itself and needs no scene dressing"* — no invented witness,
  no invented weather, no built tension —, and it refuses the screenwriter
  because *"no dramatisation is admitted here, and the scene sheet does not
  exist here"*. That is exactly what `curious-facts` now declares with
  `may_not`. `canon-writer`'s refusal gate was stale in its wording, but its
  law — the locator of **work + edition + position + tier**, and a contradiction
  **marked, never merged** — is what `lore-canon` needs, and that regime now
  declares `may`. Each agent now declares the permission its regime declares
  and refuses only when the permission is `undeclared` or absent: a silence is
  not a permission.
- **Five tests were red only because the agents were missing, and nothing
  else.** With the two directories away, `python3 -m unittest discover -s
  tests` reported `Ran 54 tests ... FAILED (failures=5)`, every one of them the
  V1 refusal *"actor 'oficio:facts-writer' does not resolve — no
  agents/facts-writer/SKILL.md"* — a missing file, not a refused law. With the
  files restored the suite is `Ran 54 tests ... OK`, and no test, flow or craft
  was edited to get there.
- **What this does not close: `current-affairs` still has no writer of its
  own.** Its permission is `may_not` and it borrows `documentary-writer`
  provisionally, and the narration register per regime is still outstanding.
  Roadmap debt `REGIME-REGISTRY` stays open.

## 2026-12-03 · current-affairs and disputed canon

### Research

- **The sixth regime is `current-affairs`, with `correspondence` verification,
  a `claims-brief` ledger, the `investigator` role label and
  `dramatisation: may_not`.** Its flow routes research to `researcher` and
  writing to `documentary-writer`; V5 accepts the gate. The shared
  three-relations default and support ladder remain intact, while the regime
  explicitly declares `disputed`: incompatible located claims survive with
  their locators, no winner is chosen, and the dispute may be narrated only as
  a dispute, never as a settled fact.
- **Record and assertion are separate by construction.** A record may be canon
  only with a primary source; an assertion never inherits that support. The
  researcher refuses an assertion about an identifiable living person without
  a primary record. Journalism locators declare `spectrum: left` or
  `spectrum: right`; going beyond the record on a disputed assertion requires
  located sources on both poles, and one-sided coverage is an explicit gap.
  Every claim carries `retrieved_at` and must be re-verified for the current
  writing run or omitted as stale.
- `tests/test_research.py` and `tests/test_flows.py` guard the regime, claim
  classes, legal refusal, disputed relation, spectrum poles, expiry and flow
  gate: 48 → 54 tests, all green. No rigor was invented for dramatic-history,
  curious-facts, technical-documentation or fiction-original.
- **Not built, deliberately:** no acquisition adapter, no engine, no new writer
  and no politics channel profile. A channel remains a separate operator
  decision; `AGENTS.md` §7, the writers and `tools/` are untouched.

## 2026-12-03 · research relations, not only precedence

### Research

- **The operator's refinement turns the strict support ladder into a universal
  three-relations model.** `contradicts` keeps canon first on the factual
  conflict without merging or deleting either side; `fills_gap` is solape, so
  tradition layers over canon when canon is silent or only mentions the
  material, and both live with no winner; `refuted_by` marks a rumor refuted by
  canon or tradition. The model is the shared default for history, technology,
  feasible facts and lore, and a regime's `rigor` must declare any modification
  explicitly rather than silently changing the default.
- **The two approved precisions are law.** Refuted means refuted, not deleted:
  the rumor stays on record with its locator and the refuting claim linked.
  Narrative potential is the writer's judgment, never the researcher's: the
  researcher reports layers, locators and gaps without putting taste into
  evidence. The researcher Guard now enforces both precisions alongside the
  existing refusal to promote ambient material.
- The regime contract declares the closed relation vocabulary and shared
  inheritance rule. The lore-canon rigor block needs no change because its
  `contradiction_policy` was already scoped to conflicts; no rigor was invented
  for the other four regimes, and no acquisition adapter or engine was added.
  `tests/test_research.py` adds guards for the three relations, the refutation
  record, writer-only narrative potential and universal-by-default inheritance.

## 2026-12-03 · declared research rigor

### Research

- **The regime contract gains an optional `rigor` block, and lore-canon is its
  first declaration.** Official sources — Black Library, Codex and Games
  Workshop — are `primary` with a `canon` ceiling; Wikihammer and Lexicanum are
  explicitly named `secondary` sources with a `tradition` ceiling; fandom,
  forums and communities are `tertiary` with an `ambient` ceiling for marked
  rumor that is never promoted. Acceptance is per named source, not a hosting
  domain: fandom.com hosting does not demote Wikihammer. Source-count and
  retrieval bounds stay optional and undeclared rather than invented.
- **The shared research core now declares the universal precedence ladder:**
  `CANON MANDA > CONOCIDO, PERO SIN SOPORTE > RUMOR`. Canon may be asserted,
  tradition attributed and ambient marked as rumor; precedence never merges or
  erases conflicting claims, whose locators survive in `contradictions`. The
  researcher enforces named-source and regime ceilings, per-regime required
  locators, and refuses ambient promotion while naming the claim, source and
  ceiling that forbid it. The other four regimes receive no guessed rigor, and
  no acquisition adapter or fetching behavior was added.
- `tests/test_research.py` adds five guards for the optional contract shape,
  the three named lore-canon source classes, the prohibition on domain-based
  source rules, the ambient ceiling and refusal, and the shared precedence
  ladder. `docs/context.md` records the rigor and precedence vocabulary.

## 2026-12-03 · the hybrid research layer

### Research

- **`craft/research.md` and `agents/researcher/SKILL.md` — one shared core and
  one regime-policy researcher.** The core owns atomic claims, closed support
  values, typed locators, legal gaps, refusal-with-exits, the `research.json`
  claims-brief envelope, and the lore-canon extension: `primary`, `secondary`
  and `tertiary` tiers plus contradiction relations whose sides are preserved,
  never merged. The researcher consumes supplied source notes or documents;
  it never fetches its own facts and never becomes a writer or channel stylist.
- **The declared regime agents stay role labels.** `investigator`,
  `light-researcher`, `lore-keeper`, `spec-reader` and `imaginador` remain the
  regimes' own vocabulary; the actual evidence-stage agent is `researcher`.
  The verification drift is repaired against the closed English tokens, the
  copied contract references now say §11, technical claims declare the SHA-256
  their locator requires, and fiction claims use `bible_entry` instead of a URL.
- **The four evidence flows route research to `oficio:researcher`.**
  `fiction-original` remains provisionally on `oficio:storytelling`, explicitly
  awaiting the imaginador and world-bible lifecycle decision.
  `tests/test_research.py` adds seven guards for the door, closed verification
  tokens, role labels, repaired shapes, flow routing and resolution, and the
  canon-ready core.
- **Not built, deliberately:** no source-acquisition adapter or fetch budget,
  no imaginador or world-bible authoring, no engine, no state file or event log,
  and no corroboration threshold. `AGENTS.md` §7 is untouched: this layer calls
  no model and executes no stage.

## 2026-12-03 · the second channel, born from the Immaterium

### Channels

- **`channels/desde-el-inmaterium/` — the first channel of a second regime.**
  A Spanish Warhammer 40k lore channel on the `lore-canon` regime, narrating
  the whole setting from the vantage that sits outside linear time: from the
  War in Heaven to M41, M42 and the speculation, with meta-lore as a declared
  series, not a byproduct. The name comes from the operator's own proposal
  after three rounds of naming research — the term is the setting's own
  (`inmaterium` carries real autocomplete in both Google and YouTube) and it
  collides with nothing. The honest caveats, recorded rather than hidden: the
  phrase itself has no autocomplete, so the search work rides the descriptor
  and the per-episode metadata (`seo.keyword_lexicon`), and the community
  already uses "regreso del inmaterium" as a joke for going silent.
- Every declared name resolves — `validate.py` and `brief.py` both exit 0
  with `_unresolved_names: []` — and the `lore-canon` flow now resolves for a
  REAL channel with its gate accepted: the dramatisation declaration of the
  same date stops being a test fixture and becomes a channel. This is the
  second real channel the project has ever had; the second voice (`es`)
  existed, the second regime did not.
- Not in this work unit, on purpose: the run. `AGENTS.md` §7 is untouched —
  nothing here executes a stage. The first real episode is its own decision.

## 2026-12-03 · the operator release, declared

### Contracts

- **`docs-contracts.md` §10 gains *The gate, and who may release it.*** A
  compatibility or routing gate is closed by default; the release is the
  operator's, per run, arriving with the operator's command on the request
  never with the data; one run's release never becomes the next run's
  default. And the sentence the whole entry exists for: **the absence of a
  release in a request is the default gate deciding — it is not a statement
  that the release is unavailable.** The operator's reason, recorded
  verbatim in intent: a model can read "not mentioned" as "forbidden", and
  silence must not become law. What is wired today is the `content_override`
  leak check in `tools/validate.py` (a channel may not declare its own
  licence); the reader that would honour a per-run release over a routing
  gate belongs to the deferred motor and is declared `[planned]`.
- `flows/contract.yaml` now points its V5 gate at that paragraph,
  `docs/context.md` gains the **operator release** vocabulary row, and
  `tests/test_flows.py::TheReleaseIsDeclaredCase` fails if the declaration
  disappears from either reader — a rule without a guard is prose.

## 2026-12-03 · the dramatisation declaration

### Regimes

- **The operator's decision on the two gated regimes, declared in the regime
  files: `lore-canon` → `dramatisation: may`, `curious-facts` →
  `dramatisation: may_not`.** Canon is fantasy and literary writing — the
  dramatisation is part of the interest — so `lore-canon` admits the
  dramatised writer with the bound that canon decides what is true: build
  scene, atmosphere and interiority from the work, invent no canon event,
  merge no marked contradiction, retcon nothing, complete nothing.
  `curious-facts` stays non-dramatic: ameno and simple, no strong plot, one
  artefact plainly carried, with the operator's register kept verbatim in
  the note.
- **Both flows now resolve with the gate accepted** — the
  `REFUSED (flagged)` line is gone from `lore-canon` and `curious-facts`.
  V5 still flags an `undeclared` gate, now from a fixture the test owns
  (`v5-undeclared-gate`, flow file and regime file written and removed by
  the test), because no real regime declares `undeclared` anymore.
- **SKILLs rewritten where the declaration falsified a claim:**
  `agents/canon-writer/SKILL.md` — Identity now declares `may` with the
  bound (dramatisation admitted, canon decides truth), the screenwriter
  refusal is reframed to inventing, and the scene-sheet question is recorded
  open; `agents/facts-writer/SKILL.md` — the `undeclared` declaration is
  replaced by `may_not`, and "no dramatisation is admitted here" is now true,
  not aspirational. The refusal gate on `undeclared`/absent is kept in both.
- **What this does not close:** roadmap debt `REGIME-REGISTRY` stays open —
  the narration register per regime and, for `lore-canon`, whether the scene
  sheet `craft/dramatisation.md` now applies. No `narration:` field was
  added, no scene sheet was imported, `flows/contract.yaml` needed no change
  (its gate table already mapped both writers).

## 2026-12-03 · the declarative flow resolver

### Flows

- **`flows/` — the flow as data: `contract.yaml` (the closed vocabulary —
  stage ids, transition keys, actor kinds, loop budgets, and each writer's
  dramatisation gate), `tail.yaml` (the shared tail
  `retention → seo → produce → publish`, written once), and five regime flows,
  each a head (`research → write`) plus `include: tail`.** Five regimes ×
  the tail composes by addition instead of by product. `docs-contracts.md`
  §10 (L8) and §13 are cited for lineage only — traceability, not authority:
  that file predates the crafts and the crafts govern (context known issue 3);
  what governs here is `flows/contract.yaml` plus the `tools/` idiom.
- **`tools/flows.py` — resolves and validates a graph; it never executes
  anything.** Same idiom as `validate.py` and `load.py`: read YAML, print or
  refuse, no model, no network, no writes. The laws: V1 every actor resolves
  (`operator`, `oficio:<name>`, `tool:<path>`); V2 every stage declares a
  transition for every outcome it can produce; V3 every transition targets a
  stage that exists (or `end`); V4 every loop declares its budget; V5 the
  writer's dramatisation gate against the regime's declared value. Exit 0 the
  graph holds, 1 a refused law, 2 usage or unknown regime — every refusal
  names the offending value and the exit.
- **V5 moves the regime refusal from runtime to load time; it does not open
  the gate.** `curious-facts` and `lore-canon` still declare
  `dramatisation: undeclared`: their flows resolve with the refusal FLAGGED
  (exit 0) because the SKILLs refuse the *write stage*, not the flow
  document — the refusal text (regime, value, writer, exits) is named at
  load, before the research is paid for. `facts-writer` and `canon-writer`
  remain gated and still need the operator's decision. Gate checked at load
  is not gate open: roadmap debt `REGIME-REGISTRY` stays fully open.
- **What this does not close.** Flows validate the graph, not the prose:
  nothing in `flows/` checks names, figures, statuses or length, and
  roadmap debt `PROSE-LINT` stays fully open. Nothing under `flows/` calls a
  model, spawns a stage, walks the graph or keeps state, a log or a resume —
  `AGENTS.md` §7 remains in force ("it never calls a model, never decides"),
  and the motor that walks a resolved graph is a separate, undecided question
  (provisional B1: the session is the motor).

### Repo

- `tests/test_flows.py` — one test per law V1–V5, each asserting the refusal
  text (V5 twice: the load-time flag and the fatal path), one happy path per
  regime, and the tool's exits: 16 → 30 tests, all green.
- `README.md`, `AGENTS.md` (routing note: flows resolve, the door still
  serves), `docs/context.md` (structure, the **flow** vocabulary entry, and
  known issue 5 corrected — only `.atl/` stays untracked, deliberately),
  `docs/roadmap.md` (the flows line).

## 2026-12-02 · the writer family

### Craft

- **Three new writers, one per regime family: `agents/documentary-writer`,
  `agents/facts-writer`, `agents/canon-writer`.** Same skeleton, same idiom, same
  contract (`"2"`, inherited from the screenwriter), same input table without a
  `scene_sheet` row, because `craft/dramatisation.md` is not for their regimes.
  Each carries only its own law —the documentary writer's versioned precision,
  the facts writer's one artefact, the canon writer's tier discipline and marked
  contradictions— and references the crafts for everything shared.
- **`craft/prose.md` § *The oral register* — the oral syntax and the anti-AI
  prose laws extracted from `agents/screenwriter/SKILL.md`.** They are universal
  to any narration this project writes, and they were being carried by one agent
  and would have been copied into four. Four copies of one law is four laws that
  drift apart, which is the bloat defect this project rejects: the section now
  lives once, in the generation layer, and every writer references it. What is
  dramatisation-specific —the close rule, the physical anchor, the intrigue and
  the speculation on the void— stayed with the screenwriter that owns them.
- **Honest record of the state of the three: two of them serve regimes whose
  dramatisation permission is `undeclared`.** `facts-writer` serves
  `curious-facts` and `canon-writer` serves `lore-canon`; both regime files
  declare `undeclared`, so both agents are built and refuse to run until the
  operator decides, and both say so plainly in their `## Identity`. Only
  `documentary-writer` can write today, because
  `technical-documentation` declares `may_not` —which it honours as the
  documentary register it is, not as a prohibition it works around. See roadmap
  debt `REGIME-REGISTRY`.
- The screenwriter's prose block is now one paragraph pointing at the craft, so
  the agent is shorter by the laws it no longer repeats and its Guard is
  unchanged.

### Repo

- `docs/context.md` — the `agents/` line lists the family plainly, and the
  vocabulary table gains **writer family**.
- `tests/e2e/screenwriter-cap2/README.md` — one sentence recording that the
  screenwriter's prose hygiene was moved to the craft after that run, so the
  record is of the pre-split contract. No measured result or sha256 was touched.

## 2026-12-02 · the screenwriter

### Craft

- `agents/screenwriter/SKILL.md` — new: the dramatised narration for the ear
  and the visual sheets for the eye, implementing `agente-version-21.md`.
  The sections the project already owned —the scene functions and the
  hook's unit (`craft/scenes.md`), the register and the exemplar
  (`craft/prose.md`), the scene sheet (`craft/dramatisation.md`), and the
  dramatisation-versus-record law
  (`catalogs/research/dramatic-history.yaml`) —were referenced, not
  re-pasted. The agent adds what the source contract lacked: an input
  contract (`profile`, `brief`, `regime`, `scene_sheet`, `source_notes`) with
  the brief as the only source of fact. Visual sheets are declared and bounded
  against `agents/production`: the screenwriter produces them, production
  turns them into a manifest, and the narration is never rewritten to serve a
  sheet.
- `agents/storytelling/SKILL.md` — one paragraph naming the screenwriter as the
  commissionable narration agent, on the same scene sheet and the same world
  law.

### Catalogs

- `catalogs/research/contract.yaml` — two new optional fields,
  `dramatisation` and `dramatisation_note`, and a closed vocabulary for the
  first: `may`, `may_not`, `undeclared`. A regime that has not decided declares
  `undeclared` —never a guessed permission— which is the doctrine
  `craft/dramatisation.md` § Activation Contract already carried in prose.
- One declaration per regime, placed after its coherence and ceiling fields:
  `dramatic-history` and `fiction-original` declare `may`;
  `technical-documentation` declares `may_not`, because the fact is the fact of
  a named version of a named system and dramatising it produces a false fact;
  `curious-facts` and `lore-canon` declare `undeclared` and leave the decision
  to the operator, through the regime debt.
- `agents/screenwriter/SKILL.md` — the gate. Before the first word the agent
  reads `regime.dramatisation`: it writes on `may`, and it refuses on
  `may_not` or `undeclared` —or when the field is absent— naming the regime,
  the value it declares and what the operator must decide. The inputs table
  records the field alongside what may be dramatised and what is rigid.
- **Honest record of the defect this closes:** four of the five regimes were
  silent, and in this project silence is read as permission. The screenwriter
  took `regime` as an input while nothing declared for which regimes it may
  write, so the dramatised writer could have applied dramatic law to
  `technical-documentation`, where dramatising is forbidden. The silence is now
  a recorded refusal, not a licence.

## 2026-12-01 · dramatisation before prose

### Craft

- `craft/dramatisation.md` and `craft/assets/scene-sheet-template.md` — new:
  the model generates the scene sheet from the complete brief and a human
  audits it before prose is written.
- The prose engine's "The dramatic imperative" and "Character and human drama"
  were not enough: the brief supplied no place or body, so the prose reported
  instead of dramatising. The sheet supplies the scene material; it does not
  replace the prose pass.

## 2026-12-01 · the narration engine, the regimes, and the record

### Catalogs

- **The research family completed to five regimes.** `curious-facts`,
  `lore-canon` and `fiction-original` ported from
  `agentic-manages-network-channels-old/network/application/profiles/research/`
  and verified field by field. `dramatic-history` occupies the slot the
  origin's `historical-documentary` filled, rewritten to the operator's
  specification. `technical-documentation` was present but undocumented —its
  origin is now recorded. `PROVENANCE.md` carries the port table.
- **The door was closed to `research`** and its absence is what forced an
  actor to browse a catalog folder to answer a question about it. Fixed:
  `tools/load.py` now serves `research` and still refuses a near-miss name.

### Craft

- `craft/scenes.md` — new: the seven functions as obligations, the premise
  (not the question), the thread map, and the universal rules. Two rules were
  wrong when written and were corrected in conversation: *a scene may not pay
  the debt it opens* (not every question is a debt), and the inventory
  sentence (a description is a moment).
- `craft/prose.md` — new: the register, read from a measured exemplar, with
  the repair table for its anti-patterns.
- `craft/prose-prompt.md` — new, then rewritten from zero. The reactive
  version (thirteen prohibitions, five iterations, measured 60→85%) is
  retired; the replacement is positive-first. The whole record, with the
  example prose and the failures, is `docs/narration-engine.md`.
- `craft/platform.md` — new: YouTube's advertiser-friendly tiers quoted, the
  line a writer can be held to (*implying the death pays; describing it does
  not*), and what belongs to packaging instead of the script.
- `craft/rubric.md` — `hook` redefined as *the question is still open when the
  scene ends*; `economy` added as a dimension; `improve` admits removals.

### The script

- `channels/pasado-oscuro/assets/guion/guion-cap1.yaml` — chapter 1, 18
  lines, 798 words, ~6:27 with the authored silences. Hook (operator's),
  the context scene generated by the instrument, the escalation, and the
  source index in the file.
- `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` — the complete
  brief for chapter 2: the material with statuses, the palette, the exact
  block, and the list of what does not exist.

### The engine, honestly

Five runs of the decoration engine on the same brief produced four of the six
defects its own catalog documents (corrupted nouns, invented circumstance,
weak length control, status shifts). The prompt is finished as a generator;
the invariables are proposed as a checker, not built. Debt: `PROSE-LINT`.

### Repo

- Apache License 2.0 added.
- README rewritten, `docs/` created: context, roadmap, changelog, and the
  narration record.
- The git history before this session ends the project's earlier work; this
  documentation set is the first commit of the new one.