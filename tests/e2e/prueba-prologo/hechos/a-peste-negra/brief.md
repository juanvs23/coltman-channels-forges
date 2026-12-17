# Prologue brief — Hechos A — La Peste Negra (1347)

Episode: `pasado-oscuro/prueba-prologo-hechos-a-peste-negra`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Subject.** Epoch/event prologue: the Black Death reaching Messina in 1347. All narration lines are new prose written for this pass; no prior prologue prose was copy-edited. Record facts are cited by claim id (see locators below); legend/atmosphere/commentary lines carry `claims: []`. The core mystery (what was actually killing people, and why the dying travelled faster than armies) is opened and never paid here — that is Act 1's debt.

**Transmission honesty.** The narration asserts spread, routes and a broadly recorded symptom (high fever, rapid death in whole houses). It does **not** assert any rat/flea or other transmission mechanism: the mechanism question is the exit button itself. Chronicle lines say the chronicles «guard an incomplete explanation».

## Size math (segmenter formula, articulation 152)

- Lines: 23 (target ~18–24); scene functions: hook (L1–L4), escalation (L5–L23)
- Narration words: 414 (target ~400–480)
- Speech: 414 / 152 × 60 = 163.4 s
- Pauses: Σ pause_after_ms = 19600 ms = 19.6 s
- **Estimate: 163.4 + 19.6 = 183.0 s = 3.05 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–8.3 s (image sentence lands by ~4.7 s) | Three Genoese galleys reach Messina in 1347; half the crew dead or dying (`c-mesina-1347`) |
| 5–15 s question lock | 2 | 8.9–12.8 s | «¿Cómo derriba un barco sin soldados a un mundo entero?» — inside 15 s |
| 15–30 s promise + loop opened | 3–4 | 14.0–28.7 s | Follow the ship: no soldiers, no cannons; it reaches the next port before the first understands the danger |
| 30–60 s first LOCAL payoff + escalation | 5–8 | 29.5–61.5 s | Spread port to port (`c-rutas`); ports close doors to new ships and houses empty (`c-puertos-cierran`, L6–L7, 37.8–54.1 s); markets/taller stop (`c-cronicas`) |
| 60 s → exit sell-straight escalation | 9–21 | 62.3–175.3 s | Inland roads; families flee; one clean pity stroke for families behind closed doors (L11); irony at power — walls and guards vs an enemy without banners (L12–L13); chronicles guard the road, not a full explanation (L14–L16); return waves (`c-olas`) |
| Exit button into Act 1 | 22–23 | 169.0–182.4 s | Return to the Messina ship, then the unresolved button, sold straight |

Hook (L1): «Mesina recibe tres galeras de Génova, en mil trescientos cuarenta y siete. La mitad de la tripulación viene muerta o agonizando.»
Lock (L2): «¿Cómo derriba un barco sin soldados a un mundo entero?»
Exit (L23): «¿Qué mataba de verdad a esa gente, y por qué avanzaba más rápido que cualquier ejército?»

## Tone and register

Direct register throughout: short SVO sentences, chronological, concrete nouns, plain signposting («Para entenderlo…», «La razón es simple» followed by its reason), no digits in narration text (dates spelled in voice, digits only in banner/ticker fields). No instant metaphor is used. Irony is aimed at power (lords' walls, guards waiting for banners) and never at victims; victims get one clean pity/respect stroke (L11: «Esa gente importaba»). No core-mystery payoff: neither the killing mechanism nor the speed question is answered.

## Locators / claims

| Claim id | Lines | Status |
|---|---|---|
| `c-mesina-1347` | 1, 21 | DOCUMENTADO — Genoese galleys reached Messina in 1347, much of the crew dead or dying |
| `c-rutas` | 5, 9, 10, 19 | DOCUMENTADO — spread port to port along sea/land routes; people moving between towns; mechanism not asserted |
| `c-puertos-cierran` | 6, 7, 20 | DOCUMENTADO (general) — ports/towns closed doors and restricted entry; houses emptied in affected places |
| `c-cronicas` | 8, 14, 15, 16 | REGISTRO — chronicles broadly record high fever, rapid death in whole houses, empty streets, stopped work |
| `c-olas` | 17 | DOCUMENTADO — the disease returned in waves over the following years |

All other lines carry `claims: []` (commentary, scene atmosphere, signposting, pity stroke).

## Intent fields and checks

- Every line carries `emotion` (directed 23/23), `music {type, mood}` from the closed workers/music.md vocabulary (`suspense-dark`, `tension`, `calm-resolve`, `neutral-bed`) and `visual {shot}`; banners/tickers ride only on fact lines (1347 arrival, ports closing, return waves) with real dates.
- Ramp (scripted): max |Δintensity| = 0.22 ≤ 0.25; angry max 0.38 ≤ 0.4; sad max 0.24 ≤ 0.3; axis switches descend through calm/low bridges (L7, L12, L20).
- `narration_lint`: 0 violations (ceiling 0, breath 0, hook 0, repetition 0).
- `tools/guion.py … pasado-oscuro`: exit 0; `storyteller-grave` on all 23 lines; emotion/music/visual forwarded on every line.
- No digits in any narration text (verified programmatically).

## Subject-specific risks

- Proper names in voice: Mesina, Génova, Mediterráneo — ASR/ear check (see hechos README).
- Historical simplification: port closures and empty houses are kept as a conservative general claim (`c-puertos-cierran`), not tied to one city's record.
- The ship/messenger speed contrast (L19, exit) is a route observation, not a mechanism claim.

Narration delivery, ASR coverage and hashes for this variant are recorded in `../README.md` (comparison) and the evidence wavs/logs under `../../evidence/hechos/`.
