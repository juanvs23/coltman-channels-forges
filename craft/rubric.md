# The retention rubric — ONE owner, TWO readers

`craft/rubric.md` is the only rubric. The writer answers it before submitting;
the retention agent scores the same dimensions downstream. When the two
disagree about what a dimension means, **this file wins** —not either agent's
memory of it.

This file replaced five per-agent copies. Their claim —*"the same dimensions
the retention agent scores downstream"*— was false when it was written: the
writer scored seven dimensions, the scorer judged five, and four of the
scored ones were never optimised. A script could pass its own check and then
be judged on what it had no reason to prepare.

## The dimensions

`owner` is who is accountable for the dimension **before** submission. `gate`
is who refuses the episode on it. A dimension with no gate is still answered:
a missing answer is a gap the run records, not a free pass.

| Dimension | Question | Floor | Owner | Gate |
| --- | --- | --- | --- | --- |
| `grounding` | Does every claim trace to `source_notes`, or declare a gap? | — | writer | writer (world law) |
| `hook` | Does the first scene open a question that is **still open** when the scene ends, and does it carry at least one located fact of the brief (a claim)? | 0.7 | writer | retention |
| `arc` | Does the story move forward in time, or circle? | — | writer | retention |
| `tension` | Is there unresolved pressure at every scene boundary? | — | writer | retention |
| `payoff` | Does the ending pay what the opening promised? | 0.7 | writer | retention |
| `open_loops` | Are loops opened deliberately and deepened, never forgotten? | 0.6 | writer | retention |
| `cadence` | Does any stretch pass without a turn? | 0.6 | writer | retention |
| `economy` | Does every clause pay rent — would removing it change anything? | 0.6 | writer | retention |
| `voice` | Could it belong to any channel in the niche? | — | writer | retention |
| `cta` | Is the invitation after the payoff, in the profile's style? | — | writer | retention |
| `closure` | Does the ending resolve the promise and hand off the CTA? | 0.6 | writer | retention |

A `—` floor means the dimension has no numeric floor: it is answered yes or
no, and a no is a gap named in the run, not a score.

A dimension is gated only on a function the writer owes. A writer that owes no
`hook` (`documentary-writer`, `facts-writer`, `canon-writer`: they refuse a
manufactured question) is not gated on `hook`, `open_loops` or `tension`; it is
gated on `context`, `closure`, `cta` and the dimensions that do not need a
question.

## Verdicts

- **`pass`** requires two things: no gated dimension below its floor, **and**
  no change — addition or removal — that would raise the episode.
- **`improve`** lists at least one change with `scene`, `change` and `why`.
  A change is an `addition` or a `removal`; a removal names the clause and what
  stopped paying rent.
  An addition **adds** —a beat, a turn, a payoff, a detail, a tension. It never
  asks to remove, shorten or replace what exists.
- **`budget_exhausted`** is an `improve` with that reason code. The loop is
  bounded by the channel's `retention.max_revisions`, never by a default.
- **Rejection is not a verdict.** The topic gate rejects, and it does so
  before any work is spent.

## What invalidates a finding

- A score without a quoted line and a scene id.
- The same dimension scored twice under two names.
- A metric presented as a judgment: "hook: 0.6" with no scene is not a finding.
- An addition the writer would have to guess at: name the scene, name what to
  add, and say why it raises the episode.

## Severity

| Level | Meaning |
| --- | --- |
| `high` | the viewer leaves: broken hook, unpaid promise, invented fact |
| `medium` | the viewer stays but the video underperforms: sagging middle, repeated beat, weak turn |
| `low` | polish: a flat line, a missed silence, a redundant clause |
