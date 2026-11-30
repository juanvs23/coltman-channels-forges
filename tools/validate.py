"""channels validate — does every NAME this channel declares resolve?

Usage:
    python3 tools/validate.py <channel-id>

A channel declares names. A name that resolves in no catalog is a channel that
cannot run: the actor that receives it will invent, and an invention in a
channel's voice is the failure this project exists to prevent.

This is the same job `validate_profile` does in the project the data came from,
reimplemented here because this project must stand alone (PROVENANCE.md). It
reads the schema and the catalogs, and nothing else.

Exit codes: 0 all names resolve · 1 something does not · 2 the channel is
unreadable.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# name -> where it must resolve. `catalog` is a directory under catalogs/.
NAMES: dict[str, tuple[str, str]] = {
    "structure.kind": ("catalogs/structures", "{name}.yaml"),
    "structure.template": ("catalogs/structures", "{name}.yaml"),
    "narrator.voice": ("catalogs/voices", "{name}.yaml"),
    "narrator.delivery": ("catalogs/deliveries", "{name}.yaml"),
    "image.direction": ("catalogs/directions", "{name}.yaml"),
    "image.default_style": ("catalogs/styles", "{name}.yaml"),
    "research.profile": ("catalogs/research", "{name}.yaml"),
}
# moods resolve one file per mood, and a missing one is a bed that cannot play.
MOODS = ("narrative", "moods")


def _dig(profile: dict, dotted: str):
    node = profile
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def validate(channel_id: str) -> tuple[list[str], list[str]]:
    profile_path = ROOT / "channels" / channel_id / "profile.yaml"
    if not profile_path.is_file():
        raise SystemExit(f"no channel named {channel_id!r} under channels/")
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8")) or {}

    missing: list[str] = []
    for dotted, (directory, pattern) in NAMES.items():
        name = _dig(profile, dotted)
        if name is None:
            continue  # the channel does not declare it; that is its choice
        if not (ROOT / directory / pattern.format(name=name)).is_file():
            missing.append(f"{dotted} = {name!r}  (no file in {directory}/)")

    styles = _dig(profile, "image.styles_available") or []
    for style in styles:
        if not (ROOT / "catalogs/styles" / f"{style}.yaml").is_file():
            missing.append(f"image.styles_available = {style!r}  (no file in catalogs/styles/)")

    instruments = _dig(profile, "image.representation.instruments") or []
    narration_instruments = _dig(profile, "seo.representation.instruments") or []
    for name in instruments:
        if not (ROOT / "catalogs/intensity" / f"{name}.yaml").is_file():
            missing.append(f"image.representation.instruments = {name!r}  (no file in catalogs/intensity/)")
    for name in narration_instruments:
        if not (ROOT / "catalogs/intensity" / f"{name}.yaml").is_file():
            missing.append(f"seo.representation.instruments = {name!r}  (no file in catalogs/intensity/)")

    moods = _dig(profile, ".".join(MOODS)) or []
    for mood in moods:
        if not (ROOT / "catalogs/music" / f"{mood}.yaml").is_file():
            missing.append(f"narrative.moods = {mood!r}  (no file in catalogs/music/)")

    # the override is not a channel key. It releases the instruments and the
    # regime's ceiling, so a channel that declared it would be a channel that
    # declared its own licence; and an agent editing a channel could set it.
    # It arrives with the operator's command, never with the data.
    for leak in ("content_override", "content.override"):
        if _dig(profile, leak) is not None:
            missing.append(f"{leak} is not a channel key — the release is declared per run, by the operator")

    # a scope mismatch is a law applied to the wrong side: an image instrument
    # on the voice's side governs a frame the voice does not paint
    import yaml as _yaml2
    for name in narration_instruments:
        f = ROOT / "catalogs/intensity" / f"{name}.yaml"
        if f.is_file():
            scope = (_yaml2.safe_load(f.read_text(encoding="utf-8")) or {}).get("scope")
            if scope != "narration":
                missing.append(f"seo.representation.instruments = {name!r} has scope {scope!r}, not 'narration'")
    for name in instruments:
        f = ROOT / "catalogs/intensity" / f"{name}.yaml"
        if f.is_file():
            scope = (_yaml2.safe_load(f.read_text(encoding="utf-8")) or {}).get("scope")
            if scope != "image":
                missing.append(f"image.representation.instruments = {name!r} has scope {scope!r}, not 'image'")

    return [f"{dotted}" for dotted in NAMES if _dig(profile, dotted) is not None], missing


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    channel_id = argv[1]
    checked, missing = validate(channel_id)
    if missing:
        print(f"INVALID {channel_id}")
        for line in missing:
            print(f"  ✗ {line}")
        return 1
    print(f"OK {channel_id} — {len(checked)} names declared, all resolve; "
          f"styles and moods checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))