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


class TheResearchRigorCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = yaml.safe_load(
            (RESEARCH / "contract.yaml").read_text(encoding="utf-8"))
        cls.lore_text = (RESEARCH / "lore-canon.yaml").read_text(encoding="utf-8")
        cls.lore = yaml.safe_load(cls.lore_text)
        cls.craft = (ROOT / "craft" / "research.md").read_text(encoding="utf-8")
        cls.researcher = (ROOT / "agents" / "researcher" / "SKILL.md").read_text(
            encoding="utf-8")
        cls.source_types = {
            source["name"]: source
            for source in cls.lore["rigor"]["source_types"]
        }

    def test_rigor_is_optional_and_its_shape_is_declared(self) -> None:
        contract = self.contract["contract"]
        self.assertIn("rigor", contract["fields"]["optional"])
        self.assertNotIn("rigor", contract["fields"]["required"])

        shape = contract["rigor"]
        self.assertEqual(
            set(shape["required"] + shape["optional"]),
            {"source_types", "required_locator", "support_ceiling", "min_sources",
             "retrieval_budget", "contradiction_policy"},
        )
        self.assertEqual(
            set(shape["source_type"]["required"]),
            {"name", "tier", "support_ceiling"},
        )
        self.assertEqual(contract["vocabulary"]["support_ceiling"],
                         ["canon", "tradition", "ambient"])
        self.assertEqual(contract["vocabulary"]["rigor_tier"],
                         ["primary", "secondary", "tertiary"])

    def test_lore_canon_names_its_source_classes_and_ceilings(self) -> None:
        expected = {
            "official": ("primary", "canon"),
            "specialized_wiki": ("secondary", "tradition"),
            "fandom_forums_communities": ("tertiary", "ambient"),
        }
        self.assertEqual(set(self.source_types), set(expected))
        for name, (tier, ceiling) in expected.items():
            with self.subTest(source_type=name):
                self.assertEqual(self.source_types[name]["tier"], tier)
                self.assertEqual(self.source_types[name]["support_ceiling"], ceiling)

        self.assertEqual(self.source_types["official"]["sources"],
                         ["Black Library", "Codex", "Games Workshop"])
        self.assertEqual(self.source_types["specialized_wiki"]["sources"],
                         ["Wikihammer", "Lexicanum"])
        self.assertEqual(self.lore["rigor"]["required_locator"],
                         ["work", "edition", "position", "tier"])
        self.assertEqual(self.lore["rigor"]["support_ceiling"], "canon")
        self.assertIn("Named sources, not platform rules", self.lore_text)
        self.assertIn("Wikihammer is hosted on fandom.com", self.lore_text)

    def test_no_source_rule_is_domain_based(self) -> None:
        platform_selectors = {
            "domain", "domains", "domain_pattern", "host", "hosts", "hostname",
            "url", "url_pattern", "match",
        }
        for name, source in self.source_types.items():
            with self.subTest(source_type=name):
                self.assertTrue(platform_selectors.isdisjoint(source),
                                "source acceptance must name sources, not platforms")
                for named_source in source.get("sources", []):
                    self.assertNotRegex(
                        named_source,
                        r"(?:https?://|www\.|\.[a-z]{2,}(?:/|$))",
                        "a domain is not a named source",
                    )

    def test_ambient_is_a_ceiling_and_promotion_is_refused(self) -> None:
        rumor = self.source_types["fandom_forums_communities"]
        self.assertEqual(rumor["support_ceiling"], "ambient")
        self.assertEqual(rumor["tier"], "tertiary")
        self.assertIn("never promoted", rumor["rule"])
        self.assertIn("Refuse any request to promote an `ambient` claim",
                      self.researcher)
        self.assertIn("an `ambient` support ceiling", self.researcher)
        self.assertIn("Name the claim, its source and that ceiling", self.researcher)

    def test_the_relation_model_is_the_shared_default(self) -> None:
        contract = self.contract["contract"]
        self.assertEqual(contract["vocabulary"]["relation"],
                         ["contradicts", "fills_gap", "refuted_by"])

        model = contract["relation_model"]
        self.assertIs(model["inherited_by_default"], True)
        self.assertEqual(model["modifiable_by"], "rigor")
        for required in (
            "shared default every regime inherits",
            "may modify it explicitly",
            "never silently different per regime",
        ):
            with self.subTest(required=required):
                self.assertIn(required, model["note"])

        for required in (
            "universal by default and modifiable per regime",
            "Every regime inherits this shared default",
            "a regime's `rigor` may modify it explicitly",
            "default is never silently different per regime",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.craft)

    def test_the_core_declares_all_three_relations(self) -> None:
        for required in (
            "`contradicts`",
            "canon manda** on the fact",
            "`fills_gap`",
            "solape**: both live, no winner",
            "tradition layers over canon and completes it",
            "`refuted_by`",
            "CANON      goes first. Kills nobody.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.craft)

    def test_a_refuted_rumor_stays_on_record_with_its_refutation(self) -> None:
        for name, text in (("core", self.craft), ("researcher", self.researcher)):
            with self.subTest(artifact=name):
                self.assertIn("`refuted_by`", text)
                self.assertIn("on record", text)
                self.assertIn("locator", text)
                self.assertIn("refuting claim linked", text)
                self.assertRegex(text, r"never eras(?:e|ed)")

    def test_narrative_potential_belongs_to_the_writer_not_the_researcher(self) -> None:
        rule = "Narrative potential is the writer's judgment, never the researcher's."
        self.assertIn(rule, self.craft)
        self.assertIn(rule, self.researcher)
        self.assertIn("reports both layers with locators and gaps marked", self.craft)
        self.assertIn("Report the layers, locators and gaps", self.researcher)

    def test_the_shared_core_declares_precedence_without_merger(self) -> None:
        for required in (
            "Every regime uses the same precedence ladder",
            "CANON MANDA > CONOCIDO, PERO SIN SOPORTE > RUMOR",
            "`support: canon`",
            "`support: tradition`",
            "`support: ambient`",
            "Precedence without merger",
            "locators in `contradictions`",
            "separate source-tier axis",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.craft)


if __name__ == "__main__":
    unittest.main()
