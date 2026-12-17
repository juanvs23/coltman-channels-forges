# Prologue brief — Tema A — La vampiresa seductora (pure legend, told straight)

Episode: `pasado-oscuro/prueba-prologo-tema-a-vampiresa`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Angle.** The seductive deadly countess as pure myth/terror: castle nights, girls arriving, fear inside the house, and the blood-bath story told only as the legend people whisper. No context lecture and no investigation start.

All narration lines are new prose written for this pass. No prior prologue version was copy-edited. Record facts are cited by claim id; the ids and locator texts were recovered from git history (`09ca857:tests/e2e/full-chapter-bathory/segmented.yaml`, `source_index`) and reproduced in `segmented.yaml`. Legend content carries `claims: []`. The core mystery (numbers truth, bath truth, conspiracy solution) is never paid in this variant — that debt belongs to Act 3.

## Size math (segmenter formula)

- Lines: 23 (target ~18–24)
- Narration words: 424 (target ~400–480)
- Speech: 424 / 152 × 60 = 167.4 s
- Pauses: Σ pause_after_ms = 18000 ms = 18.0 s (each 600–1200 ms; last line 600 ms)
- **Estimate: 167.4 + 18.0 = 185.4 s = 3.09 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–8.7 s | Closed chamber in Csejte in 1610; a girl does not come back down (`c-redada`, place/date anchor only) |
| 5–15 s question lock | 2 | 9.3–14.8 s | Statable, unanswerable: how many entered / how many left alive at dawn — lock lands inside 15 s |
| 15–30 s title promise delivered + loop opened | 3–4 | 16.0–31.4 s | The village whispers those questions; inside, one woman's order reaches every room — the loop opens on her house |
| 30–60 s first local payoff + escalation | 6–8 | 39.6–61.9 s | Payoff (small, never the core): girls keep arriving for work offers and lesser-noble daughters arrive to learn manners (`c-llegada`); escalation: a new girl lowers her eyes at her look |
| 60 s → exit sell-straight escalation | 9–22 | 62.7–176.2 s | Families hide daughters (`c-escondidas`), need outweighs fear, the name 'vampiresa de Csejte' on the roads, the night corridor, fear inside, one clean pity/respect stroke for waiting families, the bath legend told as whisper («Dicen que…») — never asserted, never debunked, never paid |
| Exit button into Act 1 | 23 | 176.9–184.8 s | Unresolved question over the closed chamber when the candle goes out; enters Act 1 without paying numbers, bath or conspiracy |

Legend/atmosphere lines carry `claims: []`. Only line 1 (`c-redada`) and the arrival/hiding lines (`c-llegada`, `c-escondidas`) carry record/attributed claims; no record fact is invented. Irony is aimed at power (the house that is its own court; nobody says no), never at victims; each variant carries one clean pity/respect stroke where a victim beat lands. No digits appear in narration texts; dates are spelled in the text or carried on banner/ticker fields (1610, 1593–1606, 1575, 1604, 1514 where used).

## Locators used

| Claim id | Line(s) | Locator (short) |
|---|---|---|
| c-redada | 1 | DOCUMENTADO — raid on Csejte 29 Dec 1610 (Bledsaw thesis; EBSCO). Place/date anchor only; outcome not narrated. |
| c-llegada | 7, 8 | ATRIBUIDO (testimony summaries) — peasant girls lured by work offers; lesser-noble daughters sent to learn courtly manners (Bartosiewicz 2018). |
| c-escondidas | 9 | ATRIBUIDO — local families hid daughters from her service (Thorne 1997 via NatGeo 2022). |

## Emotion ramp (validated)

Per-line intensities (— = neutral): — / — / a0.10 / a0.18 / a0.26 / a0.34 / a0.28 / a0.22 / a0.30 / a0.36 / a0.38 / a0.40 / a0.32 / a0.24 / — / s0.10 / s0.18 / s0.26 / s0.10 / — / a0.12 / a0.24 / a0.32. Scripted check: max |Δ| = 0.24 (≤ 0.25), angry max 0.40 (≤ 0.4), sad max 0.26 (≤ 0.3), axis switches only through neutral/low bridges. Every line carries explicit `emotion` (null = neutral), `music {type, mood}` and `visual {shot, banner?, ticker?}` intent. Music types used: `suspense-dark`, `tension` only (terror-grade bed from the first second; no calm bed).

## Validation at write time

- `python3 tools/narration_lint.py tests/e2e/prueba-prologo/temas/a-vampiresa/segmented.yaml` → 0 violation(s)
- `python3 tools/guion.py tests/e2e/prueba-prologo/temas/a-vampiresa/segmented.yaml pasado-oscuro` → exit 0 (`storyteller-grave` on every line; emotion forwarded on the 19 directed lines; music/visual forwarded; no digits in texts to normalise)
