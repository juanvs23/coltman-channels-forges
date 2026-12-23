# Test restart clean — new script from the operator's points, narration only

**Feature:** `test-restart-clean`
**Branch:** `feat/test-restart-clean` (channel-studio local only; from `feat/text-exclusivity-v91` HEAD)
**Status:** in progress — script + narration test, no music/image/render this pass
**Route:** delegated direct (one writer, fresh writing)
**Delivery strategy:** `ask-on-risk`

## Why restart

The short-test line (v5→v9.2) was successive retouching of the same script:
operator verdict — same script with touch-ups, delete this whole test line
and start again following the indicated points. `tests/e2e/chapter-short-test/`
deleted with its videos (commit `34526fb`). Old branches kept local as
history; nothing from the deleted line may be copy-edited into the new test.
Facts/locators MAY be recovered from git history (deleted chapter segmented
`source_index`); prose must be newly written.

## The points (operator, consolidated)

1. **Universal act treatment, every subject:** raw hook prologue → Act 1
   context → Act 2 runway (roads into the conflict) → Act 3 the conflict
   itself → epilogue consequences.
2. **Prologue:** myth told strong and undiluted, monster shown without
   pity/timidity, capture in the first 15 s, roughly a tenth of the piece —
   never half, never paying the core mystery.
3. **Tone:** raw, strong, irony always on the surface (against the powerful,
   liars and the myth — never victims, who get pity/respect in one clean
   stroke); just punishment said plainly. Drama, epic — not tragic lament,
   not informative lecture.
4. **Prose:** plain platform language, common words, short sentences,
   hooks/open loops paid by the story, references a viewer recognizes,
   imagination/expectation worked. No rare/archaic vocabulary.
5. **Ending:** payoff lands in Act 3 (palatine, conspiracy attributed and
   disputed, false data named); epilogue leaves only the genuinely open
   question to the viewer (vampire or not — viewer decides). Settled facts
   stated firmly (e.g. bath first printed 1729 is settled).
6. **Seat:** test is SCRIPT + NARRATION only this pass (~10–12 min
   delivered at measured articulation 152). Music/images/video next pass
   on operator approval.

## Tasks

- [ ] **T1 — Fresh script.** New evidence dir `tests/e2e/prueba-actos/`
  (`segmented.yaml`, `lines.yaml`, `brief.md`): ~75–85 lines, ~1,500 words,
  architected Prologue (~10%) / Act 1 / Act 2 / Act 3 / Epilogue above,
  Báthory facts+locators recovered from git history
  (`git show` the deleted full-chapter-bathory segmented source_index on
  predecessor commits — cite claim ids in brief). Every line: scene
  function, emotion intent ramp-valid (caps angry ≤0.4/sad ≤0.3, Δ≤0.25,
  bridges), music{type,mood} + visual{shot,banner?,ticker?} fields present
  for continuity (not rendered this pass). Zero digits in texts.
- [ ] **T2 — Narration.** guion.py → wired IndexTTS fragments+join
  (env tokens as before; GPU snapshots; never kill) → `evidence/prueba-actos.wav`
  + fragments manifest retained in evidence (gitignored wavs).
- [ ] **T3 — Measure + verdict prep.** Duration vs estimate (segmenter
  formula at 152 — both numbers shown), ASR coverage whole (index venv
  faster-whisper small), per-act wpm, F0 smoothness spot (prologue peak vs
  bridge), pause stats. README in evidence dir: act map, tone examples
  (irony line, punishment line, victim stroke, epic close), verdict
  PENDING OPERATOR. Suite green (no unit changes expected; script is
  evidence), validate pasado OK, git clean, local commits only.

## Verification evidence

- Pending.

## Next step

Delegate T1–T3 to one writer (fresh prose — do not copy-edit any deleted-line file). Operator scores script+voice; music/images/video pass follows on approval.
