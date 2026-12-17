# Layered music test — three-layer caption composition + mix under narration

**Feature:** `music-layers-test`
**Branch:** `feat/voice-music-catalog` (channel-studio local; nothing pushed)
**Status:** generation + mixes complete; verdict PENDING OPERATOR (ear)
**Route:** direct inline (bounded command actions: ACE generation, mixing, measurement; one evidence README)
**Delivery strategy:** n/a (test/evidence pass, no PR)

## Objective

Prove the three-layer bed model from `workers/music.md` end to end on real
approved material: **channel air + chapter color + scene moment** composed into
each cue's caption at generation time, then mixed under narration at the
channel's declared `bed_db`.

Material: the Black Death mini-episode
(`tests/e2e/prueba-actos-v2/evidence/mini-episodio.wav` — operator-approved
script, narrated end to end, explicitly left without music). Channel:
pasado-oscuro (air `epica-estridente`, approved; `bed_db: -4`).

## Hypotheses under test

1. **Composition:** a caption = air + color + moment generates a cue that
   keeps the air recognizable while the moment shifts rhythm/dynamics.
2. **Color:** two different chapter colors over the SAME air + moment stay
   inside the channel's rules (no forbidden elements) yet sound distinct.
3. **Mix:** `tools/music_mix.py` lays a layered cue under the episode
   narration at −4 dB bed depth with the profile's ducking envelope
   (attack 15 / release 600), output ≈ −18 LUFS under the −1.0 dBTP ceiling.

## Tasks

- [x] **T1 — Readiness.** Narration 688.6 s, 48 kHz mono; act spans from the
  delivered structure map (67.6/150.4/148.7/86.6/106.9/128.3 s epilogo+cta);
  GPU free (7.5 GiB, only kwin/plasmashell); wrapper invocation pattern
  recovered from `tests/e2e/voz-canal-v2/ace_filtro_demo.py`
  (`backend.start/warm/stop` + `pipeline.generate`). Profile ducking envelope:
  attack 15 / release 600; bed_db −4.
- [x] **T2 — Layered cue generation.** 7 cues generated (6 act cues + 1
  color-contrast), all at target durations (70/155/150/90/110/130/60 s, 48
  kHz), −17.98…−18.02 LUFS-I post-generation. Captions = AIR (verbatim cue
  G) + COLOR (peste negra) + MOMENT per act; BPM inside the approved 84–104
  band; seeds 5101–5107 echoed. Design expanded from the doc's "3 moment
  cues" to one cue per act so every act mixes seam-free.
- [x] **T3 — Mix under narration.** 6 per-act mixes at `--duck-db 4`,
  attack 15 / release 600 / ratio 5.0 (the profile's declared ratio — the
  tool default 10 was NOT used). Durations match spans ±0.05 s; −17.9/−18.0
  LUFS-I; peaks −3.8…−4.6 dBFS (ceiling never bound); concatenated
  full-episode artifact 688.555 s. Zero loop seams (every cue ≥ its span).
- [x] **T4 — Evidence + close.** README with verbatim captions, cue/mix
  tables, hashes, 5 open questions; verdict PENDING OPERATOR (ear). Commit
  on `feat/voice-music-catalog`, local only.

## Constraints

- ACE-Step GPU is exclusive: wrapper owns lifecycle; never kill unrelated
  processes; poll on timeout (orphan job risk).
- Seeds are not reproducible (DiT sampler is stochastic): evidence is
  metadata + waveform, never seed equality.
- Captions never name a tool/model/endpoint (catalog rule §4); channel-studio
  stays local (no push).

## Progress log

- 2026-12-17: T1 readiness (duration 688.6 s, act spans from the delivered
  structure map, GPU free, wrapper pattern from `ace_filtro_demo.py`).
- Duplicate-launch mistake: the generation driver was launched twice by
  error; the second launch's backend orphaned holding port 8001 + 4 GB VRAM.
  Cleaned fully (driver + both backends killed, state file gone, GPU back to
  320 MiB desktop-only) BEFORE relaunching once. No audio was lost (the dead
  run died pre-warm; evidence dir was empty).
- T2: 7/7 cues generated, backend stopped cleanly (port closed, VRAM
  released). ~3 min total generation.
- T3: first mix run had a measurement bug (ebur128 per-frame `I:` lines read
  as −70 LUFS; peak label is dBFS not dBTP) — fixed the parser, re-ran; mixes
  themselves were correct both times (deterministic ffmpeg). Also fixed a
  ROOT path bug (`parents[2]`). Added the profile's ratio 5.0 to the mix
  call.
- Full record: `tests/e2e/musica-por-capas/README.md` + both results JSONs.

## Next step

Operator listens: `mini-episodio-capas.wav` (full episode, per-act beds) +
the 7 raw cues (color contrast: capa-7 vs capa-1). The 5 open questions in
the README (color legibility, moment coherence, −4 dB depth, BPM band for
slow moments, CTA bed) are ear + catalog decisions — nothing is adopted by
this pass.