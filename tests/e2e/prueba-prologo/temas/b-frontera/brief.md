# Prologue brief — Tema B — La frontera en guerra (the world pressing in)

Episode: `pasado-oscuro/prueba-prologo-tema-b-frontera`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Angle.** The frontier castle under the Ottoman wars: soldiers on the roads, the lady who rules a war-world after her soldier husband's death, servants tied to the land, dread from outside meeting dread inside. Hook: the house under siege-world pressure becoming a trap.

All narration lines are new prose written for this pass. No prior prologue version was copy-edited. Record facts are cited by claim id; the ids and locator texts were recovered from git history (`09ca857:tests/e2e/full-chapter-bathory/segmented.yaml`, `source_index`) and reproduced in `segmented.yaml`. Legend content carries `claims: []`. The core mystery (numbers truth, bath truth, conspiracy solution) is never paid in this variant — that debt belongs to Act 3.

## Size math (segmenter formula)

- Lines: 21 (target ~18–24)
- Narration words: 429 (target ~400–480)
- Speech: 429 / 152 × 60 = 169.3 s
- Pauses: Σ pause_after_ms = 16500 ms = 16.5 s (each 600–1200 ms; last line 800 ms)
- **Estimate: 169.3 + 16.5 = 185.8 s = 3.10 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–6.7 s | Csejte on a war frontier in 1610, soldiers already on its roads (`c-frontera`, `c-redada` anchor) |
| 5–15 s question lock | 2 | 7.3–12.8 s | Statable, unanswerable: who rules there with war outside, and who brakes her if nobody enters — lock lands inside 15 s |
| 15–30 s title promise delivered + loop opened | 3–4 | 14.0–33.0 s | Promise: inside a woman commands, outside war passes, nobody watches the seam between both; frontier castles are armed posts (`c-frontera`) |
| 30–60 s first local payoff + escalation | 6–7 | 42.4–59.0 s | Payoff (small, never the core): serfs bound to the lord's land cannot leave (`c-siervos`, glossed in-line), and the house's own court judges complaints against the house (`c-siervos`) |
| 60 s → exit sell-straight escalation | 8–20 | 59.9–177.2 s | Marriage 1575 and the soldier husband (`c-matrimonio`, `c-esposo`), death in 1604 (`c-esposo`), widowhood with a minor son (`c-viuda`), servants' double weight and one clean respect stroke, soldiers still on the roads (`c-frontera`), girls arriving (`c-llegada`) and families hiding daughters (`c-escondidas`), until the fortress that should protect starts closing its people in |
| Exit button into Act 1 | 21 | 177.9–185.0 s | Unresolved trap question: when the war outside stopped protecting the house, what remained inside with her — enters Act 1 without paying numbers, bath or conspiracy |

War/serf/marriage/widowhood lines carry their recovered claims; the trap reading on lines 19–20 is escalation intent over those facts and carries no claim. No record fact is invented. Irony is aimed at power (the house that is its own court; nobody says no), never at victims; each variant carries one clean pity/respect stroke where a victim beat lands. No digits appear in narration texts; dates are spelled in the text or carried on banner/ticker fields (1610, 1593–1606, 1575, 1604, 1514 where used).

## Locators used

| Claim id | Line(s) | Locator (short) |
|---|---|---|
| c-frontera | 1, 4, 5, 15 | DOCUMENTADO — Ottoman border wars / frontier castles; Long War 1593–1606 (Academia Hungarica; Monok 2005). |
| c-redada | 1 | DOCUMENTADO — raid on Csejte 29 Dec 1610 (Bledsaw thesis; EBSCO). Place/date anchor only; outcome not narrated. |
| c-siervos | 6, 7 | DOCUMENTADO — serfs bound to the lord, judged in the manorial court, lord owed defence (Slavic Review 34.2, 1975). Glossed in-line. |
| c-matrimonio | 8 | DOCUMENTADO — married Ferenc Nádasdy in 1575 (Monok 2005; ADB). |
| c-esposo | 8, 9 | DOCUMENTADO — Ferenc Nádasdy, soldier in the Turkish wars; died 4 Jan 1604 (Monok 2005; ADB). |
| c-viuda | 10, 11 | DOCUMENTADO/ATRIBUIDO — son Paul a minor; widow managed the family business (Monok 2005; Bledsaw citing Fugedi CEU 1998). |
| c-llegada | 16 | ATRIBUIDO (testimony summaries) — peasant girls lured by work offers; lesser-noble daughters sent to learn courtly manners (Bartosiewicz 2018). |
| c-escondidas | 17 | ATRIBUIDO — local families hid daughters from her service (Thorne 1997 via NatGeo 2022). |

## Emotion ramp (validated)

Per-line intensities (— = neutral): — / — / a0.10 / a0.18 / a0.26 / a0.32 / a0.24 / a0.16 / a0.08 / — / s0.10 / s0.18 / s0.26 / s0.10 / — / a0.12 / a0.20 / a0.28 / a0.36 / a0.28 / a0.36. Scripted check: max |Δ| = 0.16 (≤ 0.25), angry max 0.36 (≤ 0.4), sad max 0.26 (≤ 0.3), axis switches only through neutral/low bridges. Every line carries explicit `emotion` (null = neutral), `music {type, mood}` and `visual {shot, banner?, ticker?}` intent. Music types used: `suspense-dark`, `tension` only (terror-grade bed from the first second; no calm bed).

## Validation at write time

- `python3 tools/narration_lint.py tests/e2e/prueba-prologo/temas/b-frontera/segmented.yaml` → 0 violation(s)
- `python3 tools/guion.py tests/e2e/prueba-prologo/temas/b-frontera/segmented.yaml pasado-oscuro` → exit 0 (`storyteller-grave` on every line; emotion forwarded on the 17 directed lines; music/visual forwarded; no digits in texts to normalise)
