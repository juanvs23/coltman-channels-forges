# Báthory full chapter — myth and reality, her world, her victims

**Feature:** `bathory-chapter`
**Branch:** `feat/bathory-chapter` (channel-studio local only; from `feat/chapter-scale`)
**Status:** script pass done — **verdict PENDING OPERATOR** on the script (renders next pass on operator go). No renders, no GPU touched.
**Route:** delegated direct (one writer: research-locator upgrade + script expansion + estimates)
**Delivery strategy:** `ask-on-risk`

## Decision record (human_choice, operator 2026-12-15)

Topic confirmed: **Elizabeth Báthory — complete: myth and reality.** Not the
bloody-countess legend alone, and not a dry record-only rebuttal either.
Operator rationale: without her world — how that household treated servants,
what could be empathized with her and with her victims — the story stays
short and incomplete; that era's society was cruel to its servants and that
must be highlighted BEFORE calling her a monster. The chapter is complex
history first, monster label last (if at all).

SEO feedback behind the choice (topic_options research 2026-12-15): channel
has no identifiable public catalogue (flagship launch, not revival); niche
median ~27 min matches the 27 floor; Báthory ES demand persistent across
media into 2026; existing cap2 script spine (19.1 min) + hook already proven.

## Structure (the completeness the operator demands)

1. **Her world first** — castle household on the Ottoman-border wars, how
   servants lived and what authority a great lady held over them, the era's
   routine cruelty inside walls, her marriages/power/isolation. Empathy
   beats for the servants as people (names/roles/unpaid suffering from the
   record, aftermath-not-act per profile law), and for her as a product of
   that machine — comprehension, never justification.
2. **The case** — Thurzó's 1610 investigation, the ~300 declarations with no
   prior complaint, girls found in the castle, the four servants' trial at
   Bytča (1611), her untried imprisonment.
3. **Myth vs record** — the number gap (36–51 confessed / 80 charged / the
   second-hand 650 register never produced) and the blood bath as a later
   invention. The monster label arriving only after the world and the record.

## Tasks

- [x] **T1 — Locator upgrade pass.** Existing spine:
  `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` (P1–P4 blocks
  with DOCUMENTADO/ATRIBUIDO/DESCONOCIDO states). Upgrade secondary locators
  (Guinness/Biography-class) with scholarly ones where the claim matters
  (legal-historical study of the case is named in current ES coverage:
  Kimberly L. Craft's work — verify existence/scope from primary sources,
  web allowed read-only). World-context blocks (household discipline, servant
  conditions, border-war society) get their own locators or are marked
  DESCONOCIDO/ATRIBUIDO honestly. Sensitivity law stays: documented violence
  narrated aftermath-only, no sadistic detail, no instrument/method detail.
- [x] **T2 — Expand script to full chapter.** Start from the corrected cap2
  script (`tests/e2e/brief-corregido-cap2/` materials — locate exact texts).
  Expand 19.1 min → **target 30 min, range 28–34** (segmenter formula,
  lint floor-checked): new world-context movements + victim-centered beats +
  her-world empathy beats woven in scene order (not appended lectures).
  Plain platform register (prose contract v3). Every line: scene function,
  emotion intent ramp-valid within policy (escalation angry ≤0.4, reveal/
  closure sad ≤0.3, max_step 0.25, bridges), music cue {type,mood} grouped,
  visual {shot,banner,ticker} with real dates (1610, 1611, 1614…). Deliverables
  in `tests/e2e/full-chapter-bathory/`: `brief.md` (decision record above +
  seo target rationale + act map + estimate math), `lines.yaml`,
  `segmented.yaml`. No renders this pass.
- [x] **T3 — Estimate + lint proof.** guion.py exit 0 on the segmented;
  segmenter-formula estimate ≥28 min shown with numbers (words, speech s,
  pauses s); `narration_lint --channel pasado-oscuro` passes (≥ floor 27);
  ramp validation spot-check (no adjacent Δ >0.25 in file — scripted check
  in evidence or test).
- [x] **T4 — Docs + close.** README in the evidence dir (act map, locator
  upgrades list, estimate table, verdict PENDING OPERATOR on script), odd doc
  evidence/hashes, changelog entry if convention applies. Suite green
  (expect 227+; add a bathory-chapter fixture test only if existing patterns
  call for it — script files are evidence, not unit fixtures, unless lint
  coverage needs one). Local commits only.

## Verification evidence

Script pass executed 2026-12-15 (foreground, observed results):

- `python3 -m unittest discover -s tests`: **Ran 233 tests — OK**
  (227 baseline + 6 new `test_bathory_chapter_script.py` locks; the
  campana chapter-test pattern calls for the lock, so it was added).
- `python3 tools/validate.py pasado-oscuro`: **OK — 7 names declared, all resolve**.
- `python3 tools/guion.py tests/e2e/full-chapter-bathory/segmented.yaml pasado-oscuro`:
  **exit 0** (203 lines, `storyteller-grave`, music/visual/emotion forwarded;
  all lines narration, so no cast is required).
- Estimate (segmenter formula, computed from the segmented file itself):
  **203 lines, 5,507 words, speech 1,668.8 s + pauses 164.0 s = 30.55 min**
  (target 30, range 28–34); reading-rate back-fill 35.53 min.
  Cap2 baseline on the same formulas: 155 lines, 2,888 words, 17.44 min.
- `python3 tools/narration_lint.py tests/e2e/full-chapter-bathory/segmented.yaml --channel pasado-oscuro`:
  **0 violations, exit 0** (ceiling/breath/hook/repetition/floor all 0).
- Scripted ramp check on `segmented.yaml`: **max adjacent Δ 0.12 ≤ 0.25,
  violations []**; peaks escalation 0.40 / reveal 0.30 / closure 0.26;
  every family switch bridged via null/≤0.15 lines.
- `git status --short`: clean after local commits (see log); no push.

File hashes (sha256, at authoring):

- `segmented.yaml` — `2c54908ecb623e6a681bdb12559de4e18371a97c978f7c666467e64e306787c3`
- `lines.yaml` — `4d6f53cfe7a03e89b5f777b79c10d74262307cbb61fe849f7f10ff3424675ad0`
- `brief.md` — `141a035d7b57f5adf7f6eaaf1e088d8741aee93aef07c986f2b59a2cc73d2113`
- `README.md` — `5d368a76d29e95d036b6fd3c8f0195fced27a048a3207ad0764e03db38b01190`
- `tests/test_bathory_chapter_script.py` — `eeecd894a420ce6c00b27ece4e74bd3dc3093264c3ea5bc6dea5aebc8a0bc71c`

Deliverables: `tests/e2e/full-chapter-bathory/{brief.md, lines.yaml,
segmented.yaml, README.md}` (act parts authored then deleted after merge;
merged files are truth), `docs/changelog.md` entry, this task doc.
Verdict on the script scale-up: **PENDING OPERATOR**.

## Next step

Delegate T1–T4 to one writer (script pass). Renders (IndexTTS ~30 min serialised, ACE cues per group, images per scene, HyperFrames) are the next pass on operator go after he reads/scores the script scale-up.
