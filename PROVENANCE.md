# Provenance

Every catalog and craft in this project is a copy, not a link. This file
records where each came from and on what date, so a snapshot is never mistaken
for a live dependency.

## Source

| What | From | When |
| --- | --- | --- |
| `catalogs/styles/` (17) | `agentic-manages-network-channels/src/network/assets/catalogs/styles/` | 2026-11-29 |
| `catalogs/voices/` (4) | same, `…/catalogs/voices/` | 2026-11-29 |
| `catalogs/deliveries/` (4) | same, `…/catalogs/deliveries/` | 2026-11-29 |
| `catalogs/directions/` (4) | same, `…/catalogs/directions/` | 2026-11-29 |
| `catalogs/structures/` (3) | same, `…/catalogs/structures/` | 2026-11-29 |
| `catalogs/music/` (4) | same, `…/catalogs/music/` | 2026-11-29 |
| `catalogs/media/` (1) | same, `…/catalogs/media/` | 2026-11-29 |
| `catalogs/transitions/` (4) | same, `…/catalogs/transitions/` | 2026-11-29 |
| `agents/*/SKILL.md` (5) | `…/src/network/application/agents/` | 2026-11-29 |
| `schemas/profile.schema.json` | `…/src/network/domain/schemas/` | 2026-11-29 |
| `channels/pasado-oscuro/` | `…/channels/pasado-oscuro/` | 2026-11-29 |
| `docs/contracts.md` | `…/docs/contracts.md` | 2026-11-29 |

## What was deliberately NOT copied

The truth regimes and the narrative registers —five of each— lived only in the
**archived** project (`agentic-manages-network-channels-old`), which declares
in `docs/lessons-from-the-previous-system.md`:

> *"The previous code base is evidence of how this product fails, not a model
> of how it should work. Nothing from it is copied, imported or cited as
> justification."*

The live project dropped them: `narrative.register` is now a slug consumed by
code, not a catalog. This project follows the live shape.

## Why a snapshot and not a link

The source is being rewritten —`network/` became `src/network/` and the
catalogs were renamed (`delivery_levels.yml` → `deliveries/`) while this
project was being built. A link into a moving codebase is debt; a dated copy is
recoverable. To refresh, re-copy and update the date in the table above.

## What is here and is NEW

`catalogs/research/dramatic-history.yaml` is **not copied**. It did not exist in
either project. It was written for this channel on 2026-11-30, from the
operator's own specification: dramatization and the literary tools lead; the
investigation is solid rather than rigid; where the two collide the
dramatization wins the scene and loses the fact; dates and acts are rigid;
legends, rumors and grandiloquence may carry a scene, marked as unverified and
nudged quietly against the record.

`contract.yaml` beside it declares the closed vocabulary a regime name must
resolve to, so the next regime is a value in a map and not a new language.

## The research family, completed 2026-12-01

The origin system carried **five** regimes, one per research agent. This project
was born with two of them and a vocabulary that named all five agents — a
catalogue that lied about its own contents. The port closed it:

| Regime | Origin | Status |
| --- | --- | --- |
| `dramatic-history` | written for this channel, 2026-11-30 | occupies the slot the origin's `historical-documentary` filled, rewritten to the operator's taste; the original was **not** copied |
| `technical-documentation` | `agentic-manages-network-channels-old/network/application/profiles/research/`, ported 2026-12-01 | was present but undocumented — the porting ledger never mentions the research family. Origin recorded here |
| `curious-facts` | same source, ported 2026-12-01 | copied, verified field by field |
| `lore-canon` | same source, ported 2026-12-01 | copied, verified field by field |
| `fiction-original` | same source, ported 2026-12-01 | copied, verified field by field |

Each copied file carries its origin, path and date in its own header, and the
`§10`/`§11` contract references point at the origin's `docs/contracts.md`, which
did not cross: the references are traceability, not a promise that the file is
here.

The live project (`agentic-manages-network-channels`, no `-old`) has **no**
regime files: its research stage is a stub that declares the gap. This
repository therefore holds the only copy of the family on disk.
