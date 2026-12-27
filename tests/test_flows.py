"""The flows laws, as executable tests.

Run: python3 -m unittest discover -s tests

One test per law (V1-V5), each asserting the refusal text, plus one happy
path per regime and the tool's exits. A law with no test is a wish.

The refusal tests write a single defective flow into flows/regimes/ and
remove it again (addCleanup runs even when the test fails), because the tool
takes a regime name and nothing else — same subprocess idiom as
tests/test_laws.py.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGIMES = ROOT / "flows" / "regimes"

# One defect per fixture, so the first refused law is always the tested one.
V1_BAD_ACTOR = """\
include: tail
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: write
      stage.failed: end
  write:
    actor: oficio:ghost-writer
    transitions:
      stage.succeeded: retention
      stage.failed: end
"""

V2_MISSING_OUTCOME = """\
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: write
  write:
    actor: oficio:screenwriter
    transitions:
      stage.succeeded: end
      stage.failed: end
"""

V3_UNKNOWN_TARGET = """\
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: rewrite
      stage.failed: end
  write:
    actor: oficio:screenwriter
    transitions:
      stage.succeeded: end
      stage.failed: end
"""

V4_UNBOUNDED_LOOP = """\
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: write
      stage.failed: end
  write:
    actor: oficio:screenwriter
    transitions:
      stage.succeeded: retention
      stage.failed: end
  retention:
    actor: oficio:retention
    transitions:
      stage.succeeded: end
      stage.failed: write
"""

# Structurally perfect — V1..V5 all hold — but its regime file does not
# exist, so V5 has nothing to read a dramatisation from and refuses.
V5_NO_REGIME_FILE = """\
include: tail
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: write
      stage.failed: end
  write:
    actor: oficio:screenwriter
    transitions:
      stage.succeeded: retention
      stage.failed: end
"""

# Structurally perfect — V1..V5 all hold — and the test owns BOTH sides:
# the flow and the regime file that declares `undeclared`. No real regime
# declares it since the operator's decision of 2026-12-03, so the V5 flag
# law keeps a witness the test controls instead of one the regime files
# happen to provide.
V5_UNDECLARED_GATE = """\
include: tail
stages:
  research:
    actor: oficio:storytelling
    transitions:
      stage.succeeded: write
      stage.failed: end
  write:
    actor: oficio:facts-writer
    transitions:
      stage.succeeded: retention
      stage.failed: end
"""

V5_UNDECLARED_REGIME = """\
name: v5-undeclared-gate
dramatisation: undeclared
"""


def run(*args: str) -> subprocess.CompletedProcess:
    """Run one tool: the FIRST argument is the tool, the rest are its arguments."""
    tool, *rest = args
    return subprocess.run([sys.executable, str(ROOT / "tools" / tool), *rest],
                          capture_output=True, text=True)


class TheFlowsCase(unittest.TestCase):
    def make_flow(self, name: str, body: str) -> None:
        path = REGIMES / f"{name}.yaml"
        path.write_text(body, encoding="utf-8")
        self.addCleanup(path.unlink, missing_ok=True)

    def make_regime(self, name: str, body: str) -> None:
        path = ROOT / "catalogs" / "research" / f"{name}.yaml"
        path.write_text(body, encoding="utf-8")
        self.addCleanup(path.unlink, missing_ok=True)


class TheLawsCase(TheFlowsCase):
    """One test per law: the refusal names the offending value and the exit."""

    def test_v1_an_actor_that_does_not_resolve_is_refused(self) -> None:
        self.make_flow("v1-bad-actor", V1_BAD_ACTOR)
        out = run("flows.py", "v1-bad-actor")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("V1", out.stderr)
        self.assertIn("oficio:ghost-writer", out.stderr)
        self.assertIn("agents/ghost-writer/SKILL.md", out.stderr)
        self.assertIn("exit 1", out.stderr)

    def test_v2_a_stage_with_no_transition_for_an_outcome_is_refused(self) -> None:
        self.make_flow("v2-missing-outcome", V2_MISSING_OUTCOME)
        out = run("flows.py", "v2-missing-outcome")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("V2", out.stderr)
        self.assertIn("stage 'research'", out.stderr)
        self.assertIn("stage.failed", out.stderr)
        self.assertIn("exit 1", out.stderr)

    def test_v3_a_transition_to_an_unknown_stage_is_refused(self) -> None:
        self.make_flow("v3-unknown-target", V3_UNKNOWN_TARGET)
        out = run("flows.py", "v3-unknown-target")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("V3", out.stderr)
        self.assertIn("stage 'research'", out.stderr)
        self.assertIn("rewrite", out.stderr)
        self.assertIn("exit 1", out.stderr)

    def test_v4_a_loop_with_no_budget_is_refused(self) -> None:
        self.make_flow("v4-unbounded-loop", V4_UNBOUNDED_LOOP)
        out = run("flows.py", "v4-unbounded-loop")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("V4", out.stderr)
        self.assertIn("stage 'retention'", out.stderr)
        self.assertIn("budget", out.stderr)
        self.assertIn("exit 1", out.stderr)

    def test_v5_an_undeclared_gate_is_flagged_with_the_refusal_text(self) -> None:
        # The fixture is owned by the test: a valid flow plus a regime file
        # declaring `undeclared`. No real regime declares it since the
        # operator's decision of 2026-12-03, and the law must not depend on
        # the regime files: the refusal moves to load time as a flag
        # (exit 0), it is not a refusal of the flow itself.
        self.make_flow("v5-undeclared-gate", V5_UNDECLARED_GATE)
        self.make_regime("v5-undeclared-gate", V5_UNDECLARED_REGIME)
        out = run("flows.py", "v5-undeclared-gate")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("undeclared", out.stdout)
        self.assertIn("facts-writer", out.stdout)
        self.assertIn("REFUSED", out.stdout)
        self.assertIn("v5-undeclared-gate", out.stdout)
        self.assertIn("exit 1", out.stdout)
        self.assertIn("exit 0", out.stdout)

    def test_v5_a_regime_with_no_dramatisation_source_is_refused(self) -> None:
        # No catalogs/research/ file means no declared value, and a
        # permission that cannot be read is never a permission.
        self.make_flow("v5-no-regime-file", V5_NO_REGIME_FILE)
        out = run("flows.py", "v5-no-regime-file")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("V5", out.stderr)
        self.assertIn("v5-no-regime-file", out.stderr)
        self.assertIn("catalogs/research", out.stderr)
        self.assertIn("exit 1", out.stderr)


class TheSixFlowsCase(TheFlowsCase):
    """One happy path per regime: exit 0 and a valid graph."""

    def assert_resolves(self, regime: str) -> None:
        out = run("flows.py", regime)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn(f"OK {regime}", out.stdout)
        self.assertIn("10 stages", out.stdout)
        self.assertIn("verify", out.stdout)
        self.assertIn("humanize", out.stdout)
        self.assertIn("retention", out.stdout)
        self.assertIn("segmentation", out.stdout)
        self.assertIn("montage", out.stdout)
        self.assertIn("publish", out.stdout)

    def test_dramatic_history_resolves(self) -> None:
        self.assert_resolves("dramatic-history")
        out = run("flows.py", "dramatic-history")
        self.assertIn("writer 'screenwriter' accepted", out.stdout)

    def test_fiction_original_resolves(self) -> None:
        self.assert_resolves("fiction-original")
        out = run("flows.py", "fiction-original")
        self.assertIn("writer 'screenwriter' accepted", out.stdout)

    def test_technical_documentation_resolves(self) -> None:
        self.assert_resolves("technical-documentation")
        out = run("flows.py", "technical-documentation")
        self.assertIn("writer 'documentary-writer' accepted", out.stdout)

    def test_curious_facts_resolves_with_may_not_and_no_refusal(self) -> None:
        # The operator declared `may_not` on 2026-12-03: the facts-writer
        # writes the ameno artefact and no refusal flag is printed.
        self.assert_resolves("curious-facts")
        out = run("flows.py", "curious-facts")
        self.assertIn("dramatisation 'may_not'", out.stdout)
        self.assertIn("writer 'facts-writer' accepted", out.stdout)
        self.assertNotIn("REFUSED", out.stdout)

    def test_lore_canon_resolves_with_may_and_no_refusal(self) -> None:
        # The operator declared `may` on 2026-12-03: dramatisation is
        # admitted, canon decides truth, no refusal flag is printed.
        self.assert_resolves("lore-canon")
        out = run("flows.py", "lore-canon")
        self.assertIn("dramatisation 'may'", out.stdout)
        self.assertIn("writer 'canon-writer' accepted", out.stdout)
        self.assertNotIn("REFUSED", out.stdout)

    def test_current_affairs_resolves_with_may_not_and_no_refusal(self) -> None:
        self.assert_resolves("current-affairs")
        out = run("flows.py", "current-affairs")
        self.assertIn("dramatisation 'may_not'", out.stdout)
        self.assertIn("writer 'documentary-writer' accepted", out.stdout)
        self.assertNotIn("REFUSED", out.stdout)


class TheToolCase(TheFlowsCase):
    """The tool's own exits: 2 for usage and unknown regime, json on request."""

    def test_an_unknown_regime_exits_2(self) -> None:
        out = run("flows.py", "no-such-regime")
        self.assertEqual(out.returncode, 2)
        self.assertIn("no flow named 'no-such-regime'", out.stderr)
        self.assertIn("exit 2", out.stderr)
        self.assertIn("regimes:", out.stderr)

    def test_no_arguments_prints_usage_and_exits_2(self) -> None:
        out = run("flows.py")
        self.assertEqual(out.returncode, 2)
        self.assertIn("Usage", out.stdout)

    def test_json_carries_the_resolved_graph_and_the_gate(self) -> None:
        out = run("flows.py", "dramatic-history", "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        plan = json.loads(out.stdout)
        self.assertEqual(plan["regime"], "dramatic-history")
        self.assertEqual(len(plan["stages"]), 10)
        self.assertEqual(
            [s["id"] for s in plan["stages"]],
            ["research", "verify", "write", "humanize", "retention", "segmentation",
             "produce", "montage", "seo", "publish"],
        )
        self.assertEqual(plan["gate"]["verdict"], "accepted")
        self.assertEqual(plan["exit"], 0)


class TheReleaseIsDeclaredCase(unittest.TestCase):
    """A rule a reader cannot find is a rule a reader will invent around.

    The operator's reason for this guard (2026-12-03): a model reading a
    contract where the per-run release is not mentioned can conclude that
    silence means prohibition. The absence of a release in a request is the
    default gate deciding — never an unavailable release — and that sentence
    must survive in every file a reader might look at first.
    """

    CONTRACTS = ROOT / "docs" / "contracts.md"
    FLOW_CONTRACT = ROOT / "flows" / "contract.yaml"
    CONTEXT = ROOT / "docs" / "context.md"

    @staticmethod
    def _flat(path: Path) -> str:
        return " ".join(path.read_text(encoding="utf-8").split())

    def test_the_contract_declares_the_release_and_its_default(self) -> None:
        text = self._flat(self.CONTRACTS)
        self.assertIn("The gate, and who may release it.", text)
        self.assertIn(
            "it is not a statement that the release is unavailable", text)
        self.assertIn("it arrives with the operator's command on the request",
                      text)

    def test_both_readers_point_at_the_declaration(self) -> None:
        self.assertIn("The gate, and who may release it",
                      self._flat(self.FLOW_CONTRACT))
        self.assertIn("operator release", self._flat(self.CONTEXT))


if __name__ == "__main__":
    unittest.main()
