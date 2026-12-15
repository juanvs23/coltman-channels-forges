# Prose register v3 — plain platform language, imagination and expectation

**Feature:** `prose-register-v3`
**Branch:** `feat/prose-register-v3` (channel-studio local only; from `feat/emotion-visual-v2`)
**Status:** in progress
**Route:** delegated direct (one writer: shared prose craft + episode rewrite + re-render)
**Delivery strategy:** `ask-on-risk`

## Operator verdict addressed (2026-12-15, recorded in pasado README v2 addendum)

V2 (emotion ramps + visual layers): **improved without doubt**. Remaining
gap is the prose: still too contrived/formal for platform/social video.
Direction: less formal language, better-used references, writing that calls
the viewer's imagination and expectation; uncommon words (e.g. «badajo»)
must go.

## Tasks

- [x] **T1 — Register contract in the shared prose craft.** Update
  `craft/prose.md` (the shared prose contract all writers reference — verify
  the reference chain from writer SKILL.md files first; if register rules
  live partly in `docs/locutor-norms.md`, update both consistently):
  platform-native register for narration — common-frequency vocabulary
  (no archaic/rare words; unavoidable historical terms get an instant plain
  gloss or are replaced — «badajo» is the canonical bad example), short
  spoken sentences, hook in the first line, open loops/expectation devices
  (unanswered question, promised payoff), direct address and sensory
  concrete imagery in moderation, recognizable references/analogies from
  everyday life anchored to the ticker dates already used, read-aloud test
  (if you stumble saying it, rewrite it). Formal-but-clear ≠ slangy:
  no obscenity, no perishable generational slang. Tests: oficios locks
  asserting the register rules exist in the shared contract (keyword-level,
  following existing lock style).
- [x] **T2 — Pasado-oscuro script rewrite (same story, plain register).**
  Rewrite the 11 lines of `tests/e2e/full-episode-pasado-oscuro/` (from its
  `segmented-v2.yaml` texts) preserving: story facts and dates (1610, the
  bell, the fifty years, etc.), scene functions/order, emotion ramp values
  per line (v2 arc unchanged), music cue types per scene, visual shots +
  banner/ticker data (dates/key points carried over, wording may simplify).
  New texts: shorter spoken sentences, hook first line may be rewritten for
  platform retention (fact-preserving), expectation devices at escalation/
  reveal boundaries, zero rare words (self-check: any word you'd need to
  look up gets replaced or glossed in-line plainly).
  Deliverable: `segmented-v3.yaml` alongside v2 (v2 untouched as record).
- [x] **T3 — Render v3 + measure.** guion (verify fields) → wired IndexTTS
  fragments+join → per-scene mixes reusing v2 cues → composition v2 builder
  (existing stills reused; banners/ticker text updated from v3 visuals) →
  `evidence/episodio-completo-v3.mp4`. Measure vs v2: per-line wpm/coverage
  (ASR should hear common words better — report deltas honestly), F0 jumps
  stay smooth (max consecutive |ΔF0| comparable to v2's 11.2 Hz), mix LUFS,
  thumbnails (banner/ticker/fade). Append v3 addendum to the episode README
  (verdict PENDING OPERATOR, target > v2).
- [x] **T4 — Docs + close.** `docs/locutor-norms.md` register section (or §9
  subsection), changelog entry, odd doc evidence/hashes. Full suite green
  (`python3 -m unittest discover -s tests`), validate pasado OK, git clean,
  local commits only. Inmaterium rewrite NOT in this task (operator scores
  v3 first; same contract then applies there).

## Verification evidence

- `python3 -m unittest discover -s tests`: **213 tests OK** (212 baseline + 1 new register lock).
- `python3 tools/validate.py pasado-oscuro`: OK (7 names declared, all resolve).
- `python3 tools/guion.py segmented-v3.yaml pasado-oscuro`: exit 0; 11 lines, banner+ticker on all lines, ramp intensities verbatim, zero rare words in the guion.
- Invariants: scene/emotion/music/pause per line identical to v2 (programmatic check); rare words («badajo», «tañido», «yugo», «alguacil», «campanario», «repicar») absent file-wide from v3; facts 1610/cincuenta años/segunda noche/al amanecer/invierno present; 19–27 words/line.
- GPU (IndexTTS wired): 323 → 5584 → **323 MiB** (snapshots `evidence/v3/vram-{before,after-warm,after-down}.txt`); nothing killed but our own hosts.
- ffprobe `evidence/episodio-completo-v3.mp4`: h264 1280×720 + AAC, **136.433 s** vs narration 136.424 s (+0.009 s, within ±0.5 s). HyperFrames check 0 errors (1 medallion texture warning, same class as v2).
- Measurements (`evidence/v3/measurements-v3.json`, same method as v2): ASR coverage mean **.961 → .979** (v3 all 1.00 except L4 .77 spelled-year); mix **−17.99 LUFS / −1.79 dBTP**; **F0 max jump 11.23 → 26.69 Hz at L8** — honest regression from the L7 angry-.4 take (79.8 wpm, F0 118.92 Hz; deterministic re-render identical; script not retuned to chase the proxy).
- Commits (local only): `569b1ba` docs(prose) register contract; `0613705` test(e2e) segmented-v3; final docs/test commit below.
- Hashes (SHA-256): `segmented-v3.yaml` `d66ccb3be6b43f8b85cc6006d6e2c2a9e72eee5ff3a69a80f206a441535d301c`; `measure_v3.py` `ee5f8ecd5b603957be36b08d741abfea0dfd561692fd014bcdc3ff6221735bdc`.

## Next step

Operator re-scores prose/register on v3 (verdict in the episode README v3
addendum: PENDING OPERATOR, target > v2), incl. the flagged L7 take. If
approved, port the register rewrite to the inmaterium episode as follow-up.
