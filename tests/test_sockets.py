"""The sockets law — AGENTS.md §4 — as an executable test.

Run: python3 -m unittest discover -s tests

§4 says the tools are sockets: image generation, music, narration and
rendering are replaceable, `workers/` documents how each is called, and
nothing under `catalogs/` or `agents/` may name a tool, a model, an
endpoint or a version. Until this file existed that law was a comment:
no tool and no test refused a tool name below the boundary.

Two assertions, and they are two halves of one gate:

  A. the declared list does not drift from the workers — every tool name
     `workers/` names is declared below, so a worker that names a new tool
     fails here until the name is declared. That is the test before the
     tool enters: the swap is recorded at the moment the list grows, and
     the guard learns instead of being maintained by memory.

  B. the boundary holds — no declared name appears in any file under
     `catalogs/` or `agents/`. On failure the file, the line number and
     the line are printed: a refusal names the fault, it does not
     summarise it.

No skip, no mock, no read outside this repository.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKERS = ROOT / "workers"
GUARDED = (ROOT / "catalogs", ROOT / "agents")

# The names this project has ever wired, in ONE place. Every one is a tool,
# a model, an endpoint or a version — never a word that could be one.
# The first block is what the workers name today, in backticks or on a
# **Tool:** line — the two places a name is written here. The second block
# is named in the README table without backticks, plus the history this
# project has already used and discarded, which is exactly what a catalog
# must never resurrect.
BANNED: tuple[str, ...] = (
    # named in the workers today, in backticks or on a **Tool:** line
    "ace-step",
    "ace-step-1.5",  # the engine under the music wrapper
    "ace-step-mcp",  # the wrapper itself
    "blender",  # optional 3D worker (workers/blender.md)
    "blender-mcp",  # its MCP wrapper
    "coltman-images",  # the binary of the images service
    "coltman-images-service",
    "gflow",  # google-flow CLI/MCP wrapper (workers/google-flow.md)
    "hyperframes",
    "hyperframes-cli",
    "hyperframes-registry",
    "nano2-lite",  # google-flow model alias
    "nano2.1",  # google-flow model alias
    "voice-forge",
    "verify-lines",  # its command that checks each fragment against its text
    # named in the README table without backticks, and the discarded history
    "dall",
    "fablecut",
    "flux",
    "fframes",  # a render candidate, watched and not wired
    "ffmpeg-sys-fframes",  # its FFmpeg binding crate
    "flux2-klein-4b-gguf-q4",  # the images service draft entry
    "flux.2",
    "gemma",
    "google-api-python-client",  # the youtube upload adapter's dependency
    "google-auth",               # (workers/publish.md); stage mode needs neither
    "llama.cpp",
    "midjourney",
    "ming-3",
    "moss-dmd-int8",  # the images service production entry
    "moss-image",
    "omniroute",
    "qwen",
    "stable diffusion",
    "step-5",
    "stepfun",
    "tone-color-vc",
    "videoserver",
    "yt-studio",  # the YouTube MCP server — the publish push path (worker-named)
    "yt-studio-mcp",
)

# A data file is not a tool, and a measurement is not a name: `<name>.yaml`
# and `307 MiB` are read past before anything is called a name.
DATA_SUFFIXES = (".md", ".yaml", ".py", ".json", ".mp4", ".wav", ".html", ".txt", ".sh")
UNITS = {"mib", "gib", "mb", "gb", "kb", "tb", "fps", "hz", "ms"}
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._+-]*$")
BACKTICK = re.compile(r"`([^`]*)`")
# A worker entry starts at its **Tool:** line — and a label is a label only
# when it opens the line, so prose that mentions `**Tool:**` names no tool.
# The first token of the value is the tool's identity.
TOOL_LINE = re.compile(r"^\*\*Tool:\*\*\s*(.+)", re.MULTILINE)
# A name is written in backticks or on the entry's own line — the two places
# this repo names a thing. Plain hyphenated prose ("re-run", "byte-exact") is
# English, not a tool, and a guard that fires on English is a guard that gets
# switched off.


def _shaped(token: str) -> bool:
    if "-" in token:
        return True
    if re.search(r"\.\d", token):  # FLUX.2, step-5 without the hyphen
        return True
    return any(c.isupper() for c in token) and any(c.islower() for c in token)


def _name(token: str) -> str | None:
    """One token, reduced to a name candidate or None. Never a guess."""
    token = token.strip("`<>()").rstrip(",;:")
    if not token or token.startswith(("-", "@", "#")):
        return None
    if "/" in token:
        token = token.rsplit("/", 1)[-1]
    if token.lower() in UNITS or token.lower().endswith(DATA_SUFFIXES):
        return None
    return token if NAME_RE.match(token) else None


def found_in_workers() -> dict[str, set[str]]:
    """Every tool name the workers name, per file. The learning pass."""
    found: dict[str, set[str]] = {}
    for path in sorted(WORKERS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        names: set[str] = set()
        # the entry's own identity, wherever it is written
        for line in TOOL_LINE.finditer(text):
            token = _name(line.group(1).split()[0])
            if token:
                names.add(token)
        # a name in backticks, in any span of the file
        for span in BACKTICK.findall(text):
            for token in span.split():
                candidate = _name(token)
                if candidate and _shaped(candidate):
                    names.add(candidate)
        found[path.name] = names
    return found


def banned_hits() -> list[tuple[str, int, str, str]]:
    """(file, line, banned name, line text) for every name below the line."""
    hits: list[tuple[str, int, str, str]] = []
    for directory in GUARDED:
        for path in sorted(directory.rglob("*")):
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for number, line in enumerate(text.splitlines(), start=1):
                low = line.lower()
                for name in BANNED:
                    if re.search(rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])", low):
                        hits.append((str(path.relative_to(ROOT)), number, name, line.strip()))
    return hits


class TheSocketsLawCase(unittest.TestCase):
    """§4 with a guard: the list learns, and the boundary refuses."""

    def test_the_declared_list_covers_every_name_the_workers_name(self) -> None:
        # A worker that names a tool the list does not carry is a swap that
        # was never recorded: the name is refused here until it is declared,
        # which is the moment the swap becomes visible.
        declared = {name.lower() for name in BANNED}
        undeclared = {
            (name, path)
            for path, names in found_in_workers().items()
            for name in names
            if name.lower() not in declared
        }
        self.assertEqual(
            undeclared,
            set(),
            "workers name tools the declared list does not carry — "
            "declare them in BANNED (tests/test_sockets.py) to record the swap:\n"
            + "\n".join(f"  workers/{path}: {name!r}" for name, path in sorted(undeclared)),
        )

    def test_no_banned_name_appears_under_catalogs_or_agents(self) -> None:
        # A catalog that spells a mechanism has taken a level below its own.
        # The fault is named per line, never summarised.
        hits = banned_hits()
        self.assertEqual(
            hits,
            [],
            "§4 refuses a tool name under catalogs/ or agents/:\n"
            + "\n".join(
                f"  {path}:{number}: {name!r} — {line}"
                for path, number, name, line in hits
            ),
        )


if __name__ == "__main__":
    unittest.main()