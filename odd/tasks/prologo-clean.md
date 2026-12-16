# Prologue clean — only the prologue, fresh prose, verified anatomy

**Feature:** `prologo-clean`
**Branch:** `feat/prologo-clean` (channel-studio local only)
**Status:** T1–T3 delivered — prologue script + narration only (no music/images/render); verdict PENDING OPERATOR
**Route:** delegated direct, FRESH agent (no inherited session context; do not copy-edit any prior test scripts)
**Delivery strategy:** `ask-on-risk`

## Scope (operator, 2026-12-16)

Only the **complete prologue** as a standalone review piece, written from
zero following the previously marked rules. The prior test line
(`tests/e2e/prueba-actos/`, killed writer's T1 script commit `ffc b0f5`) is
NOT a base to retouch: facts/locators may be recovered from git history,
prose must be newly written. No peeking at deleted short-test scripts for
lines to reuse.

## Rules in force

- **Anatomy (verified research 2026-12-16):** 0–5s in-scene image + anchor
  fact · 5–15s question lock (statable, unanswerable) · 15–30s promise
  delivered + loop opened · 30–60s first local payoff + escalation ·
  60s→exit sell-straight escalation ending on unresolved button into
  Act 1. Total prologue ≈10% of a 27–30 min chapter = **2.7–3.2 min
  delivered**; hook beat carries first 30s, lock by ~15s (channel contract).
- **Sell the myth straight:** vampiresa/monster at full strength, no
  per-line «es un cuento» hedges, no victim-lament dilution, no core-mystery
  payoff (numbers truth, bath truth, conspiracy all reserved for later acts).
- **Tone:** raw, strong, irony on the surface (never toward victims —
  pity/respect in one clean stroke if a victim beat lands); epic, not
  tragic; just punishment said plainly where the legend already carries it.
- **Prose:** plain platform language, common-frequency words (no rare/
  archaic vocabulary; unavoidable term glossed in-line plainly), short
  spoken sentences, no digits in narration text (dates live in banners).

## Tasks

- [x] **T1 — Fresh prologue script.** `tests/e2e/prueba-prologo/segmented.yaml`
  + `lines.yaml` + `brief.md`: ~18–24 lines sized by segmenter formula at
  articulation 152 to land 2.7–3.2 min delivered (show math; words ≈400–480).
  Facts only from recovered locators (git history of the deleted
  full-chapter-bathory `source_index` — cite claim ids in brief; legend
  content needs no locator, record claims do). Every line: scene function
  (hook/escalation per scenes.md), ramp-valid emotion intent (Δ≤0.25, caps),
  music{type,mood}, visual{shot,banner,ticker} with the dictum dates
  (1610 etc.) as banner/ticker data. Opening hook: prologue hook `high`,
  first two sentences carry a located fact, no verdict/thesis/method.
- [x] **T2 — Narration only.** guion.py → wired IndexTTS fragments+join
  (env per P1 wiring; GPU snapshots; never kill; poll ≤15min if <2.5G free
  else report blocked) → `evidence/prologo-limpio.wav`. No music/images/render.
- [x] **T3 — Measure + close.** Duration vs estimate, ASR coverage whole
  (index venv faster-whisper small es), F0 spot (hook line vs bridge exit),
  pause stats. README in evidence dir: second-by-second anatomy map
  (which line sits in 0–5/5–15/15–30/30–60/exit), verdict PENDING OPERATOR.
  Suite green (no unit changes expected), validate OK, local commits only.

## Verification evidence

- T1 (fresh script): 23 lines, 417 words; estimate 417/152×60 + Σ18.4 s
  pauses = 183.0 s (3.05 min, window 2.7–3.2). `narration_lint` 0
  violations; ramp max Δ 0.15. Locators recovered from
  `09ca857:.../segmented.yaml` source_index only (13 claim ids cited in
  `tests/e2e/prueba-prologo/brief.md`); no prior prose reused.
- T2 (narration): guion exit 0 (`storyteller-grave`); voice-forge doctor
  verified indextts; up/warm (host 5258 MiB) → render --fragments --trim
  (23 fragments, 159.9 s speech) → join → `evidence/prologo-limpio.wav`
  177.7 s; down restored GPU to pre-run 422 MiB used. No unrelated
  process touched.
- T3 (measure + docs): ffprobe 177.694 s, pcm_s16le 48 kHz mono,
  17,058,730 bytes. ASR faster-whisper small es (CPU int8 via IndexTTS
  venv; CUDA failed on missing libcublas) coverage 407/417 = 97.6%,
  exit line heard verbatim. F0 pyin: hook 90.1 Hz, peak (line 19,
  angry 0.38) 120.3 Hz, exit 92.8 Hz. Pause stats: Σ18,400 ms,
  min 600 / max 1200 ms. Anatomy map + verdict PENDING OPERATOR in
  `tests/e2e/prueba-prologo/README.md`.
- Suite: `python3 -m unittest discover -s tests` → Ran 223 tests, OK —
  unchanged with and without this work (the brief's "234" predates the
  lock-retirement commit `b073465`; baseline verified by rerunning
  without the new directory). `tools/validate.py pasado-oscuro` OK.

## Next step

Operator reviews prologue script+voice (`tests/e2e/prueba-prologo/`,
verdict PENDING OPERATOR); acts follow only on approval.
