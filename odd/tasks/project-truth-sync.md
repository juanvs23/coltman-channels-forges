# Project truth sync — schema, tests, CI and doc drift

**Feature:** `project-truth-sync`
**Status:** in progress — created 2026-12-12 from the read-only project review
**Route:** delegated direct (writer trigger: 2+ non-trivial files; preparation trigger: reading prepares the write)
**Delivery strategy:** `ask-on-risk` (default) — forecast above the ~400 authored-line advisory heuristic once T1's preserved block and the new tests are counted. Chain strategy deferred to the first push (same precedent as `odd/tasks/flows.md`).

## Objective

Make the project's declared contracts true again: the profile schema, the
channel guide, the two live profiles, `validate.py` and `brief.py` must
describe one and the same profile shape; the three contract-bearing tools
without tests gain guards; CI runs the gate test; and the maintained docs
stop describing a state that no longer exists.

## Why

The 2026-12-12 review found the core laws (door, rules-travel, flows V1–V5)
enforced in code, but the edges drifting:

- `schemas/profile.schema.json` does not declare
  `*.representation.instruments`, which `validate.py`, `brief.py` and
  `tests/test_laws.py` require; `seo` lacks `representation` in the schema.
- `structure.target_duration_min` is read by `brief.py` but declared in
  neither schema nor guide; likewise `structure.delivery` is cited in the
  roadmap.
- `validate.py` does not import or enforce the schema at all.
- `tools/store.py`, `tools/probe.py` and `tools/measure.py` (461 + 259 + 201
  lines) have no tests despite holding contracts (resume, socket dry-check,
  measurement plan).
- `tests/test_gate.sh` is outside the CI canonical suite.
- Doc drift: `AGENTS.md` omits the `research` kind; README/context tool
  tables omit half the tools; `workers/README.md` still names Ming-3 as the
  voice engine; the guide cites a non-existent
  `tests/test_profile_readers.py`.
- The 2026-12-09 work block is uncommitted: HEAD is `67526e9` (2026-12-08)
  and 15 files are modified in the working tree on `docs-hygiene`.

## Scope

In:

- T1: preserve the pending 2026-12-09 block verbatim as its own work-unit
  commit, before any edit below touches the same files.
- T2: one profile-shape truth across schema, guide, live profiles,
  `validate.py` and `brief.py`, guarded by a drift test.
- T3: minimal contract tests for `store.py`, `probe.py`, `measure.py`.
- T4: `bash tests/test_gate.sh` as a CI step.
- T5: doc sync in the same work units (governance rule 9).
- T6: small robustness fix in `narration_lint.py` if it stays small.
- T7 (blocked, see Acceptance): prepare a prose narration once the operator
  decides channel/regime and topic.

Out:

- No reading of `catalogs/**` contents or `agents/*/SKILL.md` bodies beyond
  what a task explicitly needs (AGENTS §0). Diff `--stat` for the T1 block is
  enough; T1 commits the operator's own pending work as-is.
- No model call, no rendering, no voice synthesis (§7 stands).
- No new runtime dependency without evidence (see Constraints).
- No push, no PR, no merge — delivery stays the operator's decision.

## Constraints

1. **Project idiom**: stdlib + `yaml` only in `tools/` (`odd/tasks/flows.md`
   constraint 1; CI installs `pyyaml` as "the only dependency"). The schema
   becomes the declarative contract, enforced by `validate.py` hand-checks
   plus a drift-guard test — not by adding `jsonschema` to the tools. If the
   writer finds this infeasible, report blocked with evidence instead of
   adding a dependency silently.
2. **Code is evidence, not automatically truth.** For each drifted key the
   writer must say which side wins and why (live profiles + tests are the
   strongest evidence; the schema/guide are claims). Dead reads
   (`target_duration_min`, `structure.delivery`) are either declared properly
   in schema + guide with their reader, or removed — never left half-true.
3. **A refusal is the design working**: failures name the offending value,
   never guess (same law as the door and flows).
4. **Docs must not lie**: every behaviour change updates its maintained doc
   in the same work unit.
5. **TDD mode: unresolved.** No project/session config declares TDD on/off;
   test presence alone does not enable it. Runner: canonical
   `python3 -m unittest discover -s tests`. Ordinary functional checks per
   task; never invent RED/GREEN evidence.
6. **400 authored lines per task is an advisory heuristic only** — never
   trim tests or correctness to fit it.

## Tasks

- [x] **T1** Commit the pending block as-is (15 files, `git diff --stat`
      already inspected by the parent: 161 insertions, 57 deletions).
      Conventional Commit message describing the 2026-12-09 block from
      `docs/changelog.md`. No edit to those files inside this task.
- [x] **T2** Profile-shape truth: align `schemas/profile.schema.json`,
      `channels/profile.guide.yaml`, both live profiles, `validate.py`
      checks and `brief.py` reads. Add a drift-guard test (schema-declared
      keys vs guide keys vs live-profile keys vs keys read by
      validate/brief). Fix the guide's phantom
      `tests/test_profile_readers.py` claim — point it at the real guard or
      create the named test if that is the honest fix.
- [x] **T3** Minimal tests: `store.py` (atomic transaction, SHA mismatch
      refused, duplicate stage on resume refused), `probe.py` dry path,
      `measure.py` `plan()` against a fixture. One test per contract, no
      ceremony beyond it.
- [x] **T4** CI: add `bash tests/test_gate.sh` to
      `.github/workflows/ci.yml` after the canonical suite.
- [x] **T5** Doc sync: `AGENTS.md` kinds list gains `research`; README tool
      table lists all of `tools/`; `docs/context.md` tool list completed;
      `workers/README.md` voice row corrected to the chosen engine
      (verify against `workers/voice.md` and the changelog, do not guess);
      `docs/changelog.md` dated entry; `docs/roadmap.md` debts closed or
      adjusted to what actually landed.
- [x] **T6** `narration_lint.py`: a missing `retention.cta` must produce the
      project's named refusal, not a raw `KeyError` traceback. Small fix +
      one test.
- [x] **T7** Prose narration preparation — operator decided 2026-12-12:
      channel `pasado-oscuro` (regime `dramatic-history`, writer
      `screenwriter`); the operator only wants to SEE the narration text.
      Standing suspicion to verify with evidence, not assume: narrations
      carry excess prose and little content, padding toward word/duration
      numbers and losing substance. The specimen must therefore be
      content-first (facts govern length; no padding to a target), loaded
      through the door (`python3 tools/load.py oficio screenwriter`),
      resolved with `tools/brief.py pasado-oscuro`, and checked with
      `tools/narration_lint.py` and `tools/guion.py` (dry socket resolution
      only — no voice call). Audit the existing cap2 narration and the new
      specimen with the SAME density metrics. Location and shape follow the
      existing e2e/lint precedents in `tests/e2e/`.
- [x] **T8** Duration-scope reconciliation — the specific detail behind the
      padding: a duration figure belongs to the COMPLETE script (the sum of
      all its chapters), never to a single chapter. A chapter that tries to
      carry the whole script's duration is born chasing minutes. Fix every
      layer that applies a total to a part: the screenwriter craft's
      identity («twenty to twenty-seven minutes», loaded through the door),
      the segmenter craft's `duration_target_min` / `shortfall` output
      shape, any tool or test asserting a per-chapter target, and the docs
      that speak of «length in range» (`docs/narration-engine.md`) without
      scope. Guard the new law in tests (authoritative craft texts state
      the script-total rule and carry no per-chapter target; segmented
      output carries a measured estimate as outcome, never a chapter
      target or shortfall). Historical e2e evidence (cap2) is immutable
      record and stays untouched; the doctrine supersedes its
      interpretation in the changelog and narration-engine doc. The
      reading rate (`reading_rate_wpm`) remains a measurement of the
      finished piece, never a quota a chapter must fill.
- [x] **T9** Retry the narration under the corrected law (operator:
      «vuelve a intentarlo», 2026-12-12): commission ONE chapter of
      `pasado-oscuro` — explicitly a chapter, never the complete script —
      from the rescoped screenwriter craft (door-loaded), same fact spine
      as cap2/T7. No duration figure is inherited by the chapter; length is
      the outcome of its content. Segment it under the rescoped segmenter
      spec (`duration_estimate_s` measured outcome; no per-chapter
      `duration_target_min`/`shortfall`), check with `narration_lint.py`
      and dry `guion.py`, and compare density metrics three ways (cap2,
      T7 specimen, T9 chapter) with the same method. Text only: no voice,
      no render, no model call.
- [x] **T10** Kill the AI verbal tic: elegant-variation restatement of one
      motif («vista / oído», «con la misma mano») at phrase level. No
      installed skill covers Spanish prose tics (the deslop skill is UI;
      §1 forbids installing anyway), `craft/scenes.md:93` bars restatement
      only at scene level, and `narration_lint.py` guards only
      ceiling/breath/hook/plan/CTA. The project way: (a) a craft rule —
      a conceptual distinction is stated once, plainly; afterwards the
      text refers (pronoun, plain noun) or is silent; synonymic
      restatement («seen / heard by ear / vista del oído») is the defect;
      (b) a deterministic repetition guard in `narration_lint.py`, tuned
      empirically on cap2/T7/T9 so it catches the motif without refusing
      legitimate referent repetition (names, «cuatro criados»); (c) rewrite
      the T9 chapter under the rule with facts and numbers unchanged,
      re-segment verbatim, re-run lint/guion. Historical specimens stay
      untouched as record.

## Route declaration (why delegated)

| Task | Route | Trigger evidence |
| --- | --- | --- |
| T1–T6 | delegated direct, **one writer** | writer trigger: 2+ non-trivial files per task; preparation trigger: reading prepares each write |
| T7 | pending decision, then delegated | needs the craft through the door plus brief/lint tooling |
| this feature doc | inline (parent) | one already-understood file |

No SDD: the operator accepted the review's recommended order in this
conversation; no remaining spec/design ambiguity needs a planning stack.

## Acceptance criteria

- [x] T1's commit exists and contains exactly the 15 pending files, no more.
- [x] `python3 tools/validate.py pasado-oscuro` and
      `python3 tools/validate.py desde-el-inmaterium` exit 0.
- [x] A deliberately broken profile key (e.g. an undeclared
      `representation.instruments` omission) is refused by `validate.py` or
      the drift-guard test — proven, not asserted.
- [x] `python3 -m unittest discover -s tests` green, including the new
      store/probe/measure tests and the T6 refusal test.
- [x] `bash tests/test_gate.sh` green and present in CI.
- [x] All six regime flows resolve: `python3 tools/flows.py <regime>` exit 0.
- [x] Every task closes with its own work-unit commit on `docs-hygiene`;
      commit identities recorded in Progress below.
- [x] T7 stays unchecked until the operator decides; no narration artifact
      is invented in the meantime.

## Checks (run every task close)

```
python3 -m unittest discover -s tests
bash tests/test_gate.sh
python3 tools/validate.py pasado-oscuro
python3 tools/validate.py desde-el-inmaterium
for r in dramatic-history technical-documentation lore-canon curious-facts fiction-original current-affairs; do python3 tools/flows.py "$r" >/dev/null || echo "FLOW FAIL $r"; done
```

Plus, only where a task touches it: `python3 tools/brief.py <channel>`
(`_unresolved_names` must be empty) and `python3 tools/probe.py` dry paths.
Known environmental expectation, NOT a failure: `narration_lint.py` over
`tests/e2e/segmenter-cap2/evidence/segmented-cap2.yaml` exits 1 with the
recorded 51-ceiling / 11-breath counts.

## Progress

- 2026-12-12: feature doc created by the parent before the first source
  write; T1–T6 delegated to one writer; T7 blocked on the operator's
  channel/topic decision.
- T1 (commit `17f606f`, doc update rides T2 because T1 contains exactly the
  15 pending files): 161 insertions / 57 deletions verified before commit;
  after: unittest 147 OK, gate 5 ok, validate both channels OK, six flows OK.
- T2 (commit `1dca586`, doc update rides T3): schema enforced by
  `validate.py` hand-checks; after: unittest 158 OK, gate 5 ok, validate both
  OK, six flows OK, `brief.py` `_unresolved_names` empty for both channels.
- T3 (commit `8ae0314`, doc update rides T4): after: unittest 164 OK, gate
  5 ok, validate both OK, six flows OK, probe dry all four sockets exit 0.
- T4 (commit `2793796`, doc update rides T5): after: unittest 164 OK, gate
  5 ok, validate both OK, six flows OK.
- T5 (commit `48ce538`, doc update rides T6): after: unittest 164 OK, gate
  5 ok, validate both OK, six flows OK.
- T6 (commit `b1eb1cd`, this closing doc commit is the immediately
  following commit the task contract allows for the hash record): missing
  `retention.cta` (and `reading_rate_wpm`) now refuse by name through the
  tool's `UNREADABLE` exit 2, proven at the command with a temp channel
  fixture; the known cap2 expectation still exits 1 with 51 ceiling / 11
  breath. After: unittest 165 OK, gate 5 ok, validate both OK, six flows OK.
- T7 (commit `399097a`, this closing doc commit is the immediately following
  commit for the hash record): content-first specimen at
  `tests/e2e/prosa-pasado-oscuro/` (same cap2 subject, facts restricted to
  cap2 prose; prose + segmented YAML committed at folder root because
  `evidence/` is gitignored and cap2's prose is untracked). Observed:
  `narration_lint.py` 0 violations exit 0; `guion.py` exit 0, 42 lines
  resolved dry to `storyteller-grave`, no voice called; `validate.py
  pasado-oscuro` OK; `brief.py` `_unresolved_names` `[]`; unittest Ran 165
  OK. Same-method metrics (words / sentences / avg / numbers-per-100 /
  proper-per-100): cap2 3021 / 167 / 18.09 / 2.88 / 0.70 vs specimen
  626 / 42 / 14.90 / 4.31 / 1.92 — suspicion nuanced: confirmed for the
  cap2 specimen, but the numeric target lives in writer-identity/segmented
  metadata and rate arithmetic, not in the profile philosophy or the lint
  (ceiling/breath/hook only). Full evidence in the folder README.
- T8 (commit `7e591fe`, this closing doc commit is the immediately following
  commit for the hash record): every duration claim mapped by scope through
  the door (12 crafts) plus tools/docs/schemas/guide. Only the screenwriter
  identity and the segmenter output spec were mis-scoped; both rescoped to
  the complete script (sum of chapters), the segmenter's per-chapter
  `duration_target_min`/`shortfall` fields removed in favour of a measured
  `duration_estimate_s` outcome. Canon/documentary/facts writers (measurement,
  never a length to fill), storytelling, assembler, production, retention,
  upload, analyst, seo, `guion.py`, `narration_lint.py` and `measure.py`
  checked and left untouched — all already speak in measured or finished-piece
  terms; no tool read or emitted a chapter target. Docs rescoped in the same
  unit (`narration-engine.md` hierarchy + superseded "length in range",
  `locutor-norms.md`, guide/schema rate wording, changelog; `context.md` and
  roadmap restate no per-chapter target, left untouched; prosa README already
  declares its specimen goal-free, left untouched). Historical cap2 evidence
  untouched. Guards: two new `test_oficios.py` cases (167 tests). Observed:
  unittest Ran 167 OK, gate 5 ok, validate both channels OK, narration_lint
  over the T7 specimen 0 violations exit 0, guion.py exit 0 dry.
  `duration_target_min` grep over tools/tests/docs/schemas/guide: sole hit is
  the new guard's own `assertNotIn`; over the 12 door-loaded crafts: 0.
- T9 (commit `aba8a17`, this closing doc commit is the immediately following
  commit for the hash record): ONE complete chapter retry at
  `tests/e2e/reintento-pasado-oscuro/` under the rescoped screenwriter law
  (door-loaded verbatim in its README), same cap2/T7 fact spine, no
  complete-script figure inherited, length as outcome; complete shape
  (hook question → context/escalation → reveal/turn → closure → one CTA
  after closure). Segmented under the rescoped spec: 42 verbatim lines,
  `duration_estimate_s` 254.63 s measured (636 words / 198 articulation
  × 60 = 192.73 s speech + 61.90 s pauses; global 149.9 vs 150), no
  per-chapter target or gap fields (grep exit 1, no hits). Observed:
  `narration_lint.py` 0 violations exit 0; `guion.py` exit 0, 42 lines
  resolved dry to `storyteller-grave`, no voice called; `validate.py
  pasado-oscuro` OK; `brief.py` `_unresolved_names` `[]`; unittest Ran
  167 OK, gate 5 ok. Same-method metrics (words / sentences / avg /
  numbers-per-100 / proper-per-100): cap2 3021 / 167 / 18.09 / 2.88 /
  0.70 vs T7 626 / 42 / 14.90 / 4.31 / 1.92 vs T9 636 / 42 / 15.14 /
  4.09 / 1.73 — the chapter held density freed from the total, diluted
  only slightly by its required hook questions and CTA. Full evidence
  in the folder README.
- T10 (commit `fdb92f3`, this closing doc commit is the immediately following
  commit for the hash record): the elegant-variation tic («vista / oído»,
  «con la misma mano») got the project-way treatment — a **Say it once**
  craft rule in the screenwriter, `craft/prose.md` and one line in
  `craft/prose-prompt.md`'s inspection list (stated once, plainly, where
  factual; afterwards pronoun/plain noun or silence; synonymic restatement
  is a defect, not style), and a deterministic `repetition` guard in
  `narration_lint.py` (counted in the summary line —contract change
  named in the changelog—; accent-folded crude stems, closed-class
  stopwords, numeral words/digits and proper names excluded; pair ≥
  max(4, sentences/12) shared sentences or phrase ≥ max(3, sentences/14)
  repeats, once per motif). Empirically tuned on the three corpora: cap2
  segmented adds 0 repetition (max pair 7/166 sentences; its «misma mano»
  ×3 below the scaled threshold —documented known false negative), the
  untouched T7 specimen refuses once («misma mano» ×3), pre-rewrite T9
  refused twice (vista/oído stems sharing 5 sentences; «misma mano» ×3).
  The T9 chapter was rewritten under the rule, facts/numbers/names
  unchanged (digit and name sequences verified identical): 636 → 594
  words, vista×1/visto×5/oído×1/oídas×1, «con la misma mano» ×1, the
  distinction standing once in the notaries' order; re-segmented verbatim
  to 41 lines, `duration_estimate_s` 239.50 s (594/198×60 = 180.00 s +
  59.50 s pauses), global 148.8 vs 150 measured, not retuned. Detector-
  bites proof: lint over the HEAD pre-rewrite segmented copy exited 1
  with both named repetitions (temporary evidence copy deleted). T7 and
  cap2 evidence untouched. After: unittest Ran 172 OK, gate 5 ok,
  validate pasado-oscuro OK, narration_lint over the rewritten chapter
  0 violations (`repetition 0`) exit 0, guion.py exit 0 dry (41 lines).

## Decisions log

- **2026-12-12 — schema enforced without a new dependency.** The schema
  becomes the accurate declarative contract; enforcement lives in
  `validate.py` hand-checks plus a drift-guard test, honouring the
  stdlib + `yaml` idiom and CI's single-dependency install.
- **2026-12-12 — T1 before T2.** The pending block is committed verbatim
  first, so later alignment edits diff against committed truth instead of
  rewriting uncommitted operator work in place.
- **2026-12-12 — a duration figure belongs to the complete script.** The sum
  of all chapters, measured at the reading rate with silences included; never
  a chapter target, never a shortfall a chapter is scored against. A short
  chapter is declared at its measured length, not padded (T8).
