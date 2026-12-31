# El Umbral — Editorial & Audio Benchmark (2026-12-28)

**Scope:** real transcription (`faster-whisper small`, Spanish, CPU `int8`) + `ffmpeg ebur128` acoustic profiling of 4 operator-supplied WAV references in `/home/juanvs23/Descargas/`, combined with structural analysis of *The Twilight Zone / La Dimensión Desconocida* (Rod Serling) and sibling channel `channels/pasado-oscuro/profile.yaml`.

**Raw evidence:** `evidence/transcripts.json` and extracted WAV slices (gitignored).

## Quantitative Comparison

| Reference | Duration | Opening WPM | Midpoint WPM | Closing WPM | LUFS (open / mid / close) | LRA (LU) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| `Noviembre Nocturno` (Krampus) | `35.3 min` | `63.3` | `116.0` | `67.5` | `-21.9 / -22.1 / -21.9` | `5.9–12.1` |
| `Terror para No Dormir` Vol. 55 | `31.9 min` | `132.0` | `132.7` | `119.5` | `-27.4 / -29.6 / -29.1` | `4.7–6.4` |
| `Archivos del Más Allá` (Maracaibo) | `38.0 min` | `100.3` | `78.0` | `2.5` (outro tail) | `-15.9 / -14.4 / -12.6` | `9.3–14.5` |
| `Nuestro Insólito Universo` (Huevo) | `5.3 min` | `99.8` (full) | — | — | `-21.1` (full) | `7.6` |

## What Each Reference Teaches `El Umbral`

### 1. *Noviembre Nocturno* (Krampus)
- **Keep:** sustained dark cinematic atmosphere, evocative imagery, unhurried breath before heavy turns, warm/enigmatic host brand sign-off at the very end.
- **Drop:** ultra-slow literary openings (`63.3 WPM`) that risk YouTube retention decay.

### 2. *3 Historias de Terror para No Dormir* Vol. 55
- **Keep:** direct second-person intimacy and conversational pacing (`120–133 WPM`), zero academic jargon.
- **Drop:** long housekeeping intro begging for likes/emails/emojis before the story begins.

### 3. *Archivos del Más Allá* (La Casa Poseída de Maracaibo)
- **Keep:** immediate dramatic question at `0:00` (*"¿Ha entrado usted en una casa embrujada...?"*), radio-drama theatricality, scene-driven characters, punchy moral kicker at the end (*"...se paga en la tierra"*).
- **Drop:** long comedic/everyday dialogue detours that drain suspense.

### 4. *Nuestro Insólito Universo*
- **Keep:** **brand bumper placed AFTER the opening hook**, never before (hook captures the listener with the mystery first, *then* delivers the short spoken signature sting).
- **Drop:** journalistic/encyclopedic tone (*Life*, *United Press*, *Albert Einstein*) — that register belongs to a documentary, not `El Umbral`.

### 5. *La Dimensión Desconocida* (*The Twilight Zone*, Rod Serling)
- **Core DNA for `El Umbral`:**
  1. **Ordinary World → Liminal Threshold (Opening Narration):** strips away everyday logic in a few crisp lines (*"entre la luz y la sombra"*), zero academic citations, zero apologies.
  2. **Brand Signpost / Intro Hook:** short spoken signature right after the prologue hook.
  3. **In-world Crucible (3 Acts):** ordinary protagonist trapped inside a myth, anomaly, or terror rule — **no** meta-commentary (*"en esta variante"*, *"fuentes secundarias"*, *"cualquier video corto"*).
  4. **The Twist:** ironic or tragic reversal tied to a human flaw (pride, guilt, fear, denial).
  5. **Moral Echo (Closing Narration, 25–45 s):** steps back to name the universal truth inside the fiction — a haunting fable, not a lecture.

## Resulting `El Umbral` Editorial Formula

1. **0:00–1:15 · Prólogo / Hook (100% diegetic):** direct question or sensory rule of terror, zero sources/dates/claims read aloud.
2. **1:15–1:22 · Intro Hook / Bumper:** `bumper_intro_hook.jpg` + short Guardián del Umbral signature line (modeled on *Nuestro Insólito Universo* + Rod Serling).
3. **Act I · Lo cotidiano y la grieta:** vivid setting + concrete characters + the first wrong detail.
4. **Act II · La escalada / La condena:** dramatized turning point, rising terror bed (`low-drone-tension` + silence).
5. **Act III · El encuentro y el giro:** climax using shadow-theater `RGBA` layers (`char-silbon` 3 poses, `char-dog-tizoco`, `char-lantern-branch`, `char-llanero`) + CC0 whistle.
6. **Epílogo · Sentencia del Umbral (30–45 s):** universal parable echo + calm return to the doorway.
7. **Music law:** pure dark terror/tension (`low-drone-tension`, `dark-ambient-llano`, sparse `whistle-drone-bed`, intentional silence) — **never** melodic folkloric beds (`folklore-night-minimal` banned from horror episodes).
8. **Sources / claims law:** real folklore citations and verification locators live exclusively in `sources/` and the YouTube description — never spoken inside the story.
