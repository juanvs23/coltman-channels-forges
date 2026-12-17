# musica-por-capas — three-layer bed test (air + color + moment)

**Verdict: PENDING OPERATOR — by ear.** The layered captions generated, the
per-act mixes landed at the channel's declared bed depth, and every measured
guarantee held; whether the color layer reads and whether −4 dB sits right
under the voice is an ear decision, not a measurement.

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

`--duck-db 4 --duck-attack-ms 15 --duck-release-ms 600 --duck-ratio 5.0`
(ratio 5.0 is the profile's declared value; the tool default 10 was NOT used).
Duck thresholds derived per act from the narration's gated loudness
(0.0637–0.0796; narration references −16.98 … −18.92 LUFS; full derivations
in `evidence/mix-capas-results.json`). Independent measurement: ffmpeg
ebur128 on the output files (the tool's own report is not the evidence).

| Mix | Span | Duration | LUFS-I | Peak (dBFS) |
|---|---:|---:|---:|---:|
| capa-mix-prologo | 67.6 s | 67.669 s | −17.9 | −4.1 |
| capa-mix-act1-contexto | 150.4 s | 150.357 s | −18.0 | −3.8 |
| capa-mix-act2-escalada | 148.7 s | 148.736 s | −17.9 | −4.6 |
| capa-mix-act3-revelacion | 86.6 s | 86.613 s | −17.9 | −4.6 |
| capa-mix-act3-giro | 106.9 s | 106.837 s | −17.9 | −4.0 |
| capa-mix-epilogo | 128.3 s | 128.341 s | −17.9 | −3.8 |
| **mini-episodio-capas** (concatenated) | 688.5 s | 688.555 s | −17.9 | −3.8 |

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
3. **−4 dB under the voice:** right depth, or does the bed disappear / fight?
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