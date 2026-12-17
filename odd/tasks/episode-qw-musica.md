# Episode join — new narrator + layered music (Pasado Oscuro)

**Feature:** `episode-qw-musica`
**Branch:** `feat/voice-music-catalog` (channel-studio local; nothing pushed)
**Status:** done — full episode joined (voice + music, rule v2); operator
listens to the prologue first, then decides production
**Route:** direct inline (bounded GPU command actions: guion regen, fragment
render, join, mixes; one evidence README)

## Objective

The operator approved both halves separately — the layered music ("la música
está perfecta", bed at rule v2) and the new narrator voice (qw-a, "voz
perfecta"). This work unit joins them into the real episode artifact:
re-narrate the Black Death mini-episode (`prueba-actos-v2`, 82 lines, same
script + emotion intent) with `narrador-qw-a` and mix it under the approved
layered cues.

## Tasks

- [x] **T1 — Guion regen.** `tools/guion.py` on the same `segmented.yaml`
  with the current profile → 82 lines, ALL `voice: narrador-qw-a` (resolved
  through `workers/voice-slugs.yaml`), 53 emotion blocks — identical to the
  old guion except the throat.
- [x] **T2 — Re-narration.** 82 fragments rendered (666.4 s speech), joined
  to `episodio-qw.wav`: 724.5 s, −18.1 LUFS, peak −1.5 dBFS.
- [x] **T3 — Span recomputation.** New spans 68.5/155.1/154.0/95.3/109.7/
  141.9 s (total 724.5 = joined ✓). Rule A re-verified (my first driver run
  used the wrong variant — boundary pauses dropped; fixed and re-verified
  against the old manifest's published spans). Pace finding: the new voice
  runs +5.2% total vs the old, concentrated in the emotional acts (revelación
  +8.7 s, epílogo +13.6 s) — the expressive dial slows the sad moments.
- [~] **T4 — Cue coverage check.** FOUR overages under the new spans: act1
  +0.1 s, act2 +4.0 s, revelación +5.3 s, epílogo +11.9 s. Decision:
  regenerate the four LONGER (160/160/100/145 s) with the SAME approved
  captions imported verbatim from `ace_capas_demo.py` (byte-identical design,
  same bpm/keys/seed — stochastic new takes); the approved originals stay
  untouched in `musica-por-capas/`; the episode carries its own cue copies.
  Rejected: loop seams (11.9 s before the end in the epílogo — audible) and
  atempo stretch (9.2% tempo change in the epílogo — would show). `ace_regen`
  running (GPU).
- [x] **T5 — Mixes + artifact.** Four cues re-drawn longer (160/160/100/145 s,
  same approved captions byte-identical, same bpm/keys/seed). All six spans
  covered → zero loop seams. `episodio-qw-musica.wav`: 724.5 s, −17.9 LUFS,
  peak −2.4 dBFS; per-act −17.9/−18.0 LUFS, peaks −2.4…−4.6. GPU note:
  IndexTTS engine had to come down (`voice-forge down`) before ACE-Step could
  warm — the 8 GiB card cannot hold both (measured OOM at 6.5 GiB held).
- [x] **T6 — Evidence + close.** README (chain, spans, measurements, hashes);
  engram mirror; work-unit commit (local only).

## Constraints

- GPU exclusive (IndexTTS engine up, 881 MiB free during render — fragment
  renders stream line by line); never kill unrelated processes.
- The old narration (`prueba-actos-v2/evidence/mini-episodio.wav`) and its
  artifacts stay untouched as the record.
- Music cues are NOT regenerated unless T4 forces it (they are approved).

## Progress log

- T1–T3 done (guion regen, render+join 724.5 s, spans re-verified after
  fixing my own formula bug — the first driver run dropped boundary pauses).
- T4: four spans outgrew their cues (new voice +5.2%, concentrated in the
  emotional acts); four cues re-drawn longer with byte-identical approved
  captions; originals untouched.
- T5: GPU exclusivity bite — IndexTTS engine (6.5 GiB) had to come down
  (`voice-forge down`) before ACE-Step could warm (measured OOM). All six
  acts mixed at rule v2, zero seams; `episodio-qw-musica.wav` 724.5 s,
  −17.9 LUFS, peak −2.4 dBFS.
- T6: README + hashes; prologue mix delivered separately for the operator's
  ear first (their request); full episode ready as a production candidate.