# Chapter brief — Elizabeth Báthory, complete: myth and reality (bathory-chapter)

Episode: `pasado-oscuro/full-chapter-bathory`
Date: 2026-12-15 · Script pass only — **no renders this pass** (next pass, on operator go).
Spine source: `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md`
(P1–P4 with DOCUMENTADO/ATRIBUIDO/DESCONOCIDO states) and the corrected cap2
script (`tests/e2e/brief-corregido-cap2/evidence/segmented-cap2.yaml`: 155
lines, 2,888 words — verified on the file). Cap2 locked facts are kept:
1610 investigation by Thurzó on the king's order, ~300 declarations mostly
hearsay, no prior complaint filed, four servants interrogated under torture
with confession figures 36–51, Bytča 2 & 7 January 1611 with 80 charged,
three executed and one imprisoned, Elizabeth never appeared, the 650 as a
second-hand figure whose register was never produced. What changes is
everything around that spine: the world first, the victims as people, the
raid, the named defendants and witness, and the myth-versus-record climax.

## Decision record (human_choice, operator 2026-12-15)

Topic confirmed: **Elizabeth Báthory — complete: myth and reality.** Not the
bloody-countess legend alone, and not a dry record-only rebuttal. The
operator's rationale, recorded in `odd/tasks/bathory-chapter.md`: without
her world — how that household treated servants, what could be empathized
with her and with her victims — the story stays short and incomplete; that
era's society was cruel to its servants inside its walls, and that must be
highlighted *before* the monster label. Empathy here means comprehension,
never justification: the script shows a system that gave one woman near-
total power over people with no appeal route, shows the servants and
accused servants living inside that same machine, and never lets
understanding of the world erase the girls. The monster label arrives last,
after the world and the record, and arrives damaged.

Sensitivity law (profile `seo.brand_limits` + representation instruments):
documented violence is narrated aftermath-not-act. No method, no instrument,
no wound detail, no sadistic inventory anywhere in the 203 lines — the
existing cap2 locks on this point are preserved and extended (the raid's
living girl is "found alive and could speak"; executions are two doors
opening; the injured girl in Beckov is a girl "being treated for wounds in
a hand", a consequence, never the act).

## SEO chapter-length decision (recorded before drafting)

Per `craft/scenes.md` § *Chapter scale* and the operator rule of
2026-12-15 (channel floor `seo.chapter_floor_min: 27` in
`channels/pasado-oscuro/profile.yaml`):

- **Chosen target:** `target_duration_min: 30`, **range 28–34 min** —
  operator-confirmed at `human_choice` for this chapter (not inherited
  from the campana chapter's 28; each chapter's figure is its own).
- **Rationale (from the topic_options research recorded in the task):**
  the channel has no public catalogue yet (flagship launch); the niche
  median chapter length found in the session research is ~27 min, which
  matches the channel floor; Báthory demand in Spanish is persistent
  across media into 2026; and the cap2 spine already proved the material
  carries a long build. 30 sits low-middle of the range: enough mass for
  three full movements (world, case, myth) without stretching the record
  past what it honestly carries.
- **Live check status:** `status: unknown` here, declared — the live
  top-video lengths and channel analytics are oficio `seo`'s production-
  time job; they were not re-run in this script pass. If the live norms
  move the range, this script is re-measured against the new figure, not
  padded.

## Act map and loop ledger

| # | Movement (lines) | Scene function | Opens | Pays |
| --- | --- | --- | --- | --- |
| 1 | The number without an object (1–10) | hook | Whence 650, if no register was ever shown? And no prior complaint — where did the case begin? | — (premise loop) |
| 2 | The border house (11–34) | context | Why could a complaint not travel? | — |
| 3 | Her road: marriage, war, widowhood (35–55) | context | How did one woman hold that much unobserved power? | The hook's "enormous command, no outside witnesses" |
| 4 | The girls who arrived (56–83) | escalation | What happened to the girls who did not return? | — (cost rises) |
| 5 | The order descends (84–102) | context | Will the file ever enter the house? + recap of the debt state | The no-complaint absence, re-grounded (recap beat at 84) |
| 6 | The raid and the confessions (103–126) | escalation | Which number, if any, is true? | The house finally seen from outside (partial) |
| 7 | Bytča: the four tried, she absent (127–145) | context bridge → reveal | Why no trial for her? | Prisoner outcomes; the 80 charge; her absence from the room |
| 8 | The witness and the empty chair (146–163) | turn | — | **The hook's 650 loop: second-hand, named, unsupported** |
| 9 | The number travels; 1729 prints the bath (164–187) | turn | — | Circulation of the number; blood bath as later print invention |
| 10 | Closure: died untried, names missing (188–202) | closure | — (premise residue declared: total toll and her full guilt stay open in the record) | Every thread closed or declared |
| 11 | Subscribe (203) | cta | — | — |

Recap beats: line 84 (act boundary world→case: number still unsupported,
now the investigation) and lines 188–190 (closure re-grounds the three
numbers once, plainly). The premise — *what was she, really?* — is left
deliberately unresolved in its totality, as the record leaves it; every
thread opened is paid or declared in the table above.

## Emotion arc (designed, ramp-valid, checked mechanically)

Policy (`pasado-oscuro` narrator): escalation = angry ≤ 0.4, reveal/closure
= sad ≤ 0.3, `max_step` 0.25, family switches through a neutral/low bridge.

- **hook / context / turn / cta lines carry no emotion** (null = 0). They
  are the bridges.
- **Escalation blocks** (movement 4 victims, peak 0.34; movement 6 raid +
  confessions, peak 0.40) ramp angry 0.12 → peak → 0.12 over the block,
  in ~0.03 steps. The block always ends low (0.12) before a null bridge.
- **Reveal block** (Bytča) enters sad at 0.10 from the null bridge after
  the context bridge lines (127–130), peaks at 0.30 mid-block, ends 0.10.
- **Closure** enters sad at 0.10 after turn-nulls, peaks 0.26, descends to
  0.06 on the final chair line; the CTA null follows at Δ 0.06.
- Measured on the merged file: **max adjacent Δ = 0.12** (bound 0.25);
  every family switch passes through null or a ≤0.15 low line; peaks:
  escalation 0.40, reveal 0.30, closure 0.26. Anger is aimed at the system
  (the household machine), never stated as a verdict on a person.

## Music and visual intent (writer-owned, grouped by scene)

12 groups, types only from the closed vocabulary in `workers/music.md`:
neutral-bed (hook, border house, her road, investigation, bridge, witness,
circulation), tension (victims, raid/confessions), suspense-dark (Bytča,
1729), calm-resolve (closure + CTA). Every line carries `music {type, mood}`
and `visual {shot, banner, ticker}`; banners/tickers quote only facts this
script itself states (1610, 1575, 1593–1606, 29 December 1610, 2 & 7
January 1611, 80, 650, 1614, 1729).

## Size and estimate math (shown, not vibes)

Profile rates (`pasado-oscuro`): `reading_rate_wpm: 155`,
`articulation_wpm: 198`.

| Movement | Lines | Words | Speech s (words/198×60) | Pauses s (Σ pause_after_ms) | Movement min |
| --- | --- | --- | --- | --- | --- |
| Hook — the number without an object | 1–10 | 268 | 81.2 | 8.2 | 1.49 |
| Context — the border house | 11–34 | 610 | 184.8 | 19.4 | 3.40 |
| Context — her road | 35–55 | 528 | 160.0 | 17.0 | 2.95 |
| Escalation — the girls who arrived | 56–83 | 770 | 233.3 | 22.6 | 4.27 |
| Context — the order descends | 84–102 | 515 | 156.1 | 15.4 | 2.86 |
| Escalation — the raid and confessions | 103–126 | 645 | 195.5 | 19.4 | 3.58 |
| Context bridge — road to Bytča | 127–130 | 113 | 34.2 | 3.4 | 0.63 |
| Reveal — Bytča | 131–145 | 388 | 117.6 | 12.2 | 2.16 |
| Turn — the witness | 146–163 | 498 | 150.9 | 14.6 | 2.76 |
| Turn — the number travels | 164–175 | 335 | 101.5 | 9.8 | 1.86 |
| Turn — 1729 prints the bath | 176–187 | 360 | 109.1 | 9.8 | 1.98 |
| Closure — died untried | 188–202 | 457 | 138.5 | 12.2 | 2.51 |
| CTA | 203 | 20 | 6.1 | 0.0 | 0.10 |
| **Total** | **203** | **5,507** | **1,668.8** | **164.0** | **30.55** |

- **Binding estimate (segmenter formula):** speech_s = 5,507 / 198 × 60 =
  1,668.8 s; pauses Σ = 164.0 s; **total 1,832.8 s = 30.55 min** — inside
  the 28–34 target range, on target 30, above the 27 floor.
- **Writer back-fill estimate (reading rate):** 5,507 / 155 = **35.53
  min**, shown for transparency. The two figures differ because authored
  spacing (800 ms ordinary, 1,000 ms at block starts) closes only part of
  the gap to the 155 global rate; achieved global on the binding estimate
  is 180.3 wpm. The floor/range are judged on the binding figure; renders
  next pass measure the true delivered pace.
- **Cap2 baseline for comparison** (same formulas, on the corrected cap2
  file): 155 lines, 2,888 words, pauses 171.3 s → **17.44 min segmenter
  formula** (18.63 min at reading rate — the "~19.1 min" of prior records
  is that back-fill figure class). This chapter is that spine re-spoken
  in the current register (cap2 as stored fails today's 22-word ceiling
  48 times, so its lines were rewritten, not copied) plus three woven
  movements of new material: the world, the victims, the raid/myth arc.

## T1 — Locator upgrades (claim → old locator → new locator / status)

States never change silently between brief and prose; `source_index` in
`segmented.yaml` carries these upgraded locators in English.

| Claim | Old locator (cap2 brief) | New locator / status |
| --- | --- | --- |
| 1610: Thurzó opens investigation on the king's order | truecrimeart.com (Várkonyi recount); Guinness 2023 | **Upgraded — DOCUMENTADO.** Bartosiewicz, "Elisabeth Báthory – a true story", *Review of Historical Sciences* 2018 (Univ. of Łódź, DOI 10.18778/1644-857X.17.03.04): spring 1610, on behalf of king and parliament, Thurzó initiated the secret investigation; witnesses interrogated by Mózes Cziráky and András Keresztúry. Corroborated by Bledsaw thesis timeline (Illinois State Univ., 2024). |
| ~300 declarations, mostly hearsay, handful eyewitness | truecrimeart.com; Guinness 2023 | **Upgraded — DOCUMENTADO (count range disputed).** Bartosiewicz 2018 (52 statements by Oct 1610, >300 by 1611, via Kord 2009); Craft 2009 (306 witnesses, "only a handful claimed to have actually seen her do anything wrong"). Script keeps cap2's locked wording *casi trescientas*; the 300–327 spread (Várkonyi's count via truecrimeart) is noted here, not narrated. |
| No complaint filed before 1610 | none stated (DESCONOCIDO) | **Kept DESCONOCIDO**, now with scholarly support for the absence: Kardoss's argument ("no document proves anyone complained") as reported in the Bledsaw thesis. Pastor Magyari's alleged 1602–04 sermons/complaints (Wikipedia EN, citing Farin) are **DISPUTADO** and deliberately **not narrated**: a sermon is not a filed complaint, and asserting it would break the cap2 lock. |
| Four servants tortured; confessions 36–51 deaths | biography.com | **Upgraded — DOCUMENTADO as confession contents; truth of the confessions remains DISPUTADO by construction.** Bartosiewicz 2018 (Szentes 36, Ficko 37, others 50+); Bledsaw (torture routine, often unrecorded by clerks). Script voices only "de sus confesiones salieron…" and states once that a confession under torture is not a proven count (cap2 lock preserved). |
| Bytča 2 & 7 Jan 1611; 3 executed, 1 imprisoned; 80 charged; she never appeared | Wikipedia EN; Britannica | **Upgraded — DOCUMENTADO.** Bartosiewicz 2018 (verdict 7 Jan 1611; Katalín life imprisonment for lack of evidence); Britannica (servants' trial 1611, three executed; Bathory never tried, confined, died 1614); Bledsaw ("officially charged with the deaths of eighty girls"). Note: a Britannica search snippet's "arrested 30 December 1609" is a date error in that snippet and was **not** used; the raid date below rests on the thesis/EBSCO/Bartosiewicz convergence. |
| **NEW** Raid 29 Dec 1610; house arrest; a girl found alive | — (cap2 P3 only says she never appeared) | **DOCUMENTADO (raid)** — Bledsaw thesis; EBSCO Research Starter (Thurzó raid 29 Dec 1610, house arrest). **ATRIBUIDO (living girl)** — Bartosiewicz 2018 citing Craft's translation (a girl still alive, able to say she had been hurt). Narrated aftermath-only; no method, no wound inventory. The "about 50 corpses found" figure in the same pages is **DISPUTADO** and is not asserted as a count in the script. |
| Witness's 650 from a court official; official never testified; register never produced | biography.com (unnamed "testigo/funcionario") | **Upgraded and named — ATRIBUIDO (650 claim) / DESCONOCIDO (register).** Bartosiewicz 2018: a servant named Susannah testified she had heard it from Jacob/Jakab Szilvásy, overseer at Čachtice, who "was never summoned to court to confirm that statement"; Craft 2009: the 650 came from "a single source — an unknown servant girl, still in childhood, who based her entire claim on hearsay". Spelling variants (Susannah/Suzannah; Jacob/Jakab) noted; script uses Susannah and Jakab Szilvásy. |
| Number left the file and circulated | Wikipedia ES (cap2 P5, deliberately unpaid there) | **Paid here (new chapter scope).** Circulation as DOCUMENTADO transmission (Bartosiewicz 2018); later writers adding/omitting freely (folklore record, Wikipedia EN popular-culture survey). |
| **NEW** Blood bath is a later invention; 1729 first print | — (cap2 P5 forbids paying the 1729 book) | **DOCUMENTADO (print fact) / legend (content).** László Turóczi's *Tragica Historia* (1729) is the first printed blood-bath account (Bartosiewicz 2018 citing Farin 1989); no 1610–11 document mentions it (National Geographic Historia ES podcast transcript, Feb 2026: "no se menciona en ningún documento de la época de Báthory"). NatGeo EN dates the wider retelling to a 1744 later edition — script uses 1729 first print and Matthias Bel's sceptical 1742 citation as the spread beat. |
| **NEW** Border-war society; serfs bound to the lord; manorial court; lord's duty of defence | — | **DOCUMENTADO (structures).** Academia Hungarica, medieval Hungary chapters (serfs "came under the legal authority of the landlord… judged at the landlord's own tribunal", landlords obliged to defence); *Slavic Review* 34.2 (1975) on the Tripartitum's perpetual serfdom; Monok 2005 (Ferenc Nádasdy captain-general of Transdanubia 1598–1604) for the war context. |
| **NEW** Routine punishment of servants; a serf's word worth little vs a noble's | — | **ATRIBUIDO (era-general statement).** NatGeo Historia ES podcast (2026), verbatim class: physical punishments habitual, torture permitted in interrogations, a serf's life/word counted little. Stated at system level only; no act detail. |
| **NEW** Girls arrived for paid work; lesser-noble daughters sent to learn manners; families hid daughters | — | **ATRIBUIDO (trial-testimony summaries).** Bartosiewicz 2018 (local peasant girls lured by work offers; lower-gentry daughters sent to the household school); Thorne (1997) via NatGeo 2022 (families hid daughters from her service). Script attributes ("según declararon testigos después"). |
| **NEW** Victims' names mostly unrecorded; a witness saw mistreated girls and did not know all names | — | **ATRIBUIDO (testimony via Craft).** Barbara Bixi's deposition as translated in Craft 2009 (saw girls with her own eyes; "does not know the names of all the girls"). Only the aftermath-safe part is narrated. Beckov witnesses seeing a girl treated for hand wounds: also via Craft depositions, narrated as consequence only. |
| **NEW** Marriage 1575; husband's Turkish wars; died January 1604; widow managed the business; minor heir; dying husband entrusted wife/heirs to Thurzó; her letters survive | — | **DOCUMENTADO.** Monok (2005, Eszterházy Univ. PDF) and Deutsche Biographie ADB article (Ferenc II Nádasdy, d. 4 Jan 1604, Turkish campaigns; widow managed the family's business; son a minor); Bledsaw thesis appendix (Francis entrusted wife and family to Thurzó); Craft (2011) *Private Letters* for the surviving correspondence. Son's tutoring passing from the mother: ATRIBUIDO (Bledsaw citing Fugedi, CEU 1998). |
| **NEW** Confined untried until death, August 1614, aged ~54; king demanded a trial until 1613 | — | **DOCUMENTADO / ATRIBUIDO.** Britannica (never tried, confined at Csejte, died 1614 aged 54); Bledsaw thesis (died mid-to-late August 1614; Matthias II demanded trial until 1613). Britannica's "reportedly bricked-in room" is **excluded** as unverified colour. |
| **NEW** Crown debt / land conspiracy as the motive | — | **DISPUTADO, asserted neither way.** Argued (Nagy, Bartosiewicz, Craft) and rejected as unsupported by the documented procedure (Bledsaw thesis). Script names the dispute in two attributed lines and declares the motive gap; it does not adopt either side. |
| **NEW (excluded legend)** Nádasdy "schooled her in torture", clawed gloves, honey-and-insects story, aunt Clara's circle, blood-bath discovery scene, epileptic-diagnosis framing | — | **DESCONOCIDO as fact — excluded from narration.** NatGeo EN itself captions the castle version "according to legend". These motifs may be atmosphere in other regimes; here they are declared absent, so no line asserts them. |

### The Craft verification (as commissioned)

**Kimberly L. Craft exists and was verified before any citation.**
Kimberly L. Craft, *Infamous Lady: The True Story of Countess Erzsébet
Báthory* (2009; 2nd ed. 2014, ISBN 978-1502581464 — catalogued on
archive.org and in the Wikipedia bibliography). She is an attorney/legal
historian (JD) who spent over a year translating Hungarian/Slovak/Latin/
German primary material into English: trial transcripts, the depositions
of 306 witnesses, private letters. **What the book establishes** (and all
this script takes from it): the contents of the primary documents in
translation — witness counts, the hearsay character of most testimony,
the single-source childhood hearsay behind the 650, confession figures,
procedure. **What it does not establish**: her conspiracy interpretation.
The Illinois State thesis (Bledsaw 2024) treats *Infamous Lady* as a
self-published "enthusiast" work whose gender/political conspiracy thesis
is unsupported by the legal record. Accordingly this chapter cites Craft
**only as a translation locator for document contents**, never for motive
conclusions — and always paired with the Bartosiewicz journal article or
the Bledsaw thesis where the claim matters.

### Declared gaps carried in the script (`gap:` fields)

- `gap-queja` — no filed complaint before 1610 located (DESCONOCIDO).
- `gap-registro` — register never produced; Szilvásy never testified; the
  book's existence DESCONOCIDO.
- `gap-nombres` — victims' names mostly unrecorded (DESCONOCIDO beyond
  roles and a handful of testimony glimpses).
- `gap-cifras` — total toll unresolvable: confessed range, charged 80 and
  the 650 do not reconcile (DISPUTADO).
- `gap-juicio-ella` — why she was never tried: no single record closes it
  (DESCONOCIDO motives).
- `gap-conspiracion` — debt/land motive theories DISPUTADO both ways.

## Register and delivery notes

- Plain platform register per `craft/prose.md`: common words only,
  historical terms glossed in-line at first use (*siervos* = peasants bound
  to the lord's land; *palatino* = second authority of the kingdom; *hoja*
  for the declaration sheet), sentences ≤ 22 words (lint ceiling), every
  line >12 words carries an internal punctuation mark (lint breath).
- All figures spelled out in the text (0 digits in any line — voice-safe
  and matching the campana chapter precedent); digits live only in
  banner/ticker metadata.
- **All 203 lines are `voice: narration`.** The cap2 script used four
  dialogue speakers; here their reconstructed speech is folded into
  narration with modal marking ("habría dicho"-class hedging where cap2
  invented a mouth). This keeps `tools/guion.py segmented.yaml
  pasado-oscuro` at exit 0 without a cast, as this pass requires; a
  future render pass may cast voices deliberately.
- Authored in five act-sized part files (one per movement group, with
  per-block music/visual intent), merged in order by a throwaway merge
  step that validated the emotion ramp and lint before writing.
  **Parts and the merge script were deleted after the merge** — the
  merged `segmented.yaml` + `lines.yaml` are the single source of truth.
- `tests/test_bathory_chapter_script.py` locks the chapter the way
  `test_chapter_script.py` locks the campana chapter: scale by the
  segmenter formula inside 28–34, ramp validity, music/visual presence,
  locked facts/dates with spelled figures, claims ⊆ `source_index`,
  whole-chapter lint clean. The existing pattern calls for it (chapter
  scripts are locked evidence, not fixtures of convenience), so the test
  was added rather than skipped.

## Verdicts at authoring

- `tools/guion.py tests/e2e/full-chapter-bathory/segmented.yaml pasado-oscuro`: **exit 0** (203 lines, `storyteller-grave`, intents forwarded).
- `tools/narration_lint.py … --channel pasado-oscuro`: **0 violations** (ceiling 0, breath 0, hook 0, repetition 0, floor 0).
- Estimate (segmenter formula): **30.55 min** — words 5,507, speech
  1,668.8 s, pauses 164.0 s. Reading-rate back-fill: 35.53 min.
- Ramp check: **max adjacent Δ 0.12 ≤ 0.25**, no ceiling breach, every
  family switch bridged (scripted in the merge step; locked in the test).
- **Verdict on the script: PENDING OPERATOR** (listen/read and score the
  empathy balance and the scale-up before renders).

## Risks declared

- **Single-pass continuity** across eleven movements written in one
  sitting: the test locks facts/dates/ramp/scale, but only listening
  (next pass) scores whether the long world build and the case build
  breathe as one chapter.
- **Estimate vs rendered reality**: 30.55 min assumes the profile's
  measured 198 wpm articulation. The campana precedent suggests the
  delivered pace may run nearer the reading-rate figure; the binding
  (lower) figure already clears the range, so the chapter is honestly
  long either way — renders next pass measure it.
- **Empathy balance**: the world movements (34 lines of border house, 21
  of her road, 28 of the arrived girls) deliberately out-weigh the case
  build, per the operator's completeness demand. The risk is a listener
  hearing comprehension of *her* as softening of the record; the script
  guards it by keeping every exculpatory reading inside attributed/
  disputed marks and by giving the girls the longest single movement.
  Operator ear is the judge.
- **DESCONOCIDO residue is the point, not a defect**: names, total toll,
  her motives and the register stay open on purpose; any future pass
  that "completes" them would break the record contract.
