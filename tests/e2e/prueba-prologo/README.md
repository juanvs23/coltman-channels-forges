# Prueba-prologo — fresh prologue, script + narration only

**Verdict: PENDING OPERATOR — script v3 (pure myth) complete + validated;
re-narration BLOCKED on GPU VRAM (see below).** The 2026-12-16 PURE-MYTH
rewrite is the current script (`segmented.yaml` + `lines.yaml`); the
direct-register v2 it supersedes is kept as the record (script in git history
`3b26afe`, audio `evidence/prologo-limpio-v2.wav`). The v3 script generated
no music, no images and no render — the `music`/`visual` fields in
`segmented.yaml` are intent for continuity only. The v3 narration
(`prologo-limpio-v3.wav`) could NOT be produced this pass: the GPU is pinned
by the session's own model host (see "Pure-myth rewrite" below). An earlier
pass added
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
| Segmented script (source of truth, v3 PURE MYTH) | `segmented.yaml` |
| Plain line index | `lines.yaml` |
| T1 brief (size math, locators, ramp — v1 pass) | `brief.md` |
| Guion v3 fed to the voice socket (evidence, gitignored) | `evidence/guion-v3.yaml` |
| v3 narration (BLOCKED — not produced; GPU VRAM) | `evidence/prologo-limpio-v3.wav` (absent) |
| Delivered narration v2 record (evidence, gitignored) | `evidence/prologo-limpio-v2.wav` |
| Per-line fragments v2 + manifest (evidence) | `evidence/fragments-v2/` |
| Guion v2 fed to the voice socket (evidence) | `evidence/guion-v2.yaml` |
| v1 narration record (kept untouched) | `evidence/prologo-limpio.wav` |
| v1 fragments + guion (kept untouched) | `evidence/fragments/`, `evidence/guion.yaml` |

## Pure-myth rewrite (2026-12-16) — `segmented.yaml` v3; narration BLOCKED

Operator decision 2026-12-16 (confirmed): the prologue becomes **PURE MYTH,
the myth that shines (lucido)**. The v2 pass spent its time on historical
context + the investigation start, which sold the pescado (the real-story
payoff) and left the myth in only seconds. Wrong. The myth (la vampiresa /
the legend) is the star and the hook.

**Removed (MOVED to Act 1, re-homed when Act 1 is rewritten — separate task
after operator approval):** the historical context — war with the Ottomans
(`c-frontera`), serfs/la tierra (`c-siervos`), her marriage/widowhood
(`c-matrimonio`, `c-esposo`, `c-viuda`), the palatino/rey's man
(`c-thurzo-encargo`) — AND the investigation start (`c-queja`,
`c-investigacion`, `c-cartas`: el rey ordena investigar, los notarios, las
cartas). Those locators live in git history (`3b26afe`) for Act 1's re-homing.

**Kept / amplified (the legend told dramatically as the hook):** Csejte 1610,
the young woman who enters and never leaves (line 1, `c-redada` anchor); the
questions «¿cuántas entraron? ¿cuántas salieron vivas?» (line 2); the house
one woman commands (line 4); the girls still arriving (lines 5, 6, 8);
families hiding their daughters (line 7); the name «la vampiresa de Csejte»
said in a low voice (line 9); the whisper that follows her (line 10); the
night corridor / doors closing (line 11, 23); the fear of the servants
(line 12); the blood-bath legend told AS LEGEND — «dicen que…», the scary
tale, NOT debunked, NOT depicted, verbal only (line 13); the village that
trembles retelling it (line 14). The sad human cost (lines 16–18) and the
open-mystery exit (lines 19–24) close it.

**Register:** the DIRECT register of `craft/prose.md` § Platform-native
register § Direct register — short punchy SVO, staccato, concrete nouns, plain
signposting, spoken connectors, ≤1 instant metaphor, no
chiasmus/inversion/aphorism/literary recap — but DIRECT AND DRAMATIC (impact
stays). The myth is sold STRONG: zero «es un cuento» hedges; the bath is told
as the legend people tell.

**Structure/rules kept unchanged:** hook capture in the first ~15 s (image +
fact line 1 `c-redada`, question lock line 2 by ~12 s); open-loop ending on
an unresolved button (now the myth's mystery — «¿la condesa de Csejte, o la
vampiresa?», the answer waiting inside, lines 20–24), NOT on the
investigation; emotion ramp max Δ 0.24 ≤ 0.25, angry max 0.38 ≤ 0.4, sad max
0.24 ≤ 0.3, axis switches only through the neutral bridges at lines 15 and
19; `music {type, mood}` (`suspense-dark`/`tension`) + `visual {shot,
banner?, ticker?}` intents per line (era-1610, policy-safe — the blood line's
visual is a candle/shadow, never the act); no digits in narration text (dates
spelled «mil seiscientos diez» or on banner/ticker). Locators: legend /
atmosphere lines carry `claims: []`; only the anchor fact (Csejte, 1610) keeps
`c-redada`; no record claims invented.

**Measurements (v3 script):**

- Lines **24** (target ~20–24), narration words **379**. Estimate (segmenter
  formula at articulation 152): 379/152×60 = 149.6 s speech + 18.4 s pauses =
  **168.0 s (2.80 min)** — inside the 2.7–3.2 min window.
- Hook capture holds: line 1 (image + fact) ≈ 7.1 s + 0.6 s pause, line 2
  (question lock) ≈ 3.9 s — both questions delivered by the ~11.6 s mark,
  inside the 15 s capture window.
- Ramp validation (scripted): max |Δintensity| = **0.24** (≤ 0.25); angry max
  **0.38** (≤ 0.4); sad max **0.24** (≤ 0.3); axis switches only through the
  neutral bridges at lines 15 and 19. Violations: **[]**.
- `narration_lint`: **0 violations** (ceiling 0, breath 0, hook 0, repetition
  0). `guion.py` (`pasado-oscuro`): exit **0**, `storyteller-grave` on all 24
  lines, emotion forwarded on the 20 directed lines (`evidence/guion-v3.yaml`).
- `python3 -m unittest discover -s tests`: **224 pass**.
- Forbidden-context grep over the narration/visual text (guerra, siervo,
  notario, palatino, rey, otomano, turco, matrimonio, viuda, esposo, carta,
  investig, nadasdy, thurzó, báthory, hijo): **0 hits**. No digits in any
  narration text.

**Re-narration BLOCKED — GPU VRAM (not produced this pass).** The cycle is
`up`/`warm`/`render --fragments --trim`/`join`/`down` with the wired IndexTTS
(`VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts`). Before
`up`, the GPU held only **666–722 MiB free** of 8188 MiB: the session's OWN
model host occupies it — `strata-host` (pid 436306, ~5.5 GB,
`strata_control.runtime --host launch-qwen4-balanced-128k`) + `strata-vision`
(pid 436286, ~1.15 GB). That is this assistant's qwen4 inference host; it is
persistent and may NOT be killed (task rule: never kill; killing it would end
the runtime). IndexTTS-2.5 needs ≈5–6 GB (doctor advisory floor ≥6 GB; v2 used
~5.26 GB). Polled the GPU for the full ≤15 min window (60 s cadence, early
exit at ≥2.5 G free; 15/15 polls completed): free stayed **666–722 MiB
throughout** — stable, not a transient spike; the window closed with the GPU
still blocked. `prologo-limpio-v3.wav` therefore does NOT exist; no
fragments, no ASR, no hash this pass. **Resume:** re-run the render cycle once
the GPU frees (≥~6 G free) — the script and `evidence/guion-v3.yaml` are ready.

**Records kept untouched:** v1 `evidence/prologo-limpio.wav` and v2
`evidence/prologo-limpio-v2.wav` (and their fragments/guions) are untouched.

**Notes for the chapter cascade (AFTER operator approval of this prologue):**

- The dropped context (war, serfs, marriage/widowhood, palatino, the
  investigation start) is re-homed when Act 1 is rewritten — separate task.
- The acts 1–3 + epilogue rewrite and the chapter cascade are NOT part of this
  pass; they follow operator approval of this prologue.

## Direct-register rewrite (2026-12-16) — `prologo-limpio-v2.wav` (superseded by the pure-myth v3 above; kept as record)

Operator verdict 2026-12-16: the prose was too "culta" (literary) for
YouTube narration; reference = Guerra Brutal channel (real YouTube
historical narration, transcribed and analyzed by the operator). The
direct register is codified in `craft/prose.md` § *Platform-native
register* § *Direct register* (commit `363d7b6`; tests 223 → 224). This
pass rewrote the 23 prologue lines in that register and re-narrated
them; everything else is kept from the pass above.

**Kept from the previous pass:** beats and scenes; claims and
`source_index` (13 ids, unchanged); the emotion ramp (same per-line
values — max Δ 0.15 ≤ 0.25, angry max 0.38 ≤ 0.4, sad max 0.28 ≤ 0.3,
axis switches only through the neutral bridges at lines 9 and 15);
every `music {type, mood}` and `visual {shot, banner?, ticker?}` intent
verbatim; every `pause_after_ms` (Σ 18.4 s); the hook structure (image
+ fact line 1, question lock line 2, promise, local payoff line 7,
unresolved exit button line 23); the myth sold straight (no per-line
hedges); no digits in narration text.

**Changed:** sentence construction only — short subject-verb-complement,
staccato emphasis, chronological telling, concrete nouns, plain
signposting, spoken connectors, at most one instant metaphor, no
chiasmus/inversion/aphorism/literary recap. The literary details the
operator named are gone: «con la tinta fría y la hoja ya abierta sobre
la mesa» → «van de pueblo en pueblo a tomar declaraciones, palabra por
palabra»; «hermosa y tranquila» cut; «ni siquiera de noche, ni siquiera
a gritos» → «Nadie se lo grita, ni de noche».

**Measurements (v2):**

- Lines 23, narration words **395** (v1: 417). Estimate (segmenter
  formula at articulation 152): 395/152×60 = 155.9 s speech + 18.4 s
  pauses = **174.3 s (2.91 min)** — inside the 2.7–3.2 min window.
  Delivered `evidence/prologo-limpio-v2.wav` = **171.54 s (2.86
  min)**: fragments sum 153.7 s speech (≈154 wpm delivered articulation
  vs 152 assumed); the joined file carries no trailing pause after line
  23.
- Hook capture holds: line 1 (image + fact) 0.0–8.9 s, line 2 (question
  lock) 9.5–14.0 s — both questions delivered by the 14.0 s mark, inside
  the 15 s capture window; line 3 closes the beat at 15.2–20.2 s. (Line
  1 is ~3.4 s longer than v1's 5.5 s: the staccato full stops each carry
  their measured ~280 ms pause. The hook still lands inside 15 s.)
- Anatomy (v2 spans from `fragments-v2/manifest.json`): hook lines 1–3
  0.0–20.2 s; context lines 4–6 21.0–44.8 s; first local payoff +
  escalation lines 7–8 45.6–59.8 s; body lines 9–22 60.6–165.6 s; exit
  button line 23 166.4–171.5 s. Pause stats unchanged: min 600, max
  1200, Σ 18,400 ms.
- `narration_lint`: **0 violations** (ceiling 0, breath 0, hook 0,
  repetition 0). `guion.py`: exit 0, `storyteller-grave` on all 23
  lines (`evidence/guion-v2.yaml`).
- ffprobe: `pcm_s16le`, 48000 Hz, 1 channel, duration 171.541625 s,
  size 16,468,074 bytes. Join mastered at the default −18 LUFS, as the
  v1 record was (measured I: −18.0 LUFS on both files).
- ASR whole-file coverage: faster-whisper `small`, language `es`, CPU
  int8 via the IndexTTS venv (CUDA failed as before — host lacks
  `libcublas.so.12`; stated honestly as CPU). Word overlap 386/395 =
  **97.7%** ≥ 90%. The 9 misses are ASR-side artefacts, not dropped
  speech: Csejte → «execte» (proper name), the line-1 date read as
  «1610» (digit normalisation), «muere» → «muera», «vampiresa» →
  «vampireza», «mal dicha» → «maldicha». Full transcript
  `evidence/asr-v2.txt`.
- GPU (voice-forge, IndexTTS via `VOICEFORGE_ADAPTER=indextts` +
  `VOICEFORGE_SPEECH_ENGINE=indextts`, doctor-verified): before up
  7533 MiB free → after up 7436 → after warm 2272 free (host pid
  422565) → during render 874 free → after down 7533 free, used back
  to the pre-run 325 MiB. No unrelated process touched (kwin,
  plasmashell unchanged throughout).
- Hashes (sha256): `evidence/prologo-limpio-v2.wav` —
  `5d44d79c58934e4fac678e0756be9be05b81fedef493661f763224d60628fc14`.
  The v1 record `evidence/prologo-limpio.wav` (`2e626684…`) is kept
  untouched.

**Notes for the chapter cascade (AFTER operator approval of this
prologue):**

- The music-example excerpts under "Music examples" were cut from the v1
  narration (`narracion-90s.wav`); they remain valid for the music
  direction choice (G), but any final mix must use the v2 audio.
- Two `music.mood` labels still quote the old imagery («nadie decía que
  no», line 13; «tinta fría, hoja abierta», line 21). Kept verbatim per
  the keep-intents instruction; they are worker-facing hints, not heard
  text — tune them when the chapter cascade re-cues the music.
- The acts 1–3 + epilogue rewrite and the chapter cascade are NOT part
  of this pass; they follow operator approval of this prologue.

## Second-by-second anatomy map (v1 delivered audio — record)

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

## Measurements (v1 record — superseded by the v2 section above)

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
