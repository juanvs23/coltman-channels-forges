# E2E · content-first prose specimen for `pasado-oscuro` (T7)

## What this specimen is

A short Spanish narration text for channel `pasado-oscuro`
(regime `dramatic-history`, writer `screenwriter`), written to be **seen**
by the operator only. No voice synthesis, no rendering and no model call
were made (project `AGENTS.md` §7). The skill was loaded legally and the
channel was resolved through code:

```
python3 tools/load.py oficio screenwriter   # exit 0; worked from this output only
python3 tools/brief.py pasado-oscuro        # exit 0; "_unresolved_names": []
python3 tools/validate.py pasado-oscuro     # exit 0
python3 tools/load.py channel pasado-oscuro # exit 0 (profile only, via the door)
```

This folder does **not** read `agents/screenwriter/SKILL.md` directly and
does not read `catalogs/**` bodies, per `AGENTS.md` §0. The prose rules
applied are the oral-register section of `craft/prose.md` (the screenwriter
craft points there), read by path as in the cap2 precedent.

## The suspicion this tests

That narrations of this channel carry excess prose and little content,
padding toward word/duration numbers and losing substance.

Verdict (see evidence below): **nuanced — confirmed for the cap2 specimen,
but the numeric target does not live in the channel profile or the lint;
it lives in inherited writer/segmented metadata and rate arithmetic.**

## Topic chosen, and why

The **same subject as cap2**, because it is identifiable from its README
and prose alone (`tests/e2e/screenwriter-cap2/README.md:38-39` and the
narration file): the 1610 investigation opened by György Thurzó over
Elisabeth's properties, the confessions of four servants, their trial at
Bytča in January 1611, and the second-hand 650-victim register claim.
Same subject, same factual spine, stricter rule — an apples-to-apples
compression test.

Every factual sentence in the new specimen is restricted to facts attested
in that cap2 prose. No new facts, dates, names or quotations were
introduced, no dialogue was invented, no interiority is stated as record,
and no speculation is used. Uncertain items are stated as record absences
("no consta...") exactly where cap2 states them as such, or omitted.
Dramatisation stays inside the loaded gate: only motive-free, documented
sequence and consequence are narrated; scene atmosphere present in cap2
(invented cold, ink, benches and gestures) is deliberately excluded.

## Audit 1 — numeric pressures: where a target exists, and where it does not

Quoted verbatim (file:line):

- `tests/e2e/screenwriter-cap2/README.md:38-39` — "Narration: **3,021
  words**, inside the 2,900–4,100 range. Declared `20 min — 3021 palabras
  de narración a 150 ppm`." A word range and a duration were checked against.
- `tests/e2e/screenwriter-cap2/README.md:77-80` — "Duration is at the
  floor and depends on the assumed rate. 3,021 words is 18.5 min at the 163
  wpm this project measured... and 20.0 min at the 150 wpm the contract
  declares."
- `tests/e2e/segmenter-cap2/evidence/segmented-cap2.yaml:2` —
  `duration_target_min: 22`, and `:1503` —
  `shortfall: "1.86 min short of the declared target"`. The segmenter
  metadata itself carries a duration target and scores against it.
- `docs/narration-engine.md:92-94` — "two melody sentences of 30–40 words
  (each carrying two or three facts)... ~110 words per paragraph." A
  per-paragraph word architecture a writer could fill.
- `docs/narration-engine.md:173` — among verification invariables:
  "length in range". Length compliance is treated as a pass/fail property.
- `docs/locutor-norms.md:58` — 150 wpm is used only "as a sanity check on
  `narrator.reading_rate_wpm: 150`". At that rate, 20 minutes is 3,000
  words by arithmetic — the conversion that turns a minute target into a
  word target.

Loaded craft, by contrast (`python3 tools/load.py oficio screenwriter`):

- `## Identity` declares "a spoken narration of twenty to twenty-seven
  minutes" — a duration band in the writer contract itself.
- `## Output` then declares the opposite discipline: "**No word count,
  sentence count or paragraph quota is a target, and no script is built
  to fill a length**", with duration back-filled after the prose.
- The channel profile loaded via the door declares, in its structure
  contract comment, that duration is an outcome measured after
  production and that declaring minutes would cap every story at a
  number nobody can know before the material exists. The profile also
  declares `reading_rate_wpm: 150` (global pace, silences included,
  marked `[planned]`), which is what makes minute↔word conversion easy
  downstream regardless of the no-target rule.

What `tools/narration_lint.py` actually enforces
(`tools/narration_lint.py:11-16`, `:65-82`): a sentence ceiling of 22
words, a breath rule (a line over 12 words needs an internal `,;:…`),
and the hook-carries-a-claim check. It counts **no** total words and
**no** duration. Lint of the cap2 segmented file today:

```
$ python3 tools/narration_lint.py tests/e2e/segmenter-cap2/evidence/segmented-cap2.yaml
62 violation(s): ceiling 51, breath 11, hook 0, plan 0, ctas 0   # exit 1
```

So: a padding target exists in the writer contract's identity band, in
cap2's accepted range, in the segmented metadata (`duration_target_min`,
`shortfall`), and implicitly whenever 150 wpm converts minutes to words.
It does **not** exist in the channel profile's stated philosophy or in
the lint. That layering conflict — not any single profile field — is
where padding pressure enters.

## Audit 2 — same-method density metrics (cap2 vs this specimen)

Method (one script, identical on both files; heading lines starting
`###` stripped — cap2 has them, the specimen has none):

- **words**: whitespace tokens.
- **sentences**: split after `. ! ? …`.
- **numbers-or-dates**: digit groups (`1610`, `80`, `650`) plus tokens in
  a fixed Spanish cardinal/ordinal list (`dos`, `tres`, `cuatro`, …,
  `ochenta`, `trescientas`, `seiscientas`, `mil`, `segunda`, …; accents
  folded for matching; the articles `un/una` excluded).
- **proper nouns**: punctuation-stripped capitalized tokens whose type
  also occurs capitalized away from a sentence start; all occurrences of
  those types counted.

| metric | cap2 specimen | this specimen |
| --- | --- | --- |
| words | 3,021 | 626 |
| sentences | 167 | 42 |
| avg words / sentence | 18.09 | 14.90 |
| numbers-or-dates | 87 (2.88 / 100 words) | 27 (4.31 / 100 words) |
| proper nouns | 21 (0.70 / 100 words) | 12 (1.92 / 100 words) |

Outcome, not goal: the same factual spine fits in 626 words at roughly
1.5× the number/date density and 2.7× the proper-noun density of cap2,
with no sentence over the 22-word ceiling. The narration file itself
states no word or duration goal, and the segmented file below carries
neither `duration_target_min` nor `achieved_words` (both present in
cap2's segmented header) — counts are reported here, after the fact.

Qualitative check — short cap2 sentences that restate or set atmosphere
without adding a fact (quoted exactly; scene labels are cap2's):

- "La sala era de piedra y guardaba el frío de la noche." (s1 hook)
- "El papel se quedó con el eco, y en el eco no hay nadie a quien se le
  pueda preguntar." (s1 hook)
- "La cifra viajaba sola, y los pueblos la guardaban de memoria." (s6 turn)

The provenance contrast (80 in the file vs 650 in circulation) is
restated, in variant wording, across cap2 scenes s4, s5, s6 and s7. That
repetition, plus a 3,021-word total sitting at the floor of its accepted
range with a self-declared 1.86-minute shortfall in its segmented
metadata, is the specimen-level evidence for the suspicion.

## Tools run on this specimen (dry socket resolution only)

The prose was hand-segmented into `segmented-pasado-oscuro.yaml`
(following the `segmented-cap2.yaml` line shape: `scene`, `text`,
`voice`, `speaker`, `pause_after_ms`, `claims`, `gap`, `cta`), preserving
every sentence verbatim — verified by rejoining the segmented texts and
diffing against the prose. Scene assignment is by paragraph (hook,
context, escalation, reveal, turn, closure); no CTA lines, because the
operator asked only to see the text and CTA placement belongs to the
retention stage.

```
$ python3 tools/narration_lint.py tests/e2e/prosa-pasado-oscuro/segmented-pasado-oscuro.yaml
0 violation(s): ceiling 0, breath 0, hook 0, plan 0, ctas 0   # exit 0

$ python3 tools/guion.py tests/e2e/prosa-pasado-oscuro/segmented-pasado-oscuro.yaml pasado-oscuro
# exit 0; 42 lines resolved to one voice: storyteller-grave
# (digits spelled out for the voice socket, e.g. "En mil seiscientos diez, ...")
# stdout only; no voice was called.
```

Required checks:

```
$ python3 -m unittest discover -s tests   # Ran 165 tests ... OK (exit 0)
$ python3 tools/validate.py pasado-oscuro # OK — 7 names declared, all resolve (exit 0)
$ python3 tools/brief.py pasado-oscuro    # exit 0; "_unresolved_names": []
```

## Placement (rule 11 precedent, and one deliberate deviation)

`git check-ignore` confirms `tests/e2e/*/evidence/` is gitignored
(`.gitignore:28`), and `git ls-files tests/e2e/screenwriter-cap2/` shows
only its `README.md` tracked — cap2's prose survives only in the
gitignored `evidence/` folder. For this specimen the prose and its
segmented support file are instead committed at the folder root, next
to this README, so the specimen itself is tracked and cannot be lost
the way cap2's was; `evidence/` here holds only regenerable run output
(the `guion.py` stdout), following the rule-11 split.

## Honest limits

- Facts are inherited from the cap2 prose (itself derived from a complete
  brief, per its README), **not** re-verified against that brief or any
  primary record in this run. This specimen proves compression of the
  cap2 spine; it is not an independent fact-check of the episode.
- Density metrics are proxies. Proper-noun counting is heuristic
  (sentence-initial occurrences of otherwise mid-sentence capitalized
  types), and number-word matching depends on the stated fixed list.
- Scope differs from cap2 by design: no visual sheets, no CTA scene, no
  marked speculation, no scene atmosphere. Part of cap2's length is that
  fuller chapter scope plus regime-permitted atmosphere, not padding
  alone — hence "nuanced", not a blanket verdict on the instrument.
- The specimen is short because its facts ran out, not because a lower
  bound was aimed at; the count is reported as an outcome.
