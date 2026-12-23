# voice — narration

**Tool:** `/mnt/1TB/IA/voice-forge` · `uv run voice-forge render <guion.yaml> --out <wav>`

**The cycle:** one engine at a time, and released: `up`, `warm`, `render`,
`down`. Measured: the engine holds ~1,6 GB. It shares the card with image
generation and with nothing heavier. Output is a 44.1 kHz mono WAV.

**The input.** A `guion.yaml` of `lines[]`, each with a `voice` and a `text`
(or a `source`), and optionally `emotion`, `speed` and `pause_after_ms`. Domain
errors go to stderr with exit 2; keys it does not know are ignored in silence,
and the render returns no per-line timings.

**The role-to-voice join, closed for narration on 2026-12-07.** The segmenter's
lines say `voice: narration` or `dialogue` —a role— while voice-forge needs a
catalog slug. `tools/guion.py <segmented.yaml> <channel>` writes the guion this
tool reads: narration takes the channel's `narrator.voice` through
`workers/voice-slugs.yaml`; dialogue needs `--cast <speaker>=<voice>`, because
the writer declares a character's voice as free text and nothing may guess it; a
voice with no declared slug is refused. voice-forge's own parser accepted the
166 lines of the chapter-2 segmentation. Emotion and speed are not emitted, and the digits are spelled in words (`spoken`).
**What stays open.** Two of the three catalog voices have no declared slug
(`alex_deep` has candidates nobody has heard against its descriptors;
`iris_warm` has no counterpart). The channel's `instruct` does have a field: the
per-line free-text `emotion.hint`; with the eight emotion axes and `speed` it is
composed into one Spanish instruction for the model. Measured 2026-12-07
(`tests/e2e/voice-emotion/`): a hint slows the delivery about 6% and any
instruction narrows the pitch variability, but **`speed` does not control speed**
(0.85 changed nothing, 1.15 was slower) and nobody has listened to whether the
emotions sound right. Mapping a delivery to axes stays a listening decision.

**The defect, not reproduced.** Short texts were recorded here as rendering a
~6,9 s silence when they are not the first request of a session (never found in
voice-forge's own docs). On 2026-12-07 two renders looked for it: 14 real lines of
12–36 words (longest silence 1,32 s) and 6 lines of 1–7 words (longest 1,28 s).
Per-line rendering with `pause_after_ms` works; the old "one paragraph per render"
rule cost the narration its written silences.

**The pace.** The engine speaks at **192–196 words per minute** on this voice,
against the 137 the chapters are designed for. Measured (`tests/e2e/pacing-diagnosis/`,
`tests/e2e/voice-model/`): no instruction or structured control moves it more than
7% (not `speed`, not English freeform, not the structured slow value); **punctuation
does** (a comma or full stop is a pause of 0.2–0.4 s: 209 wpm with none, 174 with a
comma at every breath, a new line adds nothing, repeating a sign adds nothing); and a
**time-stretch** does, but **it is not for narration**: `voice-forge render --tempo` (0.20.0)
stretches the rendered line, and both stretchers (rubberband, atempo at 0.82) sounded
robotic to the operator on 2026-12-08, while the raw and the mastered renders did not.
Keep it for a declared theatrical effect. The pace of a narration is the engine's
articulation (about 190 words/min on Ming, 187 on Chatterbox, against ~145 for a real
narrator) plus **spacing**, and spacing has exactly one owner: the per-line
`pause_after_ms` the segmenter authored, materialised here and nowhere else —
`voice-forge render --fragments --trim` writes one wav per line and `voice-forge join`
puts them together with each line's `pause_after_ms` as its per-line override
(exactly the authored milliseconds, measured exact within 50 ms; a uniform
`--gap-ms` is a fallback default, never an addition on top of a line's authored
pause). No later stage adds silence for the same pause: the assembler preserves
the materialised gap on the timeline and must not insert a second empty segment
for it (double silence). See `docs/locutor-norms.md`.

**The engine is a measured choice, not a given.** On 2026-12-08 the operator's ear found
Ming (the default) metallic with a generated reference and boxy with a human one, and found
Chatterbox (GGUF, same `audio.cpp` host, MIT, 24 kHz native) clean with the operator's 118 s
recording as the clone reference. The harness (trim, join) was verified bit-exact against
the raw engine output, so the defect was the engine. A longer clean reference clones better
(pitch spread between lines 7.2 st with a 3 s derived voice, 1.8 st with a 118 s one).
Chatterbox misreads digits (7 of 9 cases), so `tools/guion.py` spells them in words first
(`tools/spoken.py`). **The channel's voice is `storyteller_grave`**: Chatterbox cloning a generated 34 s reference, at
its default `exaggeration` 0.5 and `guidance_scale` 0.5 (the operator's ear, 2026-12-08, over 1.1 and 1.4). Tried and not
adopted: Ming (thin, high), Zonos3 (rain-like noise, clipped word endings, dropped words), CosyVoice3 (Apache, 2.2 GB, its
`instruct` template moves the pace to 143 words/min and the intonation up, but the operator hears the voice rising at the
end of each word; no measurement of ours shows it, so the ear stands). It is wired into voice-forge (0.21): `VOICEFORGE_SPEECH_ENGINE=auto` picks it when
its model is on disk, and `voice-forge verify-lines <manifest>` transcribes each fragment and
reports the share of the text heard, because an engine can drop words without failing (Zonos3 did).

**The voice is a name.** The catalog declares `language`, `pitch`, `timbre`.
The channel's `instruct` is the taste. The recipe and the WAV belong to the
tool, not to this project.

**Auth:** none — it renders locally under `uv`; no key, and no call outside
this machine.

**The port.** Any replacement, local or a paid TTS API, takes ordered lines
(role or voice name, text, optional emotion, speed and pause) and answers one
audio file plus the start and end of every line —the timings are what a
subtitle and the montage need, and today they are estimated. It rejects a key
it does not know instead of ignoring it. A paid adapter adds the key through
the environment and a cost per character.

**Retire when:** the ~6,9 s silence on short texts is not fixed upstream, or
another throat serves `catalogs/voices/` with the same instruct. Retiring is
deleting this entry; nothing under `catalogs/` or `agents/` names the tool.

**Hook timing (transversal, todos los regímenes/canales).** La narración no
espera a una intro. Inicio de voz a `0.5–0.8s` (máx. 3 s). Música/cama a `0.2s`
(bajo la voz, nunca música sola al arranque). La promesa/gancho del episodio
debe quedar clara entre `3–7s`. Los primeros 15 s definen retención (medir
15s/30s): no hay cáratula bloqueante, no hay silencio muerto, no hay saludo
largo antes de la promesa. El título/logo va como overlay corto o lower-third,
no como parada.
