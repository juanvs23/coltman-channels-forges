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

import brief as channel_brief  # noqa: E402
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
    "structure.branding_hooks",  # [planned, optional] commented in the guide
    "structure.branding_hooks.greeting",
    "structure.branding_hooks.outro",
    "seo.chapter_floor_min",  # [wired, optional] floor-declaring channels only;
    # shown commented in the guide; pasado-oscuro declares it, inmaterium does not
    "narrator.emotion_policy.base",  # [wired, optional] shown commented in the guide
    "narrator.emotion_policy.base.emotion",
    "narrator.emotion_policy.base.intensity",
    "narrator.emotion_policy.scenes.hook",  # [wired, optional] scenes the guide shows
    "narrator.emotion_policy.scenes.hook.emotion",  # commented (absent = neutral)
    "narrator.emotion_policy.scenes.hook.intensity",
    "narrator.emotion_policy.scenes.context",
    "narrator.emotion_policy.scenes.context.emotion",
    "narrator.emotion_policy.scenes.context.intensity",
    "narrator.emotion_policy.scenes.turn",
    "narrator.emotion_policy.scenes.turn.emotion",
    "narrator.emotion_policy.scenes.turn.intensity",
    "narrator.emotion_policy.scenes.cta",
    "narrator.emotion_policy.scenes.cta.emotion",
    "narrator.emotion_policy.scenes.cta.intensity",
    "narrator.pace_band",  # [wired, optional] commented in the guide
    "narrator.pace_band.slow",
    "narrator.pace_band.slow[]",
    "narrator.pace_band.measured",
    "narrator.pace_band.measured[]",
    "narrator.pace_band.brisk",
    "narrator.pace_band.brisk[]",
    "narrator.pace_band.scene_max_wpm",
    "branding",  # [planned, optional] commented in the guide
    "branding.path",
    "branding.palette",
    "branding.marquesinas",
    "adapters",  # [planned, optional] commented in the guide
    "adapters.voice",
    "adapters.music",
    "adapters.image",
    "adapters.render",
    "format",  # [planned, optional] commented in the guide
    "format.one_story_per_chapter",
    "format.arc",
    "format.structure",
    "format.structure[]",
    "format.duration_target_min",
    "format.duration_range_min",
    "format.duration_range_min[]",
    "format.image_budget_max",
    "image.visual_model",  # [wired, optional] commented in the guide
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

    def test_the_emotion_policy_is_declared_by_pasado_and_absent_elsewhere(self) -> None:
        # Point 3 (full-stack-audio-pipeline): pasado-oscuro declares the conservative
        # measured defaults; desde-el-inmaterium is untouched (absent policy = neutral).
        # emotion-visual-v2 (operator verdict 2026-12-15): the escalation ceiling drops
        # 0.5 -> 0.4 (heard exaggerated) and `max_step` caps the consecutive-line ramp
        # (heard abrupt) — the contract values changed, so these assertions follow.
        policy = self.live["pasado-oscuro"]["narrator"]["emotion_policy"]
        self.assertEqual(policy["scenes"]["reveal"], {"emotion": "sad", "intensity": 0.3})
        self.assertEqual(policy["scenes"]["escalation"], {"emotion": "angry", "intensity": 0.4})
        self.assertEqual(policy["scenes"]["closure"], {"emotion": "sad", "intensity": 0.3})
        self.assertEqual(policy["max_step"], 0.25)
        self.assertNotIn("base", policy)
        self.assertNotIn("emotion_policy", self.live["desde-el-inmaterium"]["narrator"])

    def test_the_brief_excludes_the_policy_exactly_as_it_excludes_the_rates(self) -> None:
        # The segmenter reads reading_rate_wpm/articulation_wpm from the profile
        # directly; brief.py's narrator block has never carried them. The emotion
        # policy travels the same channel (agents/segmenter World table), so the
        # brief excludes it too — pinned here so the exclusion stays deliberate.
        narrator = channel_brief.brief("pasado-oscuro")["narrator"]
        self.assertNotIn("emotion_policy", narrator)
        self.assertNotIn("reading_rate_wpm", narrator)
        self.assertNotIn("articulation_wpm", narrator)

    def test_pasado_declares_the_chapter_floor_27_and_the_brief_carries_it(self) -> None:
        # chapter-scale-seo (operator rule 2026-12-15): pasado-oscuro's
        # chapters run 27 minutes and up, the floor declared under seo where
        # the length decision lives. Inmaterium declares none and none is
        # invented. The brief carries the floor as a rule (like the rates it
        # deliberately does NOT carry — this one travels); the dead
        # per-script target_duration_min read stays gone (pinned above).
        self.assertEqual(self.live["pasado-oscuro"]["seo"]["chapter_floor_min"], 27)
        self.assertNotIn("chapter_floor_min", self.live["desde-el-inmaterium"]["seo"])
        seo = channel_brief.brief("pasado-oscuro")["seo"]
        self.assertEqual(seo["chapter_floor_min"], 27)
        guide = (ROOT / "channels/profile.guide.yaml").read_text(encoding="utf-8")
        self.assertIn("chapter_floor_min", guide)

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

    def test_an_emotion_intensity_out_of_range_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        broken["narrator"]["emotion_policy"]["scenes"]["reveal"]["intensity"] = 1.5
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("intensity" in error for error in errors), errors)

    def test_an_unknown_emotion_axis_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        broken["narrator"]["emotion_policy"]["scenes"]["reveal"]["emotion"] = "joyful"
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("joyful" in error for error in errors), errors)

    def test_a_max_step_out_of_range_is_refused(self) -> None:
        # emotion-visual-v2: max_step is a 0..1 number under emotion_policy, enforced
        # by the same schema hand-checker as the other policy fields.
        for bad in (1.5, -0.1, "loud", True):
            broken = copy.deepcopy(self.profile)
            broken["narrator"]["emotion_policy"]["max_step"] = bad
            errors = channel_validate.validate_profile(broken)
            self.assertTrue(any("max_step" in error for error in errors), (bad, errors))

    def test_an_unknown_key_under_the_emotion_policy_is_refused(self) -> None:
        broken = copy.deepcopy(self.profile)
        broken["narrator"]["emotion_policy"]["bogus"] = 0.2
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("bogus" in error for error in errors), errors)

    def test_a_chapter_floor_out_of_bounds_is_refused(self) -> None:
        # seo.chapter_floor_min is an integer count of minutes (1..120),
        # hand-checked like every other schema bound: zero, negative, a
        # word, a float and a boolean all refuse by name.
        for bad in (0, -5, "veintisiete", 27.5, True):
            broken = copy.deepcopy(self.profile)
            broken["seo"]["chapter_floor_min"] = bad
            errors = channel_validate.validate_profile(broken)
            self.assertTrue(any("chapter_floor_min" in error for error in errors), (bad, errors))

    def test_an_invented_scene_key_in_the_policy_is_refused(self) -> None:
        # `peak` is a planning resolution, not a scene function: the policy keys
        # are the seven functions of craft/scenes.md and nothing else.
        broken = copy.deepcopy(self.profile)
        broken["narrator"]["emotion_policy"]["scenes"]["peak"] = {"emotion": "angry", "intensity": 0.5}
        errors = channel_validate.validate_profile(broken)
        self.assertTrue(any("peak" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
