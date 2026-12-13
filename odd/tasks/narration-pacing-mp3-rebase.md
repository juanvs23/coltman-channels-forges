# Narration pacing MP3 rebase — faithful phrase pauses from reference audio

**Feature:** `narration-pacing-mp3-rebase`
**Branch:** `feat/narration-pacing-mp3-rebase`
**Status:** done — parent-verified 2026-12-13 (spot check below); no push/PR/merge (operator's call)
**Route:** delegated direct (writer trigger: profile + segmenter craft + assembler/voice docs + tests)
**Delivery strategy:** `ask-on-risk` (forecast well under 400 authored lines; no chain expected)
**Receipt-driven development:** off until the operator enables it; do not enable
**TDD:** unresolved (no project/session config declares it); ordinary functional checks required
**Canonical test runner:** `python3 -m unittest discover -s tests`
**Engram mirror:** `odd/narration-pacing-mp3-rebase/tasks`

## Objective

Rebase `pasado-oscuro` narration timing on the measured rhythm of the reference
audio `/home/juanvs23/Documentos/El Ejército Maya que Obedecía a una Cruz la
Rebelión que México OLVIDÓ - Guerra Brutal.mp3` (3351 s, 55:51): speech speed
and the spaces between audio moments (phrase/segment breaks).

## Measured reference (2026-12-13, this session)

- Articulation (speech-only, whisper-base word timestamps over four 120 s
  samples, 1117 words): **~179 wpm** (per-sample 165–190).
- Global pace including pauses: **~140 wpm** (132–148 per sample).
- Phrase-break gaps (>0.25 s between words): median **0.57 s**, concentrated in
  **0.5–0.8 s** (123 of ~168 breaks); almost no 1.2–2 s gaps; section
  transitions are carried by music, not silence.
- RMS check at −32 dB (music bed sits under the voice): 1278 pauses ≥0.3 s,
  median 0.5 s, ~19 % of runtime is sub-speech gap. A −38 dB silence threshold
  detects almost nothing because of the music bed.
- Phrase length: ~40 breaks per 120 s → roughly 7 words per phrase.

## Decisions

- **Operator choice (2026-12-13): faithful pauses.** Ordinary inter-phrase /
  inter-segment pauses of **500–800 ms** with lines split at sense groups,
  matching the reference at the ear. Forecast global pace at the engine's fixed
  articulation: ~152–160 wpm for 7–9-word groups (episode ~10 % shorter than
  the reference; accepted by the operator).
- `articulation_wpm` stays **198**: that is this voice's measured rate in this
  engine (`workers/voice.md`); the reference's 179 wpm is not renderable here
  (no articulation lever; `tempo`/`speed` measured ineffective/robotic and
  must not be used to pace narration).
- `reading_rate_wpm` moves 150 → **155**, the forecast global pace under the
  new pause policy (writers copy it into `estimated_duration`).
- **Single pause owner:** per-line `pause_after_ms` materialised by
  `voice-forge render --fragments --trim` + `join` per-line override is the
  only mechanism that inserts the gap. The assembler must not add a second
  empty segment for the same pause (double-silence risk flagged in
  `docs/review-2026-12-07/D-post-writing.md`). Clarify in the assembler craft
  and `workers/voice.md` if they currently imply the other.
- Scope is `pasado-oscuro` only (the channel with a declared voice
  articulation). `desde-el-inmaterium` is untouched.

## Tasks

- [x] **T1 — Profile rates.** In `channels/pasado-oscuro/profile.yaml` set
  `narrator.reading_rate_wpm: 155` and rewrite the adjacent comment: reference
  MP3 measured 2026-12-13, articulation 179 not renderable (engine fixed
  ~198, kept), global forecast ~155 with 500–800 ms sense-group pauses.
  Check: `python3 tools/validate.py pasado-oscuro` passes.
- [x] **T2 — Segmenter pause policy.** In `agents/segmenter/SKILL.md`, make
  ordinary `pause_after_ms` values land in the 500–800 ms band (target ~600),
  split lines at sense groups so the band is reachable without long lines,
  and keep the existing duration formula (`speech_s` from `articulation_wpm`
  plus Σ pauses). Routine 1200–1800 ms pauses are removed from the guidance;
  a longer scene-boundary pause, if kept, must be explicit and rare, with the
  music carrying transitions as in the reference.
  Check: `python3 -m unittest tests.test_oficios tests.test_guion` passes
  (adjust only assertions this change legitimately invalidates, per T4).
- [x] **T3 — Single pause owner.** Align `agents/assembler/SKILL.md` and
  `workers/voice.md` so exactly one mechanism materialises `pause_after_ms`
  (fragments + per-line join); remove/qualify any instruction that would add
  the same silence twice. No code change in `tools/` expected; if wording in
  `tools/guion.py` contradicts, fix the comment only.
  Check: grep shows one owner statement per file; `tools/guion.py` tests pass.
- [x] **T4 — Tests.** Extend the existing suite (unittest, `tests/`) to lock
  the new truth: `pasado-oscuro` reading rate 155 with articulation 198 still
  declared, and the segmenter craft's ordinary pause band 500–800 ms if
  `test_oficios.py` asserts craft text. Update any fixture that legitimately
  changes because of T1/T2 and say so in the report; never weaken an
  assertion to make a red test pass.
  Check: full `python3 -m unittest discover -s tests` passes (or every
  failure is a documented pre-existing base failure, verified on the base).
- [x] **T5 — Docs truth.** Record the MP3 measurement, the faithful-pause
  decision, the single-owner resolution, and the remaining open item (true
  articulation lever belongs to voice-forge upstream) in `docs/locutor-norms.md`
  and the matching `docs/roadmap.md` lines; add a `docs/changelog.md` entry.
  Check: docs and profile/craft values agree (grep the numbers).

## Verification evidence

- Baseline (untouched base, before T1): `python3 -m unittest discover -s tests` —
  Ran 172 tests, OK.
- After T4 and after T5: `python3 -m unittest discover -s tests` — Ran 174 tests, OK
  (172 + 2 new locks; the one changed assertion is the per-channel reading-rate truth).
- `python3 tools/validate.py pasado-oscuro` — OK after T1 and again at close.
- The literal form `python3 -m unittest tests.test_oficios tests.test_guion` cannot
  import (`tests/` has no `__init__.py`) — pre-existing on the base, not introduced here;
  the equivalent discover forms (`-p test_oficios.py`, `-p test_guion.py`) pass (19 + 16).
- Parent spot check (2026-12-13, orchestrator re-run, not the writer's report):
  `python3 tools/validate.py pasado-oscuro` — OK (`7 names declared, all resolve`);
  `python3 -m unittest discover -s tests` — exit 0, OK (174 tests per writer count,
  re-run confirmed unpiped after a masked-pipe false read); `git status` clean;
  `desde-el-inmaterium` untouched at 150 with no articulation declared.
- Receipt-driven development: **off** (global setting, verified read-only at close);
  no review run, delivery unmanaged per the operator's switch.

## Commits (work-unit evidence)

- T1 `803f2ff` feat(pacing): rebase pasado-oscuro reading rate to 155
- T2 `453e53d` feat(pacing): segmenter ordinary pauses in the 500-800 ms band
- T3 `6736ff0` fix(pacing): one owner materialises pause_after_ms
- T4 `bc74944` test(pacing): lock 155/198 rates, pause band and single owner
- T5 this commit — docs(pacing): record the MP3 rebase and the single pause owner.
  No push/PR/merge (operator's call).

## Next step

Delegate T1–T5 to one writer; verify with the canonical unittest runner plus
`tools/validate.py pasado-oscuro`; spot-check one reported command before closing.
