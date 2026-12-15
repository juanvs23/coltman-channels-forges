"""channels guion — the segmenter's lines, spelled for the voice socket.

Usage:
    python3 tools/guion.py <segmented.yaml> <channel-id> [--cast <speaker>=<voice>]... [--tempo <0.5..1.5>]

The segmenter writes who speaks as a ROLE (`narration`, `dialogue`) and the
voice socket needs a NAME it can render. This is that translation and nothing
more. It prints the guion on stdout, in the order it was given:

    title: <episode>
    lines:
      - voice: <slug>
        text: "<spoken: digits written as words>"
        pause_after_ms: <int>
        emotion: {<axis>: 1.0, intensity: <0..1>}   # only on lines the segmenter directed

    narration -> the channel's `narrator.voice` (profile), resolved through
                 workers/voice-slugs.yaml
    dialogue  -> the voice the operator casts for that speaker (`--cast`); the
                 writer declares a character's voice as free text, so nothing in
                 the data can choose it and this tool will not guess

The text each line carries is `spoken(text)` (tools/spoken.py): the digits are written
as Spanish words, because the voice engine misread them (measured 2026-12-08).
Bracket spans pass through verbatim (`spoken` masks them), so a voice-forge
`[pause 500ms]` marker written by the segmenter reaches the voice socket as
written. The
segmented file keeps the original for captions and on-screen text. A number the
normaliser cannot resolve with certainty (3.5, 12-10-2024, A4) REFUSES the guion: write
it in words.

`--tempo` writes the same `tempo` on every line (the voice tool time-stretches the
rendered line, pitch kept). It is NOT for narration: heard 2026-12-08, both stretchers
(rubberband, atempo) sound robotic. Keep it for a declared theatrical effect only (a
character losing strength, a robot out of energy); the tool warns on stderr when used.

Everything the segmenter keeps for its own guards (scene, claims, gap, cta,
speaker) stays in the segmented file and is not forwarded. Speed is NOT emitted.

Emotion IS forwarded when the segmenter wrote one. The segmenter assigns it per
narration line from the channel's `narrator.emotion_policy` (read from the
profile directly, like the rates; dialogue lines carry none), in the policy's
own shorthand:

    emotion: {emotion: sad, intensity: 0.3}

This tool converts that shorthand to the shape the voice socket's domain accepts
(voice-forge `domain/script.py` `_emotion`: a mapping of axis -> 0..1 plus
`intensity`): the one axis at full vector weight, `intensity` carried as given —
downstream it becomes `emo_alpha`, so intensity is the strength dial and there
is no second one. A malformed emotion (unknown axis, a non-numeric or
out-of-range intensity, a missing or extra key) REFUSES the guion, loudly, like
a missing `pause_after_ms`. An absent or null emotion emits nothing, so a
segmented file with no emotion anywhere produces exactly the guion it produced
before emotion existed.

It reads YAML and writes YAML. It calls no model and no tool (AGENTS.md §7).

Exit codes: 0 the guion is on stdout · 1 refused (a role, a speaker or a name it
cannot resolve, a missing silence or an empty text) · 2 an input is unreadable.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spoken import Unresolved, spoken  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ROOT / "workers" / "voice-slugs.yaml"
ROLES = ("narration", "dialogue")
# The eight voice-forge `EmotionAxis` names, verbatim (domain/models.py).
# Closed: an axis outside this list has no reader downstream.
AXES = ("happy", "angry", "sad", "afraid", "disgusted", "melancholic", "surprised", "calm")


class Refused(Exception):
    pass


def _read(path: Path, what: str) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise OSError(f"{what} {path}: {error}") from error


def _emotion(raw: object, number: int) -> dict | None:
    """The segmenter's policy shorthand -> the voice socket's Emotion mapping.

    `None` (absent or explicit null) is neutral: nothing is emitted. Anything
    present must be exactly `{emotion: <one of AXES>, intensity: <0..1>}` —
    the policy entry copied verbatim — or the guion is refused by name.
    """
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise Refused(f"line {number}: `emotion` must be a mapping {{emotion, intensity}} or null, got {raw!r}")
    if set(raw) != {"emotion", "intensity"}:
        raise Refused(f"line {number}: `emotion` must carry exactly `emotion` and `intensity`, got {sorted(raw)}")
    axis = raw["emotion"]
    if axis not in AXES:
        raise Refused(f"line {number}: unknown emotion axis {axis!r}; allowed: {', '.join(AXES)}")
    intensity = raw["intensity"]
    if not isinstance(intensity, (int, float)) or isinstance(intensity, bool) or not 0.0 <= float(intensity) <= 1.0:
        raise Refused(f"line {number}: `emotion.intensity` must be a number within 0..1, got {intensity!r}")
    return {axis: 1.0, "intensity": float(intensity)}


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
        try:
            said = spoken(text)
        except Unresolved as error:
            raise Refused(f"line {number}: {error}") from error
        item = {"voice": voice, "text": said, "pause_after_ms": pause}
        emotion = _emotion(line.get("emotion"), number)
        if emotion is not None:
            item["emotion"] = emotion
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
            print("WARNING: --tempo is a theatrical effect; stretched narration sounds robotic "
                  "(heard 2026-12-08). Narration is paced by spacing, not by tempo.", file=sys.stderr)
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
