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
  to its transient window on the GSAP timeline: in (~0.5 s after the scene
  start), readable dwell, out and gone within ~8 s —never the whole scene
  span (stills spans run tens of seconds to minutes); the card carries an
  inline-SVG date medallion beside the title/date/key point text;
- **ticker clips** —top-bar HTML clips in BURSTS only (opening ~20 s, act
  transitions, reveal/number moments —windows derived from the scene spans
  and documented per episode, e.g. in an overlay dwell audit), each burst's
  inner track (the item set duplicated once) translated by GSAP at the
  episode's reading speed inside its window, linear
  —seek-deterministic; no ticker clip exists outside its windows. Items:
  the scene's own `ticker` when declared, else the episode-level collected
  ticker (all scenes' items, first-appearance order, deduplicated), else
  no ticker clips at all;
- **an SVG overlay clip** spanning the composition: corner marks and a thin
  timeline progress rule whose ticks/dots sit at the exact scene-boundary
  fractions of the total —the LABELLED timeline (tick labels/dates on
  their band) shows only at the intro, dated scenes and closure; the thin
  progress sense may persist between windows (it carries no text).
  Grave register, no clip-art.

**Transient overlay rule (v5, operator verdict 2026-12-15).** Every HTML
text layer has an entrance, a readable dwell and an exit; nothing textual
dwells a whole scene. Worked windows on the Báthory chapter
(`tests/e2e/full-chapter-bathory/build_composition_max.py`): banner in
+0.5 s, gone +7.6 s; kinetic statement front-loaded, gone +6.7 s; marquee
bursts as above (max 20 s); labelled timeline gone +8.1 s after each dated
scene start. **The progress bars are transient too (addendum):** the top
progress bar and the bottom timeline rule/fill show only in brief windows
(opening seconds, act transitions, closure; the bottom rule shares the
labelled windows) —their fill values tween underneath the whole timeline
so any window reads exact, but no bar is ever permanently visible. No
element is always on: when no layer is scheduled, the frame is the still
(+ its crossfade/Ken Burns movement) and the narration only.
**Text-exclusivity invariant (v9.1/v9.2, operator verdict on short v9,
2026-12-15):** at most ONE text element is on screen at any time among
{statement, banner, date-highlight, question-card, takeover text} — show →
read → disappear → next. Per scene the order is kinetic statement first
(front-loaded), THEN the banner (entering the instant the statement is
gone, ~7 s window); date/question cards sit at their narration beat only
if the slot is free, else defer to the next free slot within the same
scene (shift recorded in the audit), and a date card with no in-scene slot
drops (card only — the date remains in banner/ticker data). Takeover and
closing-question windows are fixed and registered before deferrable cards
are placed around them. The **ticker top strip is a separate zone** (sole
element there) and is exempt. Builders must emit a per-scene text-window
audit and assert pairwise overlaps == 0, failing the build otherwise.

**Takeover segments** where the script calls for them: for a documented
span the still yields (crossfade out/in) to a full-screen centered HTML/SVG
sequence —e.g. an early timeline overview (markers at their
narration-time fractions) and a reveal numbers sequence (centered
count-up bars replacing the still) —then the still resumes; takeover
windows are listed in the overlay dwell audit like every other layer.
Verify after render with an overlay dwell audit (per layer: window vs
scene span, max dwell per element class, takeover windows) plus
thumbnails inside and after each window type, takeover moments included.

Absent intent ⇒ absent layer: a v1 composition (shot only) still builds and
renders, with crossfade/Ken Burns/SVG execution over the stills and no
banner or ticker invented. Verify after render, in addition to the v1
checks: extracted thumbnails at a banner moment (inside its dwell), the
same layer AFTER its exit window (gone), a ticker burst on and off, and a
mid-fade moment (scene boundary + ~0.3 s) show the layers on the right span.

**The port.** Any renderer takes one composition directory and answers an MP4
plus a checks report; `tools/gate.sh` refuses a composition that fails the
law, and refuses to pass without a report this run produced. A paid or cloud
renderer must keep that: the same composition, the same video.

**Retire when:** the MP4 stops being a function of timeline time, or another
renderer answers the same HTML for less. Retiring is deleting this entry;
nothing under `catalogs/` or `agents/` names the tool.
