# prueba-actos — brief (T1, fresh script, feature test-restart-clean)

New prose written from zero for this test. No line was copy-edited from the
deleted short-test line (commit `34526fb`) or from the deleted chapter script.
Facts and claim locators were recovered **read-only** from git history:
`git show 93b2a36^:tests/e2e/full-chapter-bathory/segmented.yaml`
(`source_index`), and are cited per line in `segmented.yaml → claims`.

## Act map (78 lines)

| Act | Lines | Scene functions | Job |
|---|---|---|---|
| Prologue | 1–8 | hook | Myth undiluted (first 2 lines: vampiresa, castle, night), monster without pity, bath image as myth; never pays the core mystery — loop `gap-bano` opened |
| Act 1 — context | 9–26 | context | Historical world: Ottoman frontier, Long War 1593–1606, bound servants, household discipline, marriage 1575, husband dies 1604, widow manages, Thurzó entrusted |
| Act 2 — runway | 27–44 | escalation | Roads into the conflict: rumors, hidden daughters, unattested names, wound witness, **no prior complaint**, spring-1610 royal order to Thurzó, notaries, 52 → 300+ declarations, winter ride to Čachtice |
| Act 3 — conflict/payoff | 45–66 | reveal (45–53), turn (54–66) | Raid 29 Dec 1610, girl found alive, four detained, torture confessions 36–51 named as torture contents, Bytča Jan 1611 (80 charged, 3 executed, 1 imprisoned for life), she absent and untried, palatine/conspiracy attributed+disputed, 650 register named false (never produced), bath settled firm (first print 1729) |
| Epilogue | 67–78 | closure (67–73), cta (74–78) | Consequences (empty castle, number traveling, victims' respect) + the one genuinely open question left to the viewer: «¿vampira o no?» + gentle CTA |

Loop discipline: `gap-bano` (opened L1–7, paid L66), `gap-queja` (L33, paid L34),
`gap-nombres` (opened L26, answered L69), `gap-cifras` (L50, framed L51),
`gap-juicio` (L54–57), `gap-conspiracion` (L59–61, deliberately left disputed),
`gap-registro` (L62–64), `gap-veredicto` (L71–72, **left open to the viewer by design**).

## Locator recovery list (claim id → fact used → locator, from recovered `source_index`)

- `c-circula` — the vampiresa image/number circulated by word of mouth (hook L2; Bartosiewicz 2018 transmission).
- `c-frontera` — Ottoman border wars, Long War 1593–1606 (L9–11).
- `c-siervos` — serfs bound to the lord, judged in the manorial court (L13–14, L24).
- `c-llegada` — peasant girls lured by work offers; lesser-noble daughters sent to learn manners (L15–16, L25).
- `c-matrimonio` / `c-esposo` — married Ferenc Nádasdy 1575; soldier in the Turkish wars, died Jan 1604 (L17–19).
- `c-viuda` / `c-cartas` — widow managed the estates; private letters survive and were translated (L19–20, L41).
- `c-thurzo-encargo` — on his death Ferenc entrusted widow and heirs to György Thurzó (L21).
- `c-disciplina` — attributed, era-general: servants routinely beaten (L23).
- `c-escondidas` — attributed: families hid daughters from her service (L28, L68).
- `c-nombres-olvidados` — attributed testimony: witness did not know all the girls' names (L29–30, L69).
- `c-testigo-herida` — attributed testimony: girl seen treated for hand wounds in Beckov/Újhely (L32).
- `c-queja` — no complaint filed with any authority before 1610 is recorded (L33–34).
- `c-investigacion` — spring 1610, Matthias ordered Thurzó's investigation; notaries Czirdky and Keresztury (L34–36).
- `c-declaraciones` — 52 statements by Oct 1610, 300+ by 1611, mostly hearsay (L37–40).
- `c-redada` / `c-viva` — raid on Čachtice 29 Dec 1610; a girl still alive found and could speak (L42–45).
- `c-cuatro` — four household defendants: Ilona Jó, Dorottya Szentes, János Újváry, Katarina Benická (L47–48).
- `c-tortura` / `c-confesiones` — judicial torture routine; confession contents 36–51 (not proven deaths) (L49–51).
- `c-bytca` — servants tried at Bytča Jan 1611: three executed, Katarina imprisoned for life (L54, L56).
- `c-80` — the court charged 80 deaths (L55).
- `c-ausente` / `c-encierro` / `c-muerte` — she never appeared, never tried, confined in Čachtice until death Aug 1614 (L57–58).
- `c-conspiracion` — DISPUTADO: political conspiracy argued and rejected; script asserts neither side (L59–61).
- `c-650` / `c-registro-vacio` — 650 register attributed via Szilvasy; never produced, never confirmed (L62–64).
- `c-sin-bano1610` / `c-1729` — no bath in any 1610–11 document; first in print 1729, Turoczi (L65–66).
- `c-circula` — the number left the file and traveled mouth to mouth (L67–68).

## Tone examples (quoted from the new prose)

- **Irony against the powerful:** «Y la señora, la gran acusada de todos los papeles, no compareció jamás. Ni una vez. Ni un día.» (L57) — and the palatine question L59.
- **Just punishment, plain:** «Tres personas fueron ejecutadas. A Katarina Benická la encerraron de por vida. Castigo claro, dicho en una línea y cumplido.» (L56)
- **Victim stroke (pity/respect, never irony):** «Y las muchachas cuyos nombres nadie anotó merecen lo único que el papel no les dio: respeto, sin una palabra de más.» (L69); early seed L31/L46.
- **False data named plainly:** «Dicho sin rodeos: el registro de las seiscientas cincuenta no está en el expediente. Es un dato falso viajando como verdad.» (L64) · Bath settled firm: «La primera vez que se imprimió fue en mil setecientos veintinueve, ciento diecinueve años después. El baño nació en la imprenta, no en el castillo.» (L66)
- **Epic close, open question:** «¿Vampira o no? El papel no lo dice. Esa respuesta la dejas tú…» (L72) → final line «Los papeles ya hablaron. Ahora habla tú: ¿vampira o no?» (L78)

## Emotion ramp (validated by script, output in README)

Neutral base (hook/context) → Act 2 angry ramp 0.10→0.40 (L27–43), neutral bridge L44 →
reveal sad 0.15→0.30 (L45–52), neutral bridge L53 → turn angry 0.15→0.40 (L54–66) →
neutral bridge L67 → closure sad 0.15→0.30 (L68–73), cta neutral. Caps: angry ≤0.40, sad ≤0.30,
max adjacent Δ = 0.20 (≤0.25), axis switches always through a neutral bridge line.

## Duration estimate (segmenter formula at articulation_wpm 152)

- Words: **1467** → 1467 / 152 × 60 = **579.1 s** of articulation
- Σ `pause_after_ms` = **55.5 s**
- **Estimate = 634.6 s ≈ 10.58 min** (target band 10–12 min ✓)

Zero digits in narration texts (all numbers spelled as Spanish words); screen
banners/tickers carry the dates (`1610`, `1729`, …) as on-screen text.
`narration_lint.py`: 0 violations (ceiling/breath/hook/repetition).
