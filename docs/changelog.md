# Changelog

Dated, and honest: failures are entries, not footnotes.

## 2026-12-03 · current-affairs and disputed canon

### Research

- **The sixth regime is `current-affairs`, with `correspondence` verification,
  a `claims-brief` ledger, the `investigator` role label and
  `dramatisation: may_not`.** Its flow routes research to `researcher` and
  writing to `documentary-writer`; V5 accepts the gate. The shared
  three-relations default and support ladder remain intact, while the regime
  explicitly declares `disputed`: incompatible located claims survive with
  their locators, no winner is chosen, and the dispute may be narrated only as
  a dispute, never as a settled fact.
- **Record and assertion are separate by construction.** A record may be canon
  only with a primary source; an assertion never inherits that support. The
  researcher refuses an assertion about an identifiable living person without
  a primary record. Journalism locators declare `spectrum: left` or
  `spectrum: right`; going beyond the record on a disputed assertion requires
  located sources on both poles, and one-sided coverage is an explicit gap.
  Every claim carries `retrieved_at` and must be re-verified for the current
  writing run or omitted as stale.
- `tests/test_research.py` and `tests/test_flows.py` guard the regime, claim
  classes, legal refusal, disputed relation, spectrum poles, expiry and flow
  gate: 48 → 54 tests, all green. No rigor was invented for dramatic-history,
  curious-facts, technical-documentation or fiction-original.
- **Not built, deliberately:** no acquisition adapter, no engine, no new writer
  and no politics channel profile. A channel remains a separate operator
  decision; `AGENTS.md` §7, the writers and `tools/` are untouched.

## 2026-12-03 · research relations, not only precedence

### Research

- **The operator's refinement turns the strict support ladder into a universal
  three-relations model.** `contradicts` keeps canon first on the factual
  conflict without merging or deleting either side; `fills_gap` is solape, so
  tradition layers over canon when canon is silent or only mentions the
  material, and both live with no winner; `refuted_by` marks a rumor refuted by
  canon or tradition. The model is the shared default for history, technology,
  feasible facts and lore, and a regime's `rigor` must declare any modification
  explicitly rather than silently changing the default.
- **The two approved precisions are law.** Refuted means refuted, not deleted:
  the rumor stays on record with its locator and the refuting claim linked.
  Narrative potential is the writer's judgment, never the researcher's: the
  researcher reports layers, locators and gaps without putting taste into
  evidence. The researcher Guard now enforces both precisions alongside the
  existing refusal to promote ambient material.
- The regime contract declares the closed relation vocabulary and shared
  inheritance rule. The lore-canon rigor block needs no change because its
  `contradiction_policy` was already scoped to conflicts; no rigor was invented
  for the other four regimes, and no acquisition adapter or engine was added.
  `tests/test_research.py` adds guards for the three relations, the refutation
  record, writer-only narrative potential and universal-by-default inheritance.

## 2026-12-03 · declared research rigor

### Research

- **The regime contract gains an optional `rigor` block, and lore-canon is its
  first declaration.** Official sources — Black Library, Codex and Games
  Workshop — are `primary` with a `canon` ceiling; Wikihammer and Lexicanum are
  explicitly named `secondary` sources with a `tradition` ceiling; fandom,
  forums and communities are `tertiary` with an `ambient` ceiling for marked
  rumor that is never promoted. Acceptance is per named source, not a hosting
  domain: fandom.com hosting does not demote Wikihammer. Source-count and
  retrieval bounds stay optional and undeclared rather than invented.
- **The shared research core now declares the universal precedence ladder:**
  `CANON MANDA > CONOCIDO, PERO SIN SOPORTE > RUMOR`. Canon may be asserted,
  tradition attributed and ambient marked as rumor; precedence never merges or
  erases conflicting claims, whose locators survive in `contradictions`. The
  researcher enforces named-source and regime ceilings, per-regime required
  locators, and refuses ambient promotion while naming the claim, source and
  ceiling that forbid it. The other four regimes receive no guessed rigor, and
  no acquisition adapter or fetching behavior was added.
- `tests/test_research.py` adds five guards for the optional contract shape,
  the three named lore-canon source classes, the prohibition on domain-based
  source rules, the ambient ceiling and refusal, and the shared precedence
  ladder. `docs/context.md` records the rigor and precedence vocabulary.

## 2026-12-03 · the hybrid research layer

### Research

- **`craft/research.md` and `agents/researcher/SKILL.md` — one shared core and
  one regime-policy researcher.** The core owns atomic claims, closed support
  values, typed locators, legal gaps, refusal-with-exits, the `research.json`
  claims-brief envelope, and the lore-canon extension: `primary`, `secondary`
  and `tertiary` tiers plus contradiction relations whose sides are preserved,
  never merged. The researcher consumes supplied source notes or documents;
  it never fetches its own facts and never becomes a writer or channel stylist.
- **The declared regime agents stay role labels.** `investigator`,
  `light-researcher`, `lore-keeper`, `spec-reader` and `imaginador` remain the
  regimes' own vocabulary; the actual evidence-stage agent is `researcher`.
  The verification drift is repaired against the closed English tokens, the
  copied contract references now say §11, technical claims declare the SHA-256
  their locator requires, and fiction claims use `bible_entry` instead of a URL.
- **The four evidence flows route research to `oficio:researcher`.**
  `fiction-original` remains provisionally on `oficio:storytelling`, explicitly
  awaiting the imaginador and world-bible lifecycle decision.
  `tests/test_research.py` adds seven guards for the door, closed verification
  tokens, role labels, repaired shapes, flow routing and resolution, and the
  canon-ready core.
- **Not built, deliberately:** no source-acquisition adapter or fetch budget,
  no imaginador or world-bible authoring, no engine, no state file or event log,
  and no corroboration threshold. `AGENTS.md` §7 is untouched: this layer calls
  no model and executes no stage.

## 2026-12-03 · the second channel, born from the Immaterium

### Channels

- **`channels/desde-el-inmaterium/` — the first channel of a second regime.**
  A Spanish Warhammer 40k lore channel on the `lore-canon` regime, narrating
  the whole setting from the vantage that sits outside linear time: from the
  War in Heaven to M41, M42 and the speculation, with meta-lore as a declared
  series, not a byproduct. The name comes from the operator's own proposal
  after three rounds of naming research — the term is the setting's own
  (`inmaterium` carries real autocomplete in both Google and YouTube) and it
  collides with nothing. The honest caveats, recorded rather than hidden: the
  phrase itself has no autocomplete, so the search work rides the descriptor
  and the per-episode metadata (`seo.keyword_lexicon`), and the community
  already uses "regreso del inmaterium" as a joke for going silent.
- Every declared name resolves — `validate.py` and `brief.py` both exit 0
  with `_unresolved_names: []` — and the `lore-canon` flow now resolves for a
  REAL channel with its gate accepted: the dramatisation declaration of the
  same date stops being a test fixture and becomes a channel. This is the
  second real channel the project has ever had; the second voice (`es`)
  existed, the second regime did not.
- Not in this work unit, on purpose: the run. `AGENTS.md` §7 is untouched —
  nothing here executes a stage. The first real episode is its own decision.

## 2026-12-03 · the operator release, declared

### Contracts

- **`docs-contracts.md` §10 gains *The gate, and who may release it.*** A
  compatibility or routing gate is closed by default; the release is the
  operator's, per run, arriving with the operator's command on the request
  never with the data; one run's release never becomes the next run's
  default. And the sentence the whole entry exists for: **the absence of a
  release in a request is the default gate deciding — it is not a statement
  that the release is unavailable.** The operator's reason, recorded
  verbatim in intent: a model can read "not mentioned" as "forbidden", and
  silence must not become law. What is wired today is the `content_override`
  leak check in `tools/validate.py` (a channel may not declare its own
  licence); the reader that would honour a per-run release over a routing
  gate belongs to the deferred motor and is declared `[planned]`.
- `flows/contract.yaml` now points its V5 gate at that paragraph,
  `docs/context.md` gains the **operator release** vocabulary row, and
  `tests/test_flows.py::TheReleaseIsDeclaredCase` fails if the declaration
  disappears from either reader — a rule without a guard is prose.

## 2026-12-03 · the dramatisation declaration

### Regimes

- **The operator's decision on the two gated regimes, declared in the regime
  files: `lore-canon` → `dramatisation: may`, `curious-facts` →
  `dramatisation: may_not`.** Canon is fantasy and literary writing — the
  dramatisation is part of the interest — so `lore-canon` admits the
  dramatised writer with the bound that canon decides what is true: build
  scene, atmosphere and interiority from the work, invent no canon event,
  merge no marked contradiction, retcon nothing, complete nothing.
  `curious-facts` stays non-dramatic: ameno and simple, no strong plot, one
  artefact plainly carried, with the operator's register kept verbatim in
  the note.
- **Both flows now resolve with the gate accepted** — the
  `REFUSED (flagged)` line is gone from `lore-canon` and `curious-facts`.
  V5 still flags an `undeclared` gate, now from a fixture the test owns
  (`v5-undeclared-gate`, flow file and regime file written and removed by
  the test), because no real regime declares `undeclared` anymore.
- **SKILLs rewritten where the declaration falsified a claim:**
  `agents/canon-writer/SKILL.md` — Identity now declares `may` with the
  bound (dramatisation admitted, canon decides truth), the screenwriter
  refusal is reframed to inventing, and the scene-sheet question is recorded
  open; `agents/facts-writer/SKILL.md` — the `undeclared` declaration is
  replaced by `may_not`, and "no dramatisation is admitted here" is now true,
  not aspirational. The refusal gate on `undeclared`/absent is kept in both.
- **What this does not close:** roadmap debt `REGIME-REGISTRY` stays open —
  the narration register per regime and, for `lore-canon`, whether the scene
  sheet `craft/dramatisation.md` now applies. No `narration:` field was
  added, no scene sheet was imported, `flows/contract.yaml` needed no change
  (its gate table already mapped both writers).

## 2026-12-03 · the declarative flow resolver

### Flows

- **`flows/` — the flow as data: `contract.yaml` (the closed vocabulary —
  stage ids, transition keys, actor kinds, loop budgets, and each writer's
  dramatisation gate), `tail.yaml` (the shared tail
  `retention → seo → produce → publish`, written once), and five regime flows,
  each a head (`research → write`) plus `include: tail`.** Five regimes ×
  the tail composes by addition instead of by product. `docs-contracts.md`
  §10 (L8) and §13 are cited for lineage only — traceability, not authority:
  that file predates the crafts and the crafts govern (context known issue 3);
  what governs here is `flows/contract.yaml` plus the `tools/` idiom.
- **`tools/flows.py` — resolves and validates a graph; it never executes
  anything.** Same idiom as `validate.py` and `load.py`: read YAML, print or
  refuse, no model, no network, no writes. The laws: V1 every actor resolves
  (`operator`, `oficio:<name>`, `tool:<path>`); V2 every stage declares a
  transition for every outcome it can produce; V3 every transition targets a
  stage that exists (or `end`); V4 every loop declares its budget; V5 the
  writer's dramatisation gate against the regime's declared value. Exit 0 the
  graph holds, 1 a refused law, 2 usage or unknown regime — every refusal
  names the offending value and the exit.
- **V5 moves the regime refusal from runtime to load time; it does not open
  the gate.** `curious-facts` and `lore-canon` still declare
  `dramatisation: undeclared`: their flows resolve with the refusal FLAGGED
  (exit 0) because the SKILLs refuse the *write stage*, not the flow
  document — the refusal text (regime, value, writer, exits) is named at
  load, before the research is paid for. `facts-writer` and `canon-writer`
  remain gated and still need the operator's decision. Gate checked at load
  is not gate open: roadmap debt `REGIME-REGISTRY` stays fully open.
- **What this does not close.** Flows validate the graph, not the prose:
  nothing in `flows/` checks names, figures, statuses or length, and
  roadmap debt `PROSE-LINT` stays fully open. Nothing under `flows/` calls a
  model, spawns a stage, walks the graph or keeps state, a log or a resume —
  `AGENTS.md` §7 remains in force ("it never calls a model, never decides"),
  and the motor that walks a resolved graph is a separate, undecided question
  (provisional B1: the session is the motor).

### Repo

- `tests/test_flows.py` — one test per law V1–V5, each asserting the refusal
  text (V5 twice: the load-time flag and the fatal path), one happy path per
  regime, and the tool's exits: 16 → 30 tests, all green.
- `README.md`, `AGENTS.md` (routing note: flows resolve, the door still
  serves), `docs/context.md` (structure, the **flow** vocabulary entry, and
  known issue 5 corrected — only `.atl/` stays untracked, deliberately),
  `docs/roadmap.md` (the flows line).

## 2026-12-02 · the writer family

### Craft

- **Three new writers, one per regime family: `agents/documentary-writer`,
  `agents/facts-writer`, `agents/canon-writer`.** Same skeleton, same idiom, same
  contract (`"2"`, inherited from the screenwriter), same input table without a
  `scene_sheet` row, because `craft/dramatisation.md` is not for their regimes.
  Each carries only its own law —the documentary writer's versioned precision,
  the facts writer's one artefact, the canon writer's tier discipline and marked
  contradictions— and references the crafts for everything shared.
- **`craft/prose.md` § *The oral register* — the oral syntax and the anti-AI
  prose laws extracted from `agents/screenwriter/SKILL.md`.** They are universal
  to any narration this project writes, and they were being carried by one agent
  and would have been copied into four. Four copies of one law is four laws that
  drift apart, which is the bloat defect this project rejects: the section now
  lives once, in the generation layer, and every writer references it. What is
  dramatisation-specific —the close rule, the physical anchor, the intrigue and
  the speculation on the void— stayed with the screenwriter that owns them.
- **Honest record of the state of the three: two of them serve regimes whose
  dramatisation permission is `undeclared`.** `facts-writer` serves
  `curious-facts` and `canon-writer` serves `lore-canon`; both regime files
  declare `undeclared`, so both agents are built and refuse to run until the
  operator decides, and both say so plainly in their `## Identity`. Only
  `documentary-writer` can write today, because
  `technical-documentation` declares `may_not` —which it honours as the
  documentary register it is, not as a prohibition it works around. See roadmap
  debt `REGIME-REGISTRY`.
- The screenwriter's prose block is now one paragraph pointing at the craft, so
  the agent is shorter by the laws it no longer repeats and its Guard is
  unchanged.

### Repo

- `docs/context.md` — the `agents/` line lists the family plainly, and the
  vocabulary table gains **writer family**.
- `tests/e2e/screenwriter-cap2/README.md` — one sentence recording that the
  screenwriter's prose hygiene was moved to the craft after that run, so the
  record is of the pre-split contract. No measured result or sha256 was touched.

## 2026-12-02 · the screenwriter

### Craft

- `agents/screenwriter/SKILL.md` — new: the dramatised narration for the ear
  and the visual sheets for the eye, implementing `agente-version-21.md`.
  The sections the project already owned —the scene functions and the
  hook's unit (`craft/scenes.md`), the register and the exemplar
  (`craft/prose.md`), the scene sheet (`craft/dramatisation.md`), and the
  dramatisation-versus-record law
  (`catalogs/research/dramatic-history.yaml`) —were referenced, not
  re-pasted. The agent adds what the source contract lacked: an input
  contract (`profile`, `brief`, `regime`, `scene_sheet`, `source_notes`) with
  the brief as the only source of fact. Visual sheets are declared and bounded
  against `agents/production`: the screenwriter produces them, production
  turns them into a manifest, and the narration is never rewritten to serve a
  sheet.
- `agents/storytelling/SKILL.md` — one paragraph naming the screenwriter as the
  commissionable narration agent, on the same scene sheet and the same world
  law.

### Catalogs

- `catalogs/research/contract.yaml` — two new optional fields,
  `dramatisation` and `dramatisation_note`, and a closed vocabulary for the
  first: `may`, `may_not`, `undeclared`. A regime that has not decided declares
  `undeclared` —never a guessed permission— which is the doctrine
  `craft/dramatisation.md` § Activation Contract already carried in prose.
- One declaration per regime, placed after its coherence and ceiling fields:
  `dramatic-history` and `fiction-original` declare `may`;
  `technical-documentation` declares `may_not`, because the fact is the fact of
  a named version of a named system and dramatising it produces a false fact;
  `curious-facts` and `lore-canon` declare `undeclared` and leave the decision
  to the operator, through the regime debt.
- `agents/screenwriter/SKILL.md` — the gate. Before the first word the agent
  reads `regime.dramatisation`: it writes on `may`, and it refuses on
  `may_not` or `undeclared` —or when the field is absent— naming the regime,
  the value it declares and what the operator must decide. The inputs table
  records the field alongside what may be dramatised and what is rigid.
- **Honest record of the defect this closes:** four of the five regimes were
  silent, and in this project silence is read as permission. The screenwriter
  took `regime` as an input while nothing declared for which regimes it may
  write, so the dramatised writer could have applied dramatic law to
  `technical-documentation`, where dramatising is forbidden. The silence is now
  a recorded refusal, not a licence.

## 2026-12-01 · dramatisation before prose

### Craft

- `craft/dramatisation.md` and `craft/assets/scene-sheet-template.md` — new:
  the model generates the scene sheet from the complete brief and a human
  audits it before prose is written.
- The prose engine's "The dramatic imperative" and "Character and human drama"
  were not enough: the brief supplied no place or body, so the prose reported
  instead of dramatising. The sheet supplies the scene material; it does not
  replace the prose pass.

## 2026-12-01 · the narration engine, the regimes, and the record

### Catalogs

- **The research family completed to five regimes.** `curious-facts`,
  `lore-canon` and `fiction-original` ported from
  `agentic-manages-network-channels-old/network/application/profiles/research/`
  and verified field by field. `dramatic-history` occupies the slot the
  origin's `historical-documentary` filled, rewritten to the operator's
  specification. `technical-documentation` was present but undocumented —its
  origin is now recorded. `PROVENANCE.md` carries the port table.
- **The door was closed to `research`** and its absence is what forced an
  actor to browse a catalog folder to answer a question about it. Fixed:
  `tools/load.py` now serves `research` and still refuses a near-miss name.

### Craft

- `craft/scenes.md` — new: the seven functions as obligations, the premise
  (not the question), the thread map, and the universal rules. Two rules were
  wrong when written and were corrected in conversation: *a scene may not pay
  the debt it opens* (not every question is a debt), and the inventory
  sentence (a description is a moment).
- `craft/prose.md` — new: the register, read from a measured exemplar, with
  the repair table for its anti-patterns.
- `craft/prose-prompt.md` — new, then rewritten from zero. The reactive
  version (thirteen prohibitions, five iterations, measured 60→85%) is
  retired; the replacement is positive-first. The whole record, with the
  example prose and the failures, is `docs/narration-engine.md`.
- `craft/platform.md` — new: YouTube's advertiser-friendly tiers quoted, the
  line a writer can be held to (*implying the death pays; describing it does
  not*), and what belongs to packaging instead of the script.
- `craft/rubric.md` — `hook` redefined as *the question is still open when the
  scene ends*; `economy` added as a dimension; `improve` admits removals.

### The script

- `channels/pasado-oscuro/assets/guion/guion-cap1.yaml` — chapter 1, 18
  lines, 798 words, ~6:27 with the authored silences. Hook (operator's),
  the context scene generated by the instrument, the escalation, and the
  source index in the file.
- `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` — the complete
  brief for chapter 2: the material with statuses, the palette, the exact
  block, and the list of what does not exist.

### The engine, honestly

Five runs of the decoration engine on the same brief produced four of the six
defects its own catalog documents (corrupted nouns, invented circumstance,
weak length control, status shifts). The prompt is finished as a generator;
the invariables are proposed as a checker, not built. Debt: `PROSE-LINT`.

### Repo

- Apache License 2.0 added.
- README rewritten, `docs/` created: context, roadmap, changelog, and the
  narration record.
- The git history before this session ends the project's earlier work; this
  documentation set is the first commit of the new one.