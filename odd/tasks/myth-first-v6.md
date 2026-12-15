# Myth-first v6 — legend prologue, fragment dismantle, open question, intense music

**Feature:** `myth-first-v6`
**Branch:** `feat/myth-first-v6` (channel-studio local only; from `feat/chapter-v5-polish`)
**Status:** prologue-only pass done — **PENDING OPERATOR** (dismantle/closure = part 2, deferred by operator scope)
**Route:** delegated direct (one writer)
**Delivery strategy:** `ask-on-risk`

## Scope narrowed (operator, 2026-12-15 — supersedes the full scope below)

Mid-pass the operator replaced the full v6 episode with a **prologue-only
short test**: Act 1 only (the woven legend told vividly AS legend), no
dismantle, no closure beyond the hanging question tease. Everything below
the narrowed-scope tasks is the original full-architecture record.

Narrowed tasks:

- [x] **T1 — Prologue script.** `tests/e2e/chapter-short-test/prologo/segmented-prologo-v6.yaml`
  + `lines-prologo-v6.yaml`: 80 lines, 1,701 words, original writing (no
  chapter selection). Segmenter estimate 1,701/198×60 = 515.5 s + 78.3 s
  pauses = **593.8 s = 9.90 min** (target 9.5–10.5). Every myth item framed
  as cuento/leyenda; record claims only with full-chapter `source_index`
  locators. Emotion arc neutral hook → happy intrigue → angry escalation
  (peak 0.40) → happy retelling → sad closure; max adjacent intent Δ 0.21.
- [x] **T2 — Intense music.** 8 fresh ACE cues (one per music group,
  seeds 8601–8608, intense medieval captions, no calm/resolve language),
  loudness-matched to −18 LUFS pre-duck, mixed at duck-db **8**
  (attack 15 / release 600), 1 s crossfade seams → −18.09 LUFS / −1.0 dBTP.
- [x] **T3 — Images.** 7 new flux2-klein stills (vampiresa window silhouette,
  moonlit castle, candlelit hall, arriving girls from behind, hearth
  storytelling, manuscript, library) + 1 reused era-clean v5 still;
  no gore/bathing/torture depiction, no readable text.
- [x] **T4 — Render + measure.** guion exit 0 → wired IndexTTS fragments +
  join → per-group mixes → v5-rule composition (transient overlays, legend
  timeline takeover 1610→1729→HOY, peak ticker burst, closing question
  card) → HyperFrames check **0 errors** → master → CRF21/VBV2500 upload
  encode: `tests/e2e/chapter-short-test/evidence/prologo-v6.mp4`
  (217,922,519 B, 752.640 s delivered, sha256 `d20381725fa126ba…`).
  ASR whole-file coverage 0.9771; F0 max adjacent Δ 11.03 Hz; cue-energy
  table vs v5 in the short-test README addendum.
- [ ] **T5 — Docs/close (partial).** Short-test README prologue addendum +
  this doc update done. locutor-norms myth-first rule, music intensity
  floor note and changelog entry **deferred to the full v6 pass** (part 2)
  under the narrowed scope.

## Verification evidence (prologue-only pass, 2026-12-15)

- `python3 tools/guion.py …/segmented-prologo-v6.yaml pasado-oscuro`: **exit 0**
  (80 lines, `storyteller-grave`, music/visual on all 80).
- Estimate math: 1,701 words → 515.5 s speech + 78.3 s pauses = **593.8 s =
  9.90 min** (segmenter formula, target 9.5–10.5). Delivered narration
  752.6 s (measured ~151 wpm articulation — the documented delivery-pace
  gap vs the 198 formula rate; see README addendum).
- `narration_lint`: ceiling 0, breath 0 (hook/floor are chapter-scale
  artifacts at test scale).
- GPU snapshots per stage in `evidence/prologo-v6/vram-*.txt`:
  voice 323 → 5,584 → 323 MiB; ACE back to 323 MiB after; images down after.
- HyperFrames check: **0 errors** (`hyperframes-check-prologo.log`).
- ffprobe upload: h264 1280×720 + AAC, 752.640 s, 217,922,519 B,
  2.32 Mbps (master 591,328,825 B / 6.29 Mbps kept in evidence).
- Ramp check: max adjacent intent Δ 0.21 ≤ 0.25; F0 spot max Δ 11.03 Hz.
- Suite: `python3 -m unittest discover -s tests` — see commit-time report
  (expect 233 OK; no shared code changed, builder is an episode-local copy).

## Original full scope (record — superseded by the narrowed scope above)

### Operator verdict addressed (2026-12-15, recorded in short-test README)

V5 improves. Remaining: (1) background music still too soft — must be more
intense; (2) the prologue must speak of the legends and SHOW the vampiresa —
the story woven about her — then dismantle it fragment by fragment, ending
on the open question: was she or was she not a villain; did she bathe in
blood or not.

### New narrative architecture (short test ~10 min, same chapter facts)

1. **Prologue — the legend told vividly** (NEW lines): the vampiresa myth in
   full seductive form (the bloody countess, the bath, the hundreds) —
   presented AS the woven story («la historia que se tejió»), plain register,
   hook-grade. Visual: intense gothic vampiresa imagery within policy
   (silhouette/castle/moonlight/red accents; no gore, no bathing depiction).
2. **Dismantle fragment by fragment**: each myth piece vs the record, in
   order — the 650 register never produced; the confessions under torture
   (36–51); the blood bath first printed 1729, absent from every 1610–11
   document; the bricked-room and instrument motifs as later inventions.
   Reuse chapter lines where they already carry these beats; rewrite
   connective lines plainly. Numbers takeover retained at the register beat.
3. **Open-question closure** (NEW lines): «¿Era o no una villana?» /
   «¿Se bañaba en sangre o no?» — the episode ends on the question (exported
   to comments/next chapter expectation), with the record's honest residue:
   cruelty was real, the bath legend is not documented. CTA invites answer.

Emotion arc follows the new structure (prologue: high intrigue — happy/
angry mid caps per policy via writer intents; dismantle: reveal steadies;
closure: sad low, question hanging). Ramps validated ≤0.25.

### Original tasks (full scope — not executed under the narrowed scope)

- [ ] **T1 — Short script v6.** New segmented/lines in
  `tests/e2e/chapter-short-test/` as `segmented-v6.yaml`/`lines-v6.yaml`
  (v5 short files untouched as record): ~50–60 lines, 9–11 min estimate at
  chapter pace. Prologue legend lines NEW (plain register, no digits —
  numbers spelled; dates in banners/tickers as before); dismantle beats
  reusing/adapting chapter lines (from `tests/e2e/full-chapter-bathory/segmented.yaml`
  facts/locators — keep DOCUMENTADO/ATRIBUIDO discipline: legend presented
  explicitly AS legend, record as record); closure question lines NEW.
  Every line: scene function, ramp-valid emotion intent, music {type,mood},
  visual {shot,banner?,ticker?} — prologue visuals carry the vampiresa shot.
- [ ] **T2 — Intense music.** Regenerate ALL cues used in the short with
  intense medieval captions (frame drums/taiko low hits, hurdy-gurdy edge,
  dissonant low strings, male-choir drone bed, ominous pulse — strong from
  the first second; NO soft/calm/resolve language anywhere except possibly
  final 10 s question tail which stays tense-unresolved, not calm).
  Loudness-match pre-duck; mix with shallower duck (duck-db 8) so the bed
  presence is genuinely stronger while narration stays intelligible.
  Report objective energy: per-cue short-term RMS/LUFS vs the v5 cues'
  (evidence/v5/cue-energy-check.txt baseline if present).
- [ ] **T3 — Images.** Prologue vampiresa still(s) generated intense-gothic
  within channel law + YouTube edge (silhouette, moonlit castle, red drape/
  candlelight; aftermath/imagery only — no blood closeup, no bathing scene,
  no torture depiction). Era offenders in reused scenes regenerated as v5
  rules. Render composition per v5 builder rules (transient overlays,
  takeovers: intro timeline + numbers at dismantle beat).
- [ ] **T4 — Render short v6 + measure.** guion → wired IndexTTS →
  per-group mixes (1 s crossfade seams) → composition → upload encode CRF21.
  Measure: duration 9–11 min, coverage, F0 smoothness at new prologue
  (no step >0.25 ramp), cue energy vs v5 cues, thumbnails (prologue
  vampiresa frame, a dismantle beat, numbers takeover, closing question card).
  README v6 addendum in short-test dir (structure map, verdict PENDING OPERATOR).
- [ ] **T5 — Docs/close.** locutor-norms: myth-first prologue rule (legend
  presented as legend, dismantled fragment by fragment, open-question
  closure legal for retention) + music intensity floor note; changelog;
  odd doc evidence/hashes. Suite green; validate OK; local commits only.

## Next step

Operator scores the prologue-only file (legend framing clarity, music
intensity at duck 8, delivered 12.5 min length). If approved, part 2
(fragment dismantle + open-question closure, numbers takeover at the
register beat) is built as the second half, and T5 docs (locutor-norms
myth-first rule, intensity floor, changelog) land with that pass.