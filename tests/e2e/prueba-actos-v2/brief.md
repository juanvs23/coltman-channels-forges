# prueba-actos-v2 — brief (fresh-subject act-mechanics test: La peste negra, 1347)

New Spanish prose written from zero for this test on an epoch/event subject
(no Báthory material reused). Structure follows `craft/scenes.md` § Chapter
scale (universal 5-segment treatment) and § Sell first, pay off later, and
the direct register of `craft/prose.md` § Direct register. Narration texts
carry **no digits** — dates are spelled in the voice text and carried as
digits only on screen banners/tickers. `music`/`visual` are continuity
intent for this pass only: no music, images, composition or render.

## Act map (82 lines)

| Segment | Lines | Scene function(s) | Core job |
|---|---|---|---|
| PROLOGUE | 1–8 | `hook` | Sell terror/dread of the arrival straight; monster-of-the-epoch framing; **no local payoff, no explanation, no debunk**; exits unresolved into Act 1 |
| ACT 1 — CONTEXT | 9–26 | `context` | The world before: Mediterranean trade ports, faith, medicine, hierarchy, daily life. Sells and pays the origins/world; central debt stays fully open |
| ACT 2 — RUNWAY | 27–44 | `escalation` | What was cooking starts to boil: Messina arrival lands, spread port to port, rumors outrun the sickness, authorities/church/families under tension. Pays its part; leaves everything tied tight |
| ACT 3 — CONFLICT | 45–66 | `reveal` 45–54, `turn` 55–66 | Cities collapsing, burials, work breaking; everything explodes and is paid. How it spread closes as far as the record allows; the exact transmission mechanism is **declared open**, not asserted |
| EPILOGUE — CONSEQUENCES | 67–82 | `closure` 67–76, `cta` 77–82 | Aftermath collected (what broke / what stayed); genuinely-open closing question for the viewer; farewell at the very end |

## Prologue anatomy (estimated, segmenter formula at 152 wpm)

Estimated cumulative timing for the hook's first seconds (speech words at
152 wpm plus authored pauses; delivered values are recomputed from the
fragments manifest in `README.md`):

| Mark | Line(s) | Estimated time | What lands |
|---|---|---|---|
| Anchor image + dated fact | 1 | 0.0–8.6 s | Oct 1347 spelled; Genoese ships reach Messina, the port falls silent (`c-mesina-oct1347`) |
| Monster-of-the-epoch lock | 2 | ~12–13 s (word lands inside the line) | "era un monstruo sin cara" — the epoch monster named inside the first ~15 s |
| Sell escalation, no payoff | 3–6 | 17.2–55 s | Men fall at the dock, bells, closed doors, prayer, silence — dread deepens, nothing explained |
| Central question opened | 7 | ~55–63 s | Who brought this death to Messina, and why did no door/guard/prayer stop it? (`gap-llegada`) |
| Unresolved exit bridge | 8 | ~63–70 s | Plain signpost back to the world before; debt `gap-llegada` exits fully open into Act 1 |

Prologue = lines 1–8, 162 words, estimated 69.8 s of a 680.2 s total =
**10.3%** (target ~10%).

## Sell / pay audit per act (central-debt status at each boundary)

Central debt `gap-llegada`: *how did the plague enter and move through that
world, and why did nothing stop it at the door?*

| Boundary | What the act SELLS (opens) | What the act PAYS (closes) | Central-debt status |
|---|---|---|---|
| After PROLOGUE (L8) | Terror of the arrival; the faceless monster in the port; the unanswered question L7 | Nothing local. No mechanism, no explanation, no debunk | **Fully open** — exits unresolved into Act 1 |
| After ACT 1 (L26) | That this same connected world is fragile: everything arrives by ship, and nobody watched every arrival | The origins/world in full: principals (bishop/lord/council, guilds, doctors, priests, families), faith and medicine of the time, how people lived | **Fully open** — world paid, arrival/causation untouched |
| After ACT 2 (L44) | The next port's turn; whether any door can hold; `gap-puertos` | The runway as fact: Messina Oct 1347 arrival lands (L27–29), rumor vs. response tension (council/church/families L30–33), port-to-port movement begins (L34–37) | **Open and priced** — the boil is established, the devastation and the mechanism still owed to Act 3 |
| After ACT 3 (L66) | — (no new local debt; mechanism explicitly declared open, L61–62) | The spread path paid: trade routes/ports/roads/houses (L55–56, L66); symptoms as contemporaries saw them (L47); beliefs weighed as beliefs (L59); measures arrives late (L64); labor breaking (L65). The exact person-to-person mechanism is declared genuinely open instead of invented | **Closed as far as the record allows**; mechanism declared open by design, not dropped |
| After EPILOGUE (L82) | The viewer's own answer (final line) | The residue collected: lost hands, empty houses/land, wage pressure in many places, lords pushing back, church losses, trade continuing under watch, medicine without a sure answer (L67–76) | **Declared** — story concluded; the closing question is handed to the viewer, with the farewell at the very end |

Loop ledger: `gap-llegada` (L1–2, L7 → paid L27–28 landing, L55–56/L66
path paid); `gap-puertos` (L25, L30 → paid L64 late gates); `gap-mecanismo`
(L59 → declared open L61–62, echoed L74); `gap-final` (L79, L82 → left to
the viewer by design). No other threads are left loose.

## Source index (every record claim resolves to an id used in `segmented.yaml`)

- `c-mesina-oct1347` — Genoese ships reached Messina in October 1347 (L1, L27–28). Conservative anchor; spelled date in narration, digits on banner/ticker.
- `c-barcos-enfermos` — sick men aboard the arriving ships, per chronicle accounts (L2, L28, L29, L60).
- `c-red-comercio` — Mediterranean ports linked by regular ship-borne trade in grain, salt, timber, cloth, oil and people/news (L9–12, L22, L41). General level only.
- `c-jerarquia-oficios` — bishop/lord/council authority above; guilds as rule-bound workshops of each trade (L13–14). General level.
- `c-fe-medicina` — contemporary faith practice (mass, processions, prayer for the sick) and medicine of the time (bloodletting described in plain words, purges, herbs, ancient authors) (L16–18, L32, L39, L49, L74).
- `c-creencias` — what contemporaries believed: corrupted/bad air, divine punishment, poison suspicions (L18–19, L59). Always voiced as belief, never as narration fact.
- `c-medidas-puertos` — cities tried guards, closed gates/entries, bans on sick ships, burial outside, prayer (L23, L30–31, L38–40, L44, L64). General level; no single-city ordinance invented.
- `c-rutas-1348` — spread port-to-port through the Mediterranean (Genoa/Venice named L36, Marseille/southern ports L37) and inland by roads/rivers in 1348 (L25, L34–37, L45–46, L55–56, L66). General routes only.
- `c-sintomas-cronicas` — fever, body pain, painful swellings then called buboes, death within days in many cases, as doctors/chroniclers described (L47–48). "Bubones" is glossed in-line by its plain description first.
- `c-mortalidad-general` — very heavy mortality in stricken cities within a short time (L4, L60). No single death toll is asserted anywhere.
- `c-mortalidad-1347-1351` — mass mortality across many cities during 1347–1351 (L58; digits only on banner/ticker). Range/period claim, no invented number.
- `c-entierros-trabajo` — mass burials in large pits, burial labour day and night, bells without pause, workshops/markets stopped for lack of hands (L50–52, L57, L65).
- `c-mecanismo-abierto` — the exact transmission route was not known then and is not closed today in a single route for every case; narration states this openly (L61–62) and never asserts flea/rat certainty.
- `c-culpables` — in some places blame sought scapegoats and many Jews were beaten or killed by neighbours (L63). General level, attributed to "some places".
- `c-consecuencias` — aftermath at general level: scarce hands in fields/workshops/churches, empty houses and unsown land, surviving labourers asking more where hands were scarce, some lords trying to restore old dues/rents, church losing priests and parishioners, trade continuing with watched ports (L65, L67–73, L75). Regional variation is flagged in `README.md` risks.

Legend/chronicle colour (dock deaths, bells, silent markets, L3–6, L57) is
voiced as scene image under the prologue's sell-first rule and as attributed
chronicle sight ("los cronistas vieron…", L57/L58) in Act 3 — never upgraded
to a counted record claim.

## Tone and register notes

Raw, strong, epic and ironic **at power and at confident myth** (doctors'
certainties L59–62, late gates L64, lords pushing old dues onto empty land
L71), never at victims: one explicit pity/respect stroke at L53 ("personas
con oficio, familia y nombre… merecen respeto, sin una palabra de más").
Consequences are said plainly (L63–65, L67–76); no tragic-lament wallow.
Direct register throughout: short SVO sentences, chronological order,
concrete nouns, spoken connectors ("y entonces", "mientras tanto", "para
entenderlo"), at most one instant metaphor per movement, common-frequency
vocabulary with in-line glosses («cronistas, los hombres que escribían lo que
pasaba», L29; «gremios, talleres con reglas propias», L14; buboes glossed at
L47), 22-word sentence ceiling.

## Emotion ramp (validated by script, see README)

Neutral base (hook L1, all context) → prologue `afraid` 0.10→0.30→0.15 with a
neutral bridge at L8 → Act 2 `angry` ramp 0.10→0.40, neutral bridge L44 →
Act 3 `reveal` `sad` 0.15→0.30→0.25, neutral bridge L54 → `turn` `angry`
0.15→0.40, neutral bridge L66 → epilogue `sad` 0.15→0.30→0.10 → `cta` neutral.
Caps honoured: angry ≤ 0.40, sad ≤ 0.30; max adjacent |Δ| = 0.25; every axis
switch passes through a neutral (null) bridge line.

## Duration estimate (segmenter formula at articulation 152)

- Words: **1576** → 1576 / 152 × 60 = **622.1 s** of articulation
- Σ `pause_after_ms` = **58.1 s**
- **Estimate = 680.2 s ≈ 11.34 min** (target band 10–12 min ✓)
- Per segment (estimated share): prologue 69.8 s (10.3%), Act 1 147.9 s
  (21.7%), Act 2 146.3 s (21.5%), Act 3 reveal 85.3 s (12.5%) + turn 103.0 s
  (15.1%) = 188.3 s (27.7%), epilogue closure 84.9 s (12.5%) + cta 43.0 s
  (6.3%) = 127.9 s (18.8%).

Zero digits in narration texts; all dates spelled as Spanish words in the
voice text and carried as digits only in banner/ticker fields.
`narration_lint.py`: 0 violations (ceiling/breath/hook/repetition).
