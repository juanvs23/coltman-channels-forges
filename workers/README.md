# workers — the sockets, not the asset

Nothing here is an implementation. Each file says **how to call** a tool that
already exists and owns its own code. A worker is a paragraph, and replacing a
tool is replacing a paragraph.

The rule: no catalog, no craft and no channel names a tool, a model, an
endpoint or a version. If one does, it has taken a level below its own.

| Worker | Calls | Replaced by |
| --- | --- | --- |
| `voice.md` | `voice-forge` —local TTS, Ming-3 + tone-color-vc | any TTS |
| `music.md` | `ACE-Step` —local music composition | any music model |
| `images.md` | `coltman-images-service` —FLUX.2 klein / MOSS-Image | any image model |
| `render.md` | `HyperFrames` —HTML to MP4, deterministic | any renderer |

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
  **Spike, measured 2026-12-07 on this machine** (Rust and the clone both under the IA folder
  of the data disk, v1.4.4): it builds and renders. The smallest
  example (30 s, 1080p, silent) renders in 2.5 s; the audio example (47 s with a
  video layer, waveform and subtitles) in 47 s —about real time, on the CPU—,
  and its `inspect` and `audio analyze` (−24.9 LUFS, true peak −6.8 dBTP) work.
  The GPU did not help: `--renderer gpu` gave the same time (the audio example
  does not register Skia, so it ran on the CPU), and on the trivial scene the
  CPU x264 encode dominates. Not comparable with HyperFrames' 3 m 20 s for five
  minutes, which was a real composition. **Not measured:** ducking under a
  voice-over, a real channel composition, determinism. **Costs:** a first build
  of 4–8 minutes, Rust plus clang, nasm and the x264, x265, opus and vpx
  development packages; the prebuilt FFmpeg it downloads expects x264 build 163
  while Nobara ships 165, so a build with only `h264` fails to link until
  `FFMPEG_FORCE_BUILD=1` is set and the `ffmpeg-sys-fframes` package is cleaned.
  Its README installs the skill with `npx skills add`, which §1 forbids: read
  it as a snapshot with provenance. Verdict: **watch**; the next evidence is a
  voice-over with `duck_under_voice` and one real episode composition.
- **FableCut** (a browser video editor, MIT, `ronak-create/FableCut`) —a
  timeline held in one `project.json`, driven by MCP tools and a REST API on
  localhost; it needs Node 22+ and Chromium. It overlaps the render socket only
  at "timeline to MP4"; its fit would be a finishing step (cuts, mix, captions,
  loudness). Five months old and releasing almost daily: spike one pinned
  release and one headless export before wiring.
- **Blender** (optional 3D for animation) —headless as `blender -b scene.blend
  -P script.py`, producing frames or an MP4 that a composition or editor takes
  as media. Pin the 5.2 LTS line; use a subprocess adapter with parametrised
  templates and skip the interactive MCP servers (they drive a running GUI and
  run arbitrary Python). Flags unverified against 5.3.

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
