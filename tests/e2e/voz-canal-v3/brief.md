# Voice-design brief — Pasado Oscuro narrator v3 (natural Ming candidates, no pitch-derive)

**Pass:** `voice-music-catalog` continuation. **Operator directive 2026-12-17:**
change the Pasado Oscuro channel voice using the reference MP3 as the
*character* basis — not a clone of that speaker, not his identity. The v2
candidates (`tests/e2e/voz-canal-v2/`) were **rejected**: they sounded stuck in
a funnel / like a damaged speaker, and the cause was the −6 st `asetrate`
pitch-derive (it resamples formants, which is the artifact). **This pass does
no pitch-derive, no asetrate, no time-stretch of anything.** Voices are designed
naturally, cloned, rendered, measured, and the achieved character is reported
honestly — including the gap to the reference.

## Reference character (the design basis, measured — not imitated)

From `tests/e2e/voz-canal-v2/README.md` § T1 (method: librosa pyin F0 50–400 Hz,
spectral centroid, faster-whisper `small` es CPU int8), **re-verified this pass**
on the opening window (`reverify_ref.py` → `evidence/reverify-ref.json`: 77.6 Hz,
10.6 st, voiced 0.744, centroid 2153 Hz — matches the recorded 77.6 / 10.6 /
0.745 / 2158 within noise). The reference is the *trait family* to design toward,
never a clone source and never described as a speaker to match.

| Trait | Reference (open/mid/late) | Current voice (`storyteller_grave`) |
|---|---|---|
| F0 median | 77.6 / 78.5 / 80.3 Hz (≈ 79) | 94.4 Hz |
| F0 span p10–p90 | 10.6 / 12.1 / 11.1 st (≈ 11) | 6.5 st (flat — the "too calm" complaint) |
| Voiced ratio | 0.75 / 0.78 / 0.75 | 0.64 |
| Spectral centroid | 2158 / 2180 / 2289 Hz (≈ 2200, dark) | 2359 Hz |
| Articulation | 168 / 165 / 178 wpm | 173 wpm (pace is not the gap) |

**Design consequence:** target a lower zone, darker timbre, chest weight, strong
close-mic presence, crisp-but-warm diction, grave documentary pace, and a
**wide expressive contour — explicitly not flat/monotone** (the current voice's
6.5 st flatness is what the operator rejected as "too calm").

## Hard constraint, stated before any render

Ming's natural Spanish "grave" VoiceDesign lands **≈ 160–188 Hz** median in this
runtime regardless of brief wording (v2 attempt 1: 171/179/188; attempt 2 raw:
182/164/160; the catalog's own designed graves read 156–195 Hz on their refs).
The reference is ≈ 79 Hz. **A natural Ming design will not reach 79 Hz.** This
pass does not paper over that with pitch-shifting. It designs for the maximum
natural depth/darkness/presence Ming can produce from the brief, renders,
measures the actual F0/span/centroid, and reports the depth gap plainly. If the
natural result sits well above the reference depth, that is stated and the
operator decides (accept the designed character, or explore another route).

## Original identity — how the briefs are written

The briefs describe **traits only** — age, weight, zone, darkness, resonance,
diction, pace, contour, language. They never say "sounds like the reference
narrator", never name the reference, and use no reference audio as a clone
source. Wording is terse Spanish (the `instruct` Ming consumes), modelled on the
catalog's designed-grave phrasing (`narrador-terror`: "Hombre de 60 años, voz
grave y rasposa, ritmo lento, narrador de terror, español neutro."). Contour
width and spacing also live in render direction (emotion dial + `instruct`);
the design brief carries what a timbre can carry: zone, darkness, weight,
resonance, diction, pace, and an explicit "wide, expressive, never monotone"
contour demand.

## The three design descriptions (Spanish — the text passed to `voice-forge design`)

One axis each, per the operator's suggested spread: **A weightier/older,
B darker/rougher, C more resonant/projected.** All three keep the shared base:
deep dark resonant male voice, close-mic presence, crisp-but-warm diction, grave
documentary pace, wide expressive contour, neutral Spanish.

- **A — weightier / older** (seed 1610):
  "Hombre de 65 años, voz muy grave y profunda, peso de pecho, oscura y
  resonante, cercana al micrófono, dicción nítida y cálida, ritmo pausado de
  narrador documental, matices amplios y expresivos, nunca monótona, español
  neutro."
- **B — darker / rougher** (seed 1620):
  "Hombre de 50 años, voz oscura y rasposa, muy grave, fondo de pecho, presencia
  cercana al micrófono, dicción clara y cálida, ritmo lento y grave, contorno
  dinámico amplio y expresivo, español neutro."
- **C — more resonant / projected** (seed 1630):
  "Hombre de 45 años, voz grave, amplia y resonante, profunda y oscura, cercana
  al micrófono, dicción nítida y cálida, ritmo pausado de documental, dinámica
  amplia y expresiva, español neutro."

**Design call.** Each was generated with `voice-forge design --candidates 3
--seed <base> --pick 0`: a reproducible 3-seed field per brief (seeds base,
base+1, base+2), registering **candidate 0** (the seed base) as the temporary
render handle. The field is reproducible — re-running the same command with
`--pick 1` or `--pick 2` regenerates the identical field and registers that
candidate. Ming variance is real and documented (v2: a re-run lands elsewhere);
a fixed seed makes this pass's draws repeatable.

**Preview text** (the neutral line each candidate speaks while being designed;
same passage as v2 for comparable reference clips):

> "En el silencio de la noche, el viento recorre las calles vacías del pueblo.
> Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
> la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
> él a estas horas, y sin embargo el camino parece esperar a alguien."

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (v3 pure-myth), emotions as in
the v2 pass (`evidence/renders/guion-cand-*.yaml` there):

1. **Hook (L1, no emotion):** "Castillo de Csejte. Mil seiscientos diez. La
   condesa recibe a una joven, y esa joven no sale nunca."
2. **Escalation (L13, angry 0.3):** "Dicen que se baña en la sangre de las
   muchachas, para no envejecer. Eso lo cuenta el pueblo."
3. **Reveal (L20, angry 0.12):** "¿Qué fue esa mujer de verdad? ¿La condesa de
   Csejte, o la vampiresa?"

## Rendering

The three lines are rendered through **IndexTTS-2.5 cloning** each designed
voice (`VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts`), the same
engine and the same three lines as v2, so the only change from v2 is the absence
of the pitch-derive. Fragments rendered per line (`render --fragments --trim`),
then joined with each line's authored `pause_after_ms` (`join`). Mastering
default −18.0 LUFS (matches the current voice's render; the reference bed's
−23.5 LUFS is a mastering difference, not a voice trait).

## Measured results

Method identical to the v2 pass (`measure.py`: librosa pyin F0 50–400 Hz, spectral
centroid, faster-whisper `small` es CPU int8; `diagnose_f0.py` /
`diagnose_subeq.py` for the contour check). Raw numbers:
`evidence/candidates-measured.json`, `evidence/diagnose-f0.json`,
`evidence/diagnose-subeq.json`. **No pitch-derive, no asetrate, no time-stretch —
every number below is a raw natural render.**

### Rendered lines (the operator's ear hears these)

Robust span = p90–p10 of voiced frames ≥ 80 Hz. These renders sit at a 160–186 Hz
median and carry negligible sub-80 Hz energy (≤ 0.19 %, `diagnose-subeq.json`), so
any voiced frame below 80 Hz is a pyin octave error, not real pitch; the robust
span excludes it. cand-B's raw joined span read 23.81 st purely from such
octave-error frames on its two angry lines (p10 → 66 Hz); its robust span (13.2 st)
is the honest contour.

| Trait | Reference (T1, re-verified) | Current (`storyteller_grave`) | **A** weighty/old | **B** dark/rough | **C** resonant/proj |
|---|---|---|---|---|---|
| F0 median (Hz) | ≈ 79 | 94.4 | 178.2 | 160.6 | 185.5 |
| F0 span p10–p90 (st, robust) | ≈ 11 | 6.5 | 13.28 | 13.2 | 12.6 |
| Spectral centroid (Hz) | ≈ 2200 | 2359 | 2577 | 2077 | 2936 |
| Articulation (wpm) | 165–178 | 173 | 169.7 | 156.3 | 171.3 |
| ASR coverage (strict) | — | — | 0.878 | 0.857 | 0.857 |
| **Depth gap vs reference** | — | +15 Hz | **+99 Hz (≈ +14 st)** | **+82 Hz (≈ +12 st)** | **+107 Hz (≈ +15 st)** |

### Designed reference clips (raw Ming preview — timbre/zone read)

| Trait | A | B | C |
|---|---|---|---|
| F0 median (Hz) | 177.2 | 178.2 | 173.1 |
| F0 span p10–p90 (st) | 13.2 | 10.38 | 12.26 |
| Spectral centroid (Hz) | 2302 | 2307 | 2600 |
| Voiced ratio | 0.585 | 0.694 | 0.679 |

### Reading, honestly

1. **The depth gap is real and large.** All three render at 160–186 Hz — a full
   octave or more (≈ 12–15 st) **above** the ≈ 79 Hz reference. This confirms the
   hard constraint: Ming's natural Spanish "grave" ceiling (≈ 160–188 Hz) is
   structural; no brief wording or seed in this runtime reaches the reference
   depth. Nothing was pitch-shifted to hide it.
2. **The contour is a genuine win.** All three render at 12.6–13.3 st p10–p90 —
   **wider than the current voice (6.5 st, the "too calm/flat" complaint) and wider
   than the reference (≈ 11 st).** The "wide, expressive, never monotone" demand was
   met; the flatness that was rejected is fixed by construction.
3. **B is closest to the reference character.** The "dark/rough" axis produced the
   lowest pitch (160.6 Hz) **and** the darkest timbre (centroid 2077 Hz, below the
   reference's ≈ 2200) of the three — but it is still +82 Hz above the reference, its
   roughness triggered the pyin octave errors above (an analysis artifact, not an
   audio defect), and its articulation is slightly slow (156 wpm).
4. **A** (weighty/old): mid depth (178.2), widest contour (13.28), best coverage
   (0.878), good pace (169.7). **C** (resonant/projected): the projection axis raised
   pitch (185.5) and brightness (2936) — the opposite of depth.
5. **Coverage** is below the 0.90 pickable bar on all three, with the same ASR
   artifacts the v2 pass reported: «Csejte» misheard (Xeste/Xégite/Exégete), the
   spelled date heard as digits «1610», «vampiresa» → «vampireza». No word dropped,
   every line end arrived. Counting the digit-hearing as the date heard (v2's
   secondary read) would lift these to ≈ 0.92–0.94, but the strict bar is not met —
   same as v2. The operator's ear decides regardless.
6. **No funnel / damaged-speaker artifact.** Unlike v2 (−6 st asetrate), these are
   raw natural renders — no formant resampling. The rejected artifact is absent by
   construction; whether the natural timbre is pleasing is the ear's call.
7. **Voiced ratio** (secondary): the designed clips read 0.585–0.694 vs the
   reference's 0.76 — somewhat breathier / less sustained than the reference's
   full-voiced delivery.

## Handling

Candidates are generated with `voice-forge design`, registered **only** under
temporary slugs (`voz-v3-a/b/c`) so IndexTTS can clone them, rendered, measured —
and the temporary registrations are **removed** afterwards (catalog verified: 0
`voz-v3*` voices remain). **Nothing is adopted:** `pasado-oscuro` keeps
`narrator.voice: storyteller_grave` until the operator picks by ear. The
designed characters exist only as evidence wavs + recipes, re-registerable by
`add` when picked.