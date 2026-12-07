# E2E · what the audio model answers to: controls, punctuation, tags

## What this run proves

Which levers of the voice model (Ming-3.0-tts 0.5B, through the audio.cpp runtime)
move the **pace**, the **pauses** and the **delivery**, measured on one paragraph
with the same voice and seed. It does **not** prove that anything *sounds* better:
nobody listened, and the WAVs are for the operator.

## Date

2026-12-07.

## Scope

The 31-word third paragraph of the chapter-2 hook, voice `lucia-grave`, the CUDA
backend, the runtime's CLI called directly (`evidence/run.py`). 24 renders of 3–5 s.
Internal silences are counted at 120 ms or more inside the speech.

## What the model offers (official control reference and the runtime's source)

- **Templates, exclusive**: plain `TTS`, `BASIC` (structured `speed`, `pitch`,
  `volume`), `EMOTION`, `FREEFORM` (a natural-language instruction), `VOICE_DESIGN`,
  `DIALECT`, `IP`. voice-forge used only plain and freeform.
- **Inline tags** in the text, reaching the model unchanged: `[Breathing]`,
  `[Sigh]`, `[Uhm]`, `[Laughter]`, `[Cough]`, surprise and question sounds.
- **Request options**: `guidance_scale` (default 2.0), `sigma` (0.25), `temperature`
  (0.0), `seed`.
- The documented freeform examples are in **English** ("Speak in a warm, intimate
  storytelling voice, unhurried."); voice-forge sent Spanish words.

## Results

### 1. No instruction or control brings the pace down by more than 7%

| Variant | words/min |
| --- | --- |
| plain text | 197 |
| structured `speed` slow (Chinese value) | 188 |
| structured slow + low pitch | 196 |
| structured slow (English schema) | 190 |
| structured emotion "sad" | 189 |
| freeform "warm, intimate storytelling voice, unhurried" | 183 |
| freeform "narrate slowly and gravely, pausing at every comma…" | 191 |

### 2. **Punctuation is what gives the pauses** (the operator's hypothesis, confirmed)

| Text | words/min | silences | silence total | each |
| --- | --- | --- | --- | --- |
| original (3 commas, 2 full stops) | 197 | 4 | 1.20 s | 0.16–0.40 s |
| **no punctuation at all** | **209** | 3 | 0.84 s | |
| many short sentences (the telegram) | 183 | 7 | 2.28 s | 0.14–0.44 s |
| **connected, a comma at every breath** | **174** | **9** | **2.58 s** | 0.22–0.42 s |
| commas and ellipses | 169 | 8 | 2.54 s | 0.14–0.44 s |
| semicolons | 184 | 5 | 2.00 s | one of 0.64 s |
| dashes | 204 | 5 | 1.84 s | 0.32–0.40 s |
| a new line between sentences | 211 | 3 | 0.98 s | **no pause added** |
| two new lines | 197 | 4 | 1.24 s | no change |

The comma-rich connected text gets **more** silence than the telegram, in two
sentences instead of six: a comma costs roughly 0.2–0.4 s, like a full stop. So a
slow, breathing delivery does not need fragmenting; it needs commas where a person
would breathe. The range, no punctuation to commas and ellipses, is 209 to 169 wpm.

### 3. Tags, temperature, guidance

| Variant | Result |
| --- | --- |
| `[Breathing]` between sentences | +0.2 s of speech: something was added; audibility unknown |
| `[Sigh]` mid-sentence | +0.7 s of speech: something was added; audibility unknown |
| `temperature` 0.4 (default 0) | slower (168 wpm), 2.9 s of silence, pitch variability **47.7 Hz** against 40.6: the one lever that moved the *delivery* |
| `guidance_scale` 3 and 4 | no change in pace or pitch variability |
| `sigma` 0.5 | **identical output** to the default: the option has no effect |

## The "telegram"

The 6-line `cortas.wav` the operator liked for its timing and spacing was written by
the author as a length test, not taken from the pipeline. The real chapter is not a
telegram: 166 sentences of 18.2 words on average, 7% of 6 words or fewer, 5.7
connectors per 100 words. It has the opposite fault: **26% of its sentences have 25
words or more**, with too few commas to breathe.

## Consequence

Pace is the sum of three levers, all measured: **punctuation** (209 to 169 wpm),
the **pauses between lines** (`pause_after_ms`, already written by the segmenter) and
a **time-stretch** (`tempo`, added to voice-forge 0.20.0: 140 wpm on the real
chapter). A connected text of this paragraph's kind at 174 wpm with `tempo 0.8` is
about 139 wpm, the design.

The pace follows the **density of marks** (commas, full stops, ellipses per word):

| Text | marks per word | words/min |
| --- | --- | --- |
| no punctuation | 0.00 | 209 |
| the original (one mark every ~8 words) | 0.13 | 197 |
| the telegram (one every ~4 words) | 0.26 | 183 |
| connected, commas at each phrase (one every ~3 words) | 0.30 | 174 |

About 12 wpm less per 0.1 marks per word. An earlier draft of this report proposed
"a comma every 6 to 10 words"; the numbers above refute it, because that density
is the original's 197 wpm.

Rule applied to the writer's craft on 2026-12-07 (`craft/prose.md`, `craft/prose-prompt.md`,
`agents/segmenter`), pending the operator's ear on the numbers: *punctuate for the ear: a
comma at every phrase boundary, about one mark every 3 to 4 words, a full stop
where the thought ends, no sentence over about 22 words; a comma is a pause of
0.3 s, a new line is none.* Density and `tempo` trade against each other (less
punctuation needs a lower tempo), so the rule and the tempo are chosen together.
Both must be listened to before they are law.

## Not measured, honestly

- Whether tags, `temperature` or any instruction sound better. The WAVs are in
  `/mnt/1TB/IA/voice-forge/out/model-ab/` (`P3-breathing`, `P4-sigh`, `E3-temp04`,
  `C1-comas-conectado`, `C4-comas-y-suspensivos`, `P1-muchos-puntos`) for the
  operator's ear.
- Other voices or paragraphs; one seed.

## Evidence

- `evidence/run.py` — the harness (it calls the runtime's CLI directly; the paths
  are this machine's).
- The WAVs stay outside the repository.
