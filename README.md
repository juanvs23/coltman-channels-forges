# channel-studio

**The taste is the asset. The tools are sockets.**

A channel is data. One directory, one file: `channels/<id>/profile.yaml`. This
project resolves a channel into a brief an agent can hold, and serves the
crafts on request. It never calls a model, never renders, never decides.

Licensed under Apache License 2.0. See `LICENSE`.

## The first rule

Nothing is loaded until it is asked for. The only way in is the door:

```
python3 tools/load.py <kind> <name>
```

`oficio · style · voice · delivery · direction · structure · music · transition
· media · channel · research` — one call, one file, or a refusal. There is no
second door and no glob. Read `AGENTS.md` before anything else: it is the law.

## What is here

| Directory | What it holds |
|---|---|
| `channels/` | a channel is data — its profile, and its episodes: every video and its assets live here, `<episode>/` until publication, `<episode>-<publication-date>/` after |
| `catalogs/` | **styles** (17 how the frame looks) · **voices** (4) · **deliveries**, **directions**, **structures**, **music**, **transitions** · **media** · **research** (6 regimes: how much proof a sentence needs) · **intensity** (7 instruments for rendering violence) |
| `agents/` | the thirteen crafts as files behind the door. Never installed |
| `flows/` | the declarative flow: closed contract vocabulary, the shared tail, six regime flows — resolved by `tools/flows.py`, never executed |
| `craft/` | the writing law: `law.md`, `montage.md`, `rubric.md`, `scenes.md`, `prose.md`, `prose-prompt.md`, `platform.md` |
| `tools/` | `validate.py` (every NAME resolves; the profile schema is enforced), `brief.py` (the plan an agent can hold), `load.py` (the door), `flows.py` (a regime's graph, V1–V5), `guion.py` (segmented lines become the voice socket's script), `store.py` (durable run state), `probe.py` (a candidate tool, tested before it is registered), `measure.py` (the montage numbers), `narration_lint.py` (prose, pacing and CTA checks), `spoken.py` (numbers spelled as words), `gate.sh` (the gate test's harness) |
| `docs/` | context, roadmap, changelog, and the honest record of the narration engine |
| `workers/` | the four sockets: how to call each tool and what any replacement must answer. The tools are replaceable; HyperFrames is the primary renderer, fframes the second option |

## The six regimes

Every regime is one decision repeated: how much proof a sentence needs before
the narrator says it. The family is documented in `docs/context.md`, the port
record is in `PROVENANCE.md`.

| Regime | Role label | Verification | For |
|---|---|---|---|
| `dramatic-history` | investigator | anchored-dramatization | this channel: dramatisation above the record |
| `technical-documentation` | spec-reader | versioned-precision | software, versions, flags — the fact expires |
| `lore-canon` | lore-keeper | canon-consistency | universes with a source work; the wiki is not canon |
| `curious-facts` | light-researcher | verifiability | the light, checkable datum |
| `fiction-original` | imaginador | internal-coherence | the bible is canon; what it does not say does not exist |
| `current-affairs` | investigator | correspondence | the record is disputed — canon first, solape, refuted rumor |

The role label is the regime's own vocabulary, not an agent file: the flows
declare `oficio:researcher` at the research stage of the five evidence regimes,
and `oficio:storytelling` for `fiction-original` (provisional, until
`imaginador` exists). Dramatisation decides the writer at the write stage:
`dramatic-history`, `lore-canon` and `fiction-original` declare `may`, every
other regime declares `may_not`.

Each regime declares a content ceiling — what may be shown at all — and the
style picked for a channel must not contradict it.

## Run it

```bash
python3 tools/validate.py pasado-oscuro   # every NAME resolves
python3 tools/brief.py pasado-oscuro      # the plan an agent can holds
python3 tools/load.py research lore-canon # one file, or a refusal
```

## Vendored reference tools

Cinema reference skills are vendored under `tools/cinema-skills/` (see
`tools/cinema-skills/README.md` for sources and pinned revisions). They are
included in the repo; no extra download step is required after clone.

## The honest record

This repository documents its own failures. `docs/narration-engine.md` records
what was tried to make a model write in the channel's register, which passages
were measured, the scores they got, and what the measurements showed — including
the runs that failed. `docs/changelog.md` is the dated log. Nothing in that
record was cleaned up after the fact.