"""channels brief — resolve one channel into ONE plan an agent can hold.

Usage:
    python3 tools/brief.py <channel-id> [--json|--text]

The channel is data. This tool is the only thing that reads it, and the only
thing it emits is the brief: the decisions a driver needs before it starts.

THE POLICY — rules travel, prompts stay.

A catalog field is either a RULE or a PROMPT, and the difference is not length
but kind:

  RULE    a short vocabulary value another actor must honor — `pace: measured`,
          `lighting: chiaroscuro`, `anchor: every garment belongs to the era`.
          It travels into the brief, because a driver that does not know it
          will decide wrongly.

  PROMPT  prose written for a model — a style's `prompt`, its `levels`, its
          `palette_variants`. It stays in the catalog, because the actor that
          consumes it is code (the image adapter), not the driver. Carrying it
          would put a technique in a judgment's context.

So the brief names the style and quotes its anchor, and never its prompt. The
brief names the voice and carries the channel's `instruct` —that IS a channel
decision— and never the recipe that renders it.

Nothing here calls a model, a tool or a network. This tool reads YAML and
prints. A driver that cannot read the brief offline has a bug, not a latency.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ROOT / "channels"
CATALOGS = ROOT / "catalogs"

# Which catalog each NAME resolves against, and which fields of it are RULES
# (travel) rather than PROMPTS (stay). A catalog not listed here is named only.
RESOLVERS = {
    "narrator.voice": ("voices", ["language", "pitch", "timbre"]),
    "narrator.delivery": ("deliveries", None),  # whole file is vocabulary
    "image.direction": ("directions", None),
    "image.default_style": ("styles", ["anchor"]),  # the anchor is a LAW
    "structure.kind": ("structures", None),
    "research": ("research", None),
    "structure.template": ("structures", None),
}
MOODS_CATALOG = "music"  # narrative.moods resolve to one file per mood


def _load(path: Path) -> dict:
    if not path.is_file():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _resolve(catalog: str, name: str, fields: list[str] | None) -> dict:
    data = _load(CATALOGS / catalog / f"{name}.yaml")
    if not data:
        return {"name": name, "resolved": False}
    if fields is None:
        # the whole file is vocabulary; keep every key that is not a prompt
        return {
            "name": name,
            "resolved": True,
            "rules": {k: v for k, v in data.items() if k not in ("prompt", "negative_prompt")},
        }
    return {
        "name": name,
        "resolved": True,
        "rules": {k: data.get(k) for k in fields if k in data},
    }


def brief(channel_id: str) -> dict:
    profile_path = CHANNELS / channel_id / "profile.yaml"
    if not profile_path.is_file():
        raise SystemExit(f"no channel named {channel_id!r} under channels/")
    p = _load(profile_path)

    out: dict = {
        "channel": p.get("id"),
        "profile_version": p.get("profile_version"),
        "language": p.get("language"),
        "domain": p.get("domain"),
        "focus": p.get("focus"),
    }

    # --- structure: bounds the script -------------------------------------
    st = p.get("structure") or {}
    out["structure"] = {
        "kind": st.get("kind"),
        "template": st.get("template"),
        "formats": st.get("formats"),
    }
    for key, path in (("kind", "structure.kind"), ("template", "structure.template")):
        catalog = RESOLVERS[path][0]
        resolved = _resolve(catalog, st.get(key, ""), None)
        out["structure"][key] = resolved

    # --- research: how much rigor this channel owes ------------------------
    # The regime's rules are RULES, not prompts: what a writer may invent, what
    # it may not, and who wins when the story and the record disagree. They
    # travel, because a driver that does not hold them decides wrongly.
    r = p.get("research") or {}
    regime_data = _load(CATALOGS / "research" / f"{r.get('profile','')}.yaml")
    regime = _resolve("research", r.get("profile", ""),
                     ["verification", "clash_rule", "retelling_libre",
                      "legend_policy", "rigid", "fluid", "dramatisation"])
    out["research"] = {
        "content_ceiling": regime_data.get("content_ceiling"),
        "content_override": regime_data.get("content_override"),
        "profile": regime,
        "question_template": r.get("question_template"),
    }
    # --- writing craft stack (4 layers) -----------------------------------
    voice_register_path = CHANNELS / channel_id / "voice-register.md"
    is_may = regime_data.get("dramatisation") == "may"
    out["writing_stack"] = {
        "oral_hygiene": "craft/prose.md",
        "voice_register": f"channels/{channel_id}/voice-register.md" if voice_register_path.is_file() else None,
        "allowed_genre_crafts": ["horror", "suspense", "sci-fi", "fantasy"] if is_may else [],
        "allowed_nonfiction_crafts": ["explainer", "analysis"],
        "allowed_lenses": (
            ["hitchcock", "poe", "king", "jackson", "lovecraft", "chiang", "leguin", "serling", "sanderson", "tolkien", "martin", "scovell", "highsmith", "vandine", "mcphee", "feynman", "talese", "capote"]
            if is_may
            else ["mcphee", "feynman", "talese", "capote"]
        ),
    }

    # --- narrative: the channel's own taste (this IS channel data) --------
    n = p.get("narrative") or {}
    out["narrative"] = {
        "register": n.get("register"),
        "tone": n.get("tone"),
        "arc": n.get("arc"),
        "hooks_min": n.get("hooks_min"),
        "moods": n.get("moods"),
        "cast": n.get("cast"),
    }
    moods = {}
    for mood in n.get("moods") or []:
        moods[mood] = _resolve(MOODS_CATALOG, mood, None)
    out["narrative"]["mood_rules"] = moods

    # --- narrator: the voice NAME, the channel's instruct, the stop -------
    nr = p.get("narrator") or {}
    out["narrator"] = {
        "instruct": nr.get("instruct"),  # channel taste: it travels
        "voice": _resolve(*RESOLVERS["narrator.voice"][:1], nr.get("voice", ""),
                          RESOLVERS["narrator.voice"][1]),
        "delivery": _resolve("deliveries", nr.get("delivery", ""), None),
    }

    # --- image: names, and the one law that must travel --------------------
    im = p.get("image") or {}
    out["image"] = {
        "direction": _resolve("directions", im.get("direction", ""), None),
        "default_style": _resolve("styles", im.get("default_style", ""), ["anchor"]),
        "styles_available": im.get("styles_available"),
        "style_palette": im.get("style_palette"),
        "visual_model": im.get("visual_model"),
        # the channel's instruments, resolved: each rule is short and travels,
        # because a driver that renders a frame without them invents its own
        "instruments": [
            _resolve("intensity", name, ["scope", "rule"])
            for name in (im.get("representation") or {}).get("instruments") or []
        ],
    }

    # --- audio: the mix, as declared numbers -------------------------------
    a = p.get("audio") or {}
    out["audio"] = {
        "music_volume": a.get("music_volume"),
        "sfx_volume": a.get("sfx_volume"),
        "output_gain_db": a.get("output_gain_db"),
        "ducking": a.get("ducking"),
        # the bed typology as declared rules (style names + relative bed
        # level + approval state); the style's recipe stays in its catalog
        # entry and its caption in workers/music.md, never in the brief
        "music": a.get("music"),
    }

    # --- retention, seo, publication: declared bounds ----------------------
    out["retention"] = p.get("retention")
    out["seo"] = {
        "instruments": [
            _resolve("intensity", name, ["scope", "rule"])
            for name in (p.get("seo") or {}).get("representation", {}).get("instruments") or []
        ],
        "intents": (p.get("seo") or {}).get("intents"),
        "brand_limits": (p.get("seo") or {}).get("brand_limits"),
        "max_hashtags": (p.get("seo") or {}).get("max_hashtags"),
        # the chapter-length floor travels as a rule: seo derives the
        # per-chapter targetDuration at production time (never below this
        # floor) and records it in the chapter brief before drafting
        "chapter_floor_min": (p.get("seo") or {}).get("chapter_floor_min"),
    }
    out["publication"] = p.get("publication")

    unresolved = _unresolved(out)
    out["_unresolved_names"] = unresolved
    return out


def _unresolved(node) -> list[str]:
    """Every name the channel declares that no catalog answers."""
    found: list[str] = []

    def walk(value):
        if isinstance(value, dict):
            if value.get("resolved") is False and value.get("name"):
                found.append(str(value["name"]))
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)

    walk(node)
    return found


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    channel_id = argv[1]
    as_json = "--text" not in argv
    plan = brief(channel_id)
    if as_json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        for key, value in plan.items():
            print(f"{key}: {value}")
    if plan["_unresolved_names"]:
        print(f"# unresolved names: {plan['_unresolved_names']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))