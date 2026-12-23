# Context

The purpose, the structure, the vocabulary, and the known issues. This file is
the map a new session reads first; it changes when the project does.

## Purpose

Build the system that turns one channel's taste into narrated video. Not one
video —the system. A channel is data; the narrators, the images and the
rendering are replaceable sockets behind it.

## Structure

```
channels/<id>/profile.yaml        the channel: identity, research regime,
                                  narrator, image law, SEO bounds, publication
channels/<id>/<episode>-<date>/   an episode: every video and its assets —
                                  guion, audio, images, composition,
                                  manifest — the date is the publication
                                  date; before publication the folder
                                  carries no date (operator rule 2026-12-18)
catalogs/                        the taste: styles, voices, deliveries,
                                  directions, structures, music, transitions,
                                  media, research regimes, intensity instruments
agents/                          the crafts, files behind the door, plus the
                                  shared researcher, the assembler and the
                                  writer family —four live writers:
                                  screenwriter, documentary-writer,
                                  facts-writer and canon-writer; a retired
                                  craft is archived under docs/archive/
craft/                           the research and writing law: research, montage,
                                  rubric, scenes, dramatisation, prose,
                                  prose-prompt, platform
flows/                           the declarative flow: contract vocabulary,
                                  the shared tail, six regime flows —
                                  resolved by tools/flows.py, never executed
tools/                           validate, brief, load, flows, guion, store,
                                  probe, measure, narration_lint, spoken,
                                  gate (the gate test's harness)
workers/                         the four sockets (images, voice, music, render) as
                                  ports: how each tool is called and what any
                                  replacement must answer; watched candidates
tests/                           the laws as tests (unittest, never pytest) and
                                  e2e evidence per run
docs/                            this map, the roadmap, the changelog, archive/
                                  (retired agents, verbatim) and the honest
                                  record of the narration engine
```

## Domain vocabulary

| Term | Meaning |
|---|---|
| **regime** | how much proof a sentence needs before the narrator says it. Six exist; see below |
| **posture** | whose mouth narrates, and where it stands toward the record. Five: witness of the scene, reader of the file, carrier of the rumor, borrowed mouth, chronicle |
| **ceiling** | what a regime allows to be shown at all. A style that contradicts the ceiling is refused, not rounded |
| **instrument** | a rule that keeps violent material renderable and monetizable: `blood-as-ink`, `nudity-as-silhouette`, `violence-implied`, `aftermath-not-act`, `body-as-presence`, `injury-as-consequence` |
| **the brief** | what an actor can hold: rules that travel, prompts that stay |
| **scene sheet** | the dramatised layer between brief and prose: place, hour, body, object, stake, forbidden claims |
| **visual sheet** | the eye-layer deliverable: style, character sheet, scene sheet, image prompts —produced by the screenwriter, consumed by production |
| **the door** | `tools/load.py`. One kind, one name, one file —or a refusal |
| **flow** | a regime's declared graph — stages, actors, transitions, loop budgets — resolved and validated by `tools/flows.py` (laws V1–V5). It prints the graph or refuses; it never executes a stage |
| **writer family** | four live writers, one per regime family, sharing `craft/prose.md` § *The oral register*: `screenwriter` (`dramatic-history`, `fiction-original`), `documentary-writer` (`technical-documentation`), `facts-writer` (`curious-facts`) and `canon-writer` (`lore-canon`). `current-affairs` is the only regime with no writer of its own and routes provisionally to `documentary-writer`. `facts-writer` and `canon-writer` were retired on 2026-12-04 and restored the same day, byte-exact from `docs/archive/`: the retirement was a wrong diagnosis — each writer was already the one its regime asks for — and the archived copies stay as the record of the mistake |
| **researcher** | the one research agent for the five evidence regimes. It applies `craft/research.md` and the named regime policy to supplied source notes; `regime.agent` is a role label, not another agent filename |
| **research.json** | the research artifact and, for a `claims-brief` regime, the writer's brief: closed support values, regime-shaped locators, explicit gaps and source locators; lore-canon adds tiers and unmerged contradiction relations; current-affairs adds claim classes, spectrum labels, re-verification and disputed relations |
| **rigor** | an optional per-regime evidence bar: named source classes with separate source tiers and support ceilings, required locators, a contradiction policy, and only those source-count or retrieval bounds the operator has declared. Absence is undeclared, never permission to guess or fetch |
| **support relations** | the shared default for every regime, explicitly modifiable only through its `rigor`: `contradicts` means canon wins on the fact while both claims survive unmerged; `fills_gap` is solape, with canon and tradition both live and no winner; `refuted_by` keeps a refuted rumor on record with its locator and refuting claim linked. A declared `disputed` relation preserves incompatible located claims with no winner and permits narration only as a dispute. Narrative potential belongs to the writer, never the researcher |
| **claim class** | current-affairs separates `record` (what is on record, canon only from a primary source) from `assertion` (what is claimed about reality, never inheriting record support). An assertion about an identifiable living person without a primary record is refused |
| **operator release** | the per-run override over a deterministic gate: it arrives with the operator's command on the request, never with the data, and its absence there is the default gate deciding — never a prohibition. Declared in `docs/contracts.md` §10, *The gate, and who may release it* |

## The six regimes

`dramatic-history` (pasado-oscuro) · `technical-documentation` (no channel
yet) · `lore-canon` (desde-el-inmaterium) · `curious-facts`,
`fiction-original` and `current-affairs` (no channel yet). Their port record
and origins are in `PROVENANCE.md`; `current-affairs` is the operator-approved
addition of 2026-12-03, not a ported catalog.

## Known issues

1. **No regime declares a prose narration register.** The 2026-12-07 audit
   through `tools/load.py research <name>` found `narration:` absent from all
   six regimes. Only `dramatic-history` and `technical-documentation` declare
   `content_ceiling`; `lore-canon`, `curious-facts`, `fiction-original` and
   `current-affairs` do not. The prose hygiene/register split and the rule
   refusing a style that contradicts a ceiling are still unimplemented. See
   roadmap debts `REGIME-REGISTRY` and `CEILING-PER-REGIME`.
2. **Prose checking is partial.** `tools/narration_lint.py` exists (with
   `tests/test_narration_lint.py`) and enforces sentence ceiling, breath marks,
   hook claim, repetition, chapter floor (`seo.chapter_floor_min`), and
   plan/CTA checks (`--plan`, `--ctas`). It is not the brief-vs-text invariant
   checker described by `PROSE-LINT`: the originally specified
   `tools/prose-lint.py` (names/figures matching the brief, `DESCONOCIDO`
   assertions, out-of-vocabulary content words, length out of range) is still
   unimplemented, and global-rate-vs-delivery-band checking remains open. See
   roadmap debt `PROSE-LINT`.
3. **`docs/contracts.md` is the origin project's registry.** It predates
   `craft/scenes.md` and `craft/platform.md`, and most of the 26 guards it
   names are not in this repository (contract 1's profile-shape guard landed
   2026-12-12 as `tests/test_profile_shape.py`); the crafts are authoritative.
   See roadmap debt `CONTRACT-GUARDS`.
4. **Pasado Oscuro videos were uploaded (operator-confirmed, 2026-12-23).**
   Historical/unverified chapter-structure note (not current upload status):
   chapter 1 existed as 18 lines (798 words, ~6:27); chapters 2–8 were briefs
   and beats, and the 650's birth was briefed in
   `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md`.
5. **Generated tool state stays out of the repository.** `.atl/` is a
   tool-generated skill registry and is deliberately not part of this
   repository's content; it remains ignored and out of the tree.
6. **The sockets have joins that a person still does by hand**: mood to music
   parameters, delivery to emotion (the voice's per-line timings now exist in
   voice-forge's fragments manifest but no tool here reads them yet), and a voice
   slug for `alex_deep` and `iris_warm` (role to voice is closed: `tools/guion.py`;
   the narration text reaches the voice with its digits spelled: `tools/spoken.py`). See
   roadmap debt `SOCKET-GAPS`. The profile has no `adapters:` key yet.
7. **Renderers.** HyperFrames is primary and fframes the second option
   (operator, 2026-12-07); fframes has no gate, motion or captions measured
   (`tests/e2e/fframes-hook/`). The HyperFrames CLI here is 0.9.104 against 0.10.20
   upstream.
8. **The narration is hot**: −12.5 LUFS integrated against the −14 target, so a
   music bed under it is inaudible in the numbers until both levels are decided.
9. **Blender MCP** is installed (`/mnt/1TB/IA/blender-mcp`, add-on enabled in
   Blender 5.2.4) and not registered in a harness. Its three documentation tools
   fail upstream; Blender prints an OpenColorIO error at start, so check colour on
   a first render.