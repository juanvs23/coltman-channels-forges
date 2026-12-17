# musica-por-capas — three-layer bed test (air + color + moment)

**Verdict: music approach OPERATOR-APPROVED (2026-12-17, "la música está
perfecta") with the bed level under mandatory iteration — now at rule v2:
the bed must sit 50% below the voice AT ANY MOMENT** (`bed_db: -6` duck
target = 0.5× voice + `music_gain_db: -10.46` static ceiling, schema-enforced
`maximum: 0` — a bed may only ever be lowered). Mixes below were regenerated
under rule v2; final level check PENDING OPERATOR EAR on the regenerated
sample. The open questions about color legibility and moment coherence
remain open.

**Material:** the Black Death mini-episode
(`../prueba-actos-v2/evidence/mini-episodio.wav`, 688.6 s, 48 kHz mono —
operator-approved script, narrated end to end, explicitly left without music).
Channel: `pasado-oscuro` — air `epica-estridente` (operator-approved),
`bed_db: -4`, ducking attack 15 / release 600 / ratio 5.0.

**Hypotheses tested** (feature doc `odd/tasks/music-layers-test.md`):

1. **Composition** — caption = AIR + COLOR + MOMENT keeps the channel air
   recognizable while the moment shifts density/dynamics.
2. **Color** — a different chapter color over the same air + same moment
   stays inside the channel's rules yet sounds distinct.
3. **Mix** — `tools/music_mix.py` lays a layered cue under narration at
   −4 dB bed depth with the profile's envelope, ≈ −18 LUFS under the −1.0
   dBTP ceiling.

## Layer definitions (as composed, verbatim)

**Layer 1 — AIR (constant; the operator-approved cue G caption, verbatim):**

> epic strident striking emotional cinematic underscore, piercing high string
> accents and staccato swells, a crying solo cello and violin melodic motif
> that leads and soars with raw emotion, dramatic dynamic swings from whisper
> quiet to huge fortissimo peaks, bold brass fanfare stabs, cinematic
> percussion hits, rising dissonant emotional tension, strong from the first
> second, instrumental background music, no lyrics, no vocals, no medieval
> instruments, no hurdy-gurdy, no folk instruments

**Layer 2 — COLOR (chapter flavor; shades weight/mood inside the air's rules):**

- peste negra (cues 1–6): `, a darker Old-World weight, funereal solemnity and
  dirge-like gravity in the low strings, cold dread beneath the melody,
  solemn and heavy`
- contraste (cue 7, synthetic — NOT an adopted chapter): `, a warmer
  sun-facing ceremonial weight, monumental brass gravity and ritual dread,
  majestic and relentless`

**Layer 3 — MOMENT (per act; density/dynamics, BPM inside the approved
84–104 band — the moment never leaves the band):**

| Cue | Act / span | Moment suffix (appended to AIR+COLOR) | BPM | Dur |
|---|---|---|---:|---:|
| capa-1-prologo-impacto | PROLOGUE 67.6 s | `, strong and dramatic from the first second, huge fortissimo brass fanfare stabs, powerful cinematic percussion hits, urgent driving ostinato, a shocking revelation or a monster unveiled, intense climactic energy` | 100 | 70 s |
| capa-2-act1-contexto | ACT 1 150.4 s | `, held and present beneath the story, steady low-string ostinato at low activity, breathing space between phrases, watchful and restrained, the tension waiting under the surface, no big hits yet` | 88 | 155 s |
| capa-3-act2-escalada | ACT 2 148.7 s | `, rising pressure and mounting tension, tightening ostinato, staccato string swells climbing, muted percussion building, pressure rising toward a breaking point, urgent and driving` | 96 | 150 s |
| capa-4-act3-revelacion | ACT 3 reveal 86.6 s | `, a slow heavy moment of grief, the crying solo lead over sustained low strings, restrained sorrow carried by the melody, tension held underneath, sparse percussion, slow breathing weight` | 84 | 90 s |
| capa-5-act3-giro | ACT 3 turn 106.9 s | `, a violent turn, abrupt fortissimo hits, angry driving energy, brass stabs and percussion slams, the situation breaks open, strident and forceful` | 104 | 110 s |
| capa-6-epilogo-cierre | EPILOGUE 128.3 s (closure+CTA) | `, a quiet closure, the only soft moment, the melody settling into a slow resolved cadence, soft sustained strings, gentle final cello phrase, calm aftermath, weight fading away` | 84 | 130 s |
| capa-7-contraste-maya | listening only | same moment as capa-1, COLOR = contraste | 100 | 60 s |

Every cue is ≥ its act span, so **no mix contains a loop seam**. Key: D
minor throughout (the approved air's key; the closure resolves within it).
Seeds 5101–5107 are echoed for audit; the DiT sampler is stochastic, so equal
seeds do NOT reproduce audio. All cues at −18 LUFS-I post-generation
(measured: −17.98 … −18.02).

## Mixes (T3) — `tools/music_mix.py`, profile envelope

`--duck-db 6 --duck-attack-ms 15 --duck-release-ms 600 --duck-ratio 5.0
--music-gain-db -10.46`
(ratio 5.0 is the profile's declared value, the tool default 10 was NOT
used; the bed values are the profile's mandatory rule v2, below). Duck
thresholds derived per act from the narration's gated loudness (full
derivations in `evidence/mix-capas-results.json`). Independent measurement:
ffmpeg ebur128 on the output files (the tool's own report is not the
evidence).

**Bed level rule (operator, 2026-12-17, v2, MANDATORY):** the bed must sit
**50% below the voice at any moment**. Implemented with both knobs so the
rule holds under any mixer mechanism:

- `bed_db: -6` — the duck target during speech = voice − 6.02 dB = 0.5× the
  voice (20·log₁₀(0.5)).
- `music_gain_db: -10.46` — a static ceiling on the WHOLE bed (×0.5 of the
  prior −4.44 rule), applied before ducking, pauses included; it lands the
  bed ≈ 0.23× the voice — under the 50% ceiling with ≈ 6.7 dB of margin,
  because a dense orchestral bed masks and reads louder than its RMS.

Verified A/B on a pure-silence pause window (340.6–342.0 s, bed only):
bed-alone loudness went **−31.6 → −37.4 LUFS** (Δ −5.8 dB ≈ 50% lower
loudness), i.e. **voice − 19.4 dB** against the voice's −18.0 LUFS. The
voice sits at −18.0 LUFS-I; the full mix holds −18.0 LUFS-I under the
−1.0 dBTP ceiling (peaks −3.1 … −4.8 dBFS).

| Mix | Span | Duration | LUFS-I | Peak (dBFS) |
|---|---:|---:|---:|---:|
| capa-mix-prologo | 67.6 s | 67.669 s | −17.9 | −3.8 |
| capa-mix-act1-contexto | 150.4 s | 150.357 s | −18.0 | −3.2 |
| capa-mix-act2-escalada | 148.7 s | 148.736 s | −17.9 | −4.8 |
| capa-mix-act3-revelacion | 86.6 s | 86.613 s | −18.0 | −3.5 |
| capa-mix-act3-giro | 106.9 s | 106.837 s | −17.9 | −4.6 |
| capa-mix-epilogo | 128.3 s | 128.341 s | −18.0 | −3.1 |
| **mini-episodio-capas** (concatenated) | 688.5 s | 688.555 s | −18.0 | −3.1 |

Duration matches each span within 0.05 s. Loudness lands at −17.9/−18.0 LUFS-I
(target −18); the −1.0 dBTP ceiling never bound (peaks −3.8 … −4.6 dBFS). The
full-episode artifact is a concatenation of the six act mixes — the bed changes
at act boundaries BY DESIGN (one cue per act); the joins are honest bed
transitions, not seams within a cue.

## SHA-256 (first 16 hex; full in the files' dir listings)

Cues: capa-1 `ee66fa430f4d48bd…` · capa-2 `90c260932739a952…` · capa-3
`a0d3cb91a2eacb66…` · capa-4 `70ee43bf6828660c…` · capa-5
`52952b1344985f47…` · capa-6 `40b40a594d8d08f7…` · capa-7
`0c2d7b5b15d8a753…`
Mixes: prologo `cfb047bd305b314e…` · act1 `b023cd6a17d05517…` · act2
`d396e35ea455cc3a…` · revelacion `41a02616b918b9dd…` · giro
`5d9a889df4fc6550…` · epilogo `688ffb9366339ae5…` · full
`6aa46956c052dfc5…`

## Open questions for the operator (ear + catalog decisions)

1. **Does the color read?** capa-7 vs capa-1 (same air, same moment,
   different chapter flavor): distinct enough to mark a chapter, or too
   subtle? If too subtle, the color layer needs stronger levers.
2. **Does the moment read across acts?** Listen to `mini-episodio-capas.wav`:
   does the bed feel like ONE channel air changing per act, or six unrelated
   songs?
3. ~~**−4 dB under the voice:** right depth?~~ **RESOLVED 2026-12-17 (v2):**
   the operator required the bed 50% below the voice at any moment —
   implemented as `bed_db: -6` + `music_gain_db: -10.46` (see the bed level
   rule above). Final ear check on the regenerated sample pending.
4. **BPM band vs slow moments:** this test kept every moment inside the
   approved 84–104 band (the earlier `filtro-pausa` used 66 BPM, outside it).
   If sad/pause moments should sit BELOW the band, that is a catalog
   amendment for `epica-estridente.yaml` — an operator decision, not made
   here.
5. **CTA bed:** the epilogue mix carries closure+CTA (128.3 s) on the
   cierre cue. If the CTA deserves its own bed (or silence), that is a
   scene-layer decision.

## Reproduce

```bash
python3 ace_capas_demo.py   # GPU exclusive; boots/warms/stops the backend
python3 mix_capas.py        # spans -> mixes -> concat -> measurements
```

Per repo rule 11 (`tests/e2e/*/evidence/` is gitignored), the run products —
the cue and mix wavs and both results JSONs — live in `evidence/` on disk and
are NOT committed; the committed assets are the two scripts and this README.