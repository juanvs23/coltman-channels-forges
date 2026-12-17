# Session state — 2026-12-16 close (Engram fallback record)

Engram writes failed all session (`could not confirm Engram session
registration`, every writer + parent). This file is the recovery record:
tomorrow starts from git + this note, not from memory.

## Goal

Production stack for Pasado Oscuro / Desde el Inmaterium: Ming creates
voices, IndexTTS-2.5 narrates with emotion dial, ACE-Step scores, local
images + HyperFrames compose. Chapters 27+ min, SEO proposes length,
operator decides (human_choice).

## Operator rules locked today

- Every project self-contained; tests/evidence inside the repo worked on;
  models in `models/`, engines in `engines/`, adapters/loras in own class
  folders. Nothing at disk root or /tmp as destination.
- Channel soul lives in each channel PROFILE (not docs).
- Universal act treatment (any subject): raw strong prologue (myth sold
  straight, capture in 15 s, ~first tenth, never pays core mystery) →
  Act 1 context (world + principals' history) → Act 2 runway (what was
  cooking, starts to boil, tension between principals) → Act 3 conflict
  (war/imprisonment, climax) → Epilogue consequences (aftermath, did it
  change the world) + open question only where record is genuinely open.
- Tone: raw, strong, epic not tragic; irony always on the surface (at the
  powerful/liars/myth, NEVER victims — pity/respect in one clean stroke);
  just punishment said plainly. Plain platform prose: common words, short
  SVO sentences, no rare/archaic vocabulary («badajo» canonical bad
  example), no digits in narration.
- Music: epic-strident-emotional, NON-medieval (direction G approved),
  intense at peaks, soft only in epilogue; bed −4 dB under narration
  (duck 8) so voice dominates. Images: intense, era-1610 faithful,
  borderline platform policy without crossing (aftermath/atmosphere,
  never the act, no gore). Style: dark-fantasy-ANIMATED (not photoreal) —
  pasado-oscuro default_style switched to the inmaterium's former style.
- HTML overlays transient (show→read→gone, ONE text level at a time);
  NO timeline layer (removed); marquee lower-left bursts only; numbers/
  dates as infographics; key questions as text cards.
- voice-forge publishes (push master); channel-studio stays LOCAL
  (operator: not complete, no push).

## What shipped

- **voice-forge PUBLISHED** (master `ae5497b`, remote-verified):
  `[pause Nms]` intra-line, `voice-forge doctor`, IndexTTS-2.5 HTTP host +
  adapter + emotion mapping (7244d46), low-VRAM join fix — full-line
  rendering ≤240 chars (18 exact-200ms joins → 0). `docs/models-tested.md`
  records every engine tried and why discarded/kept:
  Ming (creates voices; narration rejected by ear), Chatterbox (was default;
  fixed pace, upstream retired → superseded), CosyVoice3 (mel-resize speed,
  L3 seed truncation, not recommended), Zonos3 (noise/drops, deleted),
  F5-Spanish (weak pad-silence dial, CC-BY-NC, deleted), IndexTTS-2.5
  (adopted for narration; emo dial verified moving F0; bilibili license —
  free below 100M MAU / RMB 1B thresholds, LICENSE retained in
  `voice-forge/models/IndexTTS-2.5/`; doodle exception documented).
- **channel-studio local** (branches stacked, unpushed): `music_mix.py`
  (loop/duck/loudnorm, 12 tests), emotion_policy (schema+profile+guion
  passthrough), writer intent chain (writer owns emotion/music/visual;
  segmenter transmits+validates; assembler = video assembler per-scene
  cues/images), direct-register prose (§ Direct register in
  `craft/prose.md`), chapter floor 27 + lint refusal, SEO proposes /
  operator decides in `agents/seo` + `craft/scenes.md` + locutor-norms.
- **ACE-Step dedup**: canonical weights now ONLY in
  `ACE-Step-1.5/checkpoints/` (incl. loras/); disk-root duplicates deleted
  after sha256 identity proof; enhanced turbo .py preserved in
  `checkpoints-divergent-code/` (also identical to in-repo source).
- **Profile rates recalibrated** (pasado-oscuro): articulation 198→152,
  reading 155→140 (measured IndexTTS pace; estimates now land true).

## Approved assets (operator verdicts)

- Pure-myth prologue v3 narration:
  `tests/e2e/prueba-prologo/evidence/prologo-limpio-v3.wav` (2.76 min).
- Music direction **G** (epic-strident-emotional, non-medieval), bed −4 dB:
  `tests/e2e/prueba-prologo/evidence/ejemplos/G-epica-estridente-vol30.wav`.
- Full-chapter v1/v2 renders + short-test line: deleted by operator as
  failed proofs (recoverable from git history if ever needed).

## Next steps (tomorrow)

1. Restructure the full Báthory chapter script to the universal acts
   (prologue v3 exists; Acts 1–3 + epilogue scripts are in git history —
   rewrite to act architecture, not retouch).
2. Narrate chapter → music per group (direction G) → images (production
   model, dark-fantasy-animated, intense) → composition → render ~27–30 min.
3. Shorts ×3 from measured chapter + seo_package + private upload prep.
4. Inmaterium chapter (needs its own emotion_policy decision; articulation
   unmeasured — untouched by design).
5. Explainer-video transfers queued in `docs/roadmap.md` Next (readcheck
   QA, Foley+loudnorm, anti-slideshow intents, SRT export, 9:16 safe
   zones, sampler) — after the chapter render closes.

## Recovery pointers

- Odd contracts: `odd/tasks/bathory-chapter-video.md`,
  `odd/tasks/prologo-clean.md`, `odd/tasks/myth-sell-first-v7.md`.
- Doctrine: `craft/scenes.md` (act architecture), `craft/prose.md`
  (direct register), `docs/locutor-norms.md` §9–§12+.
- Git: voice-forge `master@ae5497b` published; channel-studio branches
  local (`feat/prologo-clean` HEAD at close).
