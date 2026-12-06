# Research rigor — declared evidence bars, starting with lore-canon

**Feature:** `research-rigor`
**Branch:** `research-layer` (continues)
**Status:** done — T1–T5 and R1–R5 landed 2026-12-03 (`abed9f6` onward, `research-layer`);
39+ tests, five flows and both channels green at the time, six now.
**Route:** delegated direct (writer trigger: 5+ non-trivial files)
**Parent:** `odd/tasks/research-layer.md` (the hybrid core + researcher)

## The operator's source policy for lore-canon / Warhammer 40k

| Source class | Tier | Support ceiling | Rule |
| --- | --- | --- | --- |
| **Official** — Black Library, Codex, Games Workshop | `primary` | `canon` | the official line |
| **Specialized wiki** — Wikihammer, Lexicanum | `secondary` | `tradition` | the semi-canon line |
| **Fandom / forums / communities** | `tertiary` | `ambient` | **rumor only, marked, never promoted** — theory and speculation live there |

**Named sources, not platform rules.** Wikihammer is hosted on the
fandom.com domain; a domain-based rule would demote the operator's own
secondary source. Acceptance is per named source, and the specialized wikis
are named explicitly.

**Contradiction law:** an `ambient` rumor may coexist with a `canon` claim
that contradicts it. Both are preserved with their locators in
`contradictions`; the rumor is never merged and never promoted.

## The universal precedence ladder (operator, 2026-12-03)

> **CANON MANDA > CONOCIDO, PERO SIN SOPORTE > RUMOR**

A global rule, not a lore-canon-only one. Three rungs:

1. **Canon manda** — the official line; it wins any conflict and is what the
   writer may assert.
2. **Conocido, pero sin soporte** — known, but without official support
   (the specialized-wiki rung); the writer attributes it, never asserts it.
3. **Rumor** — theory and speculation; marked as rumor, never promoted.

**Precedence without merger.** Canon wins, but canon does not erase: when two
claims conflict, both survive with their locators in `contradictions`, and the
ladder says what the writer may do with each — assert, attribute, or mark as
rumor. This lives in the SHARED core (`craft/research.md`), not only in
lore-canon: it is the rule for every regime.

Mapping to the existing axes (do not collapse them): rung 1 ≈ support `canon`,
rung 2 ≈ support `tradition`, rung 3 ≈ support `ambient`. The ladder is the
precedence rule between them; the tier of a source stays a separate axis.

## The refinement — from a ladder to a relation graph (operator, 2026-12-03)

The operator corrected the strict ladder, and the correction is accepted with
two precisions of mine that he approved. The model is **universal by default
and modifiable per regime** — it applies to history, technology and feasible
facts, not only to lore-canon.

### The three relations

The ladder only handled **conflict**. The real material has three relations:

| Relation | Meaning | Rule |
| --- | --- | --- |
| `contradicts` | canon says A, tradition says not-A | **canon manda** on the fact; both survive with locators, never merged |
| `fills_gap` | canon is silent, or tradition develops what canon only mentions | **solape**: both live, no winner — tradition layers over canon and completes it |
| `refuted_by` | a rumor is contradicted by canon or by tradition | the rumor is **refuted** — but kept on record with its locator and the refuting claim linked, never erased |

### The two precisions (approved)

1. **"Matar" = refutar, no borrar.** A refuted rumor stays in the record as
   refuted, with the refuting claim linked. Deleting it loses why it was
   discarded and lets the same rumor be caught again tomorrow.
2. **"Más potencial" is the writer's judgment, never the researcher's.** The
   researcher reports both layers with locators and gaps marked
   ("canon is silent here, tradition develops here"); the writer — inside the
   operator's taste — decides which has more narrative potential. Putting
   potential into the researcher puts taste into evidence, which is exactly
   what the design separates.

### The final model

```
CANON      goes first. Kills nobody.
TRADITION  layers (solape): fills gaps, and with more potential complements
           canon. On a factual conflict canon wins; on a gap both live.
RUMOR      residual, at a distance. May be REFUTED by canon or tradition
           (recorded as refuted, with the refutation linked). Un-refuted it
           lives as marked rumor, never promoted.
```

**Universality:** this is the shared core's default for every regime —
history, technology, feasible facts, lore. A regime's `rigor` may modify it
explicitly; the default is never silently different per regime.

## Scope

- **T1** `catalogs/research/contract.yaml` — declare the `rigor` block shape
  (optional): `source_types` (named sources with tier + support ceiling),
  `required_locator`, `support_ceiling`, `min_sources`, `retrieval_budget`,
  `contradiction_policy`. No regime is forced to declare one it has not
  decided; `lore-canon` is the first.
- **T2** `catalogs/research/lore-canon.yaml` — the operator's policy above,
  verbatim in meaning, with the named-sources-not-platforms note.
- **T3** `craft/research.md` + `agents/researcher/SKILL.md` — the rigor block
  is read and enforced: a claim cannot exceed its source's support ceiling,
  required locators are per regime, and the ambient-rumor law holds.
- **T4** `tests/test_research.py` — guards: lore-canon names its three source
  classes with their ceilings; no source rule is domain-based; the ambient
  ceiling is `ambient` and cannot be promoted.
- **T5** Docs in the same unit: `docs/context.md` (rigor vocabulary),
  `docs/changelog.md` dated entry, `docs/roadmap.md` if a debt opens.

## Out (explicit)

- **No acquisition adapter yet.** This unit declares the evidence bars the
  adapter will have to honour; it does not fetch anything.
- **No rigor invented for the other four regimes.** dramatic-history,
  curious-facts, technical-documentation, fiction-original keep whatever they
  declare; their rigor is the operator's next decisions, not my guesses.
- No engine, no model calls, §7 untouched.
- No change to writers.

## Acceptance

- [x] lore-canon declares the three source classes exactly as the operator
      said, with named sources and the ambient-rumor ceiling.
- [x] The rigor block is optional in the contract — no other regime forced.
- [x] The researcher refuses to promote an ambient claim and says why.
- [x] 39+ tests green; five flows and both channels unchanged and green.

## Progress

- [x] T1..T5 — declared rigor and canon-first precedence, commit `abed9f6`.
- [x] R1 — the shared core declares `contradicts`, `fills_gap` and `refuted_by`,
      canon-first-kills-nobody, solape, refutation-with-record, writer-only
      narrative potential and explicit per-regime modification of the shared
      default.
- [x] R2 — the contract declares the closed relation vocabulary and universal
      inheritance rule.
- [x] R3 — the researcher applies all three relations, reports layers and gaps
      with locators, preserves refuted rumors and refuses both ambient
      promotion and narrative-potential judgments; Guard updated.
- [x] R4 — four new executable guards cover the relation vocabulary and shared
      default, all three core relations, refutation-with-record and writer-only
      potential in both core and SKILL. No existing guard was weakened or
      removed.
- [x] R5 — context and changelog updated in this work unit.

The lore-canon `rigor` block remains byte-for-byte unchanged: its
`contradiction_policy` was already scoped to conflicts, so the refinement does
not change its meaning. No other regime received invented rigor.

### Refinement verification

- `python3 -m unittest discover -s tests` — 48 tests, OK.
- `python3 tools/validate.py desde-el-inmaterium` — OK, seven names resolve.
- `python3 tools/validate.py pasado-oscuro` — OK, seven names resolve.
- `python3 tools/flows.py <regime>` for all five regimes — each resolves six
  stages and 13 transitions, with V1–V5 holding.
- `python3 tools/load.py oficio researcher` — OK, the door serves the refined
  researcher.

### Mutation proof

Removing the writer-only narrative-potential sentence from
`agents/researcher/SKILL.md` made
`test_narrative_potential_belongs_to_the_writer_not_the_researcher` fail with
exit 1. The exact original bytes were restored (`restored_exact=True`), and the
unchanged focused test then passed.
