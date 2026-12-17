# episodio-qw-musica — La Peste Negra: voice + music joined

**Status: full episode ready for the operator's ear** (the prologue mix was
delivered separately for approval first, per operator request). This is the
Black Death mini-episode (`prueba-actos-v2`, 82 lines) re-narrated with the
approved narrator `narrador-qw-a` and laid under the approved layered music
at bed rule v2. Production candidate for one of the two first videos.

## The chain (all steps verified)

1. **Guion regen** — `tools/guion.py` on the same `segmented.yaml` with the
   current profile: 82 lines, all `voice: narrador-qw-a`, 53 emotion blocks —
   identical to the old guion except the throat.
2. **Render** — voice-forge fragments (IndexTTS-2.5, engine up/warm): 82
   fragments, 666.4 s speech.
3. **Join** — `voice-forge join` (authored pauses, −18 LUFS):
   `episodio-qw.wav` — 724.45 s, −18.1 LUFS, peak −1.5 dBFS.
4. **Spans** — rule A re-verified against the old manifest (it reproduces the
   published spans exactly): 68.5 / 155.1 / 154.0 / 95.3 / 109.7 / 141.9 s,
   total 724.5 = joined ✓.
5. **Cue coverage** — the new voice runs +5.2% total vs the old, concentrated
   in the emotional acts (revelación +8.7 s, epílogo +13.6 s — the expressive
   dial slows the sad moments). FOUR spans outgrew their approved cues
   (act1 +0.1, act2 +4.0, revelación +5.3, epílogo +11.9 s). Resolution: the
   four cues were **re-drawn LONGER** (160/160/100/145 s) with the SAME
   approved captions imported byte-identically from
   `musica-por-capas/ace_capas_demo.py` (same bpm/keys/seed — stochastic new
   takes of the same design). The approved originals stay untouched in
   `musica-por-capas/`; the episode carries its own cue copies (episode
   inputs live with the episode, `workers/music.md`). Rejected: loop seams
   (11.9 s before the end in the epílogo) and atempo stretch (9.2% tempo
   change would show).
6. **Mixes** — per act at bed rule v2 (`--duck-db 6 --music-gain-db -10.46`,
   attack 15 / release 600 / ratio 5.0); every span ≤ its cue → **zero loop
   seams**. Concatenated: `episodio-qw-musica.wav`.

## Measurements (independent ebur128 on the outputs)

| Act | Span | LUFS-I | Peak (dBFS) |
|---|---:|---:|---:|
| prologo | 68.5 s | −17.9 | −4.2 |
| act1-contexto | 155.1 s | −18.0 | −3.6 |
| act2-escalada | 154.0 s | −17.9 | −4.5 |
| act3-revelacion | 95.3 s | −18.0 | −3.2 |
| act3-giro | 109.7 s | −17.9 | −4.6 |
| epilogo | 141.9 s | −17.9 | −2.4 |
| **episodio-qw-musica** | **724.5 s** | **−17.9** | **−2.4** |

## SHA-256 (first 16 hex)

Full episode `7cd87aeabbeb6984…` · narration `2b83fcc868e961a5…` ·
re-drawn cues: act1 `9421ec7ddb77efd1…` · act2 `c2e21c69264ffb20…` ·
revelación `6769989119897cbe…` · epílogo `a9a9e215cd58e9ad…`

## Reproduce

```bash
python3 tools/guion.py tests/e2e/prueba-actos-v2/segmented.yaml pasado-oscuro > evidence/guion.yaml
# voice-forge: render --fragments --trim, then:
python3 join_and_mix.py        # join → spans → coverage → mixes → concat → measure
python3 ace_regen.py           # only if a span outgrows its cue (GPU exclusive)
```

Per repo rule 11 (`tests/e2e/*/evidence/` is gitignored), the run products —
the narration, cue and mix wavs, and `join-mix-results.json` — live in
`evidence/` on disk and are NOT committed; the committed assets are the two
scripts and this README. The old narration
(`prueba-actos-v2/evidence/mini-episodio.wav`) and the approved original
cues stay untouched as the record.