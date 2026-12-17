# Prologue brief — Hechos B — Juana de Arco (1429–1431)

Episode: `pasado-oscuro/prueba-prologo-hechos-b-juana-de-arco`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Subject.** Biography prologue: a peasant girl in armor under her banner before Orleans (1429), through capture, trial and fire, to rehabilitation and canonization. All narration lines are new prose written for this pass; no prior prologue prose was copy-edited. Record facts are cited by claim id (see locators below); commentary/atmosphere lines carry `claims: []`. The core mystery (the voices, saint or witch, who decides) is opened and never paid here — that is Act 1's debt.

**Voices honesty.** The narration reports Joan's trial testimony («Juana afirma que escuchó voces del cielo», `c-voces-testimonio`) as her stated claim recorded by the court, never as a verified supernatural fact. Dates for banner/source fields: born Domrémy c. 1412, captured 1430, condemned/burned Rouen 1431, rehabilitation 1456, canonized 1920; narration spells every number.

## Size math (segmenter formula, articulation 152)

- Lines: 24 (target ~18–24); scene functions: hook (L1–L4), escalation (L5–L24)
- Narration words: 417 (target ~400–480)
- Speech: 417 / 152 × 60 = 164.6 s
- Pauses: Σ pause_after_ms = 21600 ms = 21.6 s
- **Estimate: 164.6 + 21.6 = 186.2 s = 3.10 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–7.1 s | Orleans, 1429: a peasant girl in armor under a banner, soldiers following (`c-orleans-1429`) |
| 5–15 s question lock | 2 | 7.7–12.0 s | «¿Una muchacha de campo o una salvadora enviada por el cielo?» — inside 15 s |
| 15–30 s promise + loop opened | 3–4 | 13.2–28.7 s | Start in Domrémy (`c-domremy-1412`); France at war, losing battles (`c-guerra`) |
| 30–60 s first LOCAL payoff + escalation | 5–9 | 29.5–64.0 s | Peoples pay for the war (L5); Joan reaches Charles and asks for troops and a banner (`c-audiencia-carlos`, L6); soldiers march behind the white banner (L7); Orleans relieved (L8, 48.8–57.1 s, `c-orleans-1429`); Charles crowned at Reims (L9, `c-reims-1429`) |
| 60 s → exit sell-straight escalation | 10–22 | 65.0–174.9 s | Irony at power — nobles do not know what to do with her (L10); one clean pity stroke for the war's dead and homeless (L11); capture 1430 and handover (`c-captura-1430`); Rouen trial alone (`c-proceso-1431`); her voices testimony (`c-voces-testimonio`); «hereje» written by the judges; the king does not move a finger to save her; burned at Rouen 1431 (`c-muerte-1431`); age pity stroke (L19); rehabilitation 1456 (`c-rehabilitacion-1456`); canonized 1920 (`c-canonizacion-1920`); return to the Orleans image (L22) |
| Exit button into Act 1 | 23–24 | 168.2–185.6 s | Listen to her trial word by word; the unresolved saint-or-witch button, sold straight |

Hook (L1): «Orleans, mil cuatrocientos veintinueve. Una muchacha de campo entra con armadura y estandarte, y los soldados la siguen.»
Lock (L2): «¿Una muchacha de campo o una salvadora enviada por el cielo?»
Exit (L24): «Voces, juicio y fuego: ¿santa o bruja? ¿Quién tuvo la última palabra sobre Juana, el tribunal que la quemó o el tribunal que la absolvió?»

## Tone and register

Direct register throughout: short SVO sentences, chronological, concrete nouns, plain signposting («Para entenderlo…», «La razón es simple» followed by its reason), no digits in narration text (dates spelled in voice, digits only in banner/ticker fields). No instant metaphor is used. Epic, not tragic ornament: Orleans and Reims are told as the mythic fact they became. Irony is aimed at power (nobles, judges, the king who does not rescue) and never at victims; pity/respect for the war dead and for Joan herself is stated plainly (L11, L19). The unjust condemnation and the fire are said plainly. No core-mystery payoff: neither the voices' origin nor the saint/witch verdict is decided here.

## Locators / claims

| Claim id | Lines | Status |
|---|---|---|
| `c-orleans-1429` | 1, 8 | DOCUMENTADO — Joan entered the Orleans campaign in 1429; the siege was lifted |
| `c-domremy-1412` | 3 | DOCUMENTADO — born in Domrémy around 1412 |
| `c-guerra` | 4, 5, 11 | DOCUMENTADO (general) — France at war and losing ground; war costs in peoples and houses |
| `c-audiencia-carlos` | 6, 7 | DOCUMENTADO — Joan reached Charles, asked for troops and a banner, marched toward Orleans |
| `c-reims-1429` | 9 | DOCUMENTADO — Charles crowned at Reims in 1429 after the Orleans relief |
| `c-captura-1430` | 12, 13 | DOCUMENTADO — captured in 1430 (near Compiègne, banner only), handed to the other side |
| `c-proceso-1431` | 14, 16, 17 | DOCUMENTADO — tried and condemned at Rouen in 1431; Charles did not rescue her |
| `c-voces-testimonio` | 15 | TESTIMONIO DOCUMENTADO — Joan stated at trial that she heard voices; reported as her statement only |
| `c-muerte-1431` | 18, 19 | DOCUMENTADO — burned at Rouen in 1431, aged about nineteen |
| `c-rehabilitacion-1456` | 20 | DOCUMENTADO — a later tribunal reviewed the case and annulled the condemnation in 1456 |
| `c-canonizacion-1920` | 21 | DOCUMENTADO — canonized in 1920 |

All other lines carry `claims: []` (commentary, signposting, pity/callback strokes).

## Intent fields and checks

- Every line carries `emotion` (directed 24/24), `music {type, mood}` from the closed workers/music.md vocabulary (`suspense-dark`, `tension`, `calm-resolve`, `neutral-bed`) and `visual {shot}`; banners/tickers ride only on fact lines (1412, 1429, 1430, 1431, 1456, 1920) with real dates. The fire line's visual is a distant plaza/smoke, never the act.
- Ramp (scripted): max |Δintensity| = 0.14 ≤ 0.25; angry max 0.38 ≤ 0.4; sad max 0.24 ≤ 0.3; axis switches descend through calm bridges (L11, L16, L19).
- `narration_lint`: 0 violations (ceiling 0, breath 0, hook 0, repetition 0).
- `tools/guion.py … pasado-oscuro`: exit 0; `storyteller-grave` on all 24 lines; emotion/music/visual forwarded on every line.
- No digits in any narration text (verified programmatically).

## Subject-specific risks

- Proper names in voice: Domrémy, Orleans, Carlos, Reims, Ruan — ASR/ear check (see hechos README). Compiègne is carried by banner only, by design, to keep the voice line plain.
- Age wording is circa («unos diecisiete años», «unos diecinueve años») because the birth year is circa 1412.
- Historical simplification: the 1456 review is told in plain words («declara nulo aquel juicio»); the exit line's «el tribunal que la absolvió» refers to that annulment, recorded in `c-rehabilitacion-1456`.

Narration delivery, ASR coverage and hashes for this variant are recorded in `../README.md` (comparison) and the evidence wavs/logs under `../../evidence/hechos/`.
