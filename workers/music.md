# music — the bed

**Tool:** `/mnt/1TB/IA/ace-step-mcp` · stdio MCP `ace_step_generate`, over the engine at `/mnt/1TB/IA/ACE-Step-1.5` (API on port 8001)

**The cycle:** exclusive. The wrapper owns the lifecycle —`ace_step_status`,
`boot`, `warm`, `generate`, `shutdown`— and refuses a job when free VRAM is
low (1000 MiB warm, 5500 MiB cold). Measured peak ~5,5 GB. It shares the card
with the HTML render (which costs ~0) and with nothing else —music plus images
is a measured OOM. A timeout leaves an orphan GPU job: poll `ace_step_task_status`.

**The budget:** the tier allows 480 s per job with the LM (the API itself
accepts 10–600 s). A 15-minute piece is several jobs, and the seam between
them has no strategy yet: seeds are not reproducible, so a repeated seed does
not make two pieces match.

**The mood is a name.** `narrative.moods` resolves to `catalogs/music/<mood>.yaml`
—`energy`, `valence`, `tempo`—which are rules, not a prompt. The adapter turns
them into a prompt, a `bpm` and a `key_scale`; that mapping is a proposal that
nobody has listened to (the moods are still `provisional`).

**Output:** an audio file and `meta.json` under `/mnt/1TB/IA/music-library/`.
The wrapper's defaults are for songs (Spanish vocals, −14 LUFS); a bed under
narration wants instrumental, `lyrics` empty, and loudness left to the mixer.

**Auth:** none locally — the API listens on port 8001 on this machine; a bearer
key is optional (`ACESTEP_API_KEY`). The wrapper is **not registered** in any
harness yet; registering it is the operator's step.

**Smoke:** `curl -s localhost:8001/health`

**The port.** Any replacement takes mood tokens, `duration_s` and
`instrumental`, and answers one audio file plus its duration, format and
measured loudness. It honours the duration within a stated tolerance and fails
with a typed error —busy, out of memory, timeout, refused— never with a short
file in silence. Boot and shutdown are the adapter's business; a paid API
makes them no-ops. Audio is not deterministic: a test asserts metadata, never
the waveform.

**Retire when:** the 480 s budget per job stops covering the tier's pieces, or
a composer answers the same `catalogs/music/` rules. Retiring is deleting this
entry; nothing under `catalogs/` or `agents/` names the tool.
