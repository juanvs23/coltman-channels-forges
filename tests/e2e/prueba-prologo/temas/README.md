# Prueba-prologo — three thematic variants (A/B/C)

**Verdict: PENDING OPERATOR — pick A, B, C, or custom.** Three fresh
prologue variants on the same Báthory chapter, each a different thematic
angle, each with script + narration audio to compare by ear. No music
generation, no images, no composition/render in this pass — `music` /
`visual` fields are intent only. Prose was written from zero for this
pass; no prior prologue sentences were copy-edited. Record facts/locators
were recovered from `09ca857:tests/e2e/full-chapter-bathory/segmented.yaml`
(`source_index`) and cited per line in each `brief.md`; legend lines
carry `claims: []`. The core mystery (numbers truth, bath truth,
conspiracy solution) is paid in **no** variant — that is Act 3's payoff.

| Variant | Angle | Hook line 1 | Question lock | Exit button | Estimate | Delivered |
|---|---|---|---|---|---|---|
| A — `a-vampiresa/` | La vampiresa seductora: pure legend/terror, the deadly countess, castle nights, girls arriving, blood-bath told only as whisper | «Csejte entra en el año mil seiscientos diez. Una cámara queda cerrada, con una vela encendida. Una muchacha no vuelve a bajar.» | «¿Cuántas muchachas entraron por la puerta grande? ¿Cuántas salieron caminando, con vida, al amanecer?» | «¿Qué pasaba en esa cámara cerrada, cuando la vela se apagaba y la puerta quedaba sola?» | 185.0 s (3.08 min) | PENDING MEASUREMENT |
| B — `b-frontera/` | La frontera en guerra: the world pressing in, frontier castle under the Ottoman wars, soldiers on the roads, dread outside meeting dread inside | «Csejte se alza en una frontera en guerra. Sus caminos, en mil seiscientos diez, ya conocen soldados.» | «¿Quién manda ahí, con la guerra fuera? ¿Y quién la frena, si nadie entra?» | «Cuando la guerra afuera dejó de proteger la casa, ¿qué quedó adentro, con ella, detrás de esa puerta?» | 185.8 s (3.10 min) | PENDING MEASUREMENT |
| C — `c-palatino/` | El palatino y el poder: power descending, the vise tightening, one woman above everyone inside her walls and one man above her outside them | «En mil seiscientos diez, una orden sale de la corte. Nadie avisa a la dueña de esa casa.» | «¿Quién manda ahí adentro: ella, tras sus muros, o el hombre del rey, afuera?» | «¿Quién tendrá la última palabra cuando el hombre del rey llegue a su puerta: la señora de Csejte, o el palatino?» | 181.9 s (3.03 min) | PENDING MEASUREMENT |

**One story, three entry angles (operator clarification, mid-run).** All
three variants tell the SAME Báthory chapter from the same continuous
Elizabeth/Csejte world — they are three thematic entry lenses, not three
stories. Shared fact spine (same locators, same order of the underlying
life): Elisabeth Báthory, countess of Csejte, named once per variant ·
1610 Csejte anchor (`c-redada`) · girls arriving for work offers and
lesser-noble daughters arriving to learn manners (`c-llegada`) · families
hiding daughters from her service (`c-escondidas`) · fear inside the
house, servants bound to the house and the house judging complaints
against itself (`c-siervos` in B/C; legend-voiced fear in A) · marriage
to Ferenc Nádasdy in 1575, his death as a frontier soldier in 1604, and
the widow's sole rule with a minor son (`c-matrimonio`, `c-esposo`,
`c-viuda` in B/C; withheld in A by its pure-myth brief, never contradicted).
Each variant foregrounds one layer of that spine — A the legend/terror
surface, B the war-world pressing on the house, C the power descending
from the court (`c-frontera`, `c-thurzo-encargo`, `c-investigacion`,
`c-cartas`) — and each exit button hands into the SAME Act 1 (world and
principals) by a different open question. No variant contradicts another
variant's facts; none pays the core mystery.

All three share the verified anatomy: 0–5 s in-scene image + anchor fact
→ 5–15 s question lock → 15–30 s title promise delivered + loop opened →
30–60 s first local payoff (small concrete fact, never the core mystery)
+ escalation → 60 s→exit sell-straight escalation ending on an unresolved
button into Act 1. Per-variant line-range maps, locators and estimate
math live in each `brief.md`. Per-variant ASR coverage, ramp checks and
hashes are filled in below after measurement.

## Files

| Artifact | A | B | C |
|---|---|---|---|
| Segmented script | `a-vampiresa/segmented.yaml` | `b-frontera/segmented.yaml` | `c-palatino/segmented.yaml` |
| Plain line index | `a-vampiresa/lines.yaml` | `b-frontera/lines.yaml` | `c-palatino/lines.yaml` |
| Brief (angle, anatomy, locators, ramp) | `a-vampiresa/brief.md` | `b-frontera/brief.md` | `c-palatino/brief.md` |
| Guion fed to the voice socket (evidence, gitignored) | `evidence/temas/guion-a-vampiresa.yaml` | `evidence/temas/guion-b-frontera.yaml` | `evidence/temas/guion-c-palatino.yaml` |
| Narration wav (evidence, gitignored) | `evidence/temas/tema-a-vampiresa.wav` | `evidence/temas/tema-b-frontera.wav` | `evidence/temas/tema-c-palatino.wav` |

## Measurements

PENDING — filled after the render cycle (ffprobe duration vs estimate,
ASR whole coverage with faster-whisper `small` `es`, ramp max Δ, word and
line counts, sha256 per wav).

## Risks

- Single-take variance: IndexTTS is one take per line — pacing, pauses
  inside a line and proper-name pronunciation vary take to take; the ear
  decides, the stats only bound it.
- Proper names: «Csejte» is spoken in A/B/C openings and ASR hears it
  loosely; «Báthory» is spoken once per variant (A line 4, B line 8, C
  line 8) and «Thurzó» twice in C (lines 4 and 15) — worth an ear check. Notary names ride banners, not the voice, by design.
- Delivered duration can land outside the estimate window even when the
  segmenter estimate is inside it; any such variant is reported plainly
  below, not padded after rendering.

**Verdict: PENDING OPERATOR (pick A, B, C, or custom).**
