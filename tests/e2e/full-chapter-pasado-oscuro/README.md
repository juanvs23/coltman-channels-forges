# E2E · full chapter, pasado-oscuro (chapter-scale-seo T3)

First full chapter script at chapter scale: **182 lines, 4,974 words**,
estimated **27.44 min** by the segmenter formula (speech words at the
profile's 198 wpm articulation + authored pauses) and 32.09 min at the
155 wpm reading rate — see `brief.md` for the SEO target, rationale, act
map and the line-by-line math. Continuity with the approved test universe
(`../full-episode-pasado-oscuro/segmented-v3.yaml`: bell without its
striker piece, 1610, fifty years, second night, dawn, winter) is locked
by `tests/test_chapter_script.py`.

**Authoring choice (stated):** the script was authored in act-sized part
files under `parts/` (one per movement, scene-grouped music/visual
intent), merged in order into `segmented.yaml` + `lines.yaml` by a
throwaway merge step that also validated the emotion ramp before writing.
**Parts and the merge script were deleted after the merge** — the merged
files are the single source of truth, so no divergent authoring copies
survive. `lines.yaml` carries the ordered texts with scene labels;
`segmented.yaml` carries full per-line intent.

**No renders this pass** (script + governance only): no narration takes,
no cues, no stills, no composition. The follow-up pass renders the chain
(voice fragments, fresh cue per scene group, one still per visual intent,
HyperFrames composition) and measures the delivered duration against this
estimate. Verdict on the *script* is the operator's, after that render.

Verification at authoring: `narration_lint --channel pasado-oscuro` 0
violations (floor passes); `guion.py ... pasado-oscuro` exit 0;
`tests/test_chapter_script.py` green.
