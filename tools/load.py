"""channels load — the one door. Nothing else in this project is readable by hand.

Usage:
    python3 tools/load.py <kind> <name>

Kinds (closed — a kind outside this map is refused, not searched):

    oficio      agents/<name>/SKILL.md          the crafts
    style       catalogs/styles/<name>.yaml     how the frame looks
    voice       catalogs/voices/<name>.yaml     a voice declaration
    delivery    catalogs/deliveries/<name>.yaml how the telling is paced
    direction   catalogs/directions/<name>.yaml how the shot is built
    structure   catalogs/structures/<name>.yaml the shape of the script
    music       catalogs/music/<name>.yaml      a bed, as rules
    sfx         catalogs/sfx/<name>.yaml        a reusable sound effect, as rules
    transition  catalogs/transitions/<name>.yaml
    media       catalogs/media/<name>.yaml
    channel     channels/<name>/profile.yaml    the channel itself
    research    catalogs/research/<name>.yaml  how much proof a sentence needs

WHY THIS EXISTS

The catalogs and the crafts are the asset. They are also the thing that must
never sit in a driver's context unasked. So they are not browsable: an actor
that wants one names it and this tool hands over exactly that file, or refuses.

A refusal is the design working. `load style ../../etc/passwd` and
`load style gothic-ink-was` both fail, and the second one fails on purpose:
a near-miss name is a typo, and a typo answered with a guess is a wrong file
served with confidence.

This tool reads no model, calls no tool, opens no network. It prints one file.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# kind -> (directory, filename). The filename is built from the name; a name
# carrying a separator, a dot-dot or an absolute path never reaches the join.
KINDS: dict[str, tuple[str, str]] = {
    "oficio": ("agents", "{name}/SKILL.md"),
    "style": ("catalogs/styles", "{name}.yaml"),
    "voice": ("catalogs/voices", "{name}.yaml"),
    "delivery": ("catalogs/deliveries", "{name}.yaml"),
    "direction": ("catalogs/directions", "{name}.yaml"),
    "structure": ("catalogs/structures", "{name}.yaml"),
    "music": ("catalogs/music", "{name}.yaml"),
    "sfx": ("catalogs/sfx", "{name}.yaml"),
    "transition": ("catalogs/transitions", "{name}.yaml"),
    "media": ("catalogs/media", "{name}.yaml"),
    "channel": ("channels", "{name}/profile.yaml"),
    # research was missing, and its absence is what forces an actor to browse a
    # catalog folder to answer a question about it. Same rule as every other
    # kind: name it, get that file, or a refusal.
    "research": ("catalogs/research", "{name}.yaml"),
}


def refuse(reason: str) -> int:
    print(f"refused: {reason}", file=sys.stderr)
    print("kinds: " + ", ".join(sorted(KINDS)), file=sys.stderr)
    return 2


def load(kind: str, name: str) -> int:
    if kind not in KINDS:
        return refuse(f"no kind named {kind!r}")
    # A name is one segment. Anything that tries to walk is a refusal, not a
    # path to sanitise.
    if not name or name != Path(name).name or name in (".", ".."):
        return refuse(f"{name!r} is not one name")
    directory, pattern = KINDS[kind]
    target = (ROOT / directory / pattern.format(name=name)).resolve()
    allowed = (ROOT / directory).resolve()
    if allowed not in target.parents:
        return refuse(f"{name!r} resolves outside {directory}/")
    if not target.is_file():
        return refuse(f"no {kind} named {name!r} — check the name, do not guess")
    sys.stdout.write(target.read_text(encoding="utf-8"))
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    return load(argv[1], argv[2])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))