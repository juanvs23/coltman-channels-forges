# Review of the thirteen agents (2026-12-07)

## What this is

A full read of every agent craft and the shared crafts they cite, done after the
operator's complaint that the narrated hook was "pure prose, null content", rushed and
flat. Five independent reviewers each read a group read-only and wrote a report with
a quote and a `file:line` for every finding (`docs/review-2026-12-07/`):

| Report | Agents | Findings |
| --- | --- | --- |
| A | `researcher`, `storytelling`, `retention` | 2 blockers, 7 major, 9 minor |
| B | `screenwriter` and its crafts (the hook) | 13 entries, 7 ranked causes |
| C | `canon-writer`, `documentary-writer`, `facts-writer` | 1 blocker, 8 major, 7 minor |
| D | `segmenter`, `production`, `assembler` | 2 blockers, 12 major, 9 minor |
| E | `seo`, `upload`, `analyst` | 2 blockers, 6 major, 6 minor |

About eighty-five entries. **A reviewer's report is a claim, not a fact**: the author
checked the load-bearing ones against the files and the data, and two of them pointed
at the author's own mistakes (below). Anything not checked is marked in the reports.

## What the author verified, and what turned out to be the author's own error

Confirmed against the text or the data: the rules that leave atmosphere as the only
legal hook material (`craft/dramatisation.md:21` "dramatisation wins the scene and
loses the fact", `:43` "a figure with no body holding it stays out", `craft/scenes.md`
rule 8 against its own line 119, the brief's "El material permitido es atmósfera, no
afirmación"); writers that owe no `hook` while the rubric gates it on every writer; no
stage produces the thumbnail `upload` blocks on; no publish gate exists in `flows/`;
the analyst is in no flow; production and the segmenter share no scene key (`s1` against
function names, with `reveal` twice); 51 of 166 sentences over 22 words and 11 long
lines with no mark in the chapter-2 segmentation.

**The author's errors:** the segmenter's reported "1.86 min short of the target"
ignored the 140 s of silence it writes: at 150 wpm the chapter is 22.5 min, over the
22, and at the measured 194 wpm it is 17.9; the author's "tempo about 0.77" for 190 wpm
is 0.79; a leftover "retention's CTA" remained in the assembler.

## Why the hook came out empty (report B, ranked, and confirmed)

1. A chain of permissions made atmosphere the only legal material: "dramatisation wins
   the scene and loses the fact", "a figure with no body holding it stays out", "el
   material permitido es atmósfera".
2. The hook's own rules ban the forms its facts come in: a retrospective summary
   (author time), an absence (rule 8), a thesis candidate ("no thesis").
3. No rule obliged the hook to carry a fact and no check could see its absence: the
   rubric's `hook` asked only whether a question stayed open.
4. Intrigue was defined as an atmospheric oddity (the man with the hat), so the writer
   planned around a prop.
5. The prose craft rewards carriers over facts ("never the fact alone, bare").
6. A reading rate 29% too slow made atmosphere cheap filler against a duration target.
7. The same defect was recorded on 2026-12-02 (`screenwriter-cap2/README`) and never
   became a rule.

## Fixed today

- The hook rules: `dramatisation.md` no longer loses the fact and says a figure may be
  held by the bodies it counts; `scenes.md` makes the hook always carry a fact, never a
  quiet scene, and reconciles rule 8 with a documented absence ("no consta"); the rubric's
  `hook` asks for a claim and is gated only on functions the writer owes; the
  `screenwriter` guard and the brief say the hook opens with a fact. The chapter-2 hook
  was rewritten (`tests/e2e/hook-v3/`).
- The breathing rules became code: `tools/narration_lint.py` (ceiling, breath, hook
  claim), which finds exactly the hand counts above, and `tools/guion.py --tempo`
  closes the broken `tempo` chain.
- Earlier today: punctuation told as breath, upload's inputs, production's tempo, the
  assembler's pass-through. (The CTA's "single owner" fix, the writer, was **reverted on
  2026-12-08**: the operator's design is that `retention` writes and places the CTA.)
- Guards: 97 tests; `TheHandoffCase` fails on the old text of each fix.

## Open, by weight

**The pipeline joins**
- Production reads `script` from the write stage, the segmenter emits other keys: no join
  key between scenes (D F2). `guion.py` does not read production's manifest: `tempo` and
  `instruct` are carried by hand (D F1, F6).
- The reading rate has five values (150, 190, 192–196, 137, 194) and nobody measures
  after the instruction; the writers leave `Z wpm` free (C M7, D F17). It belongs in the
  channel's `narrator` block, with a schema key.
- The segmenter's duration excludes its own silences (fixed in its text; its e2e record
  still says "1.86 min short").

**Publication**
- Nothing produces the thumbnail image `upload` blocks on (E1); no publish gate exists
  though `upload` says "unless a human gate explicitly changed it" (E2); the archived path
  is unreachable (E5); the analyst is in no flow and its feedback loop contradicts
  `craft/law.md` ("never automatic") (E6, E7). Platform facts in `youtube.yaml` are
  `provisional`, unvalidated (E11).

**The retention loop**
- It scores 5 of the rubric's 11 dimensions and gates 9 (A B1); its "additions only" law
  contradicts the rubric's removals and the `economy` gate (A B2); it never sees the
  source notes or the regime yet is told to add "a detail", which forces invention and,
  in a `may_not` regime, dramatic devices (A M1).
- The three non-hook writers could never satisfy the hook gate (C B1): the rubric now
  scopes it, but their run has not been tried.

**Ownership: decisions claimed by two agents or by none** (report D)

| Decision | Claimed by | Status |
| --- | --- | --- |
| Pause between lines | segmenter, production, assembler, the voice tool | four claimants |
| Voice tempo | production, assembler, `guion.py`, the voice tool | chain fixed to `guion.py --tempo`; the manifest is not read |
| Reading rate | segmenter, production, the voice tool measurement | three numbers, no owner |
| Loudness target | nobody | narration measured −12.5 LUFS |
| Music level and ducking | production (names, no dB), the renderer | −18 dB measured inaudible; ducking numbers have no units |
| Captions | `craft/montage.md` requires them, the last render removed them | nobody |
| Shots per scene | `craft/montage.md` M1 | nobody can satisfy it |
| Music generation | production names it | no stage in the assembler |

**Research and the claims**
- Five regime claim shapes omit the `support` the researcher must emit (A M3); nobody
  owns turning `research.json` into the writer's state-marked brief (A M4); `storytelling`
  is a second research and write owner whose output contradicts the envelope (A M5); five
  guard tests cited in `docs/contracts.md` do not exist and are not marked planned
  (A M7; debt `CONTRACT-GUARDS`).

**Rules that cannot be checked** (B, C, D): "every clause pays rent", "decorative
intrigue", "about 12 words", the ten speculation conditions, "never round" against a
spoken text, an English-only connector list applied to Spanish narration.

## How to read the reports

Each entry in `docs/review-2026-12-07/` has a severity, a `file:line`, the quote, what it
contradicts and a one-line fix. They are the reviewers' words; line numbers are as the
door printed them on 2026-12-07 and will drift.

## Addendum 2026-12-09: second review, five read-only reviewers

Same method (a report is a claim). **Fixed today** (verified against the text): the reading
rate (one meaning, `articulation_wpm`, the writers' `Z`, the segmenter's double count), `tempo`
removed from production, the assembler, the schema and the guide, and the pause owner decided
(the segmenter). **Reported and not yet verified or decided**, by weight:

- The regime catalog for dramatic history still says the dramatisation "loses the fact" and the
  craft hierarchy puts the regime above the crafts (screenwriter).
- `narration_lint.py --ctas` cannot pass for a writer that declares no hooks (the three non-hook
  writers): it demands a declared resolution and a peak.
- The screenwriter's output template fails its own `--plan` check (the peak is the first hook's
  resolution).
- `upload` blocks on a thumbnail nobody produces and names a human gate that does not exist; its
  archived path and duration range contradict the profile; the analyst is in no flow.
- Pre-12-08 residue: storytelling and the three writers still say the retention agent scores the
  rubric (`craft/rubric.md` says no downstream scorer exists); the documentary writer gives the CTA
  place to the writer in one line and to retention in another.
- The join key between scenes (`s1` / function names / `after_scene`), `instruct` and loudness,
  bed, captions and shots with no owner (segmenter, production, assembler).
- The subscribe rule can be unsatisfiable (peak followed by a hook); a fixed 30 s closing limit
  in `narration_lint.py` is not a profile parameter.
- Digits as written in `documentary-writer` (`3.11.4`) against `tools/spoken.py`, which refuses
  ambiguous numbers.
