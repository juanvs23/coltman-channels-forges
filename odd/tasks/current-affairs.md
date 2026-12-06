# Current-affairs — the regime where canon is disputed

**Feature:** `current-affairs`
**Branch:** `research-layer` (continues)
**Status:** done — the six pieces landed 2026-12-03, commit `504ee2b` (`research-layer`);
48+ tests, both channels and the six flows green.
**Route:** delegated direct (writer trigger: 6+ non-trivial files)
**Parent:** `odd/tasks/research-layer.md`, `odd/tasks/research-rigor.md`

## Why a new regime

History and 40k have ONE canon. Politics has **disputed canon**: two or more
official records can be incompatible, and there is no winner. The shared core
does not change — the three-relations model, gaps, rumor law, precedence
without merger all hold. What is new is the regime, its claim classes, and
`disputed` as a first-class relation.

## The six pieces (operator-approved design)

1. **Regime `current-affairs`**, verification `correspondence` (the closed
   vocabulary token nobody used yet), ledger `claims-brief`,
   `dramatisation: may_not`. Writer: `documentary-writer`. Research role
   label: `investigator` (external evidence).
2. **Two claim classes, separated by construction:**
   - `record` — what is on record: a law's text, a vote tally, a dated
     statement on video. Support `canon` only with a primary source.
   - `assertion` — what is claimed about reality. It NEVER inherits the
     record's support. "He said X" is record; "X is true" is assertion.
3. **`disputed` relation** — two or more located sources on incompatible
   claims, preserved, no winner. A disputed fact may be narrated AS a
   dispute, never as a fact.
4. **Spectrum in rigor** — journalism sources carry their declared political
   sign; a disputed claim requires located sources on both declared poles
   before the writer may go beyond the record. One-sided coverage is a
   declared coverage gap, never silently filled.
5. **Legal bar as a guard** — no `assertion` about an identifiable living
   person without a primary `record`. A test that fails, not advice.
6. **Expiry** — every claim carries `retrieved_at`; the regime declares a
   re-verification policy. Politics decays like versions do.

## Tasks

- **C1** `catalogs/research/current-affairs.yaml` — the regime: role label
  `investigator`, verification `correspondence`, ledger `claims-brief`,
  `dramatisation: may_not`, the two claim classes, `disputed` handling,
  expiry policy, and the rigor block with spectrum-labelled journalism and
  the dispute_rule.
- **C2** `catalogs/research/contract.yaml` — add `disputed` to the relations
  vocabulary; declare the claim-class vocabulary (`record`, `assertion`);
  declare the `spectrum` field shape in rigor.
- **C3** `craft/research.md` — `disputed` as a first-class relation
  (alongside `contradicts`, `fills_gap`, `refuted_by`), and the
  record/assertion separation as shared vocabulary. The universal ladder is
  untouched.
- **C4** `agents/researcher/SKILL.md` — route `current-affairs` as a fifth
  evidence regime; emit `disputed` without choosing a winner; refuse an
  assertion about a living person without a primary record.
- **C5** `flows/regimes/current-affairs.yaml` — research `oficio:researcher`,
  write `oficio:documentary-writer`, `include: tail`. V5 gate:
  `documentary-writer` accepts `may_not`.
- **C6** `tests/test_research.py` (+ adjust flow-count assertions) — guards:
  the new regime resolves; `disputed` is declared in core and contract;
  record/assertion separation is declared; journalism sources carry a
  declared spectrum; the dispute_rule exists; the legal bar is stated; the
  new flow resolves with its gate accepted.
- **C7** Docs in the same unit: `docs/context.md` (six regimes),
  `docs/changelog.md` dated entry, `docs/roadmap.md` only if a debt opens.

## Out (explicit)

- **No rigor invented for the other four undecided regimes**
  (dramatic-history, curious-facts, technical-documentation,
  fiction-original) — their bars remain the operator's decisions.
- No acquisition adapter, no engine, §7 untouched.
- No neutrality promised: the design is honest about sources, not editorially
  neutral. The channel's editorial line is the operator's taste.
- No new writer agent: `documentary-writer` already honours `may_not`.

## Acceptance

- [x] Six regimes declared; six flows resolve exit 0.
- [x] `disputed` is a first-class relation in core and contract.
- [x] Record/assertion separation is declared and the legal bar has a guard.
- [x] Journalism sources in the regime carry a declared spectrum.
- [x] 48+ tests green; both channels validate; no other regime touched.
- [x] Changelog honest about what is NOT built: no acquisition, no engine,
      no politics channel profile (a channel is a separate decision).

## Progress

- [x] C1..C7
