# E2E · full chapter, Elizabeth Báthory — myth and reality (bathory-chapter)

First complete Báthory chapter script pass (no renders): **203 lines,
5,507 words**, estimated **30.55 min** by the segmenter formula (speech
words at the profile's 198 wpm articulation + authored pauses) and
35.53 min at the 155 wpm reading rate — see `brief.md` for the SEO
target decision (30 in 28–34), the full locator-upgrade table, the
emotion-arc design and the line-by-line math. `tests/test_bathory_chapter_script.py`
locks scale, ramp, intents, locked facts and lint, following the
`test_chapter_script.py` precedent for chapter evidence.

**Authoring choice (stated):** the script was authored in act-sized part
files (one per movement group, scene-grouped music/visual intent),
merged in order into `segmented.yaml` + `lines.yaml` by a throwaway
merge step that validated the emotion ramp and lint before writing.
**Parts and the merge script were deleted after the merge** — the merged
files are the single source of truth. `lines.yaml` carries the ordered
texts with scene labels; `segmented.yaml` carries full per-line intent
(scene, emotion, music, visual, claims, gap, cta) plus an English
`source_index` with the upgraded locators.

## Act map (one line each)

Hook: the 650 without its object (1–10) → the border house and its
servants (11–34) → her road: marriage 1575, war, widowhood 1604 (35–55)
→ the girls who arrived and did not return (56–83) → the 1610 order
descends (84–102) → raid of 29 Dec 1610 and the tortured confessions
36–51 (103–126) → Bytča, 2 & 7 Jan 1611: 80 charged, three executed,
one imprisoned, she absent (127–145) → Susannah repeats Szilvásy's
650; the register never appears (146–163) → the number travels; 1729
prints the blood bath a century late (164–187) → she dies untried in
1614; the names are still missing (188–202) → CTA (203).

## Locator upgrades (summary; full table in brief.md)

Secondary cap2 locators replaced or corroborated with scholarly ones:
Bartosiewicz 2018 (Univ. of Łódź journal article, DOI
10.18778/1644-857X.17.03.04) for the investigation, confession figures,
defendants' names and the Susannah/Szilvásy chain; the Bledsaw Illinois
State thesis (2024) for procedure, the 80 charge, the 29 Dec 1610 raid
and the August 1614 death; Britannica retained only where it converges;
Craft *Infamous Lady* (2009) **verified to exist** and used strictly as a
primary-source translation locator (306 depositions) — its conspiracy
thesis is treated as unsupported per Bledsaw and asserted nowhere.
World-context blocks carry their own locators (manorial jurisdiction and
serfdom: Academia Hungarica + *Slavic Review* 1975; routine punishment:
NatGeo Historia ES 2026, era-general). Blood-bath legend and the
torture-schooling motifs are excluded as DESCONOCIDO fact. Gaps declared
in-script: filed complaints, the register, victims' names, the true toll,
why she was never tried, the debt/land motives.

## What's new vs cap2

Cap2 (155 lines, 2,888 words, 17.44 min segmenter formula on today's
rules) supplied the locked spine and its atmosphere material, re-spoken
in the current register — cap2 as stored fails today's 22-word ceiling
48 times, so no line was copied verbatim. New: three woven movements
(the border household, her road and isolation, the arrived girls as
people), the December 1610 raid, named defendants (Ilona Jó, Dorottya
Szentes, János Újváry, Katarína Benická), the named witness chain
(Susannah ← Jakab Szilvásy), Bytča aftermath, the 1729 Turóczi print
climax and the disputed conspiracy theories named as disputes. All 203
lines are narration (cap2's dialogue folded into marked narration) so
`guion.py` exits 0 uncast.

## Verdict

**PENDING OPERATOR** on the script (read/listen, score the empathy
balance and the scale-up). Verification at authoring:
`narration_lint --channel pasado-oscuro` 0 violations; `guion.py …
pasado-oscuro` exit 0; ramp max Δ 0.12 ≤ 0.25 with bridged family
switches; `tests/test_bathory_chapter_script.py` green. No renders this
pass — IndexTTS/cues/stills/HyperFrames are the next pass on operator go.
