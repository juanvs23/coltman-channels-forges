# render — HTML to MP4

**Tool:** `HyperFrames` · `npx hyperframes render --workers N -o out.mp4`

**Measured:** 5 minutes at 1080p in 3 m 20 s, and a VRAM peak of 307 MiB —the
same as idle. The render is the only worker that costs nothing, so it is the
only one that can run beside any other.

**Determinism:** same HTML, same MP4. Everything visible must be a function of
timeline time —no clocks, no random, no network. Libraries are inlined, not
fetched.

**Provenance, checked 2026-12-07.** HyperFrames is maintained at
`github.com/heygen-com/hyperframes` (Apache-2.0); it is not deleted or
archived. The account `github.com/hyperframes` is an unrelated empty one. The
operator's other candidate is `fframes` (two f's), a different tool: see
`workers/README.md`, *Watched, not wired*. The CLI on this machine is
0.9.104 and the repository was already several minors ahead —pin a version and
re-run `tools/gate.sh` on a golden composition before moving it. The determinism
above is the project's own measurement, not re-run on 2026-12-07.

**Telemetry:** it becomes account-linked after `auth login`; set
`HYPERFRAMES_NO_TELEMETRY=1`.

**Auth:** none — it renders locally; no key, no account.

**Smoke:** `hyperframes --version`

**Composition inputs (the assembler's video contract).** The composition
directory carries: one still per scene (`<scene>.png`, the image capability's
output), the finished mix as the single audio track (`mix.wav` —narration
with the per-scene music already laid by `tools/music_mix.py`, never a raw
bed the composition must guess at—), and an `index.html` whose clips are
timed by the voice fragments manifest: each line's span is its measured
`duration_s` plus its authored `pause_after_ms`, summed in order —exact
milliseconds from the manifest, never estimated. The root element declares
that total as its data-duration attribute; image clips sit on track 0
with start/duration attributes per scene span, the audio clip spans the whole
composition. Libraries (GSAP) are local files in the composition directory,
inlined —no CDN, per Determinism above. Verify after render: ffprobe
streams + duration against the mix, frames extracted at scene boundaries.

**The port.** Any renderer takes one composition directory and answers an MP4
plus a checks report; `tools/gate.sh` refuses a composition that fails the
law, and refuses to pass without a report this run produced. A paid or cloud
renderer must keep that: the same composition, the same video.

**Retire when:** the MP4 stops being a function of timeline time, or another
renderer answers the same HTML for less. Retiring is deleting this entry;
nothing under `catalogs/` or `agents/` names the tool.
