"""The laws of channel-studio, as executable tests.

Run: python3 -m unittest discover -s tests

Four laws, one test each. A test that passes means the law is enforced; a law
with no test is a wish.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def run(*args: str) -> subprocess.CompletedProcess:
    """Run one tool: the FIRST argument is the tool, the rest are its arguments."""
    tool, *rest = args
    return subprocess.run([sys.executable, str(ROOT / "tools" / tool), *rest],
                          capture_output=True, text=True)


class TheDoorCase(unittest.TestCase):
    """Law: the only way in is the door, and the door refuses what is not asked."""

    def test_it_serves_what_was_named(self) -> None:
        out = run("load.py", "voice", "lucia_grave")
        self.assertEqual(out.returncode, 0, out.stderr)
        # the file's content is the declaration, not its own name
        self.assertIn("language: es", out.stdout)
        self.assertIn("timbre", out.stdout)

    def test_it_refuses_a_near_miss(self) -> None:
        # a typo is not a name: answering it with a guess serves a wrong file
        out = run("load.py", "style", "gothic-ink-was")
        self.assertEqual(out.returncode, 2)
        self.assertIn("refused", out.stderr)

    def test_it_refuses_a_walk(self) -> None:
        out = run("load.py", "oficio", "../../../etc/passwd")
        self.assertEqual(out.returncode, 2)

    def test_it_refuses_a_closed_kind(self) -> None:
        out = run("load.py", "estilo", "gothic-ink-wash")
        self.assertEqual(out.returncode, 2)


class TheBriefCase(unittest.TestCase):
    """Law: rules travel, prompts stay."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.plan = json.loads(run("brief.py", "pasado-oscuro").stdout)
        cls.raw = json.dumps(cls.plan, ensure_ascii=False)

    def test_the_style_prompt_never_travels(self) -> None:
        # the long technique prose belongs to the image adapter, not the driver
        self.assertNotIn("inked linework", self.raw)
        self.assertNotIn("palette_variants", self.raw)

    def test_the_style_anchor_does_travel(self) -> None:
        # the anchor is a law —era fidelity— and a driver that ignores it invents
        anchor = self.plan["image"]["default_style"]["rules"].get("anchor", "")
        self.assertIn("era", anchor.lower())

    def test_the_channels_instruct_travels(self) -> None:
        # the instruct is a channel decision, not a mechanism
        self.assertTrue(self.plan["narrator"].get("instruct"))

    def test_the_plan_is_small(self) -> None:
        # a brief is something a driver can hold; a catalog dump is not
        self.assertLess(len(self.raw), 12000, f"brief is {len(self.raw)} bytes")


class TheRubricCase(unittest.TestCase):
    """Law: one rubric, one owner, one reader: the writer. Retention is not a reader."""

    VENDORED = (
        ROOT / "tools" / "cinema-skills",
        ROOT / "tools" / "agent-skills",
        ROOT / "tools" / "humanizer",
    )

    def test_there_is_exactly_one_rubric(self) -> None:
        copies = [
            p for p in ROOT.rglob("rubric.md")
            if not any(p.is_relative_to(v) for v in self.VENDORED)
        ]
        self.assertEqual(len(copies), 1, f"found {[str(c) for c in copies]}")

    def test_the_writers_read_it_and_retention_does_not(self) -> None:
        for agent in ("storytelling", "screenwriter", "canon-writer", "documentary-writer", "facts-writer"):
            text = (ROOT / "agents" / agent / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("craft/rubric.md", text, f"{agent} does not cite the one rubric")
            self.assertNotIn("references/rubric.md", text)
        retention = (ROOT / "agents" / "retention" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("craft/rubric.md", retention, "retention writes CTAs; it does not score against the rubric")


class TheSplitCase(unittest.TestCase):
    """Law: seo and analyst are two agents; nothing cites the merged one."""

    def test_both_exist(self) -> None:
        for name in ("seo", "analyst"):
            self.assertTrue((ROOT / "agents" / name / "SKILL.md").is_file(), name)

    def test_the_merged_agent_is_gone(self) -> None:
        self.assertFalse((ROOT / "agents" / "seo-analytics").exists())

    def test_nothing_cites_the_merged_name(self) -> None:
        for path in ROOT.rglob("*.md"):
            if "odd" in path.parts:
                continue
            self.assertNotIn("seo-analytics", path.read_text(encoding="utf-8"),
                             f"{path} still cites the merged agent")


class TheOriginResidueCase(unittest.TestCase):
    """Law: documentation must not lie (rule 4). The surfaces an operator or an
    agent follows —channels, agents, crafts, tools, workers, flows and the root
    docs— name no path or command of the origin project. Provenance headers
    (`catalogs/`), `PROVENANCE.md`, `docs/contracts.md` (a declared snapshot) and
    the changelog are history and are not scanned."""

    SURFACES = ("channels", "agents", "craft", "tools", "workers", "flows")
    ROOT_FILES = ("README.md", "AGENTS.md")
    RESIDUE = ("src/network", "network.tools", "profiles/research", "assets/catalogs")
    PRUNE_DIRS = {"__pycache__", ".venv", "models", "cache", "node_modules"}

    def test_no_live_surface_names_the_origin(self) -> None:
        paths = [ROOT / f for f in self.ROOT_FILES]
        for surface in self.SURFACES:
            for dirpath, dirnames, filenames in os.walk(ROOT / surface):
                dirnames[:] = [d for d in dirnames if d not in self.PRUNE_DIRS]
                for fname in filenames:
                    p = Path(dirpath) / fname
                    if p.suffix in {".md", ".yaml", ".py", ".sh"}:
                        paths.append(p)
        for path in paths:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for token in self.RESIDUE:
                    self.assertNotIn(token, line,
                                     f"{path.relative_to(ROOT)}:{number} names the origin: {line.strip()}")


class TheSymmetryCase(unittest.TestCase):
    """Law: narration and image are two laws for one channel, and a channel
    with only one side has half a law."""

    def test_the_channel_names_both_sides(self) -> None:
        profile = yaml.safe_load((ROOT / "channels/pasado-oscuro/profile.yaml").read_text(encoding="utf-8"))
        frame = profile["image"]["representation"]["instruments"]
        voice = profile["seo"]["representation"]["instruments"]
        self.assertTrue(frame, "the frame declares no instrument")
        self.assertTrue(voice, "the voice declares no instrument")

    def test_each_instrument_serves_its_side(self) -> None:
        profile = yaml.safe_load((ROOT / "channels/pasado-oscuro/profile.yaml").read_text(encoding="utf-8"))
        for name in profile["image"]["representation"]["instruments"]:
            data = yaml.safe_load((ROOT / f"catalogs/intensity/{name}.yaml").read_text(encoding="utf-8"))
            self.assertEqual(data["scope"], "image", f"{name} governs a frame it cannot paint")
        for name in profile["seo"]["representation"]["instruments"]:
            data = yaml.safe_load((ROOT / f"catalogs/intensity/{name}.yaml").read_text(encoding="utf-8"))
            self.assertEqual(data["scope"], "narration", f"{name} governs a voice it cannot speak")

    def test_the_brief_carries_both_sides(self) -> None:
        plan = json.loads(run("brief.py", "pasado-oscuro").stdout)
        self.assertTrue(plan["image"]["instruments"])
        self.assertTrue(plan["seo"]["instruments"])


if __name__ == "__main__":
    unittest.main()
