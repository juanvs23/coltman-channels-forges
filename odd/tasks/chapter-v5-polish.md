# Chapter v5 polish — transient overlays, opening music intrigue, upload encode

**Feature:** `chapter-v5-polish`
**Branch:** `feat/chapter-v5-polish` (channel-studio local only; from `feat/bathory-chapter`)
**Status:** STOPPED 2026-12-15 (operator pivot) — superseded by the short test (`tests/e2e/chapter-short-test/`). The full-chapter v5 render was NOT done; no GPU/render stage was launched after the stop.
**Route:** delegated direct (one writer: composition builder + ACE cue regen + re-render + encode)
**Delivery strategy:** `ask-on-risk`

## Operator verdict addressed (2026-12-15, recorded in bathory README)

Chapter v1 render: narration fine. Failures: (1) HTML segments must not stay
on screen the whole time — show, be seen, disappear; (2) music doesn't fit
the moments — opening calls to calm when it should be intriguing, strong,
somewhat medieval; (3) file weight questioned (720p = 1.1 GB).

Weight diagnosis (parent, arithmetic): 1,175,356,788 B / 2259.2 s ≈
**4.16 Mbps average** — HyperFrames capture encoded at libx264 CRF 16
(near-transparent) preset medium; Ken Burns stills + grain inflate entropy.
Under YouTube's 720p30 guidance (~5 Mbps) but wasteful: CRF 21 + VBV cap
keeps text edges acceptable at roughly half the size. This pass encodes the
upload copy CRF 21 / VBV maxrate ~2500k and reports the delta; the CRF16
master stays as mezzanine evidence.

## Tasks

- [ ] **T1 — Transient overlays (composition v5).** In the generalized builder
  (`tests/e2e/full-chapter-bathory/evidence/render/composition` pattern +
  assembler contract in `workers/render.md`): banner shows ~6–8 s then
  animates out before scene end (never full-span dwell); statement text
  front-loaded and gone (already); marquee ticker becomes BURSTS (opening,
  act transitions, reveal/number moments) instead of permanent — items and
  timing from scene spans; SVG timeline keeps only a thin progress sense:
  full timeline visible at dated scenes + intro/closure, dimmed/absent
  in-between (choose discreet: progress bar permanent-thin is allowed,
  labeled timeline transient at dated scenes); number-gap bars only during
  reveal span. Crossfades + Ken Burns unchanged. Rule written into
  `workers/render.md` + assembler craft: *every HTML text layer has an
  entrance, a readable dwell and an exit; nothing textual dwells a whole scene*.
- [ ] **T2 — Opening music intrigue.** Regenerate ACE cues for the opening
  groups (hook/context) with medieval-intrigue captions (low strings,
  frame drums/hurdy-gurdy edge, ominous drone — strong from second one;
  no calm/calm-resolve language); keep later groups' cues, re-match
  loudness pre-duck as before. Spot-check via loudness/energy stats per cue
  (report RMS/LUFS per cue; fit verdict is operator ear). Save cues under
  episode evidence `v5/cues/` (in-project destinations).
- [ ] **T3 — Recompose + render v5 (reuse narration/stills).** Narration and
  stills from v1 render reused read-only (no TTS/image regen). New mix only
  for regenerated groups (music_mix per group, 1 s=crossfade seams as v4).
  Composition v5 → HyperFrames check 0 errors → render master; then the
  UPLOAD encode: if hyperframes CLI exposes crf/quality flags use CRF 21
  there, else transcode master with ffmpeg libx264 CRF 21 preset slow,
  VBV maxrate 2500k bufsize 5000k, AAC 160k → `evidence/episodio-completo-v5.mp4`.
  Report: master vs upload sizes, average bitrates, ffprobe both, PSNR-ish
  spot metric optional (ffmpeg psnr filter on 2 segments if cheap).
- [ ] **T4 — Verify + close.** Thumbnails: banner mid-dwell, banner AFTER
  exit window (must be gone), ticker burst on/off moments, reveal bars.
  Overlay dwell audit from composition timings (list per layer start/end vs
  scene spans — max dwell per element class printed). Append v5 addendum to
  bathory README (verdict PENDING OPERATOR). Docs: render.md contract +
  locutor-norms note if a rule changed; changelog. Suite green, tree clean,
  local commits only.


## STOP snapshot (2026-12-15, operator pivot to short test)

Written when the v5 writer was halted at a safe point (no GPU/render process
running; builder file hash stable). State at the stop:

- **Done.** T1 transient overlays in the builders: banner dwell capped
  (in +0.5 s, gone +7.6 s), ticker bursts (opening/transitions/reveal),
  statement front-loaded (gone +6.7 s), labelled timeline windows only,
  top progress bar transient (opening/transitions/closure windows with the
  fill tweening underneath), full-screen timeline takeover (24–44 s) and
  full-screen numbers takeover at the reveal scene. The generalized
  builders (`full-episode-pasado-oscuro`, `full-episode-desde-el-inmaterium`)
  carry the same transient rule. Contract text committed in
  `workers/render.md` (*Transient overlay rule*), `agents/assembler/SKILL.md`
  and a `docs/locutor-norms.md` §9 note. Builder smoke-verified on the full
  chapter into a temp dir (audit: banner max dwell 7.1 s, ticker 20 s bursts,
  takeovers present); suite green (233 tests).
- **Done (audio side).** T2 opening cues regenerated: 3 medieval-intrigue ACE
  cues (groups 0–2), loudness-matched to −18 LUFS pre-duck, energy check on
  disk; groups 0–2 remixed and `evidence/v5/mezcla-v5.wav` assembled with
  1 s acrossfade seams (narration reused read-only). Evidence under
  `evidence/v5/` (gitignored wavs; scripts `gen_cues_v5.py` / `mix_v5.py`
  committed). Still-review contact sheets under `evidence/v5/still-review/`. The in-flight
  image script (`gen_images_v5.sh`, committed in the addendum) was allowed
  to finish as the single running command after the stop: 5 era offenders
  regenerated (01, 05, 09, 10, 11) into `evidence/v5/images/` —visually
  verified era-correct— and the 7 kept stills copied alongside. No render
  or ACE stage was launched after the stop.
- **Partial.** `evidence/v5/composition/` was built by an earlier iteration
  of the builder; the settled builder was smoke-run only to a temp dir, so
  the on-disk v5 composition does not include the final edits. A
  `minitest/mini.mp4` smoke render exists from mid-work. The overlay audit
  JSON on disk predates the settled builder.
- **Not done (abandoned scope).** T3 full v5 render + upload encode (no
  `episodio-completo-v5.mp4` was produced); T4 v5 thumbnails/README addendum.
- **Untouched.** Full-chapter narration and stills (read-only inputs), the
  v1 render evidence, and the inmaterium/pasado episodes themselves (only
  their builder pattern files were generalized).
- **Reverted.** Nothing reverted to HEAD — every dirty file was coherent
  (suite green, builder smoke-verified) and is committed as this snapshot.
  One transient file was deleted instead of committed:
  `.cache/acestep/progress_estimates.json` (ACE progress cache written in
  the repo root; regenerable runtime state, not evidence).

## Verification evidence

- Pending.

## Next step

Superseded: the deliverable is now the ~10-minute short test with the v5
fixes applied (`tests/e2e/chapter-short-test/`, verdict PENDING OPERATOR).
Resume the full-chapter v5 render only on a fresh operator go.
