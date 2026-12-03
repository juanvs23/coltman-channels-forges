# Flows — the declarative flow resolver

**Feature:** `flows`
**Status:** delivered — tasks checked, verification recorded in the report
**Route:** delegated direct (writer trigger: 2+ non-trivial files)
**Delivery strategy:** `ask-on-risk` (default) — forecast ~750 authored lines, above the 400-line advisory heuristic. Chain strategy deferred to the first push (roadmap: the public push has not happened).

## Objective

Make the **flow** data, so that regime × structure × platform composes by
addition instead of by product: five flow files that reference one shared tail,
resolved and validated by one tool.

## Why

- 5 regimes × 3 structures × P platforms = 15 pipelines if each is written by
  hand; 5 + 3 + P + 1 engine if the flow is declared.
- The shared tail (`retention → seo → produce → publish`) must be written once.
  Today nothing writes it at all, so there is no duplication yet — but the
  moment a second driver exists, there would be.
- The regime gate (`dramatisation: undeclared`) is a **runtime refusal**
  today: `facts-writer` and `canon-writer` refuse after the research has been
  paid for. A validator can move that to **load time**.

## Scope

In:

- `flows/` — contract vocabulary, shared tail, one file per regime.
- `tools/flows.py` — resolver + validator; prints the resolved graph or refuses.
- `tests/test_flows.py` — one guard per law.
- Docs updated in the same work unit.

Out (explicit, so nobody builds them by accident):

- **No engine.** Nothing here calls a model, spawns a stage, or walks the
  graph. `AGENTS.md` §7 is untouched: *it never calls a model, never decides*.
  The motor that walks the graph is a later, separate decision (B1: this
  session; B2: a driver elsewhere; A: amend §7).
- No state, no event log, no resume, no LangGraph.
- No new regime, no new writer, no change to any `agents/*/SKILL.md`.
- No `publish` policy change: private-first stays contract §8.

## Constraints

1. **Same idiom as `tools/validate.py` and `tools/load.py`**: read YAML, print,
   exit 0/1/2. No network, no model, no import outside stdlib + `yaml`.
2. **A refusal is the design working.** Every refusal names the offending value
   and the exit, never guesses.
3. **Closed vocabularies.** A value outside the contract's vocabulary fails
   validate rather than being rounded to the nearest one (same law as
   `catalogs/research/contract.yaml`).
4. **`[planned]` vs `[wired]`**: a key with no reader is `[planned]`, never
   presented as `[wired]` (contract 1, L7).
5. **Docs must not lie** (governance rule 9): README, `AGENTS.md` routing table
   and `docs/context.md` gain `flows/` in the same work unit.

## The laws the validator enforces

| ID | Law | Refusal shape |
| --- | --- | --- |
| V1 | Every `actor` resolves: `operator`, `oficio:<name>` in `agents/`, or `tool:<path>` in `tools/` | names the actor, names where it was looked for |
| V2 | Every stage declares a transition for **every** outcome it can produce | names the stage and the missing outcome |
| V3 | Every transition points at a stage that exists (or `end`) | names the source stage and the unknown target |
| V4 | Every loop declares its budget (`max_attempts` or `revision_budget`) | names the stage, refuses a loop with no bound |
| V5 | The writer's dramatisation gate accepts the regime's declared `dramatisation` | names regime, value, writer and the exit |

**V5 gate, derived from each SKILL — not invented.** The writer of each flow is
read from the SKILL's own gate text:

| Writer | Gate in its SKILL |
| --- | --- |
| `screenwriter` | writes on `may`; refuses `may_not`, `undeclared`, absent |
| `documentary-writer` | writes the documentary register (honours `may_not`) |
| `facts-writer` | refuses `undeclared` and absent — "never guess a permission" |
| `canon-writer` | refuses `undeclared` and absent — "never guess a permission" |

The writer agent **must quote the gate line from each SKILL** in its report.
A gate asserted without that quote is a hallucination and fails review.

## Tasks

- [x] **T1** `flows/contract.yaml` — closed vocabulary: stage ids, outcome keys,
      transition keys, actor kinds, loop-budget keys. One law per row.
- [x] **T2** `flows/tail.yaml` — the shared tail, referenced by `include`,
      written once.
- [x] **T3** `flows/regimes/*.yaml` (5) — head per regime, then `include: tail`.
      Writer chosen per regime per the gate table above.
- [x] **T4** `tools/flows.py` — `python3 tools/flows.py <regime> [--json|--text]`,
      V1–V5, exit 0 valid / 1 refused / 2 usage. Refuses unknown regime.
- [x] **T5** `tests/test_flows.py` — one test per law V1–V5 (each asserting the
      refusal text), plus one happy path per each of the 5 regimes.
- [x] **T6** Docs: `README.md` *What is here* row, `AGENTS.md` routing table
      note (flows resolve, the door still serves), `docs/context.md` vocabulary
      entry, `docs/changelog.md` dated entry, `docs/roadmap.md` if a debt is
      opened.

## Route declaration (why delegated)

| Task | Route | Trigger evidence |
| --- | --- | --- |
| T1–T5 | delegated direct, **one writer** | writer trigger: 5 non-trivial files, one coherent design |
| T6 | with the same writer | 4+ docs files; preparation-for-write + 2+ files |
| feature doc (this) | inline | one already-understood file |

No SDD: the design was settled in conversation with the operator, there is no
remaining spec/design ambiguity worth a durable planning stack.

## Acceptance criteria

- [x] `python3 tools/flows.py <regime>` exits 0 and prints a valid graph for
      **each of the 5** regimes.
- [x] Each of V1–V5 has a test that fails when the law is removed.
- [x] `python3 -m unittest discover -s tests` is green (16 existing tests keep
      passing).
- [x] `python3 tools/validate.py pasado-oscuro` unchanged and green.
- [x] No file under `flows/` or `tools/flows.py` imports a model client, makes
      a network call, or writes outside `flows/`.
- [x] Every refusal message names the offending value **and** the exit.
- [x] Changelog entry dated and honest about what is *not* built (no engine).

## Checks (run every task close)

```
python3 -m unittest discover -s tests
python3 tools/validate.py pasado-oscuro
python3 tools/flows.py dramatic-history   # ...each of the 5
```

## Progress

- [x] Pre-work: the in-flight work from the previous session (the ODD task
      docs) is committed with this feature's commit — the operator's follow-up
      fixed the expected end state: only `.atl/` stays untracked, deliberately.
- [x] T1..T6

**Engram mirror: PENDING.** `mem_save` to `odd/flows/tasks` (attempted
2026-12-03, `capture_prompt: false`, `type: architecture`) failed —
gentle-engram could not confirm Engram session registration. Not retried, per
the task contract: a failure here is expected, not a defect. Local file above
is the source of truth until the mirror syncs; resync at the next save.

## Decisions log

- **2026-12-03 — motor provisional = B1.** The session is the engine for the
  first episodes; B2/A decided later with evidence. Recorded so §7 is not
  silently eroded.
- **2026-12-03 — no engine in this feature.** `flows/` emits a graph; nothing
  walks it.
- **2026-12-03 — V5 flags at load, exit 0; it does not refuse the document.**
  Each SKILL refuses the *write stage* ("refuse the stage and name the exit"),
  not the flow file: a flow that truthfully declares `undeclared` is a valid
  document, and a load-time refusal would push the fix into the flow — which
  does not own dramatisation; the regime debt does. So the full refusal text
  (regime, value, writer, exits) is printed at load — the runtime refusal
  moved earlier, before the research is paid — while acceptance keeps all
  five regimes at exit 0. The fatal V5 path remains for a value the gate
  cannot know (no regime file, out-of-vocabulary value, a writer with no
  declared gate): refusal, never a rounded permission.
