# La Peste Negra — music plan (three-layer, per workers/music.md)

The bed is composed per cue at generation time: **channel AIR + chapter COLOR
+ scene MOMENT** (operator rule). The air is the channel constant; the color
and moment make this chapter distinct. Bed level rule v2 at the mix
(`--duck-db 6 --music-gain-db -10.46`, attack 15 / release 600 / ratio 5.0) —
the bed sits 50% below the voice at any moment. Cue lengths are ≥ the measured
narration act spans (P2 joined 1955.58 s; per-moment spans from the fragments
manifest), so the mix has NO loop seam.

## Layer 1 — AIR (channel constant: epica-estridente, verbatim approved cue G)

> epic strident striking emotional cinematic underscore, piercing high string
> accents and staccato swells, a crying solo cello and violin melodic motif
> that leads and soars with raw emotion, dramatic dynamic swings from whisper
> quiet to huge fortissimo peaks, bold brass fanfare stabs, cinematic
> percussion hits, rising dissonant emotional tension, strong from the first
> second, instrumental background music, no lyrics, no vocals, no medieval
> instruments, no hurdy-gurdy, no folk instruments

## Layer 2 — COLOR (Peste Negra chapter; the funereal/dirge weight this
## chapter has carried since the typology work — Bathory is the gothic-noble
## menace, the Black Death is the funeral train)

> , a funereal dirge weight, slow processional grief carried by the low
> strings, mournful dread as if a vast funeral train passes beneath the
> melody, mass-grave solemnity, heavy somber weight pressing through every
> dynamic swing

(Forbidden respected: no medieval/folk instruments, no hurdy-gurdy, no vocals,
no soft pads at peaks.)

## Layer 3 — MOMENT (one cue per scene function; AIR + COLOR + moment suffix)

| # | Act / scene | Moment | BPM | Key | Length | Span |
|---|---|---|---:|---|---:|---:|
| 1 | prologue (hook) — impact: death arrives on the galleys | impact | 100 | D minor | ≥ 201.2 s | lines 1–23 |
| 2 | act1 (context) — Caffa, the routes, the voyage | held | 88 | D minor | ≥ 411.8 s | lines 24–74 |
| 3 | act2 (runway) — 1348, panic, failed medicine, quarantine | escalation | 96 | D minor | ≥ 432.3 s | lines 75–125 |
| 4 | act3 (escalation) — flagellants, pogroms, the bulls | violence | 104 | D minor | ≥ 247.5 s | lines 126–153 |
| 5 | act3 (reveal) — Yersinia, the hidden mechanism unveiled | cold unveiling | 90 | D minor | ≥ 141.0 s | lines 154–169 |
| 6 | act3 (turn) — the frozen north, the wave exhausting itself | vast cold turn | 86 | D minor | ≥ 69.7 s | lines 170–177 |
| 7 | epilogue (consequences) — 30+ million, the Danza Macabra, the open question | closure | 84 | D minor | ≥ 453.2 s | lines 178–228 |

BPM inside the approved band 84–104 (the moment shifts density/dynamics, never
tempo outside the band). Key D minor (the air's key; the closure resolves
within it). Act 3 splits at its declared scene functions (escalation/reveal/
turn in the segment file), mirroring the Bathory structure. The epilogue is
the only soft moment, per the channel tension curve.

## Generation

ACE-Step via the wrapper lifecycle (exclusive GPU; boot → warm → generate →
shutdown). One job per cue, caption = AIR + COLOR + moment, `lyrics` empty,
instrumental, loudness left to the mixer (postprocess to −18 LUFS). Seeds
5701–5707 echoed for audit (stochastic — not reproducible). Then
`tools/music_mix.py` lays each cue under its act span at rule v2; per-moment
mixes concatenate into `peste-musica.wav`.
