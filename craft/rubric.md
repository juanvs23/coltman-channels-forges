# The writer's rubric — ONE owner, ONE reader

`craft/rubric.md` is the only rubric, and the **writer** is its only reader: the writer
answers it before submitting, about its own script, hooks included. There is no
downstream scorer: `retention` does not read it, judge the script or ask for additions
(operator's design, 2026-12-08; `retention` writes and places the CTAs). What can be
counted is counted by code (`tools/narration_lint.py`); what cannot is the writer's own
judgment, and this file says what the judgment is about.

It replaced five per-agent copies, and an earlier version in which a second agent scored
the same dimensions downstream: that agent saw five of eleven and never the source notes.

## The dimensions

`owner` is who is accountable for the dimension **before** submission. `gate`
is who refuses the episode on it: here, the writer itself. A dimension with no gate is still answered:
a missing answer is a gap the run records, not a free pass.

| Dimension | Question | Floor | Owner | Gate |
| --- | --- | --- | --- | --- |
| `grounding` | Does every claim trace to `source_notes`, or declare a gap? | — | writer | writer (world law) |
| `hook` | Does the first scene open a question that is **still open** when the scene ends, and does it carry at least one located fact of the brief (a claim)? | 0.7 | writer | writer (self-check) |
| `arc` | Does the story move forward in time, or circle? | — | writer | writer (self-check) |
| `tension` | Is there unresolved pressure at every scene boundary? | — | writer | writer (self-check) |
| `payoff` | Does the ending pay what the opening promised? | 0.7 | writer | writer (self-check) |
| `open_loops` | Are loops opened deliberately and deepened, never forgotten? | 0.6 | writer | writer (self-check) |
| `cadence` | Does any stretch pass without a turn? | 0.6 | writer | writer (self-check) |
| `economy` | Does every clause pay rent — would removing it change anything? | 0.6 | writer | writer (self-check) |
| `voice` | Could it belong to any channel in the niche? | — | writer | writer (self-check) |
| `closure` | Does the ending resolve the promise? | 0.6 | writer | writer (self-check) |

A `—` floor means the dimension has no numeric floor: it is answered yes or
no, and a no is a gap named in the run, not a score.

A dimension is gated only on a function the writer owes. A writer that owes no
`hook` (`documentary-writer`, `facts-writer`, `canon-writer`: they refuse a
manufactured question) is not gated on `hook`, `open_loops` or `tension`; it is
gated on `context`, `closure` and the dimensions that do not need a
question. The CTA is not a dimension: it is `retention`'s and counted by code.

## The writer's answer

- The writer **submits** when no gated dimension is below its floor and no change —an
  addition or a removal— would, in its own judgment, raise the episode.
- Otherwise it reworks the script **before** submitting: there is no `improve` verdict, no
  downstream loop and no revision budget. An addition **adds** (a beat, a turn, a payoff, a
  detail, a tension); a removal names the clause and what stopped paying rent.
- **Rejection is not an answer.** The topic gate rejects, and it does so before any work is
  spent.

## What invalidates a self-check finding

- A score without a quoted line and a scene id.
- The same dimension scored twice under two names.
- A metric presented as a judgment: "hook: 0.6" with no scene is not a finding.
- A change the writer cannot act on: name the scene, name what to add or remove, and
  say why it raises the episode.

## Severity

| Level | Meaning |
| --- | --- |
| `high` | the viewer leaves: broken hook, unpaid promise, invented fact |
| `medium` | the viewer stays but the video underperforms: sagging middle, repeated beat, weak turn |
| `low` | polish: a flat line, a missed silence, a redundant clause |
