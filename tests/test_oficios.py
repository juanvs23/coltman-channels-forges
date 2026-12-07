"""The crafts as valid Agent Skills — validated, never installed (AGENTS.md §1).

Run: python3 -m unittest discover -s tests

Four checks, one per way a craft can quietly stop working for a driver:
the frontmatter a harness reads, the four sections every craft owes, the
references a craft makes, and whether anything ever calls it.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS = sorted(p for p in (ROOT / "agents").iterdir() if p.is_dir())

# Crafts that no flow runs, and why. A craft outside every flow must be named
# here with its reason; an unexplained orphan fails.
OUTSIDE_FLOW = {
    "analyst": "runs after publication, on measured performance — no regime stage",
}

REQUIRED_SECTIONS = ("Identity", "World", "Output", "Guard")
DESCRIPTION_LIMIT = 1024  # the Agent Skills format's own ceiling


def read(agent: Path) -> tuple[dict, str]:
    text = (agent / "SKILL.md").read_text(encoding="utf-8")
    _, front, body = text.split("---", 2)
    return yaml.safe_load(front), body


def flow_actors() -> set[str]:
    actors: set[str] = set()
    for path in [*(ROOT / "flows" / "regimes").glob("*.yaml"), ROOT / "flows" / "tail.yaml"]:
        actors |= set(re.findall(r"oficio:([a-z-]+)", path.read_text(encoding="utf-8")))
    return actors


class TheFrontmatterCase(unittest.TestCase):
    def test_every_craft_declares_what_a_harness_reads(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                front, _ = read(agent)
                self.assertEqual(front.get("name"), agent.name, "name must equal the directory")
                description = front.get("description", "")
                self.assertTrue(description.strip(), "description is empty")
                self.assertLessEqual(len(description), DESCRIPTION_LIMIT)
                meta = front.get("metadata") or {}
                for key in ("domain", "status", "contract"):
                    self.assertIn(key, meta, f"metadata.{key} missing")


class TheSectionsCase(unittest.TestCase):
    def test_every_craft_owes_identity_world_output_and_guard(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                _, body = read(agent)
                headings = set(re.findall(r"^## (.+?)\s*$", body, flags=re.M))
                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, headings, f"{agent.name} has no '## {section}'")


class TheReferencesCase(unittest.TestCase):
    def test_every_referenced_craft_and_doc_exists(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                _, body = read(agent)
                for ref in set(re.findall(r"`?((?:craft|docs)/[a-z-]+\.md)`?", body)):
                    self.assertTrue((ROOT / ref).is_file(), f"{agent.name} cites missing {ref}")


class TheHandoffCase(unittest.TestCase):
    """Defects found reading the stages against each other (2026-12-07). Each is
    a contradiction between two crafts, not a style: one stage promised what
    another never produced."""

    def test_the_cta_has_one_author_and_it_is_the_writer(self) -> None:
        # the rubric owns `cta` to the writer and retention only gates it; the
        # segmenter once expected retention to author it, a field retention
        # never emitted
        for agent in AGENTS:
            _, body = read(agent)
            for stale in ("placed_by: retention", "retention's text", "text is retention's"):
                self.assertNotIn(stale, body, f"{agent.name} still makes retention the CTA author")

    def test_upload_takes_the_video_from_the_stage_that_makes_it(self) -> None:
        _, body = read(ROOT / "agents" / "upload")
        self.assertIn("render_manifest", body)
        self.assertNotIn("the media file path", body)

    def test_no_craft_names_the_origin_project_as_a_source(self) -> None:
        for agent in AGENTS:
            _, body = read(agent)
            self.assertNotIn("| the network |", body, f"{agent.name} names the origin as a source")


class TheCoverageCase(unittest.TestCase):
    def test_every_craft_is_run_by_a_flow_or_explained(self) -> None:
        actors = flow_actors()
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                self.assertTrue(agent.name in actors or agent.name in OUTSIDE_FLOW,
                                f"{agent.name} is in no flow and not in OUTSIDE_FLOW")

    def test_no_flow_runs_a_craft_that_does_not_exist(self) -> None:
        names = {a.name for a in AGENTS}
        self.assertFalse(flow_actors() - names)

    def test_the_outside_list_does_not_rot(self) -> None:
        for name in OUTSIDE_FLOW:
            self.assertNotIn(name, flow_actors(), f"{name} now has a flow: drop it from OUTSIDE_FLOW")


if __name__ == "__main__":
    unittest.main()
