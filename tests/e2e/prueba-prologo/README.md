# Prueba-prologo — fresh prologue, script + narration only

**Verdict: PENDING OPERATOR.** No music was generated, no images were made
and nothing was composed or rendered in this pass; the `music`/`visual`
fields in `segmented.yaml` are intent for continuity only.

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
