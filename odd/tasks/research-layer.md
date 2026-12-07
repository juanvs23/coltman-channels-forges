# Research layer — the hybrid core + regime-policy researcher

**Feature:** `research-layer`
**Branch:** `research-layer` (from `flows`)
**Status:** completed (closing commit `0a87f6c05329a996b1268bbc4eae85e58ae3892a`)
**Route:** delegated direct (writer trigger: 6+ non-trivial files, one coherent design)
**Delivery:** `ask-on-risk` (default); chain strategy deferred to the first push.

## Decision (operator, 2026-12-03)

**Hybrid structure:** one shared research core + one `researcher` agent
parameterized by regime policy + `imaginador` deferred until the world-bible
lifecycle is decided. NOT five independent copies of one prompt.

The declared `agent:` values in `catalogs/research/*.yaml`
(`investigator`, `light-researcher`, `lore-keeper`, `spec-reader`,
`imaginador`) become **role labels**: they name the research role a regime
requires, and they are the regime's own vocabulary — they are NOT the name of
an agent file. The actual research agent is `oficio:researcher`.

## Why (evidence, not taste)

- The five regimes perform **three epistemic operations**, not five:
  external evidence (3 regimes), canon consistency (lore-canon), internal
  coherence (fiction-original).
- ~80% is shared machinery: claim+typed-locator discipline, legal gaps,
  refusal-with-exits idiom, `research.json` envelope, claims-brief
  serialization. Five independent agents would duplicate it and drift.
- Regime-specific = the verification policy + the locator type.
- Channel-specific (voice, mood, delivery, SEO, image) never leaks into a
  researcher. §11: a channel names a profile; it never writes its own rigor.

## Contract drift to repair FIRST (verified by the parent)

```
curious-facts    verification: "verificabilidad — …"        not in closed vocab
fiction-original verification: "coherencia interna — …"     not in closed vocab
lore-canon       verification: "consistencia con el canon…" not in closed vocab
4 of 5 regimes:  contract: §10 … the copied registry says research is §11
technical-documentation: shape omits the SHA-256 its locator prose requires
fiction-original: shape says URL, locator prose says bible-entry ID
```

The closed vocabulary is authoritative: `correspondence, verifiability,
canon-consistency, versioned-precision, internal-coherence,
anchored-dramatization`. Align the regime scalars to the token and move the
explanatory prose into the file's own prose fields — do NOT widen the
vocabulary to accommodate the drift.

## Scope

In:

- T1 `catalogs/research/*.yaml` — repair the drift above, keeping every
  regime's meaning. Headers already say `contract:` is traceability, not a
  present-file promise.
- T2 `craft/research.md` — the shared core: claim discipline, typed locators
  per regime, legal gaps, refusal-with-exits idiom, `research.json` envelope,
  and the lore-canon extension (canon tiers + contradiction relations,
  preserved never merged).
- T3 `agents/researcher/SKILL.md` — one research agent: consumes SUPPLIED
  source notes/documents (it never fetches its own facts — contract §0),
  applies the regime's policy, emits `research.json`. Not a writer, not a
  fact-checker of the world; it grounds claims, and gaps are legal.
- T4 `flows/regimes/*.yaml` — research actor → `oficio:researcher` for the
  four evidence regimes (dramatic-history, technical-documentation,
  curious-facts, lore-canon). `fiction-original` stays `oficio:storytelling`
  with a comment marking it provisional until `imaginador` exists.
- T5 `tests/test_research.py` — guards: the door serves `oficio researcher`;
  every regime's `verification` scalar starts with a token from the closed
  vocabulary (the drift test that would have caught this); every regime's
  `agent` stays a declared role label; flows still resolve.
- T6 Docs in the same unit: `docs/context.md` vocabulary (researcher,
  research.json), `docs/roadmap.md` (research layer + imaginador deferred),
  `docs/changelog.md` dated entry.

Out (explicit):

- **No source-acquisition adapter.** Contract §0: the agent never fetches
  its own facts. Who fetches, from where, with what budget = a separate
  decision; `researcher` consumes what a stage supplies.
- **No `imaginador`.** No world-bible authoring until its lifecycle is
  decided.
- **No engine.** §7 untouched: nothing here calls a model.
- **No change to any writer's SKILL.md** — the writers' input expectations
  are the acceptance criteria, not things to rewrite.
- No corroboration threshold invented: no regime declares one; do not add.

## Acceptance

- [x] `python3 tools/load.py oficio researcher` serves the agent.
- [x] All five flows resolve (`tools/flows.py <regime>` → exit 0); the four
      evidence regimes now point at `oficio:researcher`.
- [x] Every regime's `verification` starts with a closed-vocabulary token,
      and the test fails if one drifts again.
- [x] `craft/research.md` names the artifact envelope and the lore-canon
      tiers + contradiction relation that `canon-writer` expects.
- [x] 32+ tests green; both channels still validate.
- [x] Changelog honest about what is NOT built: no acquisition adapter, no
      imaginador, no engine.

## Checks

```
python3 -m unittest discover -s tests
python3 tools/validate.py desde-el-inmaterium
python3 tools/validate.py pasado-oscuro
python3 tools/flows.py lore-canon   # …each of the 5
python3 tools/load.py oficio researcher
```

## Verification

- `python3 -m unittest discover -s tests` — 39 tests, OK.
- `python3 tools/validate.py desde-el-inmaterium` — OK, seven names resolve.
- `python3 tools/validate.py pasado-oscuro` — OK, seven names resolve.
- `python3 tools/flows.py <regime>` for all five regimes — exit 0, V1–V5 hold;
  the four evidence regimes print `research oficio:researcher`, while
  fiction-original prints `research oficio:storytelling`.
- `python3 tools/load.py oficio researcher` — exit 0, the agent is served.
- Mutation proof: restoring the former `curious-facts` value
  `verificabilidad — el oyente puede comprobarlo` makes
  `test_every_verification_starts_with_a_closed_token` fail (exit 1, one
  failure). Restoring `verifiability` byte-for-byte makes all seven research
  tests pass again (exit 0).

## Progress

- [x] T1 — repair all declared registry drift against the closed vocabulary.
- [x] T2 — add the shared research core and canon-ready claims brief.
- [x] T3 — add the supplied-world, regime-policy researcher.
- [x] T4 — route the four evidence flows and mark fiction-original provisional.
- [x] T5 — add the door, vocabulary, role, shape and flow guards.
- [x] T6 — update context, roadmap, changelog and this feature record.

## Decisions log

- **2026-12-03 — hybrid chosen by the operator** over five thin entrypoints
  and over one researcher for all five.
- **2026-12-03 — declared agents become role labels**, preserving the closed
  vocabulary without inventing five agent files.
