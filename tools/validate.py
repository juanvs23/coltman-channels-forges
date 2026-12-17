"""channels validate — does every NAME this channel declares resolve?

Usage:
    python3 tools/validate.py <channel-id>

A channel declares names. A name that resolves in no catalog is a channel that
cannot run: the actor that receives it will invent, and an invention in a
channel's voice is the failure this project exists to prevent.

This is the same job `validate_profile` does in the project the data came from,
reimplemented here because this project must stand alone (PROVENANCE.md). It
reads the schema and the catalogs, and nothing else. The schema is enforced by
hand-checks against `schemas/profile.schema.json` (the subset of keywords that
schema uses) — this project carries no jsonschema dependency, so a key the
schema does not declare, a missing required block, or a value outside its
declared bounds is refused here by name.

Exit codes: 0 all names resolve · 1 something does not · 2 the channel is
unreadable.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "profile.schema.json"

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


def _load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _check_schema(value, schema: dict, path: str, errors: list[str]) -> None:
    """Hand-check `value` against the subset of JSON Schema our schema uses.

    Every refusal names the offending path and value; nothing here guesses.
    """
    where = path or "$"
    if "const" in schema and value != schema["const"]:
        errors.append(f"{where}: must equal {schema['const']!r}, got {value!r}")
        return
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} is not one of {schema['enum']!r}")
        return
    kind = schema.get("type")
    if kind == "object" and not isinstance(value, dict):
        errors.append(f"{where}: expected an object, got {value!r}")
        return
    if kind == "array" and not isinstance(value, list):
        errors.append(f"{where}: expected an array, got {value!r}")
        return
    if kind == "string" and not isinstance(value, str):
        errors.append(f"{where}: expected a string, got {value!r}")
        return
    if kind == "integer" and (not isinstance(value, int) or isinstance(value, bool)):
        errors.append(f"{where}: expected an integer, got {value!r}")
        return
    if kind == "number" and (not isinstance(value, (int, float)) or isinstance(value, bool)):
        errors.append(f"{where}: expected a number, got {value!r}")
        return
    if kind == "boolean" and not isinstance(value, bool):
        errors.append(f"{where}: expected a boolean, got {value!r}")
        return

    if isinstance(value, dict) and ("properties" in schema or "required" in schema):
        properties = schema.get("properties") or {}
        for key in schema.get("required") or []:
            if key not in value:
                errors.append(f"{where}: missing required key {key!r}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    errors.append(f"{where}: unknown key {key!r} — not declared in the schema")
        for key, subschema in properties.items():
            if key in value:
                child = f"{path}.{key}" if path else key
                _check_schema(value[key], subschema, child, errors)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{where}: needs at least {schema['minItems']} item(s), got {len(value)}")
        if schema.get("uniqueItems"):
            seen = [repr(item) for item in value]
            if len(set(seen)) != len(seen):
                errors.append(f"{where}: items must be unique, got {value!r}")
        if "items" in schema:
            for item in value:
                _check_schema(item, schema["items"], f"{path}[]", errors)
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{where}: {value!r} is shorter than {schema['minLength']} character(s)")
        pattern = schema.get("pattern")
        if pattern and not re.search(pattern, value):
            errors.append(f"{where}: {value!r} does not match {pattern!r}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{where}: {value!r} is below the declared minimum {schema['minimum']!r}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{where}: {value!r} is above the declared maximum {schema['maximum']!r}")


def validate_profile(profile: dict) -> list[str]:
    """Every refusal for one profile dict: schema shape first, then names."""
    errors: list[str] = []
    _check_schema(profile or {}, _load_schema(), "", errors)
    errors.extend(_name_errors(profile or {}))
    return errors


def _name_errors(profile: dict) -> list[str]:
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

    # the bed typology resolves like the image style roster: a named music
    # style with no catalog entry is a bed that cannot be generated
    music_default = _dig(profile, "audio.music.default_style")
    if music_default and not (ROOT / "catalogs/music-styles" / f"{music_default}.yaml").is_file():
        missing.append(f"audio.music.default_style = {music_default!r}  (no file in catalogs/music-styles/)")
    for style in _dig(profile, "audio.music.styles_available") or []:
        if not (ROOT / "catalogs/music-styles" / f"{style}.yaml").is_file():
            missing.append(f"audio.music.styles_available = {style!r}  (no file in catalogs/music-styles/)")

    # the publication destinations resolve like every other named catalog: a
    # destination whose medium has no catalogs/media/<medium>.yaml is a video
    # that cannot be published anywhere, and a default that is not a declared
    # destination points at nothing
    destinations = _dig(profile, "publication.destinations") or []
    declared_ids = {d.get("id") for d in destinations if isinstance(d, dict)}
    for dest in destinations:
        if not isinstance(dest, dict):
            continue
        medium = dest.get("medium")
        if medium and not (ROOT / "catalogs" / "media" / f"{medium}.yaml").is_file():
            missing.append(f"publication.destinations[{dest.get('id')!r}].medium = {medium!r}  (no file in catalogs/media/)")
    default_dest = _dig(profile, "publication.default_destination")
    if default_dest and declared_ids and default_dest not in declared_ids:
        missing.append(f"publication.default_destination = {default_dest!r}  (not one of the declared destinations)")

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

    # the profile's own scope word must name the side it sits on
    for dotted, expected in (("image.representation.scope", "image"),
                             ("seo.representation.scope", "narration")):
        declared = _dig(profile, dotted)
        if declared is not None and declared != expected:
            missing.append(f"{dotted} = {declared!r}, not {expected!r}")

    return missing


def validate(channel_id: str) -> tuple[list[str], list[str]]:
    profile_path = ROOT / "channels" / channel_id / "profile.yaml"
    if not profile_path.is_file():
        raise SystemExit(f"no channel named {channel_id!r} under channels/")
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8")) or {}
    checked = [dotted for dotted in NAMES if _dig(profile, dotted) is not None]
    return checked, validate_profile(profile)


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