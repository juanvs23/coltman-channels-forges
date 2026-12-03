# Research rigor — declared evidence bars, starting with lore-canon

**Feature:** `research-rigor`
**Branch:** `research-layer` (continues)
**Status:** authorized (operator answered the lore-canon rigor question, 2026-12-03)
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

- [x] T1..T5
