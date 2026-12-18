# Bathory — music plan (three-layer, per workers/music.md)

The bed is composed per cue at generation time: **channel AIR + chapter COLOR
+ scene MOMENT** (operator rule). The air is the channel constant; the color
and moment make this chapter distinct. Bed level rule v2 at the mix
(`--duck-db 6 --music-gain-db -10.46`, attack 15 / release 600 / ratio 5.0) —
the bed sits 50% below the voice at any moment. Cue lengths are pending the
narration act spans (rendering); each cue is generated ≥ its span (no loop
seam).

## Layer 1 — AIR (channel constant: epica-estridente, verbatim approved cue G)

> epic strident striking emotional cinematic underscore, piercing high string
> accents and staccato swells, a crying solo cello and violin melodic motif
> that leads and soars with raw emotion, dramatic dynamic swings from whisper
> quiet to huge fortissimo peaks, bold brass fanfare stabs, cinematic
> percussion hits, rising dissonant emotional tension, strong from the first
> second, instrumental background music, no lyrics, no vocals, no medieval
> instruments, no hurdy-gurdy, no folk instruments

## Layer 2 — COLOR (Bathory chapter; inside the air's rules, distinct from
## Black Death's funereal/dirge weight — Bathory is gothic noble menace)

> , a colder gothic weight, noble menace and predatory gravity in the low
> strings, cold dread beneath the melody as if the house is watching, solemn
> and menacing

(Forbidden respected: no medieval/folk instruments, no hurdy-gurdy, no vocals,
no soft pads at peaks.)

## Layer 3 — MOMENT (one cue per act moment; AIR + COLOR + moment suffix)

| # | Act / scene | Moment | BPM | Key | Length |
|---|---|---|---:|---|---|
| 1 | prologue (hook) — impact | `, strong and dramatic from the first second, huge fortissimo brass fanfare stabs, powerful cinematic percussion hits, urgent driving ostinato, a shocking revelation or a monster unveiled, intense climactic energy` | 100 | D minor | ≥ span |
| 2 | act1 (context) — held | `, held and present beneath the story, steady low-string ostinato at low activity, breathing space between phrases, watchful and restrained, the tension waiting under the surface, no big hits yet` | 88 | D minor | ≥ span |
| 3 | act2 (runway) — tension | `, rising pressure and mounting tension, tightening ostinato, staccato string swells climbing, muted percussion building, pressure rising toward a breaking point, urgent and driving` | 96 | D minor | ≥ span |
| 4 | act3 reveal — sad grief | `, a slow heavy moment of grief, the crying solo lead over sustained low strings, restrained sorrow carried by the melody, tension held underneath, sparse percussion, slow breathing weight` | 84 | D minor | ≥ span |
| 5 | act3 turn — angry/violent | `, a violent turn, abrupt fortissimo hits, angry driving energy, brass stabs and percussion slams, the situation breaks open, strident and forceful` | 104 | D minor | ≥ span |
| 6 | epilogue — closure | `, a quiet closure, the only soft moment, the melody settling into a slow resolved cadence, soft sustained strings, gentle final cello phrase, calm aftermath, weight fading away` | 84 | D minor | ≥ span |

BPM inside the approved band 84–104 (the moment shifts density/dynamics, never
tempo outside the band). Key D minor (the air's key; the closure resolves
within it). Act 3 splits into reveal (sad) + turn (angry) per its scene
functions (context/escalation/reveal/turn), mirroring the Black Death structure.

## Generation (when narration spans are in)

ACE-Step via the wrapper lifecycle (exclusive GPU; boot → warm → generate →
shutdown). One job per cue, caption = AIR + COLOR + moment, `lyrics` empty,
instrumental, loudness left to the mixer (postprocess to −18 LUFS). Seeds
echoed for audit (stochastic — not reproducible). Then `tools/music_mix.py`
lays each cue under its act span at rule v2; per-act mixes concatenate.