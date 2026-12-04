# voice — narration

**Tool:** `/mnt/1TB/IA/voice-forge` · `uv run voice-forge render <guion.yaml> --out <wav>`

**The cycle:** one engine at a time, and released. Measured: the engine holds
~1,6 GB. It shares the card with image generation and with nothing heavier.

**The defect:** short texts render a ~6,9 s silence when they are not the first
request of a session. Long texts (a paragraph) never do. So: **one paragraph
per render**, never one sentence.

**The voice is a name.** The catalog declares `language`, `pitch`, `timbre`.
The channel's `instruct` is the taste. The recipe and the WAV belong to the
tool, not to this project.

**Auth:** none — it renders locally under `uv`; no key, and no call outside
this machine.

**Retire when:** the ~6,9 s silence on short texts is not fixed upstream, or
another throat serves `catalogs/voices/` with the same instruct. Retiring is
deleting this entry; nothing under `catalogs/` or `agents/` names the tool.
