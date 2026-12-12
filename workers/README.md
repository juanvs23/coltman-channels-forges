# workers — the sockets, not the asset

Nothing here is an implementation. Each file says **how to call** a tool that
already exists and owns its own code. A worker is a paragraph, and replacing a
tool is replacing a paragraph.

The rule: no catalog, no craft and no channel names a tool, a model, an
endpoint or a version. If one does, it has taken a level below its own.

| Worker | Calls | Replaced by |
| --- | --- | --- |
| `voice.md` | `voice-forge` —local TTS, Chatterbox (the channel voice `storyteller_grave`, at its defaults) | any TTS |
| `music.md` | `ACE-Step` —local music composition | any music model |
| `images.md` | `coltman-images-service` —FLUX.2 klein / MOSS-Image | any image model |
| `render.md` | `HyperFrames` —HTML to MP4, deterministic | any renderer |

## Decision of 2026-12-07 (the operator)

HyperFrames stays the **primary** renderer; fframes is the **second option**,
for fast batch renders, 3D or shader sequences and audio-heavy pieces. The
choice is per channel or per scene through the port, never a migration: nothing
under `catalogs/` or `agents/` changes either way. 3D from Blender is an
**operator tool** (the official Blender Lab MCP, below), not part of the
automated flows.

## Watched, not wired

Three tools were reviewed on 2026-12-07 and given **no entry**: an entry is a
promise that `probe.py` can run it, and none has been run here.

- **fframes** (`dmtrKovalenko/fframes`, MIT, Rust, v1.4.4 released 2026-12-07)
  —a render candidate for the same port as HyperFrames. A composition is a Rust
  crate whose frames are SVG trees; its agent skill drives one CLI: `timeline`,
  `inspect --fail-on warning`, `frame`, `audio analyze` (LUFS, true peak),
  `render`. It ducks music under voice (`duck_under_voice`), has captions and
  draws on the GPU through Vulkan, which this machine has for the NVIDIA card
  as well as the Intel one. Its `inspect` and `audio analyze` are the shape of
  the checks report the port asks for.
  **Spike, measured 2026-12-07 on this machine** (full report and raw log in
  `tests/e2e/fframes-hook/`): it renders the same chapter-2 hook that
  HyperFrames rendered in 43.8 s (three stills, 45.2 s of narration, 1080p30)
  in 6–28 s depending on the x264 preset and the machine load —1.6× to 7×
  faster, files 2–4× larger—, byte-identically on repeat. `inspect`, `timeline`
  and `audio analyze` work; `duck_under_voice` drops a bed exactly 12 dB under
  the voice, but a single narration file never releases the duck in its own
  pauses (one track per paragraph releases partially). The NVIDIA card halves
  the CPU load without changing the wall time, and only when
  `VK_ICD_FILENAMES` points at it. **Not measured:** motion, captions, quality
  against HyperFrames, ducking during the voice, an agent writing the Rust.
  **Costs:** a first build of 4–8 minutes; Rust plus clang, nasm and the x264,
  x265, opus and vpx development packages; the prebuilt FFmpeg it downloads
  expects x264 build 163 while Nobara ships 165, so a build with only `h264`
  fails to link until `FFMPEG_FORCE_BUILD=1` is set and `ffmpeg-sys-fframes` is
  cleaned. Its README installs the skill with `npx skills add`, which §1
  forbids: read it as a snapshot with provenance. Verdict: **a viable second
  adapter for the render port**, still unwired: what remains is a gate built
  from `inspect` and `audio analyze`, motion and captions on a real scene, and
  one full chapter.
- **FableCut** (a browser video editor, MIT, `ronak-create/FableCut`) —a
  timeline held in one `project.json`, driven by MCP tools and a REST API on
  localhost; it needs Node 22+ and Chromium. It overlaps the render socket only
  at "timeline to MP4"; its fit would be a finishing step (cuts, mix, captions,
  loudness). Five months old and releasing almost daily: spike one pinned
  release and one headless export before wiring.
- **Blender** (optional 3D for animation) —**installed 2026-12-07 as an operator
  tool**, in two forms. (1) The official **Blender Lab MCP**
  (`projects.blender.org/lab/blender_mcp`, v1.0.3, GPL-3.0-or-later, updated for
  Blender 5.2): a Blender add-on plus an MCP server over stdio, joined by a local
  TCP socket (port 9876). Installed under the IA folder of the data disk, with the
  add-on enabled in Blender 5.2.4 LTS (it needs 5.1 or newer). Its tests: 41 of
  41 server tests pass, and 38 of 41 against a real Blender; the 3 errors are the
  documentation tools (API docs, manual search), a defect upstream shares with
  its own parser test, which fails on Python 3.14 and on 3.12 alike. (2) For the
  automated pipeline, still only the plan: a subprocess adapter, headless,
  with parametrised templates, producing frames or an MP4 that a composition
  takes as media. **Risk:** the MCP runs arbitrary Python as the invoking user
  (its own weak sandbox is guidance, not isolation): work on copies of the
  `.blend`, with a dedicated output folder. It is not registered in any harness;
  that is the operator's step. The community server with the most stars
  (ahujasid) was not chosen: it adds cloud 3D generators and a default
  anonymous usage record. Blender prints an OpenColorIO error at start (its 2.5
  colour config against the system's 2.4 library): check colour on a first
  render.

The wired renderer is alive and maintained (see `render.md`); the spike above
is the evidence that decides whether a second one earns an entry.

## The entry

A worker file opens with its capability — `# <socket> — what it answers` —
and holds one entry per tool. An entry starts at the line that names how it
is called, and declares five things, each a labelled paragraph:

| The field | The label | What it says |
| --- | --- | --- |
| the call shape | `**Tool:**` | how it is called; its first token is the entry's name |
| the capability | the file's banner | what the socket answers |
| the auth expectation | `**Auth:**` | what it takes to be let in |
| the cost or limit | `**Cost:**`, or `**The cycle:**` / `**The budget:**` / `**Measured:**` | what it costs, measured |
| the retire note | `**Retire:**` | when it stops serving, and what deleting it costs |

`**Smoke:**` — one command that proves the tool answers — is optional, and it
is what `--live` runs. An entry without one is checked dry and never called.

## Swapping a tool

1. **Write the entry for the candidate**, in the socket's file, next to the
   one it would replace. Nothing else moves: no catalog, no craft and no
   channel names a tool, which is §4 and is why this is a paragraph edit.
2. **Probe it.** `python3 tools/probe.py <socket>` must pass dry — every entry
   declares the five fields — and then once live, one entry per run:
   `python3 tools/probe.py <socket> --live --entry <name>`. The card holds one
   heavy generator at a time; two at once is a measured impossibility, so the
   probe refuses more than one entry per invocation.
3. **Re-run the suite:** `python3 -m unittest discover -s tests`. It fails
   until the new tool's name is declared in `BANNED`, at the top of
   `tests/test_sockets.py`. That refusal is the swap being recorded: a name
   the guard does not know is a name it refuses, and the declared list is
   where the project's tool history lives.

## Retiring a tool

Delete its entry. Nothing under `catalogs/` or `agents/` moves, because
nothing there names the tool — that is the whole point of §4, and
`tests/test_sockets.py` is what keeps it true.

A socket may be left empty. The flow declares the gap — `probe.py` lists the
socket with zero entries — rather than failing silently later.
