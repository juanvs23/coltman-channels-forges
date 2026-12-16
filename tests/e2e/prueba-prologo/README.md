# Prueba-prologo — fresh prologue, script + narration only

**Verdict: PENDING OPERATOR.** The script + narration pass (T1–T3) generated
no music, no images and no render; the `music`/`visual` fields in
`segmented.yaml` there are intent for continuity only. A follow-up pass added
background-music example cues under the opening excerpt for the direction
choice (see "Music examples (operator choice)" below) — still no full
composition, no images and no video this pass. A later follow-up delivered a
fifth cue (E), the operator-selected B+C hybrid; a still later one delivered
a sixth cue (F), the operator's new epic-tense NON-medieval direction that
supersedes the medieval beds (E/B); and a seventh cue (G), the operator's
refined EPIC-STRIDENT-STRIKING-EMOTIONAL direction built on F's
orchestral-tension base (still non-medieval).

| Artifact | Where |
|---|---|
| Segmented script (source of truth) | `segmented.yaml` |
| Plain line index | `lines.yaml` |
| T1 brief (size math, locators, ramp) | `brief.md` |
| Delivered narration (evidence, gitignored) | `evidence/prologo-limpio.wav` |
| Per-line fragments + manifest (evidence) | `evidence/fragments/` |
| Guion fed to the voice socket (evidence) | `evidence/guion.yaml` |

## Second-by-second anatomy map (delivered audio)

Line ranges from the fragments manifest (fragment durations + the
`pause_after_ms` placed between lines by `join`).

| Beat | Lines | Delivered span | Landmark |
|---|---|---|---|
| 0–5 s image + anchor fact | 1 | 0.0–5.5 s | Castle night; Csejte + 1610 anchor (`c-redada`, place/date only) |
| 5–15 s question lock | 2 (3 closes the beat) | 6.1–11.8 s (13.0–18.2 s) | «¿Cuántas entraron… y cuántas salieron vivas?» — statable, unanswerable |
| 15–30 s promise delivered + loop opened | 4–5 | 19.0–35.2 s | One woman commands the whole house; frontier castle, Long War (`c-frontera`) |
| 30–60 s first local payoff + escalation | 7–8 | 43.2–58.3 s | Payoff: no complaint had reached any authority before that year (`c-queja`). Escalation: serfs bound to the lord, judged in his own house (`c-siervos`, glossed in-line) |
| 60 s → exit sell-straight escalation | 9–22 | 59.1–170.9 s | Widowhood and sole rule (1575/1604), the palatino gloss, girls arriving, families hiding daughters, the vampiresa name, the night corridor, fear inside (`c-disciplina`), then the documents begin: spring-1610 order, notaries pueblo por pueblo, her surviving letters. Core mystery untouched: no numbers truth, no bath debunk, no conspiracy |
| Exit button into Act 1 | 23 | 171.7–177.7 s | Unresolved question over the sealed letters (`c-cartas`): teases the documents, pays nothing core |

## Measurements

- **Estimate vs delivered:** segmenter formula 417 words / 152 wpm =
  164.6 s speech + Σ pauses 18.4 s = **183.0 s (3.05 min)**. Delivered
  `prologo-limpio.wav` = **177.7 s (2.96 min)** — inside the 2.7–3.2 min
  window. Trimmed fragments sum 159.9 s of speech (≈156 wpm delivered
  articulation vs 152 assumed); the joined file carries no trailing
  pause after line 23.
- **ffprobe:** `pcm_s16le`, 48000 Hz, 1 channel, duration 177.694292 s,
  size 17,058,730 bytes.
- **Pause stats (manifest):** 23 pauses, min 600 ms, max 1200 ms,
  Σ 18,400 ms, mean 800 ms.
- **ASR whole coverage:** faster-whisper `small`, language `es`, run with
  `/mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python` on **CPU
  (int8)** — CUDA was attempted first and failed (host lacks
  `libcublas.so.12` for ctranslate2); reported honestly as CPU. Word
  overlap 407/417 = **97.6%**. Every line is heard, including the exit
  question verbatim. The misses are ASR-side proper-name/word-boundary
  errors: Csejte → «sette»/«execte», siervos → «ciervos»,
  vampiresa → «vampireza», «mal dicha» → «maldicha».
- **F0 spot (librosa pyin, per-fragment):** hook line 1 (neutral) median
  **90.1 Hz**; peak line 19 (angry 0.38) median **120.3 Hz** (+30 Hz —
  the ramp peak registers); exit line 23 (angry 0.22) median **92.8 Hz**
  (only +2.7 Hz over the hook — the button is carried by the words and
  the 0.8 s held pauses, not by pitch).
- **Ramp validation (scripted):** max |Δintensity| = 0.15 (≤ 0.25);
  angry max 0.38 (≤ 0.4); sad max 0.28 (≤ 0.3); axis switches only
  through neutral/low bridges (lines 9 and 15). Output in `brief.md`.
- **GPU (voice-forge, IndexTTS via `VOICEFORGE_ADAPTER=indextts` +
  `VOICEFORGE_SPEECH_ENGINE=indextts`, doctor-verified before use):**
  before up 7436 MiB free → after up 7339 MiB free → after warm
  2175 MiB free (IndexTTS host pid 2098734 using 5258 MiB) → after down
  7436 MiB free, used back to the pre-run 422 MiB. No unrelated process
  was touched (kwin, plasmashell, mpv unchanged throughout).
- **Hashes (sha256):**
  - `evidence/prologo-limpio.wav` —
    `2e626684e16d45673e9bf2be410425f5c1385120c5b37dd43c2cc6ca4df3cc10`
  - `segmented.yaml` —
    `45de4748be25db37b41ac51ff7247b8ce68e3559cb2740bd26974fa5ec7d5c57`

## Risks / operator notes

- Proper names ride banners, not the voice, by design (notaries,
  Thurzó); «Csejte» is spoken in lines 1 and 17 and ASR hears it loosely
  — worth an ear check on pronunciation.
- The exit button's pitch lift is small (+2.7 Hz); if the button feels
  flat, the fix is a higher angry intensity on line 23 within the ramp
  (Δ from line 22 allows up to 0.37), not a rewrite.
- Line 19's era-general attributed claim (`c-disciplina`) is the one
  record line phrased as daily fear inside the house; it is cited, but
  the operator may prefer it softer.

## Music examples (operator choice)

Seven fresh ACE-Step 1.5 cues — **90 s each**, instrumental
(`[Instrumental]` lyrics tag; pt backend + CPU offload, one process
generating serially — DiT ready on cuda + LLM ready; A–D in
10.7/9.2/9.2/9.2 s, E in 10.4 s, F in 12.0 s, G in 12.6 s; peak VRAM max
5.78 GB (E/F/G 5.62 GB), offload held it under the 8 GB card; GPU back to its
pre-run used-memory after each process exited; no unrelated process touched).
Generator scripts: `genera_ejemplos.py` (A–D), `genera_ejemplo_e.py` (E),
`genera_ejemplo_f.py` (F) and `genera_ejemplo_g.py` (G) in this directory;
captions + seeds also in `evidence/ejemplos/cues.json`. Raw cues kept in
`evidence/ejemplos/cues/`.

**Example E is the operator-selected hybrid.** After hearing B (epic
medieval strong) and C (tension ostinato), the operator chose a HYBRID of
the two as the prologue's background-music direction. E fuses both
mechanisms in ONE fresh ACE generation — a caption that carries B's frame
drums + deep taiko low hits + hurdy-gurdy drone edge + low wordless male
choir drone together with C's accelerating low-string heartbeat ostinato,
sparse piano stabs and rising dissonance underneath. It is deliberately
**not an amix of the B and C wavs**: the two beds have different structures,
so summing them produces mud; the fused mechanisms are baked into a single
new cue (seed 5505) instead.

**Example F is the operator's NEW direction: epic but tense, NOT
medieval.** After listening to E, the operator asked to strip ALL medieval
instrumentation (no hurdy-gurdy, no frame drums/taiko medieval, no
wordless male-choir drone) and keep the accelerating-pressure idea fused
with epic orchestral tension. F is one fresh ACE cue (seed 6606) whose
caption carries a low-string heartbeat ostinato that builds and accelerates,
deep brass swells, cinematic percussion hits, rising dissonant tension and
sparse low piano — with an explicit negative against medieval/folk
instrumentation. Per the operator this direction **supersedes the medieval
beds (E, and B by extension)**.

**Example G is the operator's REFINED direction after F: epic, strident,
striking — and it must influence EMOTIONS.** After listening to F, the
operator asked to push past tense background into music that pierces, grabs
attention and moves the chest, while staying non-medieval and building on
F's orchestral-tension base. G is one fresh ACE cue (seed 7707) whose caption
keeps F's base (cinematic percussion hits, rising dissonant tension, strong
from the first second, explicit no-medieval/no-folk negative) and adds the
emotional-strident mechanisms: **piercing high-string accents and staccato
swells**, a **crying solo cello/violin melodic motif that leads and soars**
(the emotional lead), **dramatic dynamic swings from whisper quiet to huge
fortissimo peaks**, and **bold brass fanfare stabs**. The emotional-lead
motif is caption intent — the ear verifies it on the listening pass.

Cues are rendered at 90 s so a single generation spans the whole excerpt —
no loop seam (this supersedes an earlier 60 s pass whose `-stream_loop`
seam at 60 s degraded a third of the excerpt). ACE's duration range is
10–600 s, so 90 s is the operator-specified ≥90 s with margin.

**Narration excerpt (same for all examples):** `evidence/ejemplos/narracion-90s.wav`
= first **90.000 s** of `evidence/prologo-limpio.wav` (span 0.000–90.000 s,
`ffmpeg -t 90`; 8,640,078 bytes). Note: line 13 starts at 89.4 s delivered,
so the excerpt tail carries only its first ~0.6 s — identical across
examples, so the A/B comparison is unaffected.

**Mixing (identical settings):** each raw cue loudness-matched pre-duck to
−18 LUFS by constant gain (v4 pattern: measure with `loudnorm`, gain =
−18 − input_i, passed as `--music-gain-db`), then `tools/music_mix.py
--duck-db 8 --duck-attack-ms 15 --duck-release-ms 600` (narration reference
−18.27 LUFS; duck threshold 0.043859 for every example). Because each cue
is exactly 90 s = the excerpt, `music_mix.py`'s `-stream_loop` takes a
single pass with **no seam**; final mixes are normalised to ~−18 LUFS
under a −1 dBTP ceiling.

| Ex. | Direction | Seed / BPM / key | Raw cue: integrated / TP | Gain to −18 | First-5 s RMS raw → after gain | Mix file (90.000 s, stereo 48 kHz) | Mix integrated / TP |
|---|---|---|---|---|---|---|---|
| A | Terror high-suspense | 1101 / 80 / D minor | −14.07 LUFS / −1.00 dBTP | −3.93 dB | −17.91 → −21.84 dBFS | `A-terror.wav` (17,280,078 B) | **−18.00 LUFS / −4.08 dBTP** |
| B | Epic medieval strong | 2202 / 100 / E minor | −13.64 LUFS / −0.61 dBTP | −4.36 dB | −18.49 → −22.85 dBFS | `B-epica-medieval.wav` (17,280,078 B) | **−18.01 LUFS / −3.90 dBTP** |
| C | Tension ostinato | 3303 / 90 / D minor | −15.98 LUFS / −1.00 dBTP | −2.02 dB | −28.91 → −30.93 dBFS | `C-tension-ostinato.wav` (17,280,078 B) | **−18.01 LUFS / −3.52 dBTP** |
| D | Dark ambient minimal (control) | 4404 / 60 / C minor | −17.03 LUFS / −0.99 dBTP | −0.97 dB | −50.04 → −51.02 dBFS | `D-ambient-oscuro.wav` (17,280,078 B) | **−17.99 LUFS / −1.85 dBTP** |
| E | Hybrid B+C (superseded by F per operator) | 5505 / 96 / E minor | −13.44 LUFS / −0.95 dBTP | −4.56 dB | −26.98 → −31.54 dBFS | `E-hibrido-bc.wav` (17,280,078 B) | **−18.00 LUFS / −3.71 dBTP** |
| F | **Epic orchestral tension, NOT medieval (operator's new direction)** | 6606 / 92 / D minor | −15.67 LUFS / −1.00 dBTP | −2.33 dB | −23.98 → −26.31 dBFS | `F-epica-tensa.wav` (17,280,078 B) | **−18.00 LUFS / −4.09 dBTP** |
| G | **Epic strident striking emotional, NOT medieval (operator's refined direction after F)** | 7707 / 96 / D minor | −12.78 LUFS / −1.00 dBTP | −5.22 dB | −20.05 → −25.27 dBFS | `G-epica-estridente.wav` (17,280,078 B) | **−18.00 LUFS / −3.99 dBTP** |

Raw cues (90.000 s each, 17,280,078 bytes): `cues/A-terror-raw.wav`,
`cues/B-epica-medieval-raw.wav`, `cues/C-tension-ostinato-raw.wav`,
`cues/D-ambient-oscuro-raw.wav`, `cues/E-hibrido-bc-raw.wav`,
`cues/F-epica-tensa-raw.wav`, `cues/G-epica-estridente-raw.wav`.

Captions (verbatim; also in `cues.json`):

- **A:** "high-suspense horror film underscore, dissonant string glissandi,
  detuned music-box figure, deep sub-bass pulse, swelling wordless choir
  shrieks, dark and strong from the first second, instrumental background
  music, no lyrics, no sung vocals, no melody"
- **B:** "epic medieval film underscore, frame drums and deep taiko low
  hits, hurdy-gurdy drone edge, low wordless male choir drone, driving
  string ostinato, powerful warlike pulse from the first second,
  instrumental background music, no lyrics, no sung vocals"
- **C:** "tense ostinato underscore, repeating low-string heartbeat pulse
  slowly accelerating, sparse piano stabs, rising dissonance, pressure
  without melody, instrumental background music, no lyrics, no vocals"
- **D:** "dark ambient underscore, low root drone, sparse detuned piano
  notes, cold wind texture, quiet menace, minimal instrumental background
  music, no lyrics, no vocals"
- **E:** "dark epic medieval-ostinato film underscore, frame drums and
  deep taiko low hits, hurdy-gurdy drone edge, low wordless male choir
  drone, a repeating low-string heartbeat ostinato pulse that accelerates as
  it goes, sparse piano stabs, rising dissonance underneath, dark epic
  building pressure, strong from the first second, instrumental background
  music, no lyrics, no sung vocals"
- **F:** "epic cinematic orchestral tension underscore, low string
  ostinato building and accelerating like a heartbeat pulse, deep brass
  swells, cinematic percussion hits, rising dissonant tension, sparse low
  piano notes, dark epic pressure, strong from the first second,
  instrumental background music, no lyrics, no vocals, no medieval
  instruments, no hurdy-gurdy, no folk instruments"
- **G:** "epic strident striking emotional cinematic underscore, piercing
  high string accents and staccato swells, a crying solo cello and violin
  melodic motif that leads and soars with raw emotion, dramatic dynamic
  swings from whisper quiet to huge fortissimo peaks, bold brass fanfare
  stabs, cinematic percussion hits, rising dissonant emotional tension,
  strong from the first second, instrumental background music, no lyrics,
  no vocals, no medieval instruments, no hurdy-gurdy, no folk instruments"

First-5 s RMS read (pre-duck, after the −18 LUFS gain): A attacks hardest
from second 1 (−21.84 dBFS); B now opens strong (−22.85), matching its
"strong from second 1" intent (the earlier 60 s B opened quieter, after
the drums entered); C starts sparse (−30.93) by design; D is near-silent
at the head (−51.02) — that is the control doing its job, but flag it for
the ear if the head feels empty under the voice; **E opens on the
accelerating ostinato and drone bed rather than a hard hit (−31.54 dBFS,
close to C's sparse head), with the frame drums, taiko and male choir
piling on as pressure builds — deliberate "building pressure" intent, not a
second-one attack**; **F opens strong from second one (−26.31 dBFS, closest
to A/B's attack), matching its "strong from the first second"
intent — the ostinato is already driving under the brass/percussion from the
head, no quiet entry**; **G opens with the strident high strings already
piercing from second one (−25.27 dBFS after gain, the third-strongest head
of the seven behind A/B and ahead of F; its raw head −20.05 dBFS is the
second-loudest of the seven after A), matching its "strong from the first
second" + epic-strident intent — no quiet entry.** The music also carries
`music_mix.py`'s own 0.5 s fade-in and 1.0 s fade-out at the outer ends
only.

**No loop seam:** every cue is rendered at exactly 90 s = the excerpt
length, so `tools/music_mix.py`'s `-stream_loop` takes a single pass with
hard seam never triggered. (An earlier 60 s pass left a seam at 60 s; this
pass removes it.)

**Intelligibility spot (B):** faster-whisper `small`, `es`, CPU int8 via
the IndexTTS venv (CUDA unavailable there: `libcublas.so.12` missing —
device stated honestly as CPU int8), whole 90 s excerpt of
`B-epica-medieval.wav` at **8 dB duck**, scored against lines 1–12 script
words (217 words; line 13's first 0.6 s inside the excerpt excluded):
**207/217 = 95.4%**. The misses are ASR-side artefacts, not masked
speech — the dates read as digits ("1610", "1604") where the script
spells them (mil/seiscientos/diez/cuatro), Csejte→«sette»,
siervos→«ciervos», «Él»→`El`, and «no saldrá»→«nos saldrá». Every line
1–12 is heard; the exit line 13 begins inside the tail ("Y ella…"). Full
transcript in `evidence/ejemplos/asr-B.txt`.

**Intelligibility spot (E, the B+C hybrid, 8 dB duck):** same setup as B
(faster-whisper `small`, `es`, CPU int8 via the IndexTTS venv; CUDA
unavailable there — `libcublas.so.12` missing — stated honestly as CPU).
Whole 90 s excerpt of `E-hibrido-bc.wav` scored against lines 1–12 script
words (217) with the same token-alignment metric that reproduces B's 95.4%:
**214/217 = 98.6%**. The three misses are ASR-side artefacts, not masked
speech — Csejte→«sette», «no saldrá»→«nos saldrá», «Él»→`El`. This matters
because E is the densest bed (frame drums + taiko + hurdy-gurdy + male choir
+ accelerating ostinato under the voice); the duck-8 masking spot confirms
the ostinato+choir density does **not** cost intelligibility (98.6% ≥ B's
95.4%, ≥ 90% floor). Full transcript in `evidence/ejemplos/asr-E.txt`.

**Intelligibility spot (F, the epic-tense non-medieval cue, 8 dB duck):**
same setup as B/E (faster-whisper `small`, `es`, CPU int8 via the IndexTTS
venv; CUDA unavailable there — `libcublas.so.12` missing — stated honestly
as CPU). Whole 90 s excerpt of `F-epica-tensa.wav` scored against lines
1–12 script words (217) with the same token-alignment metric:
**212/217 = 97.7%** ≥ 90% floor (B 95.4%, E 98.6%). The five misses are
ASR-side artefacts, not masked speech — Csejte→«sette», «no saldrá»→«nos
saldrá», «Él»→`El`, «murió»→«murio» (accent dropped by the ASR), and
«viuda» lost to a difflib alignment gap around it (the word IS heard in the
transcript: «ella quedó viuda y dueña de todo»). The orchestral-tension
density under duck 8 does not cost intelligibility. Full transcript in
`evidence/ejemplos/asr-F.txt`; measurements
`evidence/ejemplos/measure_F.json`.

**Intelligibility spot (G, the epic-strident-emotional cue, 8 dB duck):**
same setup as B/E/F (faster-whisper `small`, `es`, CPU int8 via the IndexTTS
venv; CUDA unavailable there — `libcublas.so.12` missing — stated honestly
as CPU). Whole 90 s excerpt of `G-epica-estridente.wav` scored against lines
1–12 script words (217) with the same token-alignment metric:
**207/217 = 95.4%** ≥ 90% floor (B 95.4%, E 98.6%, F 97.7%). The ten misses
are ASR-side artefacts, not masked speech — six are the date
digit-normalisation B also shows ("mil seiscientos diez"→«1610», "mil
seiscientos cuatro"→«1604»), plus Csejte→«7», Él→`El`, «no saldrá»→«nos
saldrá», and «Viuda»→«Vuda» at line 11's head (the word IS heard in the
transcript at line 10: «quedó viuda»). G is the loudest/most present bed so
far (raw −12.78 LUFS, first-5 s RMS −25.27 dBFS after gain) and its coverage
lands 2.3 points under F's 97.7% — at B's 95.4% and above the 90% floor — so
the strident peaks and the louder bed do not measurably cost intelligibility
at duck 8; the delta vs F is nonetheless noted for the ear, since the
whisper-to-fortissimo swings are exactly what the listening pass must judge.
Full transcript in `evidence/ejemplos/asr-G.txt`; measurements
`evidence/ejemplos/measure_G.json`.

**Verdict: PENDING OPERATOR — the operator's LATEST direction is G, epic,
strident, striking and emotional, still explicitly NOT medieval (refined
after his listening pass on F; F had superseded the medieval beds E and B
per the operator).** G is its realization: piercing high-string accents +
crying solo-cello/violin emotional lead + whisper-to-fortissimo dynamic
swings + brass fanfare stabs over F's orchestral-tension base, no medieval
instrumentation. Awaiting the operator's listening pass to confirm G as the
final bed, or to send it back for a tweak; D remains the control. All seven
beds land at ~−18 LUFS (D −17.99 at −1.85 dBTP; E −18.00 at −3.71 dBTP;
F −18.00 at −4.09 dBTP; G −18.00 at −3.99 dBTP — none of these generations
trips the −1 dBTP ceiling). Any full composition/video follows only on that
confirmation.
