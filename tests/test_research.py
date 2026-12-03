"""The research layer's executable guards.

Run: python3 -m unittest discover -s tests

The regime vocabulary is loaded from its contract rather than copied into the
verification test, so a scalar that drifts away from the closed tokens fails.
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "catalogs" / "research"
FLOWS = ROOT / "flows" / "regimes"

ROLES = {
    "dramatic-history": "investigator",
    "technical-documentation": "spec-reader",
    "curious-facts": "light-researcher",
    "lore-canon": "lore-keeper",
    "fiction-original": "imaginador",
}


def run(*args: str) -> subprocess.CompletedProcess:
    """Run one tool: the FIRST argument is the tool, the rest are its arguments."""
    tool, *rest = args
    return subprocess.run([sys.executable, str(ROOT / "tools" / tool), *rest],
                          capture_output=True, text=True)


def regime(name: str) -> dict:
    return yaml.safe_load((RESEARCH / f"{name}.yaml").read_text(encoding="utf-8"))


class TheResearchDoorCase(unittest.TestCase):
    def test_the_door_serves_the_researcher(self) -> None:
        out = run("load.py", "oficio", "researcher")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("name: researcher", out.stdout)
        self.assertIn("stage: research", out.stdout)
        self.assertIn("craft/research.md", out.stdout)
        self.assertIn("source_notes", out.stdout)
        self.assertIn("research.json", out.stdout)


class TheResearchRegimeCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        contract = yaml.safe_load((RESEARCH / "contract.yaml").read_text(encoding="utf-8"))
        cls.vocabulary = contract["contract"]["vocabulary"]

    def test_every_verification_starts_with_a_closed_token(self) -> None:
        allowed = set(self.vocabulary["verification"])
        for name in ROLES:
            with self.subTest(regime=name):
                value = regime(name)["verification"]
                self.assertIsInstance(value, str)
                token = value.split(maxsplit=1)[0]
                self.assertIn(token, allowed,
                              f"{name}.verification drifts outside the closed vocabulary")

    def test_every_agent_remains_its_declared_role_label(self) -> None:
        allowed = set(self.vocabulary["agent"])
        for name, role in ROLES.items():
            with self.subTest(regime=name):
                self.assertEqual(regime(name)["agent"], role)
                self.assertIn(role, allowed)

    def test_contract_references_and_locator_shapes_are_aligned(self) -> None:
        for name in ROLES:
            with self.subTest(regime=name):
                self.assertTrue(regime(name)["contract"].startswith("§11"))

        technical = regime("technical-documentation")
        self.assertIn("sha256", technical["claim_shape"])
        self.assertIn("sha256", technical["locator"])

        fiction = regime("fiction-original")
        self.assertIn("bible_entry", fiction["claim_shape"])
        self.assertNotIn("url", fiction["claim_shape"])
        self.assertIn("biblia", fiction["locator"])


class TheResearchFlowCase(unittest.TestCase):
    def test_only_the_four_evidence_regimes_route_to_the_researcher(self) -> None:
        for name in ROLES:
            with self.subTest(regime=name):
                flow_path = FLOWS / f"{name}.yaml"
                flow = yaml.safe_load(flow_path.read_text(encoding="utf-8"))
                expected = ("oficio:storytelling" if name == "fiction-original"
                            else "oficio:researcher")
                self.assertEqual(flow["stages"]["research"]["actor"], expected)

        fiction = (FLOWS / "fiction-original.yaml").read_text(encoding="utf-8")
        self.assertIn("Provisional", fiction)
        self.assertIn("imaginador", fiction)

    def test_all_five_flows_resolve(self) -> None:
        for name in ROLES:
            with self.subTest(regime=name):
                out = run("flows.py", name)
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
                self.assertIn(f"OK {name}", out.stdout)


class TheResearchCraftCase(unittest.TestCase):
    def test_the_core_declares_the_envelope_and_canon_extension(self) -> None:
        text = (ROOT / "craft" / "research.md").read_text(encoding="utf-8")
        for required in (
            "research.json",
            "claims-brief",
            "primary",
            "secondary",
            "tertiary",
            "contradicts",
            "locator.tier",
            "never a new blended claim",
        ):
            with self.subTest(required=required):
                self.assertIn(required, text)


if __name__ == "__main__":
    unittest.main()
