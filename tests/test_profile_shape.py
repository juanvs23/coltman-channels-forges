"""Profile-shape truth: schema, guide, live profiles and readers name one shape.

Run: python3 -m unittest discover -s tests

The schema is the declarative contract, enforced by `tools/validate.py`
hand-checks (no jsonschema dependency). This guard keeps the four surfaces
honest: every key a live profile declares is declared in the schema, every
schema key is shown in the guide (active, or in its commented optional/
retired block), and every dotted profile path the readers (`validate.py`,
`brief.py`) look up is declared. Broken copies are refused by name.
"""

from __future__ import annotations

import ast
import copy
import json
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import validate as channel_validate  # noqa: E402

LIVE = ("pasado-oscuro", "desde-el-inmaterium")

# Schema keys the guide shows only commented out (optional or retired).
# A key landing here must be shown in the guide's commented blocks; a key
# leaving the schema must leave this set too.
OPTIONAL_COMMENTED = {
    "audio.music_volume",  # [retired]
    "narrative.cast",  # [retired]
    "narrative.cast[]",
    "research.question_template",  # [planned, optional]
    "retention.cta.community",  # [planned, optional]
    "retention.cta.community.say",
    "retention.cta.community.url",
    "structure.delivery",  # [planned, optional] declared by pasado-oscuro
    "structure.delivery.cut_from",
    "structure.delivery.ratio",
    "structure.delivery.ratio.long",
    "structure.delivery.ratio.short",
    "structure.delivery.shorts_are",
}

# Dotted literals that are not profile paths.
NOT_PROFILE_PATHS = {
    "content.override",  # validate.py forbids this leak; it must stay undeclared
    "profile.schema.json",
    "profile.yaml",
}


def profile_paths(node, prefix: str = "") -> set[str]:
    out: set[str] = set()
    if isinstance(node, dict):
        if not node and prefix:
            out.add(prefix)
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else key
            out.add(path)
            out |= profile_paths(value, path)
    elif isinstance(node, list):
        out.add(f"{prefix}[]")
        for item in node:
            out |= profile_paths(item, f"{prefix}[]")
    elif prefix:
        out.add(prefix)
    return out


def schema_paths(node, prefix: str = "") -> set[str]:
    out: set[str] = set()
    if isinstance(node, dict):
        for key, subschema in (node.get("properties") or {}).items():
            path = f"{prefix}.{key}" if prefix else key
            out.add(path)
            out |= schema_paths(subschema, path)
        if "items" in node:
            out.add(f"{prefix}[]")
            out |= schema_paths(node["items"], f"{prefix}[]")
    return out


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class TheShapeCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = schema_paths(
            json.loads((ROOT / "schemas/profile.schema.json").read_text(encoding="utf-8")))
        cls.guide = profile_paths(load_yaml(ROOT / "channels/profile.guide.yaml"))
        cls.live = {name: load_yaml(ROOT / f"channels/{name}/profile.yaml") for name in LIVE}

    def test_live_profiles_declare_no_undeclared_key(self) -> None:
        for name, profile in self.live.items():
            undeclared = profile_paths(profile) - self.schema
            self.assertEqual(undeclared, set(), f"{name}: {sorted(undeclared)}")

    def test_live_profiles_pass_validation(self) -> None:
        for name, profile in self.live.items():
            self.assertEqual(channel_validate.validate_profile(profile), [], name)

    def test_ids_match_directories(self) -> None:
        for name, profile in self.live.items():
            self.assertEqual(profile["id"], name)

    def test_guide_declares_no_undeclared_key(self) -> None:
        self.assertEqual(self.guide - self.schema, set(),
                         f"guide: {sorted(self.guide - self.schema)}")

    def test_every_schema_key_is_in_the_guide(self) -> None:
        shown_only_commented = self.schema - self.guide
        self.assertEqual(shown_only_commented, OPTIONAL_COMMENTED,
                         f"schema-only keys drifted: {sorted(shown_only_commented)}")

    def test_every_reader_path_is_declared(self) -> None:
        for tool in ("validate.py", "brief.py"):
            tree = ast.parse((ROOT / "tools" / tool).read_text(encoding="utf-8"))
            dotted = {
                node.value
                for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, str)
                and re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_]+)+", node.value)
            } - NOT_PROFILE_PATHS
            undeclared = {path for path in dotted
                          if path not in self.schema and f"{path}[]" not in self.schema}
            self.assertEqual(undeclared, set(), f"{tool} reads undeclared: {sorted(undeclared)}")

    def test_the_dead_target_duration_read_stays_gone(self) -> None:
        brief_source = (ROOT / "tools/brief.py").read_text(encoding="utf-8")
        self.assertNotIn("target_duration_min", brief_source)
        self.assertNotIn("target_duration_min", self.schema)
        for name, profile in self.live.items():
            self.assertNotIn("target_duration_min", profile_paths(profile), name)

    def test_the_guide_names_no_phantom_test(self) -> None:
        guide = (ROOT / "channels/profile.guide.yaml").read_text(encoding="utf-8")
        self.assertNotIn("test_profile_readers", guide)
        self.assertIn("test_profile_shape", guide)


class TheRefusalCase(unittest.TestCase):
    """Deliberately broken copies are refused by name. Live files untouched."""

    def setUp(self) -> None:
        self.profile = load_yaml(ROOT / "channels/pasado-oscuro/profile.yaml")

    def test_an_omitted_instruments_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        del broken["image"]["representation"]["instruments"]
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("instruments" in error for error in errors), errors)

    def test_an_undeclared_key_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        broken["seo"]["bogus_key"] = 1
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("bogus_key" in error for error in errors), errors)

    def test_an_out_of_bounds_value_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        broken["retention"]["cta"]["gap_ms"] = 99999
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("gap_ms" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
