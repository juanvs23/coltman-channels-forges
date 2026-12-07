# Review A: researcher, storytelling, retention (read-only)

Paths: R = agents/researcher/SKILL.md, S = agents/storytelling/SKILL.md, T = agents/retention/SKILL.md (line numbers as printed by tools/load.py).

## BLOCKER

### B1. Retention scores 5 dimensions, its Guard says "every dimension", the rubric has 11 and gates 9 on retention
- T:49-50 "Every dimension is scored; every improvement names the scene and what to add." vs T:66 `"dimensions": {"hook","open_loops","payoff","cadence","closure"}`.
- craft/rubric.md:24-32 gates `arc`, `tension`, `economy`, `voice`, `cta` on retention too; rubric.md:8-12 says the old "same dimensions" claim "was false when it was written"; S:94-95 repeats that claim ("the same dimensions the retention agent scores downstream").
- Problem: five gated dimensions (arc, tension, economy, voice, cta) cannot be recorded, so "pass requires no gated dimension below its floor" (rubric.md:39) cannot be evaluated for `economy` (floor 0.6). The exact defect the rubric says it replaced is back. contracts.md:3 "How to extend": "a dimension that is scored but not recorded is a second owner."
- Fix: make the T:66 `dimensions` object list all 11 rubric keys, or cut the rubric to the 5 and move the rest to writer-only.

### B2. Additive-only law contradicts the rubric, the storytelling craft and the economy gate
- T:51-52 "an `improve` verdict asks for additions only. It never asks to remove, shorten or replace". contracts.md:182 L2 "never a removal", L2b "keeps every scene id ... and adds at least one".
- vs rubric.md:41-43 "A change is an `addition` or a `removal`; a removal names the clause"; rubric.md:39 pass needs "no change — addition or removal — that would raise the episode"; S:52-55 "A pass may cut any clause that does not pay rent ... Every pass reports both: `addition` ... and `removal`"; scenes.md:23 "Prose improves by subtraction."; rubric `economy` "would removing it change anything?" is gated on retention.
- Problem: retention may not ask for the only fix `economy` can ever demand; L2b forces at least one added scene per loop, so 3 passes grow the script monotonically. At ~194 wpm every added scene is minutes of audio. Neither T:66 nor S:125 (`script.json`) has a `removal`/pass-report field, so the report S:55 requires has nowhere to live.
- Fix: pick one law. Either allow retention `removal` entries (and drop L2b "adds at least one") or delete `economy`/removal language from rubric, scenes.md:127-135 and S:52-55.

## MAJOR

### M1. Additions requested without source notes or regime: pushes invention, and invention in regimes that may not dramatise
- T:34-35 "You never see the source notes." and T:28-32 inputs (no `regime`) vs T:43 "which scene would gain from a turn, a detail or a payoff it does not have" and T:68 example "a turn that reopens the question".
- vs S:92-93 world law "every asserted fact traces to `source_notes`"; catalogs/research/technical-documentation.yaml:18 and current-affairs.yaml:55 `dramatisation: may_not`; flow tail routes every regime through `retention` with `decision.improve: write` (flows/tail.yaml:12).
- Problem: a "detail" the reviewer cannot ground, forced by L2b (one addition per loop), makes the writer either invent or declare a gap. In `may_not` regimes a "turn" is a dramatic device the regime forbids. rubric.md:63 also rates "invented fact" as `high` severity, which retention cannot detect.
- Fix: give retention `regime` and the claim ids list (not the text); require every `additions[]` to say `from_claim: cN | needs_gap`; forbid `turn` additions when `dramatisation: may_not`.

### M2. Nothing makes the hook carry a fact, a stake or a number; several rules make an empty atmospheric hook pass (operator's main complaint)
- craft/scenes.md:77 "A hook may end on a queue, a raised hand, a room that has not been explained." scenes.md:119 "It **may** state: an image, a number, an attribution, an absence." scenes.md:21-22 "a scene may owe nothing at all: a quiet scene with no question is not a failed scene". scenes.md:47 (rule 7) calls a stated question "an essay question and costs the listener nothing". scenes.md:48 (rule 8) "Absence is dramatised, never declared". dramatisation.md:31-34 "Place, hour, weather, posture and object are atmosphere. Invent them generically" and "terror comes from the room, the waiting, the silence after".
- rubric.md:23 `hook` floor 0.7 asks only "Does the first scene open a question that is still open"; T:40 "whether the opening earns the next moment of attention". Neither requires a claim id, a checkable particular, or a named stake. S:125 `claims` per scene is optional for the hook (no rule that `hook.claims` is non-empty). dramatic-history.yaml:`retelling_libre` lets "weather, the order of small talk, and the length of a silence" be invented.
- Problem: every rule in the chain says what the hook must NOT do (thesis, verdict, method, explanation) and "image" is the first thing it may state; the positive requirement is "unresolved", not "factual and at stake". A moody room with an unanswered detail satisfies the contract, the exit test (scenes.md:84) and the rubric.
- Fix: add to scenes.md hook row and rubric `hook`: "at least one claim id from `source_notes`, a named person or number, and what that person can lose, in the first 2 sentences; atmosphere only after"; make T score `hook` as 0 if `scenes[hook].claims` is empty.

### M3. Researcher serializes `support` on every claim, but five regime claim shapes do not carry it
- R:71-73 "Preserve the closed `support` value"; craft/research.md:31 "Carry `support` from the contract's closed set"; contracts.md:~689 "Every claim carries `support`".
- vs catalogs/research/dramatic-history.yaml:7 `claim_shape: "id, text, quote, locator {url, position, sha256}, date, retrieved_at, status"` (no `support`), technical-documentation.yaml:4, curious-facts.yaml:10 "id, text, quote, url, retrieved_at", lore-canon.yaml:10, fiction-original.yaml:10. Only current-affairs.yaml:4 lists `support`. R:154-155 "A non-empty claim uses the regime's full declared fields".
- Problem: the researcher is told to emit the declared fields and `support`, and the ladder (research.md:107-113) that decides assert/attribute/rumor depends on `support`. Under dramatic-history the only status field is `status`, an unspecified value. The writer's `DOCUMENTADO / ATRIBUIDO / DISPUTADO / DESCONOCIDO` markers (agents/screenwriter/SKILL.md:49) have no defined mapping from `support`/`status`.
- Fix: add `support` to all six `claim_shape` strings and define the mapping canon->DOCUMENTADO, tradition->ATRIBUIDO, relation disputed->DISPUTADO, gap->DESCONOCIDO in research.md.

### M4. Ownership gap: who turns `research.json` into the "state-marked brief" the screenwriter needs
- R:121-123 "The same claims brief and the explicit `source_notes` locators pass to the writer; do not create a second, lossy summary." and R:27 "you produce no scenes".
- vs agents/screenwriter/SKILL.md:49 `brief` | "the operator" | "the complete thematic brief with every claim state-marked ... the exact block, the declared absences"; the screenwriter also needs a `scene_sheet` (S:62 "build the scene sheet with craft/dramatisation.md"). canon-writer/documentary-writer take `brief` "from the research stage" (their World tables) instead.
- Problem: in dramatic-history/fiction-original the screenwriter's brief comes from the operator, in the other regimes from research; flows/regimes/dramatic-history.yaml:5-15 wires researcher straight into screenwriter with no stage that builds the brief, the movements ("one block per movement in the brief", dramatisation.md:162) or the sheet. Nobody owns movement order or the "exact block".
- Fix: state in the flow and in both agents that the researcher's `research.json` IS the brief, and name the actor that splits it into movements (screenwriter step 0).

### M5. Storytelling is a second research/write owner whose output contradicts the researcher/regime envelope, and its write stage is dead
- S:7 `stage: research, write`; S:103-113 `research.json` = `{"agent":"storytelling","stage":"research","claims":[{"id","text","support","locator":"..."}],"gaps","candidate_scenes"}` vs craft/research.md:240-272 envelope (`regime`, `role`, `verification`, `ledger`, `contradictions`, `source_notes`, typed locator, `quote`) and research.md:284 "The claims brief contains no scenes".
- flows/regimes/fiction-original.yaml:4-12: storytelling runs only `research`; `write` is `oficio:screenwriter`. S:67-70 "The narration may also be commissioned to the screenwriter agent" but no flow runs storytelling's `write`, and the `script.json` it defines (S:115-128) is the same artifact the screenwriter produces.
- Also S:36 "`source_notes` | the research stage | fetched material" in a flow where storytelling IS the research stage (circular), and catalogs/research/fiction-original.yaml:10 shape is `locator {bible_entry}` not a free string.
- Fix: either retire storytelling's write stage and output schema (research-only for fiction-original, aligned to the regime envelope), or make it the declared writer and drop the screenwriter overlap; remove `candidate_scenes` (judgement R:118 forbids for researcher).

### M6. "Write stage does not run without source_notes" vs "an explicit empty set is a valid world"
- craft/scenes.md:10-11 "The write stage does not run without `source_notes`."
- vs R:53-55 "An explicit empty `source_notes` list is a valid world: emit no claims and declare the gap." S:36 "`source_notes` ... or an explicit empty set". S:39 "omit, declare a gap, or fail the stage."
- Problem: with the empty set researcher succeeds (`stage.succeeded: write`, flows/regimes/*.yaml) and the writer then must either refuse (scenes.md:10) or write from nothing (S:39). Nobody says which.
- Fix: say in scenes.md and flows that an empty `claims` list ends the run at `write` with `stage.failed`, reason `no_claims`.

### M7. Guards cite tests that do not exist and are not marked planned
- docs/contracts.md:182-187 (retention L2b, L3), cited by T:55 "Contract: docs/contracts.md §3": `tests/test_orchestrator_graph.py (test_improvement_only_adds_and_never_subtracts)` and `(test_the_budget_is_the_profile_policy_not_a_runtime_default)`. contracts.md:194 and 145 `tests/test_measurement_contract.py`. contracts.md:151 and 71 `tests/test_skill_spec.py`.
- Measured: `ls tests/` has only test_flows, test_gate.sh, test_guion, test_laws, test_oficios, test_research, test_sockets, test_speaker_frontier plus e2e/. None of the five named files exists; grep finds the test function names only in contracts.md. (L1/L2 `test_retention_contract.py [planned: P2]` and `test_script_contract.py [planned: P2]` are honestly marked.)
- Effect: "additive law", "bounded loop" (T:51-54) and "no time threshold" are stated as guarded laws and have no executable check. tests/test_laws.py:90-94 only checks that both agents contain the string `craft/rubric.md`.
- Fix: mark them `[planned]` or write them; at minimum a test that retention output with a removal entry or an empty `additions` fails.

## MINOR

### m1. T:53-54 "Bounded loop ... When the budget is exhausted the run records `budget_exhausted`" but T:65 `verdict` is `pass|improve` with no reason field
- rubric.md:46 "`budget_exhausted` is an `improve` with that reason code." Output schema has no `reason`; `revision: 0` has no stated owner or limit. Fix: add `"reason": null|"budget_exhausted"` and say the loop controller, not the agent, writes it.

### m2. Output field names differ between rubric and agent
- rubric.md:41 "`improve` lists at least one change with `scene`, `change` and `why`" vs T:67 `additions: [{"scene","addition","why"}]`; rubric.md:53 "A score without a quoted line and a scene id" invalidates a finding but T:66-67 has no `quote` field and `dimensions` are bare floats with no scene. Fix: add `quote` to additions and `evidence` per dimension.

### m3. Retention reads a "hook floor" and "audience promise" from the profile that the profile does not have
- T:31 "`profile` | ... hook floor, CTA style, audience promise". channels/profile.guide.yaml:116 has `narrative.hooks_min: 3 # [planned]` (a count) and `seo.cta_style`; no hook-floor or audience-promise key (grep). Floors are in rubric.md:20-32 (0.7/0.6) and contracts.md:L5 says count is the channel's, "what makes a hook is the rubric's". Fix: T:31 -> "`hooks_min`, `cta_style`; floors come from rubric.md".

### m3b. `open_loops_min` is `[planned]`, yet `open_loops` is a gated 0.6 dimension
- channels/profile.guide.yaml:145 "open_loops_min: 2 # [planned] loops tracked, not forgotten" vs rubric.md:27. A loop count nobody counts. Fix: have retention list loop ids (scene opened, scene paid) in its output.

### m4. Voice/audio: the writer is told it does not own sound but is told to place silence
- S:24-25 "a visual director or a narrator (you write what will be said, not how it looks or sounds)" and S:49 "the cadence of reveals and the placement of deliberate silence".
- vs agents/segmenter/SKILL.md:63 "**the length of each silence.** You write the pause after every line" and craft/prose.md:80-84 punctuation = 0.2-0.45 s pause, "a new line is none". The writer can only set silence through punctuation density; "deliberate silence" in the script itself has no marker (S:121-128 has no pause field). Fix: S:49 -> "where pauses fall, by punctuation (prose.md 'Punctuate for the ear'); lengths belong to the segmenter".

### m5. Retention's `cadence` and the "no stopwatch" law are unmeasurable and stale given a fixed reading rate
- rubric.md:28 `cadence` "Does any stretch pass without a turn?" (no unit); contracts.md:194 "the rubric has no time threshold".
- Measured: the voice model reads ~194 wpm regardless of instruction, so words per scene converts to seconds within a few percent; "a stretch" can be a word count (e.g. N words without a turn) without a stopwatch. As written, 0.6 is an uncalibrated LLM number. Fix: define "stretch" as a word count or a number of consecutive scenes in rubric.md; keep the "no minutes" law but allow words.

### m6. Retention cannot judge the CTA scene it is told to gate, and the CTA and closure dimensions overlap
- T:45 "whether the CTA arrives after the payoff"; rubric.md:31-32 `cta` "Is the invitation after the payoff" and `closure` "resolve the promise and hand off the CTA". Two dimensions ("scored twice under two names", rubric.md:55 forbids this) test one fact (CTA after payoff). Fix: drop "hand off the CTA" from `closure`.

### m7. Researcher: re-verification "for the current run" has no input to compare against
- R:93-94 "omit a claim not re-verified for the current run as a stale-evidence gap"; craft/research.md:219-222. R:39-45 World table has no run date or "current notes" flag, and R:26-29 bars it from judging the world. A rule that cannot be checked (no field, no test beyond string presence, tests/test_research.py:356). Fix: add `run_at` to the World or define re-verified as `retrieved_at >= run_at` copied from the note.

### m8. Researcher: `contradicts` precedence names canon-first for conflicts, but regimes without tiers have no `canon` source rule
- R:101-102 "canon wins on the fact" applies to "every regime" (research.md:103) while only lore-canon/current-affairs declare `rigor` with `source_types` (grep `rigor` in catalogs: current-affairs.yaml:18, lore-canon.yaml:17). For dramatic-history/technical/curious a conflict between two `canon` claims has no rule (R:84-85 refuses threshold). Silent case, not a contradiction. UNVERIFIED whether a test covers it. Fix: one line in research.md: two same-support conflicting claims -> `disputed`-style preserve both, no winner.

## Counts
blocker 2, major 7 (M1-M7), minor 9 (m1, m2, m3, m3b, m4, m5, m6, m7, m8).
