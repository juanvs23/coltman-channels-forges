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
that total as its data-duration attribute; the audio clip spans the whole
composition. Libraries (GSAP) are local files in the composition directory,
inlined —no CDN, per Determinism above. Verify after render: ffprobe
streams + duration against the mix, frames extracted at scene boundaries.

**Composition v2 layers (when writer `visual` intent carries them).** The
worked pattern is the episode builders
(`tests/e2e/full-episode-*/build_composition.py`); the inputs they consume
beyond the stills and the mix are the scene spans plus, per scene, the
writer's extended visual intent (`banner {title, date, key_point}`,
`ticker [{date, text}]` —forwarded by `tools/guion.py`, carried on the
segmented lines). The composition then carries:

- **crossfades** —image clips sit one per scene on distinct tracks; each
  still except the last extends ~0.6 s past its scene span, and the GSAP
  timeline (paused, seeked —a function of timeline time, never wall-clock
  CSS) fades the next still in over the overlap and the outgoing still out;
- **Ken Burns** —the GSAP timeline animates each still's scale/translate
  slowly (zoom in/out, pan) across its full extended span, direction chosen
  deterministically per scene index;
- **banner clips** —one HTML clip per scene that declares a banner, timed
  exactly to the scene span, animated in (~0.3 s after the scene start) and
  out (before the scene end) on the GSAP timeline; the card carries an
  inline-SVG date medallion beside the title/date/key point text;
- **ticker clips** —one top-bar HTML clip per scene, its inner track
  (the item set duplicated once) translated by GSAP from 0% to −50% across
  the scene span, linear —a seamless, seek-deterministic marquee. Items:
  the scene's own `ticker` when declared, else the episode-level collected
  ticker (all scenes' items, first-appearance order, deduplicated), else
  no ticker clips at all;
- **an SVG overlay clip** spanning the composition: corner marks and a
  timeline rule whose ticks/dots sit at the exact scene-boundary fractions
  of the total —grave register, no clip-art.

Absent intent ⇒ absent layer: a v1 composition (shot only) still builds and
renders, with crossfade/Ken Burns/SVG execution over the stills and no
banner or ticker invented. Verify after render, in addition to the v1
checks: extracted thumbnails at a banner moment, a ticker moment and a
mid-fade moment (scene boundary + ~0.3 s) show the layers on the right span.

**The port.** Any renderer takes one composition directory and answers an MP4
plus a checks report; `tools/gate.sh` refuses a composition that fails the
law, and refuses to pass without a report this run produced. A paid or cloud
renderer must keep that: the same composition, the same video.

**Retire when:** the MP4 stops being a function of timeline time, or another
renderer answers the same HTML for less. Retiring is deleting this entry;
nothing under `catalogs/` or `agents/` names the tool.
