# images — the stills

**Tool:** `/mnt/1TB/IA/coltman-images-service` · `bin/coltman-images generate --prompt P --out <abs.png>`

**The cycle:** a loopback server on `127.0.0.1:8420`, one model at a time,
started by hand (`coltman-images start [--model ID]`, ~11–15 s warm-up) and
stopped by hand. `generate` never starts it: no server is exit 4. One request
at a time. Exclusive with music; shares with voice (this last is unverified).

**The models.** `moss-dmd-int8` is the production entry (1280×720, ~41 s,
6.2 GB peak). `flux2-klein-4b-gguf-q4` is the draft entry and the default when
`start` names none (1152² or 1536×864, ~13–29 s, 4.8 GB peak). Start the one
the channel's look needs; the service's README calls klein "promoted" while its
roster says MOSS is production —ask the roster, not the README. Sizes above a
model's ceiling need `--upscale`, and the answer says so (`upscale.from`).

**The style is a name.** `catalogs/styles/<name>.yaml` carries the prompt, the
anchor, the levels and the palette variants. **The adapter reads all of it; the
brief carries only the anchor**, because the anchor is a law —era fidelity— and
the prompt is a technique. The request vocabulary is closed: prompt, seed,
width, height, steps, out, upscale, lora, image, expect_model. There is **no
negative prompt and no guidance field**, so a style cannot rely on either.

**Steps:** 8, not 4, for klein: four steps produce a measured occlusion defect.

**Auth:** none — the service runs on this machine; no key, and no endpoint
outside it. No per-request timeout: only `stop` aborts.

**Smoke:** `curl -s localhost:8420/health`

**The port.** Any replacement, local or paid, takes `prompt`, optional `seed`,
`width`, `height`, `steps` and reference images, and answers one PNG at an
absolute path plus `seed`, size, `model` and `render_s` — and whether pixels
were synthesized by an upscale. Its errors are four kinds: invalid request (do
not retry), render failed (retry once), unavailable, and missing asset or auth.
It declares its own limits and refuses past them instead of resizing silently.
A paid adapter adds the key through the environment, never a catalog, plus a
cost per still and rate-limit backoff.

**Always pass an absolute `--out`:** the service's own `out/` holds 312 files
and grows unbounded inside its tree.

**Retire when:** a still that meets the anchor's era fidelity stops arriving
at 8 steps, or a cheaper model answers the same call. Retiring is deleting
this entry: nothing under `catalogs/` or `agents/` names the tool, so nothing
else moves.
