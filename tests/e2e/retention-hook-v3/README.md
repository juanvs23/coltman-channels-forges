# E2E · `retention` run on the rewritten hook, twice, blind

> **Correction, 2026-12-08.** The operator clarified the roles: the literary **hook**
> (the point of highest tension that keeps the listener) belongs to the **writer**;
> `retention` reads the finished script and **writes and places the CTAs** (subscribe,
> join the community, "keep watching" nudges) at the exact point and in the most useful
> way to turn a viewer into a subscriber. It does not judge hooks. This run exercised
> the craft **as it is written today** (a judge that scores the hook and asks for
> additions), which is the wrong role, so read it as evidence of that craft's defects
> and of the hook's weak points as two readers felt them, not as a retention review.

## What this run proves

That the `retention` craft can be executed by an independent agent that reads it
through the door and sees only the inputs it is allowed, that it returns a review in
its declared format, and **where the craft and the rubric fail the person following
them**. It is the first real run of this craft: until now `retention` appeared in the
evidence only as a simulation (`segmenter-cap2`). It does **not** prove the hook is
good, and the two runs are by the same model family, so they are not a human audience.

## Date

2026-12-07.

## Method

The hook of `tests/e2e/hook-v3/` as one scene (`evidence/script.json`: function `hook`,
claim ids c1 to c4). Two agents, each with no prior context and blind to the other,
read `retention` through `python3 tools/load.py oficio retention` and `craft/rubric.md`,
received **only** what the craft's World table allows (the script and the channel
profile; no brief, no source notes, no regime) and were told to write the review in the
craft's Output format and to list every place the craft could not be followed as
written. The author did not judge the hook: he wrote it.

## Result

| | Run 1 | Run 2 |
| --- | --- | --- |
| Verdict | improve | improve |
| `hook` (floor 0.7) | **0.6** (below) | **0.75** (above) |
| `open_loops` | 0.6 | null |
| `cadence` | 0.5 | null |
| `payoff`, `closure` | null | null |
| Additions | 3, all on `s1` | 3, all on `s1` |

Both outputs are valid in the craft's format. **Every dimension that a one-scene hook
cannot judge was written `null` by both agents**, though the schema shows only numbers.

### Where they agree (the findings to trust)

1. **The waiting man is opened and dropped.** Sentence 4 ("espera un hombre") is the
   first real hook for both, and sentence 5 abandons him for a statistic. Both ask to
   return to him before the numbers.
2. **The closing contradiction is implicit.** Sentence 7 ("no consta una sola queja…
   antes de 1610") is the only line that makes either lean in, and both ask for it to be
   stated as a pending question, unanswered.
3. **The opening is a header.** Both read a date, a king and a name as "an institutional
   date, not a moment"; run 1 would have left around sentences 3–4.

### Where they differ

- **The `hook` score straddles the gate**: 0.6 and 0.75 against a floor of 0.7, the same
  text, two blind runs. Both noted that the scale has no anchor ("what is 0.6 versus
  0.7 is my judgment"). A floor of 0.7 gated on a score with this noise passes or fails
  the same hook by chance.
- Run 2 alone asks to say what Elisabeth has at stake: she "arrives as a bare first
  name". Run 1 alone asks for a held silence after the last sentence and scores
  `cadence` (0.5: no short sentence in the hook).

## What the hook got wrong, as the runs read it

**The channel's own prologue mandate** (`channels/pasado-oscuro/profile.yaml`:
"Abre en la escena, no en la fecha") **is broken by the hook's first sentence**, which
opens on the date. The author chose "fact first" to satisfy the new hook rule and did not
check the profile. Both can be met: scene first, the fact in the second sentence.
Retention could not ask for it: the only fix is a reorder, and its law is additive.

## What the craft got wrong, confirmed by both runs

Each point below was reported independently by both agents, and each one confirms a
finding of the review (`docs/agents-review.md`, report A) that had only been read, not
run:

1. **Five dimensions in the craft, eleven in the rubric** ("Every dimension is scored").
   Both scored the craft's five and left the other six unscored.
2. **No way to say "cannot be judged".** The Output schema shows numbers; both wrote
   `null`. The rubric already says a missing answer is "a gap the run records".
3. **`addition` against `change`.** The craft's JSON uses `addition`, the rubric says
   `change`.
4. **No place for the quoted line the rubric demands** ("a score without a quoted line
   and a scene id is invalid"): the quotes went inside `additions[].why`.
5. **Additions with no source to stand on.** Both were told to add "a detail" without
   seeing the brief; each constrained its addition to "a located fact or a declared gap",
   which the writer must verify. This is report A's M1, observed.
6. **The additive law against the profile.** Run 2: the prologue mandate's only fix "is a
   replacement or reorder, which I may not ask for".
7. **The new hook rule cannot be checked by retention.** The rubric's `hook` now asks that
   the scene carry a located fact; retention sees claim ids c1–c4 but not which
   sentence carries which, so "located" cannot be verified from its inputs. The check
   belongs to `tools/narration_lint.py`, which reads the claims line by line.
8. **No hook floor in the profile** (the craft says it comes from there; the profile has
   only `hooks_min: 3`, which one scene cannot test), no current revision number given,
   and no statement of which writer wrote the script, so whether `hook` is owed has to
   be assumed.

## Not proven, honestly

- The scores are one model's opinion, twice: no audience was shown the hook, and the
  agreement on the three findings is the only thing that raises their weight.
- `retention` was run as a subagent reading the craft, not by the pipeline's flow, and the
  loop (the writer applies the additions, a second review) has not been run.
- Two runs measure the spread of the score, not its distribution.

## Evidence

- `evidence/script.json` — the input.
- `evidence/run1.json`, `run2.json` — the two reviews.
- `evidence/run1-notes.md`, `run2-notes.md` — what each felt, line by line, and what it
  could not follow as written.
