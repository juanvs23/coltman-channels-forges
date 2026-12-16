# Prologue brief — prueba-prologo (fresh prose, T1)

Episode: `pasado-oscuro/prueba-prologo`. Channel: `pasado-oscuro`
(narrator `storyteller_grave` → slug `storyteller-grave`; articulation
152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

All narration lines are new prose written for this pass. No prior test
script was copy-edited. Record facts are cited by claim id; the ids and
locator texts were recovered from git history
(`09ca857:tests/e2e/full-chapter-bathory/segmented.yaml`, `source_index`
section only) and are reproduced in `segmented.yaml`. Legend content
(lines 2–4, 13, 17–18) carries no claim, per the prologue rule: the myth
is sold straight, with no per-line tale hedges and no core payoff.

## Size math (segmenter formula)

- Lines: 23 (target ~18–24)
- Narration words: 417 (target ~400–480)
- Speech: 417 / 152 × 60 = 164.6 s
- Pauses: Σ pause_after_ms = 18,400 ms = 18.4 s (each 600–1200 ms)
- **Estimate: 164.6 + 18.4 = 183.0 s = 3.05 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s image + anchor fact | 1 | 0.0–6.5 s | Castle night, countess receives a girl who will not leave; Csejte + 1610 anchor (`c-redada`, place/date only; date also on banner) |
| 5–15 s question lock | 2–3 | 6.5–19.6 s | One statable, unanswerable question (how many entered / how many left alive); the village asks it in a low voice |
| 15–30 s promise + loop opened | 4–5 | 19.6–37.0 s | Promise delivered: behind the door, a whole house obeying one woman; a frontier castle in a long war (`c-frontera`) |
| 30–60 s first local payoff + escalation | 7–8 | 44.9–62.1 s | Local payoff: no complaint had reached any authority before that year (`c-queja`); escalation: serfs bound to the lord, judged in his own house (`c-siervos`, term glossed in-line) |
| 60 s → exit sell-straight escalation | 9–22 | 62.1–176.5 s | Widowhood and sole rule, girls arriving for work and manners, families hiding daughters, the vampiresa name on the roads, the night corridor, fear inside, then the documents begin (spring 1610 order, notaries, her letters). No core payoff: the numbers truth, the bath truth and the conspiracy question are all reserved for later acts |
| Exit button into Act 1 | 23 | 176.5–183.0 s | Unresolved question over her sealed letters (`c-cartas`); teases the documents without paying anything core |

Irony is aimed at power (the house that is its own court; nobody says no
to her), never at victims. One plain respect beat (line 8) grounds why
no complaint could travel. No digits appear in narration texts; dates
live in banner/ticker fields (1610, 1593–1606, 1575, 1604).

## Locators used

| Claim id | Line(s) | Locator (short) |
|---|---|---|
| c-redada | 1 | DOCUMENTADO — raid on Csejte 29 Dec 1610 (Bledsaw thesis; EBSCO). Used as place/date anchor only; the raid outcome is not narrated. |
| c-frontera | 5, 6 | DOCUMENTADO — Ottoman border wars, Long War 1593–1606 (Academia Hungarica; Monok 2005). |
| c-queja | 7 | DESCONOCIDO — no complaint filed with any authority before 1610 is recorded (cap2 lock; Bledsaw ISU thesis 2024). |
| c-siervos | 8 | DOCUMENTADO — serfs bound to the lord, judged in the manorial court (Slavic Review 34.2, 1975; Academia medieval Hungary). Glossed in-line: «gente atada a la tierra del señor». |
| c-matrimonio | 9 | DOCUMENTADO — married Ferenc Nadasdy in 1575 (Monok 2005; ADB). |
| c-esposo | 9, 10 | DOCUMENTADO — soldier in the Turkish wars; died 4 Jan 1604 (Monok 2005; ADB). |
| c-viuda | 10, 11 | DOCUMENTADO/ATRIBUIDO — son Paul a minor; widow managed the family business (Monok 2005; Bledsaw citing Fugedi CEU 1998). |
| c-thurzo-encargo | 12 | DOCUMENTADO — Ferenc entrusted widow and heirs to Gyorgy Thurzo (Bledsaw persons appendix; Monok 2005). «Palatino» glossed in-line. |
| c-disciplina | 19 | ATRIBUIDO (era-general) — servants routinely beaten (NatGeo Historia ES podcast transcript, Feb 2026). |
| c-llegada | 14, 15 | ATRIBUIDO (testimony summaries) — girls lured by work offers; lesser-noble daughters sent to learn manners (Bartosiewicz 2018). |
| c-escondidas | 16 | ATRIBUIDO — families hid daughters from her service (Thorne 1997 via NatGeo 2022). |
| c-investigacion | 20, 21 | DOCUMENTADO — spring 1610 Matthias ordered Thurzo investigation; notaries Mozes Czirdky and Andras Keresztury (Bartosiewicz 2018; Bledsaw timeline). Names ride the banner, not the voice. |
| c-cartas | 22, 23 | DOCUMENTADO — her private letters survive and were translated (Craft 2011). |

## Emotion ramp (validated)

Neutral → angry ramp to 0.35 (lines 3–6), descending through 0.25/0.15
to a neutral bridge (line 9), then sad entering low (0.10 → 0.28 →
0.08, lines 10–14), neutral bridge (line 15), angry ramp to the 0.38
peak at line 19, descending to 0.12 and rising to the 0.22 exit button.
Scripted check: max |Δ| = 0.15 (≤ 0.25), angry max 0.38 (≤ 0.4), sad max
0.28 (≤ 0.3), axis switches only through neutral/low bridges. Every line
carries explicit `emotion` (null = neutral), `music {type, mood}` and
`visual {shot, banner?, ticker?}`. Music types used: `suspense-dark`,
`tension` only (terror-grade bed from the first second; no calm bed).

## Validation at write time

- `python3 tools/narration_lint.py tests/e2e/prueba-prologo/segmented.yaml`
  → 0 violation(s)
- `python3 tools/guion.py tests/e2e/prueba-prologo/segmented.yaml pasado-oscuro`
  → exit 0 (voice `storyteller-grave` on every line; music/visual/emotion
  forwarded; no digits in texts to normalise)
