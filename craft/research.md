# Research

Research turns supplied source material into a claims brief. It grounds what a
writer may say; it does not write the narration, acquire sources, or audit the
world beyond the material it received. The stage assembles the world, and the
agent never fetches its own facts (contract §0).

## The boundary

The research world has three inputs:

- `brief` — the operator's topic and requested investigation;
- `regime` — one named file from `catalogs/research/`, carrying the role label,
  claim shape, verification policy, ledger and coherence law;
- `source_notes` — supplied documents or notes with verbatim excerpts and
  locator metadata, or an explicit empty set.

A channel's voice, mood, delivery, SEO and image choices are not research
inputs. They can narrow a later rendering, never the rigor applied here.
Memory is not a source. A URL in a note is a locator, not permission to retrieve
anything, and no corroboration threshold is inferred from a source count.

## Claim discipline

A claim is one atomic statement that the supplied material can carry without
strengthening it.

- Give each claim an `id` unique within the artifact and a plain `text`.
- Copy `quote` verbatim from the supplied note. Never manufacture a quotation
  or improve its wording.
- Carry `support` from the contract's closed set: `canon`, `tradition` or
  `ambient`. Verification does not silently upgrade it.
- Preserve a declared status: a legend or rumor remains unverified and is never
  serialized as a documented event.
- Copy dates, versions, retrieval timestamps and hashes from the note. A
  missing required field is a gap, not a value for the researcher to invent.
- Keep incompatible accounts as separate claims. More notes do not erase a
  disagreement, and no source-count rule promotes a claim.

`support`, `verification` and a canon `tier` answer different questions:
respectively, what kind of statement this is, which regime policy governs it,
and which canon source carries it. None substitutes for another.

Where a regime declares `claim_class`, the closed shared vocabulary separates:

- `record` — what is on record. It may carry `support: canon` only from a
  primary source; the record establishes the statement or artifact, not the
  truth of what it says.
- `assertion` — what is claimed about reality. Its support is established
  independently and **never inherits the record's support**. "He said X" is a
  record; "X is true" is a separate assertion.

## Universal support relations

**The model is universal by default and modifiable per regime.** It applies to
history, technology, feasible facts and lore.
Every regime inherits this shared default;
a regime's `rigor` may modify it explicitly;
the default is never silently different per regime.

The strict precedence ladder handled only conflict. The material has three
relations:

| Relation | Meaning | Rule |
| --- | --- | --- |
| `contradicts` | canon says A, tradition says not-A | **canon manda** on the fact; both survive with locators, never merged |
| `fills_gap` | canon is silent, or tradition develops what canon only mentions | **solape**: both live, no winner — tradition layers over canon and completes it |
| `refuted_by` | a rumor is contradicted by canon or by tradition | the rumor is **refuted** — but kept on record with its locator and the refuting claim linked, never erased |

The three relations above are the shared default. A regime may also declare
the first-class `disputed` relation explicitly in its `rigor`; silence never
invents that modification:

| Relation | Meaning | Rule |
| --- | --- | --- |
| `disputed` | two or more located sources carry incompatible claims | preserve every claim and locator, choose **no winner**, and narrate the disputed fact **AS a dispute, never as a fact** |

`disputed` is not `contradicts`: the support ladder does not settle it, merge
it or promote either side. Any additional coverage requirement, such as
declared source-spectrum poles, must be explicit in the regime's dispute rule.

```
CANON      goes first. Kills nobody.
TRADITION  layers (solape): fills gaps, and with more potential complements
           canon. On a factual conflict canon wins; on a gap both live.
RUMOR      residual, at a distance. May be REFUTED by canon or tradition
           (recorded as refuted, with the refutation linked). Un-refuted it
           lives as marked rumor, never promoted.
```

**Refuted means refuted, not deleted.** A refuted rumor stays in the record as
refuted, with its own locator and the refuting claim linked; it is never
erased. Deleting it would lose why it was discarded and allow the same rumor to
be caught again.

**Narrative potential is the writer's judgment, never the researcher's.** The
researcher reports both layers with locators and gaps marked — "canon is silent
here, tradition develops here" — and never decides which layer has more
narrative potential. The writer makes that judgment inside the operator's
taste; putting potential into research would put taste into evidence.

Within `contradicts`, **Precedence without merger** still applies.
Every regime uses the same precedence ladder for that factual conflict:

> **CANON MANDA > CONOCIDO, PERO SIN SOPORTE > RUMOR**

1. **Canon manda** maps to `support: canon`: the official line wins the factual
   conflict, and the writer may assert it.
2. **Conocido, pero sin soporte** maps to `support: tradition`: the claim is
   known without official support, so the writer attributes it and never
   asserts it as the official line.
3. **Rumor** maps to `support: ambient`: theory and speculation stay marked as
   rumor and are never promoted.

Canon takes precedence, but it does not erase the other account: both claims
survive with their locators in `contradictions`. The ladder controls what the
writer may do with each side — assert, attribute or mark as rumor. It maps to
support without collapsing the separate source-tier axis. It does not turn a
`fills_gap` relation into a contest and does not license deleting a rumor
linked by `refuted_by`.

## Declared rigor

A regime may declare the optional `rigor` block. Its absence means that no
regime-specific rigor policy or relation-model modification has been decided;
the shared three-relations default still applies, and the researcher never
invents a regime-specific policy. When the block is present:

- Resolve each source through the named entry in `source_types`. Its `tier`
  and `support_ceiling` travel with the claim. Acceptance is per named source,
  never a hosting domain or platform rule.
- A claim cannot exceed its named source's `support_ceiling` or the regime's
  overall `support_ceiling`. More notes, a conflict winner and verification
  never raise either ceiling.
- `required_locator` makes the listed fields mandatory for that regime. Never
  substitute another regime's locator shape; the regime's other declared claim
  and retrieval fields remain required as well.
- `min_sources` and `retrieval_budget` apply only when the regime declares
  them. An omitted bound is undeclared, not zero or unlimited; no source count
  promotes a claim, and no budget authorizes the researcher to fetch.
- `contradiction_policy` preserves conflicting claims under the universal
  three-relations model. It never licenses a blended replacement claim. Any
  explicit regime modification of that model must be declared in `rigor`;
  silence inherits the shared default unchanged.

## Typed locators

The claim layout follows the regime's declared `claim_shape`; its locator prose
and its serialized fields must agree.

| Regime | Required source identity |
| --- | --- |
| `dramatic-history` | `locator {url, position, sha256}`, plus the declared date and retrieval fields |
| `technical-documentation` | `locator {url, version, sha256}`, plus the declared date and retrieval fields |
| `curious-facts` | the claim-level `url` declared by its shape, plus `retrieved_at` |
| `lore-canon` | `locator {work, edition, position, tier}`, plus `retrieved_at`; `date_in_world` is optional |
| `current-affairs` | `locator {url, position, sha256}`, plus `claim_class`, `date`, `retrieved_at` and `status`; journalism locators also carry `spectrum` |
| `fiction-original` | `locator {bible_entry}`, plus `retrieved_at`; this is the declared shape for the deferred world-bible lifecycle, not an imaginador implementation |

For the URL-and-hash shapes, `position` identifies the passage where the
regime declares it, and `sha256` identifies the fetched text supplied by the
stage. The researcher checks that these values are present; it does not fetch a
document to produce them. `curious-facts` deliberately keeps its declared
claim-level `url` rather than acquiring a different locator wrapper.

## The lore-canon extension

Every lore-canon claim carries `primary`, `secondary` or `tertiary` in
`locator.tier`. The tier travels with that claim and is never upgraded by
another source. The supplied material must support the tier assignment; an
unstated tier is a gap.

A contradiction is a relation between claims, never a new blended claim:

```json
{
  "claims": ["c1", "c2"],
  "relation": "contradicts",
  "note": "The supplied accounts disagree about the event; neither account is withdrawn."
}
```

Both sides remain in `claims`, each with its own work, edition, position and
tier. The relation names the disagreement without reconciling chronology,
merging wording or retconning either side. On this factual `contradicts`
relation, canon takes precedence: the writer may assert the canon side,
attribute the tradition side and mark the ambient side as rumor. That
precedence withdraws neither claim; both locators remain in `contradictions`.
This is the input `canon-writer` needs to mark the contradiction rather than
smooth it away. A `fills_gap` relation instead preserves two live layers, and
a `refuted_by` relation preserves the refuted rumor and its refutation.

## The current-affairs extension

Every current-affairs claim carries `claim_class` and `retrieved_at`. A
`record` may be canon only with a primary source. An `assertion` never inherits
that record's support: the researcher grounds its truth separately or marks the
gap. The researcher refuses an assertion about an identifiable living person
without a primary record; the primary record is necessary, not sufficient
proof of the assertion.

A current-affairs dispute is a relation between intact claims, never a blended
replacement or a settled fact:

```json
{
  "claims": ["c1", "c2"],
  "relation": "disputed",
  "note": "The located sources carry incompatible claims; both sides survive and no winner is chosen."
}
```

Every journalism locator declares `spectrum: left` or `spectrum: right`. Before
the writer may go beyond the record on a disputed assertion, located journalism
sources must cover both declared poles. One-sided coverage is a declared
coverage gap, never silently filled. Even with both poles, the disputed fact
may be narrated only AS a dispute, never as a fact.

The regime's re-verification policy requires every claim to be checked against
supplied current source notes before each new writing run and whenever its
source changes. A claim not re-verified for the current run is omitted as stale
and declared as a gap; `retrieved_at` is copied, never manufactured.

## Gaps and refusal

A gap is a legal, non-blocking outcome. Omit an unsupported candidate or record
a gap that names the missing evidence or locator field. An explicit empty
`source_notes` set produces an empty `claims` list and a gap naming the
uninvestigated brief; it does not license invention.

Fail the research stage only when the interface itself cannot be honored: the
regime or its policy is missing or invalid, `source_notes` was not supplied even
as an explicit empty set, or the requested regime is not routed to this agent.
A refusal names the stage, the offending or absent input, and the exit required
from the operator or supplying stage. A refusal is never disguised as a claim
or a gap.

## `research.json` and the claims brief

For every regime whose ledger is `claims-brief`, `research.json` is the brief
passed to the writer. There is one serialization, not a second summary that can
drift from it:

```json
{
  "agent": "researcher",
  "stage": "research",
  "regime": "lore-canon",
  "role": "lore-keeper",
  "verification": "canon-consistency",
  "ledger": "claims-brief",
  "claims": [
    {
      "id": "c1",
      "text": "An atomic claim carried by the supplied work.",
      "quote": "The exact supplied excerpt.",
      "support": "canon",
      "locator": {
        "work": "The supplied work",
        "edition": "The supplied edition",
        "position": "chapter/episode/page",
        "tier": "primary"
      },
      "date_in_world": null,
      "retrieved_at": "The supplied retrieval timestamp"
    }
  ],
  "contradictions": [],
  "gaps": [],
  "source_notes": ["the full locator of each supplied note"]
}
```

`agent` is the actual agent name; `role` copies the regime's declared role label
and is never an agent filename. `verification` is the closed-vocabulary token,
not its explanatory prose. `claims` uses the active regime's full declared
shape, so other regimes replace the example locator with their own typed
locator and declared fields. `contradictions` carries relation objects when
the active regime needs them, including a declared `disputed` relation, and
remains an empty list otherwise. `gaps` and
`source_notes` are always explicit lists; an empty source list means the stage
supplied no material, not that the researcher may remember some.

The claims brief contains no scenes, narration, visual sheets or channel
packaging. `fiction-original` keeps its `world-bible` ledger and provisional
storytelling route until the deferred imaginador decision; this core does not
serialize a world bible or author new world entries.
