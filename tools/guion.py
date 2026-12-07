"""channels guion — the segmenter's lines, spelled for the voice socket.

Usage:
    python3 tools/guion.py <segmented.yaml> <channel-id> [--cast <speaker>=<voice>]... [--tempo <0.5..1.5>]

The segmenter writes who speaks as a ROLE (`narration`, `dialogue`) and the
voice socket needs a NAME it can render. This is that translation and nothing
more. It prints the guion on stdout, in the order it was given:

    title: <episode>
    lines:
      - voice: <slug>
        text: "<verbatim>"
        pause_after_ms: <int>

    narration -> the channel's `narrator.voice` (profile), resolved through
                 workers/voice-slugs.yaml
    dialogue  -> the voice the operator casts for that speaker (`--cast`); the
                 writer declares a character's voice as free text, so nothing in
                 the data can choose it and this tool will not guess

`--tempo` writes the same `tempo` on every line (the voice tool time-stretches the
rendered line, pitch kept: the one pace control that works). It is the value
production's manifest declares (`voice.tempo`), carried here because this tool does
not read the manifest.

Everything the segmenter keeps for its own guards (scene, claims, gap, cta,
speaker) stays in the segmented file and is not forwarded. Emotion and speed are
NOT emitted: mapping a delivery to them is a listening decision, not a rule, and
it is recorded as open in the roadmap (SOCKET-GAPS).

It reads YAML and writes YAML. It calls no model and no tool (AGENTS.md §7).

Exit codes: 0 the guion is on stdout · 1 refused (a role, a speaker or a name it
cannot resolve, a missing silence or an empty text) · 2 an input is unreadable.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ROOT / "workers" / "voice-slugs.yaml"
ROLES = ("narration", "dialogue")


class Refused(Exception):
    pass


def _read(path: Path, what: str) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise OSError(f"{what} {path}: {error}") from error


def _slug(name: str, slugs: dict) -> str:
    if not (ROOT / "catalogs" / "voices" / f"{name}.yaml").is_file():
        raise Refused(f"voice {name!r} is in no catalog (catalogs/voices/)")
    slug = slugs.get(name)
    if not slug:
        raise Refused(f"voice {name!r} has no slug declared in workers/voice-slugs.yaml: "
                      "declare which throat plays it, after hearing it")
    return str(slug)


def build(segmented: dict, profile: dict, cast: dict[str, str], slugs: dict, tempo: float | None = None) -> dict:
    lines = segmented.get("lines")
    if not isinstance(lines, list) or not lines:
        raise Refused("the segmented file has no `lines`")
    narrator = (profile.get("narrator") or {}).get("voice")
    out = []
    for number, line in enumerate(lines, 1):
        role = line.get("voice")
        if role not in ROLES:
            raise Refused(f"line {number}: role {role!r} is neither narration nor dialogue")
        text = line.get("text")
        if not isinstance(text, str) or not text.strip():
            raise Refused(f"line {number}: the text is empty")
        pause = line.get("pause_after_ms")
        if not isinstance(pause, int) or isinstance(pause, bool) or pause < 0:
            raise Refused(f"line {number}: `pause_after_ms` must be an explicit integer, no silence is assumed")
        if role == "narration":
            if not narrator:
                raise Refused("the profile declares no `narrator.voice`")
            voice = _slug(narrator, slugs)
        else:
            speaker = line.get("speaker")
            if not speaker:
                raise Refused(f"line {number}: a dialogue line names no speaker")
            if speaker not in cast:
                raise Refused(f"line {number}: speaker {speaker!r} is not cast; pass --cast {speaker}=<voice>")
            voice = _slug(cast[speaker], slugs)
        item = {"voice": voice, "text": text, "pause_after_ms": pause}
        if tempo is not None:
            item["tempo"] = tempo
        out.append(item)
    return {"title": str(segmented.get("episode", "")), "lines": out}


def main(argv: list[str]) -> int:
    args, cast, i, tempo = [], {}, 0, None
    while i < len(argv):
        if argv[i] == "--tempo":
            try:
                tempo = float(argv[i + 1])
            except (IndexError, ValueError):
                print("REFUSED: --tempo takes a number", file=sys.stderr)
                return 1
            if not 0.5 <= tempo <= 1.5:
                print("REFUSED: --tempo must be within 0.5..1.5", file=sys.stderr)
                return 1
            i += 2
        elif argv[i] == "--cast":
            if i + 1 >= len(argv) or "=" not in argv[i + 1]:
                print("REFUSED: --cast takes <speaker>=<voice>", file=sys.stderr)
                return 1
            speaker, _, voice = argv[i + 1].partition("=")
            cast[speaker] = voice
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        segmented = _read(Path(args[0]), "segmented file")
        profile = _read(ROOT / "channels" / args[1] / "profile.yaml", "channel")
        slugs = _read(SLUGS, "slug table") or {}
        if not isinstance(segmented, dict) or not isinstance(profile, dict):
            raise OSError("an input is not a mapping")
        guion = build(segmented, profile, cast, slugs, tempo)
    except OSError as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    except Refused as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(yaml.safe_dump(guion, sort_keys=False, allow_unicode=True, width=10_000))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
