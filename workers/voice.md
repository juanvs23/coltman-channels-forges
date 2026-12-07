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
166 lines of the chapter-2 segmentation. Emotion and speed are not emitted.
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
against the 137 the chapters are designed for. Neither `speed` nor a hint such as
"narra muy despacio" slows it (+0 to +4%); a time-stretch of the rendered audio
does (0.70 gives 137 wpm, 0.75 gives 147). Measured in
`tests/e2e/pacing-diagnosis/`; the stretch has not been listened to.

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
