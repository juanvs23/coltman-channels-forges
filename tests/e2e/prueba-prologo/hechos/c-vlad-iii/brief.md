# Prologue brief — Hechos C — Vlad III, el Empalador (1462)

Episode: `pasado-oscuro/prueba-prologo-hechos-c-vlad-iii`. Channel: `pasado-oscuro` (narrator `storyteller_grave` → slug `storyteller-grave`; articulation 152 wpm; emotion policy max_step 0.25, angry ≤ 0.4, sad ≤ 0.3).

**Subject.** Biography prologue: a border prince whose night attack and impalement reputation in period sources became the Dracula legend. All narration lines are new prose written for this pass; no prior prologue prose was copy-edited. Record facts are cited by claim id (see locators below); legend lines carry `claims: []` and legend language. The core mystery (monster of the tales or prince defending a frontier; how a border prince became Dracula) is opened and never paid here — that is Act 1's debt.

**Legend honesty and gore rule.** The night attack and the 1462 campaign are documented; their details are debated (`c-campana-1462`). Impalement is told only as reputation in period sources («dicen las fuentes», «las fuentes de su tiempo hablan de…», `c-reputacion-estacas`, ATRIBUIDO/CONTESTADO): no scale is asserted, the narration itself says nobody today knows how much grew with the telling (L16), and no text field depicts gore — every stakes visual is a distant misty hill «sin cuerpos». The Vlad→Dracula link is told as later tradition (L20, `claims: []`); only the 1897 novel is a documented claim (`c-novela-1897`), and its banner states the link is a later tradition, not a documented direct source.

## Size math (segmenter formula, articulation 152)

- Lines: 24 (target ~18–24); scene functions: hook (L1–L4), escalation (L5–L24)
- Narration words: 425 (target ~400–480)
- Speech: 425 / 152 × 60 = 167.8 s
- Pauses: Σ pause_after_ms = 18200 ms = 18.2 s
- **Estimate: 167.8 + 18.2 = 186.0 s = 3.10 min** (window 2.7–3.2 min)

## Anatomy (estimated seconds from the formula above)

| Beat | Lines | Estimated span | What lands |
|---|---|---|---|
| 0–5 s in-scene image + anchor fact | 1 | 0.0–7.5 s | 1462, Wallachia: Vlad attacks an Ottoman camp by night; wooden stakes in mist behind (`c-campana-1462`, legend image as suggestion) |
| 5–15 s question lock | 2 | 8.1–12.8 s | «¿El monstruo de los cuentos o un príncipe que defiende una frontera?» — inside 15 s |
| 15–30 s promise + loop opened | 3–4 | 14.0–31.8 s | Look first at his frontier between two great powers (`c-frontera-valaquia`); few soldiers, so fear, surprise and night blows |
| 30–60 s first LOCAL payoff + escalation | 5–7 | 32.6–59.1 s | The documented 1462 campaign in plain words: Ottomans cross to punish his rebellion, Vlad meets them before they reach his villages (`c-campana-1462`, L5); period sources speak of impalements and great fear (`c-reputacion-estacas`, L6); the night attack sows confusion (L7) |
| 60 s → exit sell-straight escalation | 8–21 | 59.9–168.2 s | Flashback signed plainly («Ahora vuelve atrás»): son of Vlad Dracul (`c-padre-dracul`); Ottoman hostage youth and return (`c-rehen-otomano`); prince of Wallachia from 1456 in two stretches (`c-reinado-valaquia`); irony at power — envoys sign far away, soldiers die nearby (L12); one clean pity stroke for peoples paying with burned houses and lost sons (L13–L14); «tirano» / «escudo» labels attributed to the reputation sources (L15); honest unknown scale (L16); loses the throne in 1462; impalement named plainly as his most feared punishment **as the sources report it** (L18); enemies also punish harshly (L19); tales join his name to Dracula (L20, legend); Stoker's novel, 1897 (`c-novela-1897`) |
| Exit button into Act 1 | 22–24 | 168.2–185.4 s | Return to the misty hill image; follow his life from the beginning; the unresolved prince-or-monster button, sold straight |

Hook (L1): «Mil cuatrocientos sesenta y dos, Valaquia. Vlad ataca de noche un campamento otomano. Atrás, estacas de madera con niebla.»
Lock (L2): «¿El monstruo de los cuentos o un príncipe que defiende una frontera?»
Exit (L24): «¿Fue Vlad un príncipe que defendió su frontera, o el monstruo que cuentan los cuentos? ¿Cómo nace Drácula de un hombre real?»

## Tone and register

Direct register throughout: short SVO sentences, chronological after the signed flashback, concrete nouns, plain signposting («Para entenderlo…», «La razón es simple» followed by its reason), no digits in narration text (dates spelled in voice, digits only in banner/ticker fields). No instant metaphor is used. Epic and raw, not tragic: the 1462 campaign is told as a frontier defence. Irony is aimed at power (envoys signing far away; enemies writing their own fear stories) and never at victims; victims get one clean pity stroke (L13–L14). Punishment is said plainly where the sources support it — attributed to those sources, never dwelt on, never depicted. No core-mystery payoff: neither the monster verdict nor the Dracula transformation is explained here.

## Locators / claims

| Claim id | Lines | Status |
|---|---|---|
| `c-campana-1462` | 1, 5, 7 | DOCUMENTADO — 1462 campaign against the Ottomans including the night attack; night details debated, not asserted beyond campaign + night attack |
| `c-frontera-valaquia` | 3, 11, 13, 14 | DOCUMENTADO — Wallachia a border principality between Ottoman power and Hungary, exposed to crossing armies |
| `c-reputacion-estacas` | 6, 15, 18 | ATRIBUIDO / CONTESTADO — period foreign sources report impalements and terror reputation; scale disputed; narration attributes it to the sources |
| `c-padre-dracul` | 8 | DOCUMENTADO — son of Vlad Dracul |
| `c-rehen-otomano` | 9 | DOCUMENTADO — Ottoman hostage in youth, later returned to Wallachia |
| `c-reinado-valaquia` | 9, 10, 17 | DOCUMENTADO — prince of Wallachia from 1456 in interrupted reigns; lost the throne in 1462 |
| `c-novela-1897` | 21 | DOCUMENTADO — Bram Stoker published *Dracula* in 1897; no direct documented Vlad→Stoker link asserted |

All other lines carry `claims: []` (legend transition, unknown-scale honesty line, commentary, signposting, pity stroke).

## Intent fields and checks

- Every line carries `emotion` (directed 24/24), `music {type, mood}` from the closed workers/music.md vocabulary (`suspense-dark`, `tension`, `calm-resolve`, `neutral-bed`) and `visual {shot}`; banners/tickers ride only on fact lines (1456, 1462, 1897) with real dates. All stakes visuals are distant, misty and explicitly body-free — verbal/visual suggestion only, no gore.
- Ramp (scripted): max |Δintensity| = 0.20 ≤ 0.25; angry max 0.38 ≤ 0.4; sad max 0.24 ≤ 0.3; axis switches descend through calm bridges (L8, L10, L13, L16, L20).
- `narration_lint`: 0 violations (ceiling 0, breath 0, hook 0, repetition 0).
- `tools/guion.py … pasado-oscuro`: exit 0; `storyteller-grave` on all 24 lines; emotion/music/visual forwarded on every line.
- No digits in any narration text (verified programmatically).

## Subject-specific risks

- Proper names in voice: Valaquia, Dracul, Drácula, Bram Stoker, Hungría — ASR/ear check (see hechos README).
- The night-attack confusion detail (L7) is kept inside the documented campaign claim; its banner/source record states the night's details are debated.
- «El Empalador» is carried by the reputation claim and the title of this brief, not asserted as a measured fact in the voice (L16 states the honest unknown).

Narration delivery, ASR coverage and hashes for this variant are recorded in `../README.md` (comparison) and the evidence wavs/logs under `../../evidence/hechos/`.
