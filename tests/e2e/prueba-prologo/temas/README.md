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
| A — `a-vampiresa/` | La vampiresa seductora: pure legend/terror, the deadly countess, castle nights, girls arriving, blood-bath told only as whisper | «Csejte entra en el año mil seiscientos diez. Una cámara queda cerrada, con una vela encendida. Una muchacha no vuelve a bajar.» | «¿Cuántas muchachas entraron por la puerta grande? ¿Cuántas salieron caminando, con vida, al amanecer?» | «¿Qué pasaba en esa cámara cerrada, cuando la vela se apagaba y la puerta quedaba sola?» | 185.0 s (3.08 min) | **187.1 s (3.12 min)** |
| B — `b-frontera/` | La frontera en guerra: the world pressing in, frontier castle under the Ottoman wars, soldiers on the roads, dread outside meeting dread inside | «Csejte se alza en una frontera en guerra. Sus caminos, en mil seiscientos diez, ya conocen soldados.» | «¿Quién manda ahí, con la guerra fuera? ¿Y quién la frena, si nadie entra?» | «Cuando la guerra afuera dejó de proteger la casa, ¿qué quedó adentro, con ella, detrás de esa puerta?» | 185.8 s (3.10 min) | **189.0 s (3.15 min)** |
| C — `c-palatino/` | El palatino y el poder: power descending, the vise tightening, one woman above everyone inside her walls and one man above her outside them | «En mil seiscientos diez, una orden sale de la corte. Nadie avisa a la dueña de esa casa.» | «¿Quién manda ahí adentro: ella, tras sus muros, o el hombre del rey, afuera?» | «¿Quién tendrá la última palabra cuando el hombre del rey llegue a su puerta: la señora de Csejte, o el palatino?» | 181.9 s (3.03 min) | **185.8 s (3.10 min)** |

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

Narration cycle (wired IndexTTS, `VOICEFORGE_ADAPTER=indextts
VOICEFORGE_SPEECH_ENGINE=indextts`, doctor-verified): `up` → `warm`
(host 5258 MiB; 2277 MiB free) → `render --fragments --trim` per variant
→ `join` per variant → `down`. GPU snapshots in
`evidence/temas/narration-cycle.log`: before `up` 7539 MiB free / 320 MiB
used → after `warm` 2277 MiB free → during renders 879 MiB free → after
`down` 7539 MiB free, used back to the pre-run 320 MiB. No unrelated
process was touched (kwin/plasmashell unchanged throughout). All three
delivered durations land inside the 2.7–3.2 min window — reported as
measured, with no prose padded after rendering.

| Variant | Lines | Words | Estimate (152 wpm + pauses) | Delivered (ffprobe) | ASR coverage | Ramp max Δ / angry max / sad max | F0 spot hook → peak → exit |
|---|---|---|---|---|---|---|---|
| A vampiresa | 23 | 423 | 185.0 s (3.08 min) | **187.087 s (3.12 min)**, pcm_s16le 48 kHz mono, 17,960,450 B | 410/423 = **96.9%** | 0.24 / 0.40 / 0.26 | 91.7 → 118.2 Hz (L12) → 106.6 Hz |
| B frontera | 21 | 429 | 185.8 s (3.10 min) | **189.016 s (3.15 min)**, pcm_s16le 48 kHz mono, 18,145,568 B | 404/429 = **94.2%** | 0.16 / 0.36 / 0.26 | 89.3 → 109.7 Hz (L19) → 103.5 Hz |
| C palatino | 22 | 418 | 181.9 s (3.03 min) | **185.775 s (3.10 min)**, pcm_s16le 48 kHz mono, 17,834,502 B | 402/418 = **96.2%** | 0.16 / 0.36 / 0.26 | 93.8 → 111.0 Hz (L19) → 95.5 Hz |

ASR: faster-whisper `small`, language `es`, run with
`/mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python` — CUDA was
attempted first and failed (`libcublas.so.12` missing), so coverage is
**CPU int8**, stated honestly. Transcripts: `evidence/temas/asr-{a,b,c}.txt`.
Every exit line is heard. Misses are ASR-side artefacts, not dropped
speech: spelled dates normalised to digits by the ASR («mil seiscientos
diez» → «1610»), proper names (Csejte → «Xeste»/«Sejete», Báthory →
«Patory»/«Batory»/«Batoris», Thurzó → «Turso»/«Tursó», Nádasdy garbled in
B/C), and isolated word-boundary errors (A «vampiresa» → «vampireza»;
B «pesaba» → «empezaba»; C «firmado» → «afirmado»). Whether the proper
names are also mispronounced by the voice is an ear check — ASR alone
cannot prove it.

Hashes (sha256):

- `evidence/temas/tema-a-vampiresa.wav` — `dafc4fe2e09a49ec0dfa77d57ce7ee7bcec6f3b606c1436d248f9c1ac7825f72`
- `evidence/temas/tema-b-frontera.wav` — `2cdb80af682793dc45c817e90d41d337fdf9e2553020d1eb4ff09caba4b409b0`
- `evidence/temas/tema-c-palatino.wav` — `c60437b26596ccff4e92d4de5c063917d6f35b897247894750c3026b95a8f611`
- `a-vampiresa/segmented.yaml` — `438f319a4bf2f893ff8579f99e102fc81e82d88c559073bf11d6fb2ac3141f1d`
- `b-frontera/segmented.yaml` — `478e027c016ec4b35a92f1db5dee05e6524280808fa369c3ddf073576bbdcd00`
- `c-palatino/segmented.yaml` — `d2a62bae36bfa50b6d81383a26f92d2d6663a171ffa2c31dddfdd2210d8cd053`

Suite: `python3 -m unittest discover -s tests` → **224 tests OK**
(actual branch baseline; unchanged by this work). `narration_lint` →
0 violations on all three; `guion.py` → exit 0, `storyteller-grave` on
every line, emotion forwarded on 19/17/18 directed lines (A/B/C).

## Risks

- Single-take variance: IndexTTS is one take per line — pacing, pauses
  inside a line and proper-name pronunciation vary take to take; the ear
  decides, the stats only bound it.
- Proper names: «Csejte» is spoken in A/B/C openings and ASR hears it loosely
  («Xeste», «Sejete»); «Báthory» is spoken once per variant (A line 4, B
  line 8, C line 8) and «Thurzó» twice in C (lines 4 and 15) — ASR hears
  «Patory»/«Batory»/«Batoris» and «Turso»/«Tursó»; worth an ear check. Notary names ride banners, not the voice, by design.
- Delivered duration can land outside the estimate window even when the
  segmenter estimate is inside it; here all three landed inside
  2.7–3.2 min delivered (B closest to the top at 3.15 min) — reported as
  measured, not padded after rendering.
- C's exit button carries little pitch lift (F0 95.5 Hz vs hook 93.8 Hz
  at angry 0.28); if it feels flat, the fix is a higher exit intensity
  within the ramp, not a rewrite. A's exit registers (+14.9 Hz over hook).

**Verdict: PENDING OPERATOR (pick A, B, C, or custom).**
