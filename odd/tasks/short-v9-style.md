# Short v9 — true 10 min, dark-age animated stills, top bar gone

**Feature:** `short-v9-style`
**Branch:** `feat/short-v9-style` (channel-studio local only; from `feat/myth-sell-first-v7`)
**Status:** done — verdict PENDING OPERATOR (see Verification evidence)
**Route:** delegated direct (one writer: profile recalibration + script trim + stills regen + composition + render)

## Operator verdict addressed (2026-12-15, recorded in short-test README v8 addendum)

V8 approved directionally with three faults: (1) summarized test delivered
13.7 min, not ~10 — estimates lie because `articulation_wpm: 198` is the old
Chatterbox measurement while IndexTTS-2.5 actually articulates ~152 wpm;
(2) images came out nearly PHOTOREALISTIC — wrong look: intended style is
dark-age ANIMATED illustration (the inmaterium former default,
`dark-fantasy-animated`, now pasado-oscuro's profile default), not photo;
(3) top timeline/progress bar must go entirely — ticker text and indicator
with background must never coexist; one element or the other.

## Tasks

- [x] **T1 — Recalibrate profile rates from measured IndexTTS pace.**
  `channels/pasado-oscuro/profile.yaml`: `articulation_wpm` 198 → measured
  IndexTTS-2.5 range (chapter groups 149–165, prologue 146–160; declare
  **152** with dated provenance comment naming both measurements and that
  198 was the Chatterbox voice). `reading_rate_wpm` 155 → **140** (measured
  delivered globals: chapter 132, prologue-short ~139; 140 also matches the
  original MP3 reference global — state provenance). Update adjacent comments
  (the "gap is SPACING (~170 with 1.2s between lines)" line is stale for this
  engine — replace with measured reality). Tests: per-channel rate locks in
  `tests/test_narration_lint.py` updated with stated contract reason
  (operator verdict + measured pace); profile validate OK. Inmaterium profile
  untouched (its rates are its own voice's; IndexTTS articulation there is
  unmeasured — note in odd doc, do not invent).
- [x] **T2 — True-10-min short script.** Trim the v8 prologue script
  (`tests/e2e/chapter-short-test/segmented-v7.yaml` is the v8 source — verify)
  to a delivered ~10 min using the NEW articulation 152 in the segmenter
  formula: target ≈1,380–1,450 words incl. pauses landing 9.5–10.5 min
  estimated AND expected delivered (state both estimates). Cut by removing
  whole beats/lines (not padding new prose): keep hook→vampiresa peak→
  bath legend→numbers register moment (numbers infographic beat preserved)→
  open question close. Intents/ramps of kept lines unchanged (revalidate
  adjacent deltas at cut seams; adjust intensities only where a cut creates
  a >0.25 jump — bridge via nearest kept line values, document). Output:
  `segmented-v9.yaml` + `lines-v9.yaml` in the short-test dir.
- [x] **T3 — Stills in dark-age ANIMATED style.** Regenerate ALL stills used
  by the short script in `dark-fantasy-animated` style via the image service
  (workers/images.md contract: pass the style NAME correctly — diagnose why
  moss sessions came out photoreal: style argument not reaching the model,
  or model bias; fix the CALL, using production model only if it can honor
  animated illustration, else the test model with explicit animated-illustration
  prompt discipline). Subjects/intensity = v8 approved content (vampiresa
  silhouette, basin prop empty basin red surface, castle, corridor, manuscript)
  — same compositions, animated rendering. Era 1610 discipline + hard limits
  unchanged (no gore/bathing act/minors in danger/readable text). Verify by
  thumbnails: every still reads painted/animated, zero photoreal frames.
- [x] **T4 — Composition: top bar deleted.** Builder: remove the top progress
  bar element and its windows completely (grep-proof: no progress-bar artefacts
  in built HTML). Ticker remains the ONLY top element, only in its bursts;
  audit must show zero frames with two top elements coexisting. Rebuild
  composition with v9 script spans + new stills; check 0 errors.
- [x] **T5 — Render + measure + close.** guion (verify) → IndexTTS fragments
  (new lines only change) → mixes reusing v8 cues by type (no new ACE unless
  a group vanished/merged — state) → render → CRF21 upload encode →
  `evidence/prologo-v9.mp4`. Measure: delivered duration (target 9.5–10.5,
  report actual), ASR coverage, F0 smoothness, size/bitrate, thumbnails
  (animated stills proof, ticker-only top moment, numbers infographic).
  Append v9 addendum to short-test README (recalibration table old→new rates,
  verdict PENDING OPERATOR). locutor-norms note if rate semantics text changed;
  changelog entry. Suite green (expect 234 + rate-lock updates), validate OK,
  git clean, local only.

## Verification evidence

- T1: `channels/pasado-oscuro/profile.yaml` articulation 198 → **152**,
  reading_rate 155 → **140** (dated provenance comments; inmaterium untouched,
  its IndexTTS pace unmeasured — noted, not invented). Test locks updated with
  contract reason in-code: `test_narration_lint` per-channel lock, plus the two
  chapter-scale estimate ceilings computed at 198 (`test_chapter_script`
  32 → 36 min at true 35.04; `test_bathory_chapter_script` 34 → 40 min at
  38.96). `tools/validate.py pasado-oscuro` OK. Suite: **234 tests OK**.
- T2: 22 whole lines cut from the v7 (= v8) script (`segmented-v9.yaml`,
  `orig_line` per kept line; cut map in the short-test README v9 addendum).
  58 lines / 1,394 words; estimate 599.9 s = 10.00 min at 152; max seam
  ramp Δ 0.25, no intensity adjustments needed. `guion.py` exit 0.
- T3: diagnosis — v7/v8 scripts passed no style name (prompt-only service) in
  the old ink-wash register; moss test still (seed 8911) with the explicit
  dark-fantasy-animated register proved moss honors animated, so production
  stays. All 11 stills regenerated (seeds 8911–8921), same v8 compositions
  incl. empty-basin tableau; contact sheet viewed: every frame painted/
  animated, zero photoreal. Deviation: v8 eq grade measured crushing cel
  flats (scene-05 mean luma 14.2 → 1.9, subjects vanish) — replaced with
  contrast 1.05 / saturation 1.05, documented in `assemble_images_v9.py`.
- T4: `build_composition_v9.py` — top indicator element/windows/CSS/JS/audit
  deleted; `grep -ci progress` = 0 on built HTML and builder; audit progress
  rows []; ticker sole top-strip element (8 bursts). HyperFrames check
  0 errors (7 warnings, inherited classes).
- T5: IndexTTS (GPU free 7535 → 2274 → 876 → 7535 MiB, nothing killed) →
  narration 598.28 s (speech 152.2 wpm — declared 152 validated); mix reuses
  the 12 v8 tension cues by (type,mood) group (no new ACE), −17.99 LUFS;
  final `evidence/prologo-v9.mp4` **599.317 s (9.99 min)**, 90,488,102 B,
  1.21 Mbps, sha256 `9dae6c852efea2cb2ed347283c3b6937193b7df11d7766d9bc579adc4a0029c4`;
  ASR whole 0.9168; F0 max Δ 16.78 Hz (peak 112.32 → bridge 92.5 Hz);
  thumbnails viewed (ticker-top, vampiresa, basin, castle, numbers, closing).
  Constitution check: **delivered 9.99 min inside 9.5–10.5 — the estimate
  (599.9 s) told the truth (Δ −0.1%).** Verdict PENDING OPERATOR.

## Amendment 2026-12-16 — v9.1 superseded by v9.2 (feat/text-exclusivity-v91)

Operator verdict on v9: visual/story/music fine; ONE fault — banner and
statement texts showing at once. Texts must be exclusive (one at a time).
Mid-pass amendment (before any v9.1 render; the v9.1 composition was built
and audited but never rendered, no `prologo-v9.1.mp4` exists): the 10-min
cut feels cramped — restore ~15–20 cut lines and raise inter-line pauses
(test-scoped 1400/1600/2000 ms; global craft band untouched). Amended
deliverable: `evidence/prologo-v9.2.mp4`, 820.672 s (13.68 min), 75 lines /
1,788 words (17 restored), estimate 820.0 s at articulation 152, delivered
within 0.1%. Text-exclusivity scheduler in the builder (statement → banner
→ deferred date/question cards; ticker exempt separate zone): pairwise
text overlaps asserted 0 (former fault: 5.90 s banner×statement in all 11
scenes), 5 card shifts, 0 dropped. Invariant codified in `workers/render.md`.
Full evidence in the short-test README v9.2 addendum. Verdict PENDING OPERATOR.
