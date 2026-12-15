# Chapter scale — SEO-governed length (27 min+) and first full chapter script

**Feature:** `chapter-scale-seo`
**Branch:** `feat/chapter-scale` (channel-studio local only; from `feat/music-voice-fixes-v4`)
**Status:** complete (script + governance) 2026-12-15 — rendering is the follow-up pass
**Route:** delegated direct (one writer this pass: governance wiring + full chapter script + estimates; renders next pass)
**Delivery strategy:** `ask-on-risk`

## Operator decision (2026-12-15, recorded in pasado README v4 addendum)

V4 approved as-is for quality. Length correction: test pieces (1:43) are not
chapters. **A chapter runs 27 minutes and up, governed by the SEO analysis at
the moment — that analysis sets the size of the videos.** Scripts must be
written to that length; the target is an input, not an afterthought.

## Governance design (smallest coherent wiring)

- **SEO step first:** `agents/seo/SKILL.md` (oficio seo) gains a chapter-length
  analysis output: `target_duration_min` (range + chosen target) with rationale
  recorded at production time (topic type, current platform long-form norms for
  the niche — the SEO agent verifies live sources when run; the craft instructs
  HOW to derive it, it does not hardcode an eternal number). Current operator
  floor for this channel: **27 min**.
- **Profile carries the floor:** `channels/pasado-oscuro/profile.yaml` gains the
  chapter-length floor in its SEO/retention area (schema-validated if the schema
  has a home; smallest honest extension otherwise, e.g. under `retention` or a
  new `chapter` block — writer inspects schema conventions first). Search-engine
  discoverable target range recorded in profile comments with provenance date.
- **Writer writes to target:** writer crafts (via shared contract in
  `craft/scenes.md` / prose.md chain) require a chapter brief with
  `target_duration_min` BEFORE drafting; structure scales (acts/beats/open
  loops sustained across 27+ min, recaps, chapter-scale pacing — not a mini
  episode stretched). Estimated duration computed from `reading_rate_wpm`
  (existing writer duty) must land inside target range; `tools/narration_lint.py`
  (or the writer's own estimate check in existing lint) REFUSES/flags scripts
  under floor — inspect existing duration estimation first and extend minimally.
- **Segmenter at scale:** ~200-line segmented input must work (chunked authoring
  allowed: writer may emit script in act parts that segmenter merges in order;
  intents/ramps per line as already wired). No format break for small inputs.

## Tasks (this pass)

- [x] **T1 — SEO governance wiring.** `agents/seo/SKILL.md`: chapter-length
  analysis section (inputs it must check live: current top-video lengths in the
  niche/topic, platform long-form retention norms, channel analytics if
  available; outputs: target range, chosen `target_duration_min`, rationale
  lines recorded into the chapter brief). Flow wiring: locate where seo output
  enters production (flows/ + `agents/production`?) and add the length decision
  as a required brief input before writer drafting. Tests: oficios locks for
  seo output fields.
- [x] **T2 — Profile floor + writer contract.** Schema/profile extension for the
  chapter floor (pasado-oscuro: 27 min floor, provenance comment dated
  2026-12-15, operator SEO rule). Writer shared contract (`craft/scenes.md`):
  chapter-scale structure rules (act map for 27+ min: hook extended, acts with
  open-loop chains, recap beats, closure; sustained plain register from
  prose-register-v3; scene intents per line as already wired). Narration lint
  (or existing estimate path): estimated duration < floor → FLAG/REFUSE with
  the estimate shown. Tests: profile shape, lint floor (under-floor refused,
  at-floor passes), guide alignment (`channels/profile.guide.yaml`).
- [x] **T3 — First full chapter script (pasado-oscuro, 27+ min target).**
  Topic: same bell mystery universe as the 1:43 test (continuity) expanded to
  full chapter — OR a fresh saga chapter if the craft story bible supports it
  (writer decides from repo story materials; do not contradict existing lines'
  facts: 1610, campana sin pieza, cincuenta años). Author via segmented parts
  merged in order (`tests/e2e/full-chapter-pasado-oscuro/segmented.yaml` +
  `lines.yaml`): target 27–32 min estimated at profile reading rate
  (≈3,800–4,600 words; ~180–220 lines at 20w). Every line: scene function,
  emotion ramp-valid intents (policy ceilings, max_step), music cue per scene
  group, visual intent with banner/ticker facts from the script. Plain
  platform register (prose contract v3). Deliverable committed: segmented +
  lines + chapter brief (seo target + rationale + estimate math). NO renders
  this pass (next pass renders; GPU scenes stay sequential there).
- [x] **T4 — Docs + close.** locutor-norms chapter-length section, changelog,
  odd doc evidence (word count, estimated minutes at reading_rate, line count,
  lint verdict). Full suite green; validate pasado OK; git clean; local only.

## Verification evidence (2026-12-15, this pass)

- Suite: `python3 -m unittest discover -s tests` → **227 tests OK**
  (213 baseline + 14 new: seo/writer locks replaced for the stated
  contract change, profile floor + refusals, lint floor refusal/pass,
  chapter script locks).
- `python3 tools/validate.py pasado-oscuro` → OK (also desde-el-inmaterium).
- Duration: `python3 tools/guion.py tests/e2e/full-chapter-pasado-oscuro/segmented.yaml pasado-oscuro`
  → exit 0. Estimate (segmenter formula): 4,974 words / 198 × 60 = 1,507.3 s
  speech + 138.9 s authored pauses = **1,646.2 s = 27.44 min** (≥ 27.0);
  reading-rate figure 4,974 / 155 = 32.09 min. Per-act math in the chapter
  brief. Lint under-floor refusal: `narration_lint.py --channel pasado-oscuro`
  on the v3 proof piece refuses at 1.4 min vs the 27 floor (test-locked);
  at-floor passes in `TheFloorCase` + chapter lock.
- `narration_lint.py tests/e2e/full-chapter-pasado-oscuro/segmented.yaml --channel pasado-oscuro`
  → 0 violations (ceiling/breath/hook/repetition/floor all 0).
- Counts (wc): segmented.yaml 69,470 bytes; 182 lines, 4,974 spoken words;
  scene functions hook 11 / context 75 / escalation 30 / reveal 17 /
  turn 27 / closure 22; music groups 17 (all four cue types).
- Hashes (sha256):
  - segmented.yaml `cb09e25b9cfef7c9e1655afd3fbd602a8bc818b98aeef549bc52191e4d38013d`
  - lines.yaml `3f39d8463c0be518ce79b7461b67f4a0070de5a29e423b2cab04cdd9380b44f6`
  - brief.md `410af5c852a3badfd4afa373f6003a55009c3431c2e6e03862aa01653c79912c`
- Parts deleted after merge (merged files are the single source);
  `git status` clean at close; local commits only, no push, no renders.

## Next step

Delegate T1–T4 to one writer (script-heavy; author in act-sized chunks written to files, merged). Next pass after operator approves script scale: full render chain (IndexTTS ~200 lines serialised GPU, ACE cues per group, images per scene, HyperFrames 27-min render) + QA measurements.
