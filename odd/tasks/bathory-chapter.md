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

## Render pass (2026-12-15, operator go: render now, HTML+marquee always)

Executed as one bounded writer pass, R1–R7, evidence in
`tests/e2e/full-chapter-bathory/evidence/render/` (+ README addendum
with full tables). Outcome:

- **R1 guion** exit 0 — 203 lines; emotion 82, music 203, visual 203.
- **R2 narration** — 11 act batches (IndexTTS host held), all exit 0
  first try, walls 105–309 s (2174 s total), sampled VRAM peak
  6982 MiB used; joined **2259.2 s (37.65 min)** vs segmenter estimate
  1832.8 s (30.55 min). Delivered pace ≈158 wpm speech: the render
  lands **above the 28–34 range** — stated honestly in the README
  addendum; accept-or-tempo is the operator's call.
- **R3 music** — 12 fresh ACE cues per consecutive (type,mood) group
  (no v4 reuse: caption families are the other episode's; no
  suspenso-v1 reuse: groups exceed its 60 s), seeds 7201–7212,
  180 s cap on 7 groups, loudness-matched to −18 LUFS, duck 12 /
  attack 15 / release 600, 1 s seam crossfades → `mezcla.wav`
  (2259.168 s, exact).
- **R4 images** — 12 flux2-klein stills (steps 8, ~29 s each, peak
  sampled 4166 MiB used); scene-08 regenerated once after a radiator
  anachronism in take 1.
- **R5 composition MAX** — permanent marquee + per-scene banner +
  kinetic statement + SVG 1610→1614 timeline + number-gap bars at the
  reveal + end card; HyperFrames check **0 errors** (after fixing
  letterSpacing tweens and SVG-label contrast found on first check).
- **R6 render** — `evidence/episodio-completo.mp4`: h264 1280×720 +
  AAC, **2259.2 s, 1,175,356,788 bytes**, rendered in 17m35s
  (workers 4). First render's thumbnails caught an end-card/banner
  overlap and 1611 label collisions; builder fixed, re-checked,
  re-rendered. Five thumbnails visually inspected (hook banner,
  ticker, escalation mid-Ken-Burns, reveal numbers, end card) — all
  layers present in each.
- **R7 measure** — ASR whole-file (faster-whisper small, es, CPU int8,
  394 s): coverage **0.9586 whole / 0.9574 mean / 0.565 min** (min =
  proper-name line 111); per-act wpm 149.6–164.8; mix **−18.06 LUFS,
  TP −1.0**; F0 spot-check at the angry-0.40 peak line shows **no
  pitch lift** (114.9 Hz vs 126.0/112.2 neighbours) — recorded as
  measured.

Render hashes (sha256): `episodio-completo.mp4`
`505330a091497fe0108a761cee4dff90fde5ab2f297d33be695d08ed9f04c09f`;
`narration.wav` `0a1c587cf317caa28c654ba00f877b384490b91c87e9e763def8768d86ec52d6`;
`mezcla.wav` `2bffd433326eb269de937358de795fd8a9e51958dbf23adfb46af6e5119fbc06`;
`guion.yaml` `0ed8868a6ee56048b495593d1ed9f356633496be785309086cf0806e3ef98f13`.

Verdict on the render: **PENDING OPERATOR** (watch/listen and score;
the duration-vs-range question above is part of that verdict).
