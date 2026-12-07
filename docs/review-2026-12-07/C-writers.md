# C-writers: review of canon-writer, documentary-writer, facts-writer (vs screenwriter)

Paths: agents/<name>/SKILL.md (line numbers equal the `tools/load.py oficio <name>` output). P = craft/prose.md, S = craft/scenes.md, R = craft/rubric.md.
Counts: blocker 1, major 8, minor 7.

## BLOCKERS

### B1. The three writers cannot satisfy the gate retention applies to them (hook / payoff / open_loops / tension)
- facts-writer:68-72 "it owes no `hook`, `escalation`, `reveal` or `turn`, because a verifiable artefact is not an enigma, and a manufactured question in front of it is dramatisation wearing a curiosity's coat". Same in documentary-writer:76-80. canon-writer:120 `"function": "context|closure|cta"`.
- craft/rubric.md:23 "| `hook` | Does the first scene open a question that is **still open** when the scene ends? | 0.7 | writer | retention |", and :24-27 tension, payoff 0.7, open_loops 0.6 for every writer. agents/retention/SKILL.md:66 scores hook/open_loops/payoff on every script, and the retention verdict `improve` only asks for additions (SKILL Guard "Additive law"). flows/tail.yaml: `decision.improve: write`.
- Why: a script with no hook scene and a forbidden "manufactured question" scores below the 0.7 hook floor by construction. Retention then asks the writer to ADD a question, the writer is told that is dramatisation, and the loop burns `retention.max_revisions` to `budget_exhausted`. Nothing in the rubric or retention exempts `may_not` regimes. UNVERIFIED whether retention in practice scores these regimes leniently (no e2e for these three writers in tests/e2e names them).
- Fix: add a per-regime rubric table (which dimensions apply to `may_not`) and have the writers state which dimension substitutes for the hook (e.g. "the artefact/version stated as a concrete particular").

## MAJOR

### M1. facts-writer contradicts itself and its own regime about the dramatisation permission
- facts-writer:49-50 "this regime has not declared a permission for it" vs facts-writer:24 "**This regime declares `dramatisation: may_not`.**" and catalogs/research/curious-facts.yaml "dramatisation: may_not" (operator, 2026-12-03, flows/regimes/curious-facts.yaml:3).
- Also facts-writer:27-29 "you refuse only when the permission is `may`, `undeclared` or absent" vs :82-83 "If it is `undeclared`, or the field is absent, refuse" and Guard :133 "no narration exists while the permission is undeclared" (both omit `may`).
- Fix: line 49-50 -> "this regime declares `may_not`"; make :82 and :133 list `may`, `undeclared`, absent.

### M2. canon-writer cites a stale "open question"
- canon-writer:52-54 "whether it now applies to this regime is an open question recorded in roadmap debt `REGIME-REGISTRY` — not a row, and not decided here."
- docs/roadmap.md:190-206 "The operator's decision on `curious-facts` and `lore-canon` is MADE (2026-12-03): ... `lore-canon: may`"; craft/dramatisation.md:Activation "`dramatic-history`, `fiction-original` and `lore-canon` may dramatise". Same file :26 "This regime declares `dramatisation: may`".
- Why: the writer is told dramatisation applies "or not" while the regime has settled it; and craft/dramatisation.md (scene sheet) is declared "the dramatised layer" yet canon gets no scene_sheet.
- Fix: say the permission is decided (`may`) and state explicitly whether the scene sheet applies to canon.

### M3. canon-writer contradicts its regime on how much dramatisation is allowed
- canon-writer:99-100 "no invented interior life, no invented scene, no atmosphere beyond what the work already gives"; :36-37 refuses "the screenwriter who invents" (:33-35 "scene, atmosphere and interiority come from the work").
- catalogs/research/lore-canon.yaml:45-50 "dramatisation is admitted because canon is fantasy — literary writing, and the dramatisation is part of the interest: it may build scene, atmosphere and interiority from the work". Also canon-writer:26-28 "dramatisation may carry a scene above the record".
- Why: the writer's operative rule ("no invented scene") nullifies what the regime admits; "may" then means nothing and the canon test (:164) is not distinguishable from facts-writer's. Also canon declares only `context|closure|cta` (:120) so there is no scene function that dramatisation could occupy.
- Fix: define "from the work" operationally (what may be built: place/hour/gesture implied by a cited passage; what may not: events, interior states not in a claim) and align with lore-canon.yaml.

### M4. documentary-writer has no refusal step; the three differ on the permission gate
- documentary-writer: no "read `regime.dramatisation`" step; only :21 "the regime declares `may_not`" and :52-53. canon-writer:89-92 and facts-writer:82-85 and screenwriter:35-40 all carry "Before the first word, read `regime.dramatisation`... refuse".
- canon-writer:28-29 refuses "only when the permission is `undeclared` or absent": canon never says what it does under `may_not`; facts refuses on `may`; documentary says nothing.
- Why: V5 gate is in flows, but the crafts are meant to be self-contained; three wordings of one rule is the drift prose.md:52-55 warns about ("four laws that drift apart"). Not tested: tests/test_oficios.py has no check on a refusal clause.
- Fix: one shared sentence (in craft/ or a single clause) listing the exact accepted value per writer; add a test.

### M5. Documentary opening is a version string and nothing the listener needs; the "version first" rule reads as flat
- documentary-writer:92-93 "state the **version and the platform** with the first claim"; :15-16 "The version is named before the fact is stated"; guard :143 "the version and the platform are stated with the first claim"; :25-28 "no question to seed". facts-writer:89 "name the **artefact** and its **source** with the first claim"; Guard :135-136 "the artefact is named and placed before anything is said about it". canon-writer:101 "the **work and the edition** are named with the first claim".
- Why (informationless opening): all three prescribe a citation as the first utterance. No rule asks for the stake (why this matters to the listener, what breaks, what they will be able to do). Compare scenes.md hook "one concrete unresolved particular" and rule 1 "a narration is not a promise machine" (S:21-22); the writers take the second and drop the first, and curious-facts.yaml dramatisation_note says "a narration that binds with the listener, soft questions" (see M6). With a 22-word cap and "never round" the first sentence is a spec header read aloud.
- Fix: require the first scene to carry one concrete consequence for the listener before or with the version/source; make "version stated" satisfiable in the first scene rather than the first sentence.

### M6. facts-writer forbids what its regime asks for
- facts-writer:68-72, :93 "no built tension", "a manufactured question ... is dramatisation wearing a curiosity's coat".
- catalogs/research/curious-facts.yaml dramatisation_note: "ameno and simple, ... a narration that binds with the listener, soft questions, a narration that does NOT seek mystery, tension or intrigue, but pleases the listener and says there is more coming."
- Why: the regime keeps "soft questions" and "says there is more coming" (the operator's register, "kept verbatim"); the writer bans questions and says the rest are "later episodes" without allowing the listener to be told. The word "ameno" (the register) never appears in facts-writer: it says "plain and clear" (:27). Result: dry register against an operator who wanted warm.
- Fix: carry "ameno", "soft question allowed", "a closing line that points to more coming" into facts-writer; keep "no mystery/tension".

### M7. `estimated_duration: X min — Y narration words at Z wpm`: Z has no source, no check, and the field is mis-sequenced
- Field is in all four: canon-writer:112, documentary-writer:113, facts-writer:105, screenwriter:244. No writer says where Z comes from.
- screenwriter:277-278 "The estimated duration is measured from the written prose at the profile's words-per-minute and declared after the fact". But channels/profile.guide.yaml:78-81 "the channel declares a SHAPE ... never a number of minutes"; grep finds no words-per-minute field in the profile guide. segmenter:101-102 "divide by the reading rate the analysis declares (the e2e used 150 words per minute)". production:41-43 "190 into 150 is about 0.77". Measured: tests/e2e/pacing-diagnosis/README.md:19-21 192-196 wpm voice, 137 design; tests/e2e/screenwriter-cap2/README.md:78 "163 wpm this project measured"; tests/e2e/voice-model/README.md:87-89 `tempo 0.8` about 139 wpm. workers/voice.md:47 "Nobody has listened to the result." docs/changelog.md:23 "the reading rate is unanchored (the writers leave `Z wpm` free)".
- Contradiction inside the three writers: facts-writer:116 / documentary:124 / canon:132 "`planning` is declared before prose is written" while `estimated_duration` and "Y narration words" cannot be known before the prose exists.
- Z has four values in the repo (150 analysis, 137 design, 163 measured, 190-194 voice-natural). Nothing (no test, no tool: grep `estimated_duration` in tools/ and tests/ finds nothing) fixes or checks it; the segmenter duplicates the estimate. Also no writer declares a target duration (screenwriter:15-17 hard-codes "twenty to twenty-seven minutes" against the profile guide's "never a number of minutes"; the three others say "duration" is in `profile` input, which the guide says is an outcome).
- Fix: define Z once (the post-tempo target rate, from the profile/analysis, not the writer's choice), move `estimated_duration` out of `planning` to a post-prose field or delete it in favour of the segmenter's count, and add a test that Z equals the declared rate.

### M8. Documentary "never round" and "as written" collide with a text that is spoken
- documentary-writer:96-99 "quote a command, a flag, an output or an error code as written, with its exact spelling and case; **never round**: a version is `3.11.4`, never 'three point eleven'"; facts-writer:91 "quote a figure or a name as written"; documentary Guard :149-150 "no exception granted for a technical name".
- craft/prose.md:50-53 "the sentence is heard before it is read"; :80-84 punctuation is the pause control; segmenter Guard "verbatim ... as a whole unit" and the 22-word ceiling.
- Why: the narration is TTS input. `3.11.4`, `--no-cache`, `ERR_CONNECTION_RESET` are read unpredictably (digits, dots, dashes) and a dot inside a version may or may not be a pause; the craft says nothing about a spoken form, so "exact spelling" and the ear rule conflict. UNVERIFIED how the voice model reads these (no e2e for it in tests/e2e/voice-model/).
- Fix: add a "spoken form" rule (write version/flag/code as the voice should say it, keep the exact string in the claim) and test one real render.

## MINOR

### m1. CTA guidance drifts; facts and canon carry none; documentary lets it sit anywhere
- documentary-writer:74-75 "where the **cta** sits —the one place the channel's bounds may be addressed" and :55-57 "the place of the call to action are yours" vs scenes.md:90 "`cta` | the invitation, after the payoff | anything before the payoff" and rubric R:31.
- canon-writer and facts-writer have the `cta` function in the schema (:120, :110) but no craft line or guard about it (their Guards, :149-162 and :127-137, contain no cta check); screenwriter's Guard also lacks it. Contrast segmenter Guard "CTA honoured". The CTA text source (profile style, fixed text) is never named in any writer.
- Fix: one shared line "cta follows the payoff, text from the profile's CTA style" in all four; add the guard.

### m2. Shared-craft pointer is partial; the part "that writes" is not cited by the three
- canon:83, documentary:84, facts:76 cite only `craft/prose.md` § *The oral register*. screenwriter:85-89 and :184-188 also cite the register and exemplar, scenes.md and dramatisation.md. prose.md:3-6 "This file says how the sentence sounds ... the generation layer ... this is the part that writes", i.e. the mechanisms (one fact one carrier, human beat, "never a verdict on a person") and the exemplar, outside "The oral register". scenes.md is not cited by canon at all although its functions are used. P:42-45 mechanism 5 requires a "human beat" with listener address; facts/documentary tell the writer to carry no wonder/adjective (facts:65-66).
- Why: the three guards test "prose" only against the fences (anti-AI list), not against what generates good sentences. Retention judges `voice`.
- Fix: cite § mechanisms and scenes.md rules 0-9 (esp. 2, 6, 8, 9) from all three.

### m3. scenes.md rule 0 vs "explicit empty source_notes"
- canon:50, documentary:50, facts:47 "`source_notes` | ... locators, or an explicit empty set".
- scenes.md:10-14 "The write stage does not run without `source_notes`. ... That is not a style problem; it is a missing input."
- Fix: say what a writer does with an empty set (refuse), not accept it.

### m4. Rules that cannot be checked, or point to checks that do not exist
- Guards are prose ("each one is answered yes or it is a rewrite"): canon:149-162, documentary:138-149, facts:127-137. tests/test_oficios.py only checks sections exist (REQUIRED_SECTIONS), references resolve, and stale strings; no test of any writer guard (traceability, "no rounding", "one artefact", "tier stated").
- Unverifiable as worded: "no atmosphere beyond what the fact needs" (documentary:21-22), "nothing outside the work ... in any layer" (canon:156), "no close that is an idea instead of the artefact" (facts:94), "the reader of the work would recognise a sentence this narration added" (canon:164), "A fact with the authority of a true one". "Subordination every three sentences" is mechanically checkable but only the segmenter's `breathing` guard (22 words, 12-word comma) is code-backed, and it lives in the segmenter prompt, not in tools/.
- Fix: list per guard its machine check (or mark it review-only), and add at least `no_second_voice` / `one version stated` lints.

### m5. `no second voice` vs speaker marks; facts/doc omit anchors
- facts:121-123 and documentary:132-134 "Every line is `NARRADOR (VO):`". canon:137-145 allows `PERSONAJE (id):` and `anchors`. Output shape: canon:118 has `anchors`, facts/documentary none, and the "voice-forge" second voice is only reachable through anchors. Drift is deliberate but only canon documents "quoted speech of a canon character" (:144-145); documentary:94-102 quotes commands "as written" with no rule on who says a quoted error. Minor.
- Also screenwriter:282 "`NARRATOR (VO)`" vs "`NARRADOR (VO):`" at :287 (same file, English vs Spanish mark): the segmenter reads the Spanish one.
- Fix: one spelling of the mark in all four.

### m6. Oral register is English-only while channels differ in language
- P:65-69 `however`, `nevertheless`, `therefore`, `consequently`, `it should be noted`, `on the other hand`, `in short`, `firstly` are English; connectors list `and`, `but`, `well`. Examples elsewhere are Spanish (P:19-26, :124-131, canon:143 "—Eso dicen por los pueblos"). channels/profile.guide.yaml:72 `language: en`. The writers' output is `<profile.language>` (canon:109).
- Why: the guard "no forbidden connector" cannot be applied to a Spanish script; also the 22-word ceiling and "one mark every three or four words" are language-agnostic but only measured on Spanish (UNVERIFIED for en).
- Fix: put the forbidden-connector list per language in the profile/prose craft.

### m7. Ownership overlap with segmenter and retention
- Segmenter cuts: segmenter Step 4 "A line in author time is cut, not repaired" vs its own Guard "nothing added" and breathing guard "cutting inside a sentence is rewriting". Author-time lines (`Seguimos sabiendo`, `Vas a ver`, S:67-70) are writer decisions; a segmenter that deletes writer lines breaks the verbatim guard for those scenes. Also segmenter:98 uses scenes.md "hook's unit" filters on scripts with no hook scene (facts/doc/canon), and its example `scene_order: [hook, context, escalation]` and `scene: hook` do not apply to them.
- Retention vs documentary/facts: retention SKILL Craft "which scene would gain from a turn, a detail or a payoff it does not have" vs documentary:76-80 "owes no ... `turn`". Retention's additive-only law (SKILL Guard) vs scenes.md:23-25 "Every clause pays rent ... Prose improves by subtraction" and the writers' compression rule.
- Pause ownership: docs/changelog.md:24-25 already lists "the segmenter and production both claim the pause between lines" as open.
- Fix: state per regime which dimensions retention may ask for; segmenter returns author-time lines to the writer instead of cutting.

## Drift table (rule carried by one, lacking in others)
| Rule | screenwriter | canon | documentary | facts |
| --- | --- | --- | --- | --- |
| read `regime.dramatisation` / refuse | :35-40 (may/may_not/undeclared) | :89-92 (undeclared only) | absent | :82-85 (undeclared; line 27 adds `may`) |
| "never a verdict on a person" (P:46-49) | not cited | not cited | not cited | not cited |
| "not the researcher / fact-checker / SEO" refusals | :24-33 | :31-39 (no researcher) | :32-39 (spec auditor) | :31-36 (no production-agent) |
| no prolepsis / no concealment declared | :105-108 | absent | absent | absent |
| cta guard | absent | absent | absent | absent |
| `\"planning\" before prose` but duration estimated | contradiction :275-278 | :132 | :124 | :116 |

## UNVERIFIED
- Whether retention scores `may_not` regimes with the same floors (B1): rubric is silent; no test or e2e names facts/documentary/canon.
- TTS pronunciation of versions, flags, error codes (M8).
- Whether the 22-word ceiling and 3-4 words/mark rule hold at 150 wpm effective target after tempo; the e2e measured 174 wpm with a comma every breath at tempo 1.0.
