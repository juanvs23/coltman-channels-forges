# E2E · the new `retention` writes the CTAs of chapter 2, twice, blind

## What this run proves

The whole design of 2026-12-08 on a real chapter: the writer **declares** its hooks and
resolutions, `retention` **writes and places** the CTAs from them, and `tools/narration_lint.py
--ctas` **checks** them. It also shows where the craft left two independent agents guessing.
It does not prove the CTA texts convert: no audience has heard them.

## Date

2026-12-08.

## Method

The six-scene script of `tests/e2e/brief-corregido-cap2/` (2868 spoken words, 19.1 min at the
channel's 150 wpm; `evidence/script.json`). The author, acting as the writer, declared
`planning`: three hooks (`h1` prologue `high` in s1, `h2` in s3, `h3` in s5), three
resolutions (`r1` s3, `r2` s4, `r3` s6) and the peak `r3` (`evidence/planning.json`; it passes
`--plan`). Two agents with no prior context, blind to each other, read `retention` through
the door and received only the script, the planning and the channel profile.

## Result

Both runs produced the same structure: one keep-watching after s3 (r1, ~636 s), the
subscribe after s6 (the peak, ~1150 s), the end screen at the end. Both rejected r2 for the
same reason, a hook (h3) follows it, and both wrote texts in the channel's style, personalised
and without new facts (`evidence/run1.json`, `run2.json`).

The checker found **the same three violations in both**, all on the keep-watching CTA:

1. **A hook is still open.** r1 and hook h2 share scene s3: after s3, h2 has not been paid, so
   the CTA falls inside a tension. Both agents flagged exactly this doubt in their notes.
2. **It leans on the wrong hook.** A keep-watching must promise what comes, so it leans on the
   next hook (h3); both used h2.
3. **Too close to the subscribe.** 524 s apart against the 600 s the profile asks for. Both
   agents read the spacing rule as applying only between keep-watching CTAs.

So for this 19-minute chapter the right answer is **no keep-watching CTA**: the only slot the
rules leave is the one the checker refuses. `evidence/corrected.json` (the same run without
it: the subscribe and the end screen) passes clean. That is "the minimum possible" working:
the count is a ceiling, `floor(19.1 / 10) = 1`, never a quota.

## What the runs taught the craft (fixed on 2026-12-08)

The notes of both agents listed the same ambiguities; each was closed in
`agents/retention/SKILL.md` and in the checker:

- the spacing is against **any** other CTA except the end screen, the subscribe included;
- no CTA **while a hook is open**, which excludes a resolution that shares its scene with the
  next hook;
- a keep-watching leans on the **next** hook, the subscribe on the hook the **peak pays**;
- a second is estimated from the **spoken** words (a speaker mark is not one: the checker
  counted 3176 words, the agents 2868, the checker was wrong) plus the words and the two
  silences of every CTA before it;
- the count is a ceiling, and writing none is a valid answer.

## Open, for the operator

- **Settled by the operator (2026-12-08):** when the peak is the last scene, as here, the
  subscribe and the end screen landing ~15 s apart is right, and best as **one closing
  gesture, like street theatre that passes the hat at the very end and leaves the notice of
  the next show**; the montage fades between them. The craft and the checker now say so (at
  most 30 s apart).
- **The community does not exist yet**, so it is not declared and no community CTA is written;
  the operator wants it created soon (a task for them, not for the system).
- Whether a keep-watching should ever appear in a video under ~25 minutes is a number: with
  `keep_watching_every_min: 10` and a peak near the end, almost never.

## Not proven

Two runs of the same model family, on one chapter, with a plan the author declared. The texts
were not heard. The writer did not declare its own hooks in a real run: that is the next one.

## Evidence

`evidence/script.json`, `planning.json` (the inputs), `run1.json`, `run2.json` (the CTAs),
`run1-notes.md`, `run2-notes.md` (what each could not follow as written), `corrected.json`.
