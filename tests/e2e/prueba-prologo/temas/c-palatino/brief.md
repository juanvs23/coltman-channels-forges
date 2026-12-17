# Prologue brief — Tema C — El palatino y el poder (power descending)

Episode: `pasado-oscuro/prueba-prologo-tema-c-palatino`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Angle.** Power descending: the king's man and the order forming, a great lady with no one above her inside her walls and one man above her outside them. Hook: who really holds power over her, and what happens when it finally moves.

All narration lines are new prose written for this pass. No prior prologue version was copy-edited. Record facts are cited by claim id; the ids and locator texts were recovered from git history (`09ca857:tests/e2e/full-chapter-bathory/segmented.yaml`, `source_index`) and reproduced in `segmented.yaml`. Legend content carries `claims: []`. The core mystery (numbers truth, bath truth, conspiracy solution) is never paid in this variant — that debt belongs to Act 3.

## Size math (segmenter formula)

- Lines: 22 (target ~18–24)
- Narration words: 418 (target ~400–480)
- Speech: 418 / 152 × 60 = 165.0 s
- Pauses: Σ pause_after_ms = 16900 ms = 16.9 s (each 600–1200 ms; last line 600 ms)
- **Estimate: 165.0 + 16.9 = 181.9 s = 3.03 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–7.1 s | An order leaves the court in 1610 and nobody warns the house's owner (`c-investigacion`, spring-1610 order as anchor) |
| 5–15 s question lock | 2 | 7.7–13.2 s | Statable, unanswerable: who rules inside — her behind her walls, or the king's man outside — lock lands inside 15 s |
| 15–30 s title promise delivered + loop opened | 3–4 | 14.4–30.2 s | Promise: inside nobody says no to her; outside one name starts moving — the palatine, glossed in-line, is Gyorgy Thurzó (`c-thurzo-encargo`, `c-investigacion`) |
| 30–60 s first local payoff + escalation | 5–6 | 31.0–48.7 s | Payoff (small, never the core): on Ferenc's death in 1604 the widow and heirs were entrusted to Thurzó (`c-esposo`, `c-thurzo-encargo`), and no complaint against the house is recorded before 1610 (`c-queja`, located absence) |
| 60 s → exit sell-straight escalation | 7–21 | 49.6–172.2 s | Marriage 1575 (`c-matrimonio`), widowhood and sole management (`c-viuda`), servants with nowhere to complain and the house judging itself (`c-siervos`), one clean respect stroke, girls arriving (`c-llegada`) and families hiding daughters (`c-escondidas`), then the spring-1610 order and the notaries (`c-investigacion`, notaries' names ride the banner, not the voice) and her surviving letters (`c-cartas`) as the vise closes — no numbers truth, no bath truth, no conspiracy solution paid |
| Exit button into Act 1 | 22 | 173.0–181.3 s | Unresolved power question: who holds the last word when the king's man reaches her door — enters Act 1 without paying anything core |

Political-order lines carry `c-investigacion` / `c-thurzo-encargo`; «palatino» is glossed in-line in plain words at first use. Notary and palatine proper names ride banners where the voice would only stumble. No record fact is invented. Irony is aimed at power (the house that is its own court; nobody says no), never at victims; each variant carries one clean pity/respect stroke where a victim beat lands. No digits appear in narration texts; dates are spelled in the text or carried on banner/ticker fields (1610, 1593–1606, 1575, 1604, 1514 where used).

## Locators used

| Claim id | Line(s) | Locator (short) |
|---|---|---|
| c-investigacion | 1, 4, 15, 16 | DOCUMENTADO — spring 1610 Matthias ordered Thurzó investigation; notaries Mozes Czirdky and Andras Keresztury (Bartosiewicz 2018; Bledsaw timeline). Names ride the banner. |
| c-thurzo-encargo | 4, 5 | DOCUMENTADO — on his death Ferenc entrusted widow and heirs to Gyorgy Thurzó (Bledsaw persons appendix; Monok 2005). |
| c-esposo | 5, 7 | DOCUMENTADO — Ferenc Nádasdy, soldier in the Turkish wars; died 4 Jan 1604 (Monok 2005; ADB). |
| c-queja | 6 | DESCONOCIDO — no complaint filed with any authority before 1610 is recorded (Bledsaw ISU thesis 2024). Stated as located absence. |
| c-matrimonio | 7 | DOCUMENTADO — married Ferenc Nádasdy in 1575 (Monok 2005; ADB). |
| c-viuda | 8 | DOCUMENTADO/ATRIBUIDO — son Paul a minor; widow managed the family business (Monok 2005; Bledsaw citing Fugedi CEU 1998). |
| c-siervos | 10, 11 | DOCUMENTADO — serfs bound to the lord, judged in the manorial court, lord owed defence (Slavic Review 34.2, 1975). Glossed in-line. |
| c-llegada | 12, 13 | ATRIBUIDO (testimony summaries) — peasant girls lured by work offers; lesser-noble daughters sent to learn courtly manners (Bartosiewicz 2018). |
| c-escondidas | 14 | ATRIBUIDO — local families hid daughters from her service (Thorne 1997 via NatGeo 2022). |
| c-cartas | 21 | DOCUMENTADO — her private letters survive and were translated (Craft 2011). |

## Emotion ramp (validated)

Per-line intensities (— = neutral): — / — / a0.10 / a0.18 / a0.26 / a0.32 / a0.24 / a0.16 / a0.08 / — / s0.10 / s0.18 / s0.26 / s0.10 / — / a0.12 / a0.20 / a0.28 / a0.36 / a0.28 / a0.20 / a0.28. Scripted check: max |Δ| = 0.16 (≤ 0.25), angry max 0.36 (≤ 0.4), sad max 0.26 (≤ 0.3), axis switches only through neutral/low bridges. Every line carries explicit `emotion` (null = neutral), `music {type, mood}` and `visual {shot, banner?, ticker?}` intent. Music types used: `suspense-dark`, `tension` only (terror-grade bed from the first second; no calm bed).

## Validation at write time

- `python3 tools/narration_lint.py tests/e2e/prueba-prologo/temas/c-palatino/segmented.yaml` → 0 violation(s)
- `python3 tools/guion.py tests/e2e/prueba-prologo/temas/c-palatino/segmented.yaml pasado-oscuro` → exit 0 (`storyteller-grave` on every line; emotion forwarded on the 18 directed lines; music/visual forwarded; no digits in texts to normalise)
