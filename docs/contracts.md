# Contract registry

> **Provenance notice (read first).** This file is a snapshot of the origin
> project's registry (see `PROVENANCE.md`). The laws are this repository's
> reference; the **guards, paths and layers it names are the origin's**:
> `src/network/...`, `application/...`, `domain/...` and every
> `tests/test_*_contract.py`-style file below do not exist here. The guards that
> run in this repository are `tests/test_laws.py`, `test_sockets.py`,
> `test_flows.py`, `test_research.py` and `test_speaker_frontier.py`. Where a
> law below names an origin guard, treat it as unguarded here until a guard
> exists in `tests/`.

This file is the product. A contract is the only place where a rule about the
system's behaviour is allowed to live, and a rule without a guard is prose.

## How to read a law

A law constrains the product's behaviour. It never governs the conversation of
the person or model working on the repository: a contract cannot forbid an answer,
a question or a proposal.

Every law names its **Guard** — the test that fails when the law breaks. A law
without a guard is a documentation bug, registered in *Known violations*, not a
stronger rule. A law without a stated scope is the same bug: it will be obeyed in
situations it was never written for, which is how documentation turns into
paralysis.

When a law collides with an explicit operator instruction, the collision is named
and decided with the operator (AGENTS.md, *Authority and precedence*). It is never
resolved silently in either direction.

## The shape of every contract

Every entry has the same five parts, in this order:

1. **Interface** — what crosses the boundary, and which layer owns it.
2. **Catalog** — the named values the interface resolves against, or `none`.
3. **Laws** — numbered `L<n>` statements with the exact guard that fails.
4. **How to extend it** — the procedure, in order, including the guard.
5. **Guards** — the tests that enforce the laws.

A declared key may be retired, never silently. `[retired]` means declared on
purpose and never read; `[planned]` means declared and read later; `[wired]`
means a reader consumes it today.

---

# 0 — Grounded output

**Interface.** Every agent's world and output. The world is assembled by the
stage; the agent never fetches its own facts.

**Catalog.** `none`.

**Laws.**

- **L1** An asserted fact traces to the world the agent received, or is a declared
  gap. *Guard*: `tests/test_grounding_contract.py [planned: P2]`.
- **L2** The legal moves when the world is silent are omit, declare a gap, fail
  the stage. Invention is not a move. *Guard*: the agent rubric names the move;
  violation registered as V1 until an execution guard exists.
- **L3** Verification is non-blocking: a gap does not stop a run, a fabricated
  fact does. *Guard*: rubric dimension `grounding`; stage failure on an unresolved
  claim.
- **L4** A myth may be narrated as a myth; it may not be narrated as a record.
  *Guard*: `claim.support` is a closed set (`canon`, `tradition`, `ambient`).

**How to extend it.** Add the new support level to the closed set, to the rubric,
and to the guard in the same work unit.

**Guards.** `tests/test_skill_spec.py` (every agent declares its World and Guard),
`tests/test_grounding_contract.py` `[planned: P2]`.

---

# 1 — Channel profile

**Interface.** `channels/<id>/profile.yaml` → `ProfileRepositoryPort.load(id) →
ChannelProfile`. The profile is the only surface a channel reads.

**Catalog.** `src/network/domain/schemas/profile.schema.json`. The schema is the
single owner of the key structure; the example profile is a valid instance.

**Laws.**

- **L1** A channel exists when its directory and profile exist. No Python change
  creates a channel. *Guard*: `tests/test_profile_contract.py`.
- **L2** An unknown key is rejected. A key not in the schema claims a reader it
  does not have. *Guard*: `additionalProperties: false` + the same test.
- **L3** A required block missing is a failure at load, before any stage runs.
  *Guard*: the same test.
- **L4** `id` equals the directory name. *Guard*: the same test.
- **L5** A channel speaks one language; every prose value that reaches the
  listener, the platform or a model is written in `language`. *Guard*: schema
  `x-language: channel` annotation; enforcement in P2.
- **L6** A catalog name that does not resolve fails the stage that reads it.
  *Guard*: `tests/test_style_catalog.py` for styles;
  `tests/test_catalog_resolution.py` for the rest (shipped 2026-11-28, roadmap
  P1: one resolver answers the question for every family, and a missing name
  inside a deployed family fails naming the profile key and the offending
  value).
- **L7** `[wired]` is a claim with a reader. A key tagged `[wired]` is read by the
  code during a stub run, at key granularity; a key with no tag is treated as
  `[planned]`; `profile_version` is read by the schema validator. *Guard*:
  `tests/test_profile_shape.py` — schema-declared keys, guide keys, live-profile
  keys and the keys `validate.py`/`brief.py` read must name one shape, and
  deliberately broken profile copies (an omitted `instruments`, an undeclared
  key, an out-of-bounds value) are refused by `validate.py` by name.

**How to extend it.** Add the key to the schema with its `x-contract`,
`x-status` and `x-why`; add it to `channels/profile.guide.yaml`; declare its
reader; ship its guard. A key without a reader is `[planned]`, never presented as
`[wired]`.

**Guards.** `tests/test_profile_shape.py`.

---

# 2 — Narrative craft

**Interface.** `structure` and `narrative` blocks of the profile → `storytelling`
agent → `research.json`, `script.json`.

**Catalog.** `src/network/assets/catalogs/structures/` — named structural
spines, shipped 2026-11-28 (roadmap P1) and **provisional**: a spine is a
declared shape, not yet exercised by a real storytelling pass. `narrative.register`
stays a free slug, and the script carries its own `arc` from the profile.

**Laws.**

- **L1** The narrator may dramatize; it may not document what it did not receive.
  *Guard*: contract 0.
- **L2** Each scene declares a function from the closed set
  (`hook`, `context`, `escalation`, `reveal`, `turn`, `closure`, `cta`).
  *Guard*: script schema.
- **L3** The hook lands in the opening scene. Position is structural, never a
  stopwatch: narrative time is not linear in seconds before it is narrated.
  *Guard*: retention rubric (`hook` dimension) +
  `tests/test_script_contract.py [planned: P2]`.
- **L4** The CTA never precedes the payoff. *Guard*: scene ordering check
  `[planned: P2]`.
- **L5** `narrative.hooks_min` is the channel's floor of strong hooks; the count
  is the channel's law, what makes a hook is the rubric's. *Guard*: rubric
  dimension `hook`.
- **L6** The profile declares shape, not length. No stage derives a duration from
  the profile; a script that carries a duration figure before production is a
  defect. *Guard*: `tests/test_measurement_contract.py` (the schema rejects a
  duration key and the script artifact carries none).

**How to extend it.** Add the structural spine to the catalog, the scene function
to the closed set, and the rubric dimension; guard all three together.

**Guards.** `tests/test_skill_spec.py` (the contract names its rubric),
script schema `[planned: P2]`.

---

# 3 — Retention

**Interface.** `script.json` → `retention` agent → `retention_review.json` →
`decision.recorded` → conditional edge back to `write`. The channel declares
`retention.open_loops_min` and `retention.max_revisions` — a floor and a policy
bound, never a duration or a forecast. The stub also accepts
`brief.force_improvement` (`[stub only]`) to exercise the loop; it disappears
when the retention agent is real (P2).

**This loop does not reject.** Rejection happens once, at the topic gate,
before any work is spent. After acceptance every cycle must improve the script
**by adding**: a beat, a turn, a payoff, a detail. No pass may remove what an
earlier pass produced.

**Catalog.** `none`. The rubric is the catalog:
`craft/rubric.md`.

**Laws.**

- **L1** A verdict is `pass` or `improve`; a score alone is not a verdict.
  *Guard*: `tests/test_retention_contract.py [planned: P2]`.
- **L2** Every `improve` names at least one **addition** — what to add, where,
  and why — never a removal. An `improve` with no addition fails the stage.
  *Guard*: the same test.
- **L2b** An improvement pass is additive by construction: the new script keeps
  every scene id of the previous one and adds at least one. *Guard*:
  `tests/test_orchestrator_graph.py`
  (`test_improvement_only_adds_and_never_subtracts`).
- **L3** The loop is bounded by the channel's `retention.max_revisions`. There is
  no runtime default: the value is the channel's policy, read from its profile.
  *Guard*: `tests/test_orchestrator_graph.py`
  (`test_the_budget_is_the_profile_policy_not_a_runtime_default`).
- **L4** Exhausting the budget records `budget_exhausted`; it does not retry
  forever. *Guard*: the same test.
- **L5** The evaluator never rewrites. *Guard*: the agent's Identity section and
  the artifact shape (no `script` field).
- **L6** Retention is judged on beats and measured on the published retention
  curve, never on a stopwatch before the media exists. *Guard*: the rubric has no
  time threshold; `tests/test_measurement_contract.py`.

**How to extend it.** Add a dimension to the rubric and to the artifact in the
same work unit; a dimension that is scored but not recorded is a second owner.

**Guards.** `tests/test_orchestrator_graph.py`, `tests/test_retention_contract.py`
`[planned: P2]`.

---

# 4 — Discoverability (SEO)

**Interface.** `script.json` + `seo` block → `seo_package.json`.

**Catalog.** `seo.intents` is a closed list owned by the profile schema.
`seo.keyword_lexicon` is the channel's own vocabulary.

**Laws.**

- **L1** One owner per rule: the network does not spread one channel's keywords
  across another. *Guard*: `tests/test_seo_contract.py [planned: P3]` — the guard
  must prove two profiles never share a lexicon.
- **L2** The title promises only what the script delivers. *Guard*: claim guard
  `tests/test_seo_contract.py [planned: P3]`.
- **L3** Every metadata field the SEO stage owns — title, description, tags,
  hashtags, thumbnail text — is present or the stage fails. Chapters are not
  owned here: they are timestamps resolved at publication (contract 12).
  *Guard*: the same test.
- **L4** Hashtags never exceed `seo.max_hashtags`. *Guard*: the same test.
- **L5** Thumbnail text is at most four words. *Guard*: the same test.

**How to extend it.** Add the field to the artifact, the guard and the profile
key; if it needs a catalog, add the catalog first.

**Guards.** `tests/test_profile_contract.py`, `tests/test_seo_contract.py`
`[planned: P3]`.

---

# 5 — Image: direction and style

**Interface.** `script.json` + `image` block → `production_manifest.json` →
`MediaPort`.

**Catalog.** `src/network/assets/catalogs/styles/` — 16 style recipes and the
broadcast negative base. A style is a complete recipe: `prompt`, `anchor`,
`negative_prompt`, optional `levels` and `design`. Directions
(`src/network/assets/catalogs/directions/`) shipped 2026-11-28 (roadmap P1) and
are **provisional**.

**Laws.**

- **L1** Direction (how the shot is built) and style (how the frame looks) are
  different axes and never collapse into one key. *Guard*:
  `tests/test_orchestrator_graph.py` (the manifest keeps `direction` and `style`
  as separate keys).
- **L2** Every style named by a profile resolves in the styles catalog, and a
  named palette resolves in that style. *Guard*:
  `tests/test_style_catalog.py`. Every other family — directions, voices,
  deliveries, structures, moods, transitions — resolves through
  `tests/test_catalog_resolution.py` and declares its own shape and separation
  in `tests/test_catalog_families.py` (both shipped 2026-11-28, roadmap P1).
- **L3** Content limits declared under `image.representation.directives` are
  honoured by the image prompt and never by the narration. *Guard*:
  `tests/test_visual_contract.py [planned: P4]`.
- **L4** The image prompt contains no fact that is absent from the script scene it
  serves. *Guard*: contract 0.
- **L5** A technique prompt carries no content (era names, "historical") and no
  negation ("NO x"), and a style never drops the broadcast negative base.
  *Guard*: `tests/test_style_catalog.py`.
- **L6** The catalog is **provisional** until every recipe is validated against
  the image engine this project uses. A catalog declares `status` and, when
  validated, `validated_against` with the exact system and version; it may not
  claim a validation it did not have. *Guard*:
  `tests/test_style_catalog.py` (`test_the_catalog_never_claims_unproven_validation`).

**How to extend it.** Add the catalog entry, the manifest field and the guard
together; a style without a negative prompt is an incomplete recipe.

**Guards.** `tests/test_style_catalog.py`, `tests/test_catalog_resolution.py`
`[planned: P2]`.

---

# 6 — Voice and audio

**Interface.** `script.json` + `narrator`/`audio` blocks → `production_manifest.json`
→ `TtsPort`, `AudioPort`.

**Catalog.** `src/network/assets/catalogs/voices/`, `deliveries/`, `music/` —
shipped 2026-11-28 (roadmap P1) and **provisional**. They are not imported from
any previous system, and they carry **no numeric calibration** (no Hz, no BPM, no
level): a number without a measurement is a guess with a key, so each entry
declares tokens until the voice engine and the music library this project
actually uses measure them (V9, V10, roadmap P4).

**Laws.**

- **L1** A delivery stop is intensity, not velocity; it never invents a character
  the voice does not have. *Guard*: `tests/test_audio_contract.py [planned: P4]`.
- **L2** The music bed sits under the voice by construction (ducking), not by
  luck. *Guard*: `tests/test_orchestrator_graph.py` (every scene's `sound`
  carries `ducking`).
- **L3** Music and SFX never determine the narrator's timbre. *Guard*:
  `tests/test_orchestrator_graph.py` (a scene carries `voice` and `sound`
  separately).
- **L4** `narrator.voice` resolves in the voices catalog. *Guard*:
  `tests/test_catalog_resolution.py` (shipped 2026-11-28, roadmap P1), which
  resolves every catalog name a profile declares — a family whose directory is
  absent is *not deployed* and contradicts nothing, while a missing name inside
  a deployed family fails naming the key and the value.
- **L5** A voice, delivery or music entry is provisional until measured against
  the engine that will render it; the catalog declares its status and the system
  it was validated against (AGENTS.md rule 15). *Guard*:
  `tests/test_audio_contract.py [planned: P4]`.

**How to extend it.** Add the catalog entry and its measured calibration; a
number without a measurement is a guess with a key.

**Guards.** `tests/test_audio_contract.py` `[planned: P4]`.

---

# 7 — Montage

**Interface.** Scene manifest + media artifacts → `AssemblyPort` → the video
file.

**Catalog.** `src/network/assets/catalogs/transitions/` — shipped 2026-11-28
(roadmap P1) and **provisional**. A transition may be shaped and never timed:
a duration is measured, never an input (contract 12, L2).

**Laws.**

- **L1** The montage unifies what image and audio delivered; it introduces no new
  content. *Guard*: `tests/test_montage_contract.py [planned: P4]`.
- **L2** Every transition resolves in the catalog. *Guard*: catalog resolution.
- **L3** The final duration is measured, never estimated. *Guard*: assembly
  reports the measured duration into the artifact.
- **L4** A cut is mechanically reproducible from the manifest. *Guard*: re-running
  assembly from the same manifest produces the same timeline.

**How to extend it.** Add the transition, the manifest field and the
reproducibility check in one unit.

**Guards.** `tests/test_montage_contract.py` `[planned: P4]`.

---

# 8 — Publication

**Interface.** `production_manifest.json` + `seo_package.json` + `publication`
block → `PublishPort` (`tools/publish.py`) → `publication.json`.

**Catalog.** `catalogs/media/<medium>.yaml` — the platform registry (each medium
carries its content policy + an `upload:` block: adapter id, metadata
capabilities, visibility, credentials). `schemas/publication.schema.json` — the
artifact. Adding a platform = add its registry file + its adapter.

**Multi-destination.** A run may publish to several declared destinations. The
publish stage asks the operator which (`human_choice`: `option:<id>` /
`custom:<list>` / cancel), defaulting from the profile's `default_destination`;
the artifact carries one result per platform. This supersedes the old "one run
targets ONE".

**Modes.** `stage` (default, no credentials): validate + package + write the
artifact with `status: staged`, `video_id: null`. `upload`: the real push,
behind the platform's credential seam — without the wired credentials/client a
platform is `failed` with the reason in `blocked_by`; the port never fakes a
push and never probes for or hardcodes secrets.

**Laws.**

- **L1** The network always delivers private. A public push is a human decision.
  *Guard*: `tests/test_publication_contract.py`.
- **L2** The schedule is a proposal; it never schedules before
  `now + review_buffer_hours`. *Guard*: the same test.
- **L3** Platform flags come from the profile destination, never from a default
  invented in code. *Guard*: the same test; `validate.py` resolves each
  destination's `medium` in `catalogs/media/`.
- **L4** A partial upload is a failure and says so. *Guard*: `blocked_by` must be
  empty for `stage.succeeded`; the port exits nonzero on any blocker.
- **L5** An archived run never touches the publishing port. The video is produced
  for the operator and published nowhere; the channel is not exposed.
  *Guard*: `tests/test_orchestrator_graph.py`
  (`test_an_archived_run_produces_and_never_publishes`).

**How to extend it.** Add the platform block to the registry, the field to the
publication schema, and the guard together.

**Guards.** `tests/test_publication_contract.py` (the §8 laws the port owns);
L5 is the orchestrator graph guard.

---

# 9 — Analytics feedback

**Interface.** `AnalyticsPort.read_video_stats(video_id)` → `feedback.json` →
next episode's `audience_signal`.

**Catalog.** `none`.

**Laws.**

- **L1** A metric is named and measured; an impression is not a metric. *Guard*:
  `tests/test_feedback_contract.py [planned: P6]`.
- **L2** One lever per observation. *Guard*: the same test.
- **L3** Confidence states what the sample supports; one data point is `low`.
  *Guard*: the same test.
- **L4** The feedback stage never rewrites the episode it measures. *Guard*: the
  graph runs feedback after publication, on the next brief.

**How to extend it.** Add the metric to the port, the lever to the closed set and
the rubric together.

**Guards.** `tests/test_feedback_contract.py` `[planned: P6]`.

---

# 10 — Events and orchestration

**Interface.** `EventBusPort.publish(event)`, `EventSinkPort.append(event)` and
`EventSinkPort.next_seq()`, `Event` in `domain/events.py`. The sink is the only
owner of "last sequence", so the producer asks it instead of counting. The retry
limit every run obeys is loaded once, at graph build time, by
`application/limits.py`: `config/network.yaml` owns the default and
`NETWORK_MAX_ATTEMPTS` — the real environment, or a `.env` file at the repository
root — overrides it. Nothing else may set it, and no ceiling remains in code.

**Catalog.** `EventName` and `ReasonCode` in `src/network/domain/events.py` are
the register. This section documents it; it does not own it. A guard fails if this
document stops covering every member.

**Events.**

| Name | When | Payload |
| --- | --- | --- |
| `run.started` | the input is persisted and the first stage is about to begin | `channel_id`, `profile_path` |
| `run.paused` | a stage declares a human interrupt and waits for the operator, before it starts | `stage`, `attempt`, `artifact`, `reason`, `prompt` |
| `run.resumed` | a run continues: the answer is handed to the gate that waited, or the run is entered at the stage the log authorizes — never a second episode | `stage`, `attempt`, `source` |
| `stage.started` | a node begins | `stage`, `attempt`, `revision`, `max_attempts` |
| `stage.succeeded` | the artifact is written and re-read | `stage`, `artifact` |
| `stage.failed` | a stage fails: its use case raises, or the store refuses the artifact write | `stage`, `error`, `reason_code`, and `budget_spent` on the attempt that spends the budget |
| `artifact.written` | a file is persisted | `name`, `path`, `bytes` |
| `measurement.recorded` | the world was measured | `name`, `value`, `unit`, `source` |
| `decision.recorded` | the flow branches | `stage`, `decision`, `reason_code` |
| `run.succeeded` | the last stage completes | `artifacts` |
| `run.failed` | a stage failed | `stage`, `reason_code` |
| `run.rejected` | the operator declined, cancelled, or stayed silent | `topic`, `reason`, `mode` |
| `run.archived` | produced, published nowhere: no eligible destination | `topic`, `reason`, `artifacts` |

**Reason codes.** `invalid_profile`, `unparsable_artifact`, `agent_refused`,
`contract_violation`, `external_failure`, `environment_failure`,
`budget_exhausted`, `improvement_requested`, `approved`, `rejected`,
`cancelled`, `timeout`, `no_eligible_destination`. Silence has no code of its
own: it is cancel (contract 13, L9), and a reason code the contract calls
"equal to cancel" is a code that lies. `budget_exhausted` names the close of a
bounded loop, and there are two — the channel's revision budget (contract 3,
L4) and a stage's retry budget (L12 below). One spelling serves both, because
the question it answers — the loop stopped because its budget ran out — is the
same question, and the event it travels on says which loop closed.

**Vocabulary change, 2026-11-27 (operator's decision, recorded here and in
`docs/changelog.md` because a closed vocabulary that changes silently is a
lie):**

- `environment_failure` **added**. A full disk is not a provider failure: an
  unclassified `OSError` used to fall through `_reason_of` to
  `external_failure`, so the operator read "provider failed" and changed
  provider while the disk was full. The sustainer is documentary — the machine
  exists and fails, and it is not the provider — and the classifier's order is
  part of the change (contract 12, L6): `TimeoutError` and `ConnectionError`
  are both `OSError` subclasses, so the connection reads as the provider and
  only the rest of the machine reads as the environment.
- `missing_artifact` **withdrawn**. A missing artifact is a symptom whose
  causes the vocabulary already names: the disk is `environment_failure`, the
  API is `external_failure`. It had no emitter and no sustainer of its own, so
  by the operator's rule it comes off the list rather than staying for company.
  The member is kept out of the enum by
  `tests/test_event_register.py::test_retired_reason_codes_stay_retired`.
- `agent_refused` **reserved**. The member stays declared with its sustainer:
  no emitter exists today (the five agents are contracts, V1), the slot waits
  for roadmap P2 when they start executing, and AGENTS.md's second law already
  names "fails the stage" as an allowed move. Nothing may classify to it yet,
  so it reads `unassigned` (contract 14) instead of an owner no emitter would
  justify.

**Transition keys.** The graph routes on `Outcome`: `stage.succeeded`,
`stage.failed`, `decision.accept`, `decision.reject`, `decision.custom`,
`decision.cancel`, `decision.improve`, `decision.pass`, `decision.archive`.
A transition key is a projection of the event that closed the
stage, never a stage-completion flag: the graph advances because a declared
outcome happened.

The decision keys are not the same kind of decision. `decision.accept` and
`decision.reject` belong to the human topic choice and happen before any work is
spent. `decision.custom` re-enters `topic_options` with the operator's edited
topic — a cycle with no limit, recorded by the `stage.succeeded` of
`human_choice` and the re-entered `stage.started`, never by a
`decision.recorded`. `decision.cancel` closes the run with no video, reason
`cancelled`, on the same `run.rejected` terminal as a decline — the reason code
distinguishes the close (`cancelled` vs `rejected`), and the payload's `mode`
distinguishes an explicit cancel (`explicit`) from silence (`silence`); silence
is cancel, not a third code. `decision.improve` is the only loop after
acceptance, and it asks for additions, never for a restart. `decision.pass`
means the evaluator has nothing left worth adding. `decision.archive` means the
episode is complete but published nowhere.

**Laws.**

- **L1** An undeclared event name or reason code is a defect. *Guard*:
  `tests/test_event_register.py`.
- **L2** The log is append-only and ordered per run. *Guard*: the same test
  asserts monotonic `seq`, a successful round-trip, and that a torn last line is
  skipped rather than repaired.
- **L3** A stage publishes `stage.succeeded` only after its artifact re-reads and
  parses. *Guard*: `tests/test_orchestrator_graph.py`.
- **L4** The graph owns order: no agent and no use case decides the next stage.
  *Guard*: `tests/test_architecture_law.py`
  (`test_agents_never_import_the_orchestrator`).
- **L5** LangGraph is imported only by `orchestrator/graph.py`. *Guard*:
  `tests/test_architecture_law.py`.
- **L6** Content never travels in `RunState`: no prompt, no script, no image
  byte, and no answer the operator still owes. The pause position (`paused`,
  `pause_stage`, `pause_reason`) is a position, not content. *Guard*: the graph
  test asserts state keys are an allow-list.
- **L7** A stage failure is an event the graph routes on, never an exception that
  abandons the log. The run closes with `run.failed` and every event before it
  survives. *Guard*: `tests/test_orchestrator_graph.py`
  (`test_a_failed_stage_routes_to_run_failed_and_keeps_the_log`).
- **L8** Every stage declares a transition for every outcome it can produce; an
  undeclared outcome is a contract violation at load or at route time. *Guard*:
  `load_wiring` plus the same test file.
- **L9** A stage that declares `human_interrupt` pauses **before** it starts:
  `run.paused` is published, the run suspends until the operator answers, and
  `stage.started` is published only once the answer is back — a stage that never
  started never logs as started. A resume re-enters the node from the top, so
  the pause is announced once per wait, not once per entry, and the append-only
  log is the idempotency guard. A pause carries **no reason code**: it is a
  suspension, not a verdict, and the graph never routes on it. *Guard*:
  `tests/test_orchestrator_graph.py`
  (`test_a_gate_with_no_answer_pauses_the_run_before_the_stage_starts`,
  `test_resuming_the_gate_completes_the_run_without_re_announcing_the_pause`,
  `test_a_gate_without_a_pause_dependency_never_announces_a_pause`).
- **L10** A resume continues the run that waited, and the position it continues
  from is validated: the store's claim is reconciled against the log's, a
  disagreement aborts instead of re-executing a node the log already carried,
  and a resume whose store lost the position is refused rather than inventing an
  episode with an empty id — L11 owns what that run may still do. A honoured
  suspension publishes `run.resumed` once, and `run.started` is never published
  again. *Guard*:
  `tests/test_orchestrator_graph.py`
  (`test_a_resume_survives_the_process_that_suspended_it`,
  `test_a_lost_store_reconstructs_the_pause_position_from_the_log`,
  `test_reconcile_aborts_when_the_store_and_the_log_disagree`,
  `test_the_pause_position_reads_the_log_in_both_directions`).
- **L11** An entry (`resume_at`) goes to the one stage the log authorizes and
  nothing else: the gate that waits, or the stage in flight. A stage whose
  artifact already exists is never authorized — re-entering it would regenerate
  work the run already paid for, and in a channel that produces media that is
  regenerating video — and a stage that never began is never authorized either,
  because nothing ordered it. An entry publishes `run.resumed` once, naming the
  stage, the attempt and where the position survived (`store` when the
  checkpointer still claims one, `log` when it lost the run), and never a second
  `run.started`: it continues the run that started, never a new episode. Where
  the entry lands never depends on the store. *Guard*:
  `tests/test_orchestrator_graph.py`
  (`test_a_lost_store_continues_the_run_from_the_log_without_regenerating_anything`,
  `test_a_mid_graph_entry_with_an_intact_store_names_the_store_as_its_source`,
  `test_entering_a_stage_whose_artifact_exists_is_refused`,
  `test_entering_a_stage_that_never_started_is_refused`,
  `test_the_authorized_entry_stage_reads_the_log_in_both_directions`,
  `test_an_entry_stage_the_wiring_does_not_declare_is_refused`) plus
  `tests/e2e/mid-graph-resume/` for the two-process proof.
- **L12** A stage may declare `max_attempts` in the wiring: how many attempts it
  may run before its `stage.failed` closes the run, default 1 — so a stage that
  declares none keeps the behaviour every stage had before the key existed. The
  budget is **the stage's**: a retry returns to the stage that failed and
  nowhere else, the router's condition is the only path back, and the attempt
  it re-enters at is the next one the log has not started. Re-executing an
  attempt the log already carried is refused by the node itself: a stage whose
  artifact exists and whose success is the most recent thing the run did
  returns the recorded position and publishes nothing — not even a second
  `stage.started`, which would make the log claim a run the stage did not do. A
  pause is a suspension, not a failure, and consumes no attempt. When the budget
  is spent, the closure names the detention and not the adapter: `run.failed`
  carries `budget_exhausted`, every `stage.failed` keeps the reason its own
  attempt produced, and the attempt that spends the budget declares
  `budget_spent` in its payload. A failure that spends no budget — a stage that
  declares none, or one that declares 1 — closes with the reason it published,
  so the vocabulary does not blur. *Guard*:
  `tests/test_orchestrator_graph.py`
  (`test_a_stage_with_a_budget_retries_until_it_succeeds`,
  `test_a_spent_budget_closes_the_run_without_a_fourth_attempt`,
  `test_a_spent_budget_names_the_detention_and_keeps_the_cause`,
  `test_only_the_attempt_that_spends_the_budget_declares_it`,
  `test_a_failure_that_spends_no_budget_names_only_the_adapter`,
  `test_a_stage_whose_success_is_logged_never_runs_twice`,
  `test_a_stage_with_no_budget_fails_once_and_closes`,
  `test_a_budget_of_one_is_todays_behaviour_exactly`,
  `test_a_retry_costs_only_the_stage_that_failed`,
  `test_the_log_names_the_next_attempt_and_the_revision_it_carries`,
  `test_every_way_a_stage_can_fail_carries_the_attempt`).
- **L13** The retry limit a declared budget is measured against has one owner
  and one entry point: `config/network.yaml` declares the default
  (`retry.max_attempts`, 3) and `NETWORK_MAX_ATTEMPTS` — the real environment
  first, then a `.env` file at the repository root, never both — overrides it.
  No `.py` file holds a ceiling; a declared budget above the effective limit is
  refused, never clamped; a budget below it still stands. An override that is
  not a positive integer fails the build instead of falling back, and because an
  override is not reviewed the effective value is recorded in every
  `stage.started` (`max_attempts`), next to the attempt it bounded. *Guard*:
  `tests/test_limits.py` and `tests/test_orchestrator_graph.py`
  (`test_the_config_file_owns_the_limit_when_nothing_overrides_it`,
  `test_the_environment_overrides_the_config_file`,
  `test_the_env_file_overrides_the_config_file_and_the_environment_beats_it`,
  `test_an_override_that_is_not_a_positive_integer_is_refused`,
  `test_the_limit_is_the_bound_and_not_a_constant_in_the_code`,
  `test_a_stage_may_declare_fewer_attempts_than_the_limit`,
  `test_every_started_stage_records_the_limit_it_ran_against`,
  `test_a_run_under_an_override_logs_the_overrides_value`).

**Resume.** `application/resume.py` reads a run back: the position the log implies
(`position_from_log`), the one stage it authorizes entering
(`authorized_entry_stage`), the position the store claims
(`load_checkpoint_position`), the abort when the two disagree (`reconcile`) and
the `RunState` a fresh graph needs to continue (`reconstruct_state` — paths,
never content). The checkpoint is a cache of the position the log already
implies, so a store that lost the run is a legitimate state: `resume_graph`
resumes from the store and refuses when it has none, while `resume_at` enters the
stage the log authorizes and names where the position survived — `store` when
the checkpointer still claims one, `log` when it lost the run. Both are reachable
today; the log is the only one of the two that survives a lost store.

**Retry.** `max_attempts` in `wiring.yaml` is a stage's retry budget, and a stage
that declares none declares 1: one attempt, then `end`. The attempt a stage is on
is the log's count of its own starts — never a runtime counter — and
`stage.started` carries it together with the revision its pass runs with, so a
fresh runtime numbers the next attempt correctly and a retry is distinguishable
from a revision.

**A spent budget signs its own closure.** When the budget runs out, the run
closes with `budget_exhausted`: the cause of the detention, which is a different
truth from the reason each attempt failed and does not erase it. Every
`stage.failed` keeps the reason its own adapter produced (`external_failure`,
`unparsable_artifact`), and the attempt that spends the budget carries
`budget_spent` in its payload — so one log answers "why did this attempt fail"
and "why did the run stop" without counting `stage.started` by hand. A failure
that spends no budget — a stage that declares none, or one that declares 1 —
closes with the reason it published, and the vocabulary does not blur. No new
event and no new reason code name any of it: `budget_exhausted` already existed,
and the closure reads it from the state the failing node writes, because a
conditional edge routes on its destination and carries no write of its own.

**The limit, and who may move it.** The bound a declared budget is measured
against is not a constant: `config/network.yaml` owns it, `application/limits.py`
is the only place it enters the system, and `NETWORK_MAX_ATTEMPTS` (environment,
then `.env`) overrides the file for the whole run. The operator asked for the
dial and accepted the consequence: with the override in place the code no longer
bounds the spend, so the effective value travels with every attempt —
`stage.started` records `max_attempts` next to `attempt`, and `Limits.source`
says whether the number came from `config` or from `env`. A log therefore answers
"how many attempts ran" and "what was the limit at the time" from the same
record, and an unparseable or non-positive override fails the build rather than
running on a number nobody wrote.

**The gate, and who may release it.** A compatibility or routing gate is
deterministic and closed by default: it routes, or it refuses and names its
exits, and it never decides on taste. The release belongs to the operator and
it is **per run**: it arrives with the operator's command on the request,
never with the data — no channel profile, flow or catalog carries it, the
same law `tools/validate.py` holds for `content_override`, because a channel
that declared it would be a channel that declared its own licence. The
absence of a release in a request is the default gate deciding — **it is not
a statement that the release is unavailable**, and a reader that treats that
silence as prohibition has read a law the contract never wrote. One run's
release never becomes the next run's default: a default that moves is a
channel law changing its profile on purpose. What holds today is the leak
check that refuses a channel declaring its own licence; the reader that would
honour a per-run release over a routing gate belongs to the deferred motor
(roadmap: the engine decision) and is declared `[planned]` here, so the rule
cannot be lost while it waits.

**How to extend it.** Add the member to the enum, the row to this table, the
payload to the test, and the consumer in the same work unit. A consumer without a
declared event is a subscriber to a lie. A new limit follows the same shape: the
key in `config/network.yaml`, the reader in `application/limits.py`, the payload
that records the effective value, and its guard — never a constant in a `.py`
file, because a limit nobody can read is a limit nobody can review.

**Guards.** `tests/test_event_register.py`, `tests/test_orchestrator_graph.py`,
`tests/test_architecture_law.py`, `tests/test_limits.py`.

---

# 11 — Research

**Interface.** `research` block of the profile + the brief → `storytelling` agent
→ `research.json` (claims with support level and locator, or declared gaps).

**Catalog.** `src/network/assets/catalogs/research/<name>.yaml` `[planned: P1]` —
minimum sources, accepted source types, corroboration, verification mode. A
channel names a profile; it never writes its own rigor.

**Laws.**

- **L1** Rigor is a channel decision: a historical-documentary channel and a
  fiction channel owe different evidence, and both declare it by name. *Guard*:
  profile schema requires `research.profile`.
- **L2** Every claim carries `support` from the closed set (`canon`, `tradition`,
  `ambient`) and a locator, or is a declared gap. *Guard*:
  `tests/test_grounding_contract.py [planned: P2]`.
- **L3** A gap is a legal outcome; it does not block the run. *Guard*: contract 0
  L3 and the retention rubric.
- **L4** Verification never silently upgrades a claim: `tradition` stays
  `tradition` in the script. *Guard*: the same grounding test.

**How to extend it.** Add the research profile to the catalog and the accepted
source type to the closed set; a new rigor without a guard is a promise.

**Guards.** `tests/test_profile_contract.py` (the block is required),
`tests/test_grounding_contract.py` `[planned: P2]`.

---

# 12 — Measurement, time and cost

**Interface.** `MeasurementPort` `[planned: P4]` and the event
`measurement.recorded` → artifacts and feedback. A measurement is
`{name, value, unit, source, at}`.

**Catalog.** `none`. Units are closed per measurement name, not free text.

**Laws.**

- **L1** Nothing the world decides is computed arithmetically. The duration of a
  video, the latency of a model, the behaviour of an API and the cost of a run are
  **measured and published as events**, never derived from the profile or from a
  stage's plan. *Guard*: `tests/test_measurement_contract.py` (the profile schema
  rejects a duration key) and `tests/test_orchestrator_graph.py` (`script.json`
  and `production_manifest.json` carry no duration figure; the manifest starts
  with `measurements: []`).
- **L2** Duration is an outcome, never an input. A channel declares shape
  (`structure.kind`, `structure.template`, `structure.formats`) and never a number
  of minutes. *Guard*: `tests/test_measurement_contract.py`; contract 2 L6.
- **L3** A measurement names its source and its unit; a number without a source is
  an opinion. *Guard*: `[planned: P4]` — the payload contract arrives with
  `MeasurementPort` (V11).
- **L4** A bound is a policy, not a prediction. `retention.max_revisions` limits a
  loop; it does not estimate how many revisions a script needs. *Guard*: contract
  3 L3.
- **L5** A forecast may exist as an explicit uncertainty with a range, never as a
  stored measurement and never as a gate. *Guard*:
  `tests/test_orchestrator_graph.py` (no artifact carries an `estimate`).
- **L6** Failure is classified by what happened, not by a timer: a timeout is
  `timeout`, a provider outage is `external_failure`, a full disk is
  `environment_failure`. Because `TimeoutError` and `ConnectionError` are both
  subclasses of `OSError`, the classifier's branch order is part of the law:
  the connection reads as the provider, only the rest of the machine (disk,
  permission, process) reads as the environment, and no branch may answer the
  machine before the connection. A refusal is `agent_refused`, reserved for
  P2 with no emitter yet. *Guard*: `tests/test_reason_classifier.py`
  (`test_the_classifier_orders_the_oserror_family_by_cause`,
  `test_a_real_environment_failure_closes_the_run_with_environment_failure`,
  `test_the_classifier_guards_are_not_vacuous`) and
  `tests/test_event_register.py` (the codes exist and are documented).

**How to extend it.** Add the measurement name, its unit, the source that produces
it and the consumer that reads it; a measurement nobody reads is a deleted field,
not a metric.

**Guards.** `tests/test_measurement_contract.py`, `tests/test_event_register.py`.

---

# 13 — Topic selection and destinations

**Interface.** The operator supplies **a topic and a channel**. The channel is
the run's `channel_id`; the topic is `brief.topic`. The agent analyzes the topic
and offers **three topic alternatives derived from that topic**, states the fit,
and the operator chooses.

```
operator: topic + channel
        │
        ▼
topic_options   alternatives + fit + interest + scores + per-destination policy
        │       recommended: <option id> | null (withheld, see L12)
        ▼
human_choice    option:<id> | custom:<text> | cancel | reject | archive
        │       waits: run.paused, then the operator's answer by resume
        │       (no answer = silence = cancel, mode says which)
        ├─ custom:<text> ──▶ topic_options   the edited topic, analyzed as new; no limit
        ├─ option:<id> ────▶ research → … → publish
        ├─ archive ────────▶ research → …   produced, published nowhere
        └─ cancel | reject ─▶ END           run.rejected; no video
```

**Choice domain.** `option:<id>` | `custom:<text>` | `cancel` | `reject` |
`archive`. An unknown option id or a malformed choice (including `custom:`
without text) is a `StageError`, never a silent archive. `custom:<text>` and
`cancel` ride inside `choice`; the brief keeps exactly its four declared keys.

**Catalog.** `src/network/assets/catalogs/media/<medium>.yaml` — the medium's
content policy, with `status`, `checked_on` and one closed effect per flag
(`forbidden` | `allowed`). The channel's own law is `seo.brand_limits` and
`image.representation.directives`.

**Brief.** Its keys are a contract, not a bag. Enforced by
`tests/test_brief_contract.py`, which fails when code reads an undeclared key or
a declared key goes unread.

| Key | Owner | Purpose |
| --- | --- | --- |
| `topic` | operator | what the episode is about |
| `choice` | operator | `option:<id>`, `custom:<text>`, `cancel`, `archive` or `reject` |
| `content_flags` | operator / analysis | policy flags the topic carries |
| `force_improvement` | stub only | exercises the improvement loop in tests |

**Laws.**

- **L1** Interest is a judgement with evidence, never a threshold in code. It
  arrives through `MarketSignalPort`; with no adapter the status is `unknown` and
  says so. *Guard*: `tests/test_topic_contract.py`.
- **L2** Permission is a rule, not a judgement: an alternative is admitted to a
  destination only if neither the channel nor the medium forbids one of its
  content flags. *Guard*: `tests/test_topic_contract.py`.
- **L3** One run, one medium. A channel may have several destinations; a video
  serves one. *Guard*: `topic_choice.json` carries a single destination or none.
- **L4** Unknown medium or unknown content flag fails closed. *Guard*:
  `tests/test_topic_contract.py`.
- **L5** No destination eligible → the episode is **archived**, not discarded:
  the full process runs and publication is skipped. *Guard*:
  `test_an_archived_run_produces_and_never_publishes`.
- **L6** The options are **topic alternatives derived from the operator's
  topic**, not destinations and not "angles of the channel": three of them carry
  distinct topic texts, and a stub says `stub: true`. The gate does not invent
  an analysis it cannot perform. *Guard*: `tests/test_topic_contract.py`
  (`test_the_gate_offers_three_distinct_topic_alternatives`).
- **L7** The choice records `recommended` and `chosen`; a difference is an
  `override`, recorded for later measurement. A withheld recommendation
  (`recommended: null`, L12) is not overridden: there is nothing to override,
  so any choice records `override: false`. *Guard*:
  `tests/test_topic_contract.py`
  (`test_choosing_the_recommended_alternative_is_not_an_override`,
  `test_choosing_another_alternative_is_recorded_as_an_override`,
  `test_a_withheld_recommendation_is_not_overridden`,
  `test_a_stub_gate_withholds_the_recommendation_it_cannot_score`).
- **L8** Declining is the operator's, and it is terminal: `run.rejected`, with
  the topic, the reason and the `mode` that says how the close happened.
  Archiving is not declining. *Guard*:
  `test_a_rejected_topic_closes_the_run_without_work`.
- **L9** Silence **is** cancel. An empty or absent choice takes the cancel
  path: terminal `run.rejected`, reason `cancelled` — the same close as an
  explicit `cancel` — and `mode` records which form closed the run
  (`"silence"` vs `"explicit"`). Measurability lives in the payload, never in a
  second reason code. Not deciding is deciding: the analysis already spent is
  the operator's cost. The gate waits before it asks (contract 10, L9), so the
  operator meets the question once and silence is the answer they give by
  resuming without one. *Guard*: `tests/test_topic_contract.py`
  (`test_silence_is_a_cancel_with_mode_silence`) and
  `tests/test_orchestrator_graph.py` (`test_silence_closes_the_run_as_a_cancel`).
- **L10** `custom:<text>` re-enters `topic_options` with the edited topic,
  analyzed as if it were a brand-new topic: fresh fit, fresh interest, fresh
  policy check, three fresh alternatives. It is a real graph cycle
  (`human_choice → topic_options`) with **no loop limit, counter or threshold** —
  the operator bears the cost, same philosophy as silence. The `topic_choice`
  artifact records the original topic, the modified topic, and that it was a
  custom re-analysis; later passes carry that record forward. The custom answer
  is consumed by the re-analysis (the brief's `choice` is cleared), so the gate
  re-asks — a brief with no further answer is silence, and silence is cancel
  (L9), so an interactive operator answers again: the cycle has no cap.
  *Guard*: `tests/test_orchestrator_graph.py`
  (`test_custom_reanalysis_cycles_back_to_the_gate_as_a_new_topic`,
  `test_the_custom_cycle_has_no_counter_or_limit`).
- **L11** `cancel` closes the run with **no video produced**: terminal, nothing
  downstream runs, publish is never called, reason `cancelled`. Two modes ride
  the same close: `mode: "explicit"` when the operator typed `cancel`,
  `mode: "silence"` when they did not answer (L9) — one reason code, the
  difference recorded in the payload. `reject` stays separate and unchanged: the
  deliberate refusal of the options, reason `rejected`, `mode: "explicit"`.
  Terminal no-video closes are exactly two — `reject` and `cancel` — and the
  three forms (reject, cancel-explicit, cancel-silence) are distinguishable by
  reason code + mode. *Guard*: `tests/test_orchestrator_graph.py`
  (`test_cancel_closes_the_run_with_no_video`,
  `test_the_three_terminal_no_video_closes_are_distinguishable`).
- **L12** The recommendation is a score, never a position. Each option carries
  `scores: {"seo": <number|null>, "analytics": <number|null>}` — higher is
  better, produced by the agents (P2), `null` until an adapter computes them.
  **Recommended = the highest mean of the available scores; an SEO score is
  required for an option to be recommendable (SEO is the primary axis — analytics
  joins the average only when present); ties break to the higher SEO score.**
  When no option has an SEO score the recommendation is withheld:
  `recommended: null`, `recommendation_withheld: true`, reason
  `no_seo_scores_yet` — never fabricated, never positional. *Guard*:
  `tests/test_topic_contract.py`
  (`test_a_stub_gate_withholds_the_recommendation_it_cannot_score`,
  `test_the_highest_average_score_wins`, `test_a_tie_breaks_to_the_higher_seo_score`,
  `test_without_analytics_the_seo_score_decides_alone`,
  `test_an_option_without_an_seo_score_is_never_recommended`).

**How to extend it.** Add the medium policy first, then the destination, then the
flag to the policy — a flag with no rule fails closed. A new brief key is declared
here and in the brief guard in the same unit. A new choice value is declared in
the choice domain here, in `human_choice`, and in its guard in the same unit.

**Guards.** `tests/test_topic_contract.py`, `tests/test_brief_contract.py`,
`tests/test_orchestrator_graph.py`.

---

# 14 — Failure ownership and run views

**Interface.** `domain/failure.py` (`FailureOwner`, `Failure.from_event` — the
vocabulary and the structure, stdlib-only), `application/failure_policy.py`
(`FailurePolicy`, `load_failure_policy`, `owner_of`, `terminal_of` — the one
entry point for the map), and `application/views.py` (`failures_of`,
`failures_by_owner`, `materialize_views`, `verify_views`). A reader asks a run
directory "where, when, why — and whose lever do I pull", and every answer is
derived from the event log: never written beside it as a second truth.

**Catalog.** `FailureOwner` in `domain/failure.py` is the closed vocabulary of
owners. `ReasonCode` in `domain/events.py` remains the single owner of *why* a
failure happened; this section describes the derivation, it does not restate
the reason codes. The derivation is one owner per reason code, total over the
vocabulary — and the map itself is **data**: `config/network.yaml`'s `failure:`
section declares it, in the same shape as the retry limit (contract 10, L13).

| Owner | Action the owner takes | Reason codes it owns |
| --- | --- | --- |
| `provider` | change or fix the external service | `external_failure`, `timeout` |
| `policy` | change the declared bound or rule; nothing outside it is broken | `budget_exhausted`, `improvement_requested`, `approved`, `no_eligible_destination` |
| `channel` | edit `channels/<id>/profile.yaml` | `invalid_profile` |
| `code` | fix the network's own machinery | `unparsable_artifact`, `contract_violation` |
| `environment` | fix the machine: disk, network, memory, process | `environment_failure` |
| `operator` | none is owed; a new brief with a new topic | `rejected`, `cancelled` |
| `unassigned` | none yet — reserved, not guessed: no emitter exists to measure | `agent_refused` (reserved for P2) |

The table is the shipped default, not a second owner: the file above is the
owner, and an operator whose operation disagrees overrides one seat at a time.

**Laws.**

- **L1** Every reason code has exactly one owner, derived by `owner_of` through
  the loaded policy, and a reader never meets a code the vocabulary refuses to
  classify: a code added without an owner fails loudly instead of reading as a
  gap. *Guard*:
  `tests/test_failure_owner.py`
  (`test_owner_of_is_total_and_exact_over_the_reason_vocabulary`,
  `test_a_reason_code_the_map_does_not_name_is_refused_not_guessed`) and
  `tests/test_failure_policy.py`
  (`test_a_map_that_stops_covering_the_vocabulary_is_refused`).
- **L2** An owner that cannot be justified reads as `unassigned`, and the codes
  that read that way are named — the gap is visible, not silent. *Guard*:
  `tests/test_failure_owner.py`
  (`test_unassigned_names_exactly_the_codes_no_owner_was_justified_for`) and
  `tests/test_run_views.py`
  (`test_the_unassigned_gap_is_visible_in_the_views`).
- **L3** Whether a failure closes the run or can be retried is derived by
  `terminal_of` from the same vocabulary, in both directions. *Guard*:
  `tests/test_failure_owner.py`
  (`test_terminal_of_separates_the_terminal_reasons_both_ways`).
- **L4** `Failure.from_event` reads an owner; it never records one. A reading
  that classified would be a second truth beside the log. *Guard*: the same
  file (`test_from_event_reads_a_failure_and_derives_its_owner`,
  `test_the_owner_guards_are_not_vacuous`).
- **L5** A by-owner view is a derived reading: the event log is the truth, and
  `verify_views` regenerates every view byte for byte and fails on the first
  difference, so a view cannot drift into a second truth. *Guard*:
  `tests/test_run_views.py`
  (`test_materialize_then_verify_round_trips_on_a_real_log`,
  `test_verify_fails_when_a_view_is_tampered_with`,
  `test_a_view_the_log_does_not_derive_is_drift`).
- **L6** A decision reason is not a failure. `failures_of` reads `stage.failed`
  and `run.failed` and nothing else, so a log that only decided is read as a
  log that never failed. *Guard*:
  `tests/test_failure_owner.py`
  (`test_from_event_returns_none_for_a_non_failure_event`) and
  `tests/test_run_views.py`
  (`test_a_clean_run_has_no_failures_and_leaves_no_views`).
- **L7** The owner map and the terminality map are **data, not code**: who owns
  the action a reason code demands, and whether a failure closes the run, are
  operational decisions. `config/network.yaml`'s `failure:` section declares
  the default — total over the closed vocabulary — and `NETWORK_OWNER_<CODE>` /
  `NETWORK_TERMINAL_<CODE>` (the real environment, then a `.env` file at the
  repository root, then the file, never both — the precedence
  `application/limits.py` owns) override it per reason code. An unknown value
  raises `ContractViolation` naming the key and the value: a silent fallback
  takes the action of the cause it guessed, which is worse than a crash.
  `agent_refused` stays `unassigned` unless the config explicitly assigns it —
  the seat is a documented reservation with no emitter (roadmap P2), never
  silently occupied. The effective map's source travels on
  `FailurePolicy.source` (`config` or `env`) and the by-owner views are
  materialized under the policy in force, so a policy that changed between the
  materialization and the reading surfaces as drift instead of a silent
  re-classification. *Guard*: `tests/test_failure_policy.py` (the whole file)
  and `tests/test_run_views.py`
  (`test_an_owner_override_lands_the_failure_in_the_overridden_view`).
- **L8** The write path has no opinion of its own. A stage's failure — the use
  case raising, or the store refusing the artifact write — is classified by
  `_reason_of`, the one classifier, and by nothing else: a second opinion
  hardcoded at a call site called a full disk the provider, and the operator
  changed provider while the disk was full. *Guard*:
  `tests/test_reason_classifier.py`
  (`test_the_classifier_orders_the_oserror_family_by_cause`) and
  `tests/test_run_views.py`
  (`test_a_write_refusal_closes_the_run_with_environment_failure`).

**How to extend it.** A new reason code ships with its owner, its terminality,
its row in the table above, its `config/network.yaml` entry and the guard
update in the same work unit; a new owner names the action that actor takes. A
new view is derived from the log and guarded by `verify_views`, or it does not
exist.

**Guards.** `tests/test_failure_owner.py`, `tests/test_failure_policy.py`,
`tests/test_run_views.py`, `tests/test_reason_classifier.py`.

---

# Known violations, in one list

A law without a guard is prose. These are the laws whose guard does not exist
yet. The list is the debt contract: every row names where it lives and where it
is paid.

| # | Violation | Where | Paid at |
| --- | --- | --- | --- |
| V1 | Agent contracts are `draft`: no adapter executes them, so no output is guarded | `src/network/application/agents/*/SKILL.md` | roadmap P2 |
| V2 | `llm`, `media`, `publish` and `analytics` ports have stub adapters only | `src/network/adapters/` | roadmap P2–P6 |
| V3 | The topic gate's human interrupt is real and its resume is an event (`run.resumed`); the publish and budget approval gates are not interrupts yet | `application/orchestrator/graph.py`, `odd/tasks/resume-from-log.md` (step 4) | roadmap P5 |
| V4 | Cost budget per run is not enforced | — | roadmap P7 |
| V5 | One-run-per-channel concurrency is not enforced | — | roadmap P7 |
| V6 | ~~Styles resolve; voices, directions, structures and music moods do not yet~~ **PAID 2026-11-28 (roadmap P1)**: the six families ship as provisional directories and `tests/test_catalog_resolution.py` guards L6 for every family. The remaining provisional-ness is not V6 — it is V8/V9/V10, which are about *validating against engines*, not about *existing*. The guard that no channel identifier is hardcoded in `src/network/` was vacuous until P1 added a real channel and is meaningful now | `tests/test_style_catalog.py`, `tests/test_catalog_resolution.py`, `tests/test_catalog_families.py`, `tests/test_architecture_law.py` | paid |
| V7 | `docs/contracts.md` guard coverage is textual, not semantic | `tests/test_event_register.py` | roadmap P1 |
| V8 | The styles catalog is `provisional`: 16 recipes, none validated against the image engine this project will use | `assets/catalogs/styles/contract.yaml` | roadmap P4 |
| V9 | Voices and delivery catalogs do not exist; they must be authored against the new voice engine, not imported | — | roadmap P4 |
| V10 | The music catalog does not exist; it must be built from measured analysis of the new library | — | roadmap P4 |
| V11 | `MeasurementPort` and the measurement adapter do not exist; `measurement.recorded` is declared and tested, not yet produced | — | roadmap P4 |
| V12 | A run whose store lost the position is re-entered at the stage the log authorizes (`resume_at`, contract 10 L11), and that is the only stage it may enter: `source: "log"` was unreachable before 2026-11-27 and is reachable now | `application/orchestrator/graph.py`, `odd/tasks/resume-from-log.md` (step 4) | paid 2026-11-27 (V3 step 4), roadmap P5 |
| V13 | A stage's retry is wired and guarded from the log (contract 10 L12), but a retried stage re-pays its own adapter cost: no backoff, no per-attempt cost attribution | `application/orchestrator/nodes.py`, `odd/tasks/resume-from-log.md` (step 5) | roadmap P7 — the retry lands 2026-11-27 (V3 step 5); the supervisor's bounded recovery (backoff, model downgrade, cost accounting per attempt) is P7 |
| V14 | Two reason codes had no justified owner: `missing_artifact` (the write path, the store or a stage that never ran) and `no_eligible_destination` (the medium policy, the channel's destinations or the topic) read as `unassigned` instead of a guessed one, and `environment` was declared with no code mapped to it, because the closed reason vocabulary had no code that names the machine — a full disk arrived as `external_failure` | `domain/failure.py` (vocabulary and structure), `application/failure_policy.py` (the derivation, since 2026-11-27 it reads the owner and terminal maps as data from `config/network.yaml`, overridable by `NETWORK_OWNER_*` / `NETWORK_TERMINAL_*`), `application/views.py` | paid 2026-11-27 for three of the four: `missing_artifact` withdrawn (a symptom whose causes are already named), `no_eligible_destination` mapped to `policy` (the medium policy declares eligibility, emitted by `use_cases/publish.py`), `environment` mapped to `environment_failure` with the classifier ordered so a connection is not the machine. The fourth item stays open: `agent_refused` remains in `unassigned`, deliberately, as the one reserved slot with no emitter until roadmap P2 |

| V15 | No external source measures topic interest: `MarketSignalPort` is wired to `NullMarketSignal`, which answers `unknown` with `no_market_signal_adapter`. The gate therefore offers a recommendation over an interest score that declares itself unmeasured | `src/network/adapters/market/null_signal.py`, `src/network/ports/market_signal.py`, `application/use_cases/topic_options.py` | roadmap P6 (audience and market signals) — registered 2026-11-28 when roadmap P1 closed on its acceptance without this item, because claiming it would have claimed a measurement the seam refuses to make |
| V16 | Catalog resolution answers existence, not nesting: a name declared INSIDE a catalog entry (a direction pointing at a style, a structure naming a research profile) is not followed | `src/network/adapters/config/yaml_catalogs.py` | roadmap P2 — when the storytelling and production readers consume these families, the nesting they need is the nesting the resolver learns; registered 2026-11-28 |
| V17 | The original P1 acceptance demanded two channels; amended 2026-11-28 to one. The demand was ill-timed, not unmet: with every engine adapter a stub (V2) and every catalog provisional (V8/V9/V10), a second channel would have been a second copy of data no reader can exercise, buying no coverage a synthetic profile in a test cannot buy. One channel already proves the clause that mattered — no code difference — and its guard reads the live directory. **When, not what:** this project is a system for creating and operating multiple video channels of different purposes on different platforms, and in the current phase only one channel is created (more are added later). This row is never a licence to build a one-channel network — every mechanism P1 shipped is channel-agnostic on purpose (the resolver walks directories, the catalogs are shared data, the guard reads the live `channels/` directory instead of a list) | `channels/pasado-oscuro/profile.yaml`, `tests/test_architecture_law.py::test_no_channel_identifier_is_hardcoded` | roadmap P2 — the first phase that consumes channel taste end to end; a second channel is required there, not before |
