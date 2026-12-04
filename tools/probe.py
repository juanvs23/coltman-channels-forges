"""channels probe — a candidate tool, tested before it is registered.

Usage:
    python3 tools/probe.py                      # the sockets, and their entries
    python3 tools/probe.py <socket> --dry       # the default: structural check
    python3 tools/probe.py <socket> --live --entry <name>   # one smoke test

WHY THIS EXISTS

AGENTS.md §4 says the tools are sockets: replaceable, and never named below
the boundary. A candidate enters through here, not through the catalog.

An entry is a block in workers/<socket>.md that starts at its **Tool:**
line and declares five things: the call shape (**Tool:**), the capability
it answers (the file's banner `# <socket> — <what it answers>`), the auth
expectation (**Auth:**), the cost or limit note (**Cost:**, or the older
**The cycle:** / **The budget:** / **Measured:** labels) and the retire
note (**Retire:**). --dry checks exactly that, per entry, naming what is
missing. No network, no process, no side effect.

--live runs ONE entry's **Smoke:** line — the one command that proves the
tool answers — and refuses more than one per invocation, because the card
is one GPU at a measured 8188 MiB and two heavy generators at once is an
impossibility, not a preference. It prints the call before making it, and
reports the observed latency and the outcome. Without a **Smoke:** line an
entry can be probed dry and never live: nothing is called on its behalf.

Exit codes: 0 the sockets listed, the structure complete, the smoke green ·
1 the structure incomplete or the smoke red · 2 a refusal, usage or an
unknown socket or entry — an unknown name is refused, never guessed.
"""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKERS = ROOT / "workers"
# README.md documents the sockets; it is not one.
SOCKETS = ("images", "music", "render", "voice")

BANNER = re.compile(r"^#\s*(\S+)\s*—\s*(.+)$")
LABEL = re.compile(r"^\*\*([^:*]+):\*\*\s*(.*)$")
TOOL = "tool"

# The five declared things. Cost keeps the labels the workers already write;
# the set is closed and every alias means the same field.
FIELDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("tool", ("tool",)),
    ("capability", ("capability",)),
    ("auth", ("auth",)),
    ("cost", ("cost", "the cycle", "the budget", "measured")),
    ("retire", ("retire", "retire when")),
)
# How much of a smoke's output is worth reading.
OUTPUT_LINES = 40


def refuse(reason: str, context: str | None = None) -> int:
    print(f"refused: {reason}", file=sys.stderr)
    if context:
        print(context, file=sys.stderr)
    return 2


def read_entries(socket: str) -> tuple[list[dict[str, str]], str | None]:
    """(entries, capability). An entry is the labels from one **Tool:** on."""
    path = WORKERS / f"{socket}.md"
    capability = None
    labels: list[tuple[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        banner = BANNER.match(line)
        if banner and banner.group(1) == socket and capability is None:
            capability = banner.group(2).strip()
            continue
        label = LABEL.match(line)
        if label:
            # a value wears its own backticks; the call shape does not.
            labels.append((label.group(1).strip().lower(),
                           label.group(2).strip().strip("`")))
    aliases = {alias: field for field, names in FIELDS for alias in names}
    entries: list[dict[str, str]] = []
    for name, text in labels:
        if aliases.get(name) == TOOL:
            entries.append({})  # an entry starts at its call shape
        if not entries:
            continue  # a label before the first Tool line belongs to nobody
        # a declared field under its canonical name; anything else — Smoke,
        # a note — under its own, readable by live and by the reader.
        entries[-1].setdefault(aliases.get(name, name), text)
    for entry in entries:
        entry.setdefault("capability", capability or "")
    return entries, capability


def entry_name(entry: dict[str, str]) -> str:
    """The tool's identity: the first token of the call, path reduced."""
    tokens = entry.get("tool", "").split()
    token = tokens[0].strip("`<>()") if tokens else ""
    return token.rsplit("/", 1)[-1] if "/" in token else token


def missing_fields(entry: dict[str, str]) -> list[str]:
    return [field for field, _ in FIELDS if not entry.get(field, "").strip()]


# --- the three modes -----------------------------------------------------

def list_sockets() -> int:
    print("sockets — workers/*.md, one file per socket:")
    for socket in SOCKETS:
        entries, _ = read_entries(socket)
        names = ", ".join(entry_name(e) for e in entries)
        print(f"  {socket} · {len(entries)} "
              f"{'entry' if len(entries) == 1 else 'entries'}"
              + (f" · {names}" if names else " · (empty — the gap is declared)"))
    return 0


def dry(socket: str) -> int:
    entries, _ = read_entries(socket)
    print(f"{socket} — {len(entries)} "
          f"{'entry' if len(entries) == 1 else 'entries'}, dry (structure, no call)")
    incomplete = 0
    for entry in entries:
        missing = missing_fields(entry)
        name = entry_name(entry) or "(unnamed)"
        if missing:
            incomplete += 1
            print(f"  ✗ {name} — missing: {', '.join(missing)}")
        else:
            print(f"  ✓ {name} — tool, capability, auth, cost, retire")
    if incomplete:
        print(f"{socket} — {incomplete} entry incomplete; declare the missing "
              f"fields in workers/{socket}.md before it is registered")
        return 1
    print(f"{socket} — every entry declares the five fields")
    return 0


def live(socket: str, requested: str) -> int:
    entries, _ = read_entries(socket)
    named = [e for e in entries if entry_name(e) == requested]
    if len(named) > 1:
        return refuse(f"two entries named {requested!r} in {socket} — rename one", "entries: "
                      + ", ".join(entry_name(e) for e in entries))
    if not named:
        return refuse(f"no entry named {requested!r} in socket {socket!r}",
                      "entries: " + (", ".join(entry_name(e) for e in entries) or "(none)"))
    entry = named[0]
    command = entry.get("smoke", "").strip()
    if not command:
        return refuse(
            f"entry {requested!r} declares no smoke — add a **Smoke:** line to "
            f"workers/{socket}.md: the one command that proves it answers",
            "dry only: the entry is structurally checked, never called",
        )
    try:
        argv = shlex.split(command)
    except ValueError as broken:
        return refuse(f"entry {requested!r} declares a smoke that does not parse: {broken}")
    print(f"live: {socket}/{requested} — one entry, one call")
    print(f"  about to call: {' '.join(argv)}")
    started = time.perf_counter()
    done = subprocess.run(argv, capture_output=True, text=True)
    elapsed = time.perf_counter() - started
    print(f"  outcome: exit {done.returncode} in {elapsed:.1f} s")
    for stream, text in (("stdout", done.stdout), ("stderr", done.stderr)):
        lines = text.splitlines()
        if not lines:
            continue
        print(f"  {stream} ({len(lines)} lines):")
        for line in lines[:OUTPUT_LINES]:
            print(f"    {line}")
        if len(lines) > OUTPUT_LINES:
            print(f"    ... {len(lines) - OUTPUT_LINES} lines trimmed")
    return 0 if done.returncode == 0 else 1


# --- the door -------------------------------------------------------------

def parse(argv: list[str]) -> tuple[list[str], list[str], list[str], int | None]:
    """(positional, flags, entry names, refusal). The entry's name is not a
    positional: it follows --entry, and naming two is naming two."""
    positional: list[str] = []
    flags: list[str] = []
    entries: list[str] = []
    index = 0
    while index < len(argv):
        argument = argv[index]
        if argument == "--entry":
            if index + 1 >= len(argv) or argv[index + 1].startswith("--"):
                return positional, flags, entries, refuse("--entry needs one name, got none")
            entries.append(argv[index + 1])
            index += 2
            continue
        if argument.startswith("--entry="):
            entries.append(argument.split("=", 1)[1])
            index += 1
            continue
        if argument.startswith("--"):
            flags.append(argument)
            index += 1
            continue
        positional.append(argument)
        index += 1
    return positional, flags, entries, None


def main(argv: list[str]) -> int:
    if "--help" in argv or "-h" in argv:
        print(__doc__)
        return 0
    positional, flags, entries, refusal = parse(argv[1:])
    if refusal is not None:
        return refusal
    unknown = [f for f in flags if f not in ("--dry", "--live")]
    if unknown:
        return refuse(f"no flag named {unknown[0]!r}",
                      "modes: --dry (default), --live (with --entry <name>)")
    if len(positional) > 1:
        print(__doc__)
        return 2
    if not positional:
        return list_sockets()
    socket = positional[0]
    if socket not in SOCKETS:
        return refuse(f"no socket named {socket!r} — check the name, do not guess",
                      "sockets: " + ", ".join(SOCKETS))
    if "--live" in flags and "--dry" in flags:
        return refuse("--dry and --live are two modes — name one")
    if len(entries) > 1:
        return refuse(
            "one entry per invocation: "
            + " ".join(repr(name) for name in entries)
            + " — the card is one GPU at a measured 8188 MiB, and two heavy "
              "generators at once is an impossibility, not a preference",
            "run them one at a time",
        )
    if entries:
        if "--live" not in flags:
            return refuse(f"--entry {entries[0]!r} belongs to --live — name the mode")
        if "," in entries[0] or " " in entries[0]:
            return refuse(f"one entry per invocation: {entries[0]!r} names more than one")
        return live(socket, entries[0])
    if "--live" in flags:
        declared, _ = read_entries(socket)
        return refuse("live runs one entry — name it: --entry <name>",
                      "entries: " + (", ".join(entry_name(e) for e in declared) or "(none)"))
    return dry(socket)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))