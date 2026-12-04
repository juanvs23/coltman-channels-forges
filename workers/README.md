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
