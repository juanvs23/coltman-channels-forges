# narrador-qw-a — narrator switch sample (Pasado Oscuro)

**Operator instruction 2026-12-17:** the channel narrator becomes the
qw-a voice (`tests/e2e/voz-qwen/evidence/renders/qw-a.wav` — the Qwen male
pick, 89.6 Hz rendered median). The switch is wired; this sample is for the
operator's ear to confirm. `storyteller_grave` is kept in both catalogs —
one profile field reverts if the ear rejects it.

## The sample

`evidence/muestra-narrador.wav` — the approved prologue hook (L1+L2,
`tests/e2e/prueba-prologo/lines.yaml`), narrated through the full chain:
voice-forge `preview` → IndexTTS-2.5 cloning the registered `narrador-qw-a`
reference (Qwen3-TTS VoiceDesign design "qw-a", `origin=designed`), emo dial
`afraid=0.3` (the hook arc's peak).

| Measurement | Value |
|---|---|
| Duration / rate | 12.57 s @ 22050 Hz (IndexTTS native) |
| F0 median | **93.1 Hz** (design render 89.6 Hz; reference narrator ~79 Hz) |
| F0 p10–p90 | 81.0–112.0 Hz (≈5.6 st — contour present, not flat) |

The design depth survives the clone (+3.5 Hz vs the design's own take-to-take
spread) and IndexTTS adds the pitch movement the flat Qwen design lacked —
the two-engine architecture doing its job (design = neutral voice,
narrator = emotionality).

## The wiring (four places moved together)

1. voice-forge catalog: `narrador-qw-a` registered from
   `tests/e2e/voz-qwen/evidence/designs/qw-a.wav` (the neutral design voice,
   `origin=designed`, design brief + transcript carried in the entry).
2. `catalogs/voices/narrador_qw_a.yaml` — channel identity entry
   (es / low / deep; mechanism-neutral per §4).
3. `workers/voice-slugs.yaml` — `narrador_qw_a: narrador-qw-a` (the throat
   mapping, declared after hearing it, per the file's own contract).
4. `channels/pasado-oscuro/profile.yaml` — `narrator.voice: narrador_qw_a`.

`tests/test_guion.py` snapshots updated (two assertions pinned the old
narrator slug): legitimate contract change — the narrator identity moved by
operator decision; the assertions stay exact, only the slug changed.
224 tests OK; `validate.py pasado-oscuro` OK.

## Verdict

Sample delivered for the ear. Adoption stands unless the operator rejects
it — revert is one field (`narrator.voice` back to `storyteller_grave`).