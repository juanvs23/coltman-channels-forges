# voice — narration

**Tool:** `/mnt/1TB/IA/voice-forge` · `uv run voice-forge render <guion.yaml> --out <wav>`

**The cycle:** one engine at a time, and released: `up`, `warm`, `render`,
`down`. Measured: the engine holds ~1,6 GB. It shares the card with image
generation and with nothing heavier. Output is a 44.1 kHz mono WAV.

**The input.** A `guion.yaml` of `lines[]`, each with a `voice` and a `text`
(or a `source`), and optionally `emotion`, `speed` and `pause_after_ms`. Domain
errors go to stderr with exit 2; keys it does not know are ignored in silence,
and the render returns no per-line timings.

**The gap, measured on 2026-12-07.** The segmenter's lines say `voice:
narration` or `dialogue` —a role— while voice-forge needs a catalog slug, and
nothing maps one to the other. Its slugs use hyphens where this
project's catalog names use underscores, and one catalog voice (`iris_warm`)
has no counterpart there. The channel's `instruct` and `delivery` have no field there: the
render takes only a per-line emotion and speed. Until an adapter owns that
mapping, a render needs it done by hand.

**The defect:** short texts render a ~6,9 s silence when they are not the first
request of a session; recorded here, and not found in voice-forge's own docs
(unverified). Until it is checked: **one paragraph per render**, never one
sentence.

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
