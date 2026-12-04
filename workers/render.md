# render — HTML to MP4

**Tool:** `HyperFrames` · `npx hyperframes render --workers N -o out.mp4`

**Measured:** 5 minutes at 1080p in 3 m 20 s, and a VRAM peak of 307 MiB —the
same as idle. The render is the only worker that costs nothing, so it is the
only one that can run beside any other.

**Determinism:** same HTML, same MP4. Everything visible must be a function of
timeline time —no clocks, no random, no network. Libraries are inlined, not
fetched.

**Auth:** none — it renders locally; no key, no account.

**Retire when:** the MP4 stops being a function of timeline time, or another
renderer answers the same HTML for less. Retiring is deleting this entry;
nothing under `catalogs/` or `agents/` names the tool.
