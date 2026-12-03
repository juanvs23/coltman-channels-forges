# Dramatisation declaration — the operator's decision on the two gated regimes

**Feature:** `dramatisation-declaration`
**Status:** done (one commit, 2026-12-03)
**Route:** delegated direct (writer trigger: 6 non-trivial files across SKILL, regimes, tests, docs)
**Parent feature:** `odd/tasks/flows.md` (V5 moved this decision to load time; this is the decision itself)

## The decision (operator, 2026-12-03)

> **lore-canon SÍ requiere dramatización** — canon is fantasy, literary writing,
> and the dramatisation is part of the interest.
>
> **curious-facts must NOT be dramatic** — ameno and simple, no strong plot, a
> narration that binds with the listener, soft questions, a narration that does
> NOT seek mystery, tension or intrigue, but pleases the listener and says
> there is more coming.

Therefore:

| Regime | `dramatisation` | Why |
| --- | --- | --- |
| `lore-canon` | **`may`** | literary dramatisation is the point of the regime |
| `curious-facts` | **`may_not`** | verifiable, ameno, no intrigue — matches its writer's own Identity |

## Why this is not a two-line change

1. **`agents/canon-writer/SKILL.md` currently states a falsehood under `may`.**
   Its Identity says *"You refuse to be: the screenwriter — no dramatisation is
   admitted here, and the scene sheet does not exist here."* Declaring `may`
   makes "no dramatisation is admitted here" **false**, and governance rule 9
   (docs must not lie) forbids leaving it. The SKILL's dramatisation claim must
   be rewritten to the new law.
2. **A test's fixture disappears.** `tests/test_flows.py::test_v5_an_undeclared_gate_is_flagged_with_the_refusal_text`
   reads the REAL `curious-facts` regime and asserts `undeclared`. After this
   change no regime declares `undeclared`, so the V5 flag path loses every real
   witness.

## Test-change contract (stated BEFORE the edit, per rule 16)

- **The requirement that changed:** the operator declared `dramatisation`
  values for `curious-facts` (`may_not`) and `lore-canon` (`may`) on 2026-12-03.
  The regime files are the fixtures this test read.
- **What must NOT change:** the LAW the test guards — *V5 flags an undeclared
  dramatisation gate with the full refusal text (regime, value, writer, exits)
  at load.* The test must still fail if that flag logic is removed.
- **What changes:** only the *source* of the `undeclared` value — from a real
  regime file to a fixture the test controls.
- **Reported separately** from the YAML changes in the final report.

## Tasks

- [x] **D1** `catalogs/research/lore-canon.yaml` — `dramatisation: may`, and a
      `dramatisation_note` written in the idiom of `dramatic-history`'s: it must
      state the admission AND the law that governs the writer once inside
      (the source work decides what is true; dramatisation may build scene,
      atmosphere and interiority; it may NOT invent canon events, merge marked
      contradictions, retcon or complete the world).
- [x] **D2** `catalogs/research/curious-facts.yaml` — `dramatisation: may_not`,
      and a note stating what the absence means in this regime: no scene, no
      mystery, no tension, no intrigue — one ameno artefact, plainly carried.
      **Record the operator's register verbatim in the note's final sentence**
      (binds with the listener, soft questions, pleases and promises more) so
      his words are not lost while `REGIME-REGISTRY` owns the full `narration:`
      block. Do NOT invent a `narration:` field — that is the open debt's target.
- [x] **D3** `agents/canon-writer/SKILL.md` — rewrite the Identity claims that
      `may` falsifies. Keep everything that stays true: fidelity first, tiers
      stated, contradictions marked never merged, refusal to be a canon editor
      (no reconcile/retcon/complete), the scene-sheet row decision, and the
      refusal gate on `undeclared`/absent. Add the bound: dramatisation is
      admitted, and canon decides truth.
- [x] **D4** `tests/test_flows.py` — give the V5 flag test a fixture it owns, so
      the law survives the regime files changing. Plus assert the two NEW real
      states: `lore-canon` resolves with `may` and no refusal flag;
      `curious-facts` resolves with `may_not` and no refusal flag.
- [x] **D5** Docs, same unit: `docs/roadmap.md` (REGIME-REGISTRY — the operator
      decision is now MADE for both regimes; what remains open is the narration
      register per regime and, for `lore-canon`, whether the scene sheet
      `craft/dramatisation.md` now applies — **flag both, do not close the
      debt**), `docs/changelog.md` dated entry, `docs/context.md` if the
      vocabulary or known issues now read stale.

## Hard limits

- **Do not weaken or delete any test.** The V5 flag law must still be guarded.
- `flows/contract.yaml`'s gate table already maps `canon-writer: may: write` and
  `facts-writer: may_not: write` — **V5 needs no change**; verify it, do not
  edit it unless a gate quote is genuinely wrong (and then say so).
- No new schema field. `narration:` belongs to `REGIME-REGISTRY`, still open.
- No scene-sheet import into `canon-writer` in this unit — record the question
  as open, do not answer it.
- `AGENTS.md` §7 untouched. `flows/` untouched. Other three regimes untouched.

## Verification

```
python3 -m unittest discover -s tests
python3 tools/validate.py pasado-oscuro
python3 tools/flows.py lore-canon        # exit 0, NO "REFUSED" flag
python3 tools/flows.py curious-facts     # exit 0, NO "REFUSED" flag
python3 tools/flows.py dramatic-history  # unchanged
python3 tools/flows.py technical-documentation
python3 tools/flows.py fiction-original
grep -n "no dramatisation is admitted here" agents/canon-writer/SKILL.md   # must be empty
```

Baseline: 30 tests green, five flows exit 0.

## Acceptance

- [x] Both regimes declare their value; `flows.py` prints no refusal flag for either.
- [x] The V5 flag test still exists, still guards the same law, and passes.
- [x] No sentence in any SKILL is falsified by a declared regime value.
- [x] The operator's register description for `curious-facts` is preserved verbatim somewhere durable.
- [x] `REGIME-REGISTRY` is updated but NOT closed.
- [x] One commit, English, no attribution, Engram mirror attempted once via CLI.
