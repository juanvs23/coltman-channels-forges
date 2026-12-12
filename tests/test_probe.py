"""probe dry contract: an entry declares tool, capability, auth, cost, retire.

Run: python3 -m unittest discover -s tests

`tools/probe.py --dry` checks exactly those five declarations per entry and
names what is missing. Fixture socket files live in a temp workers/ tree.
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import probe  # noqa: E402

BANNER = "# voice — answers narration\n\n"


def entry(auth: bool = True) -> str:
    lines = [
        "**Tool:** `voice-forge` say",
        "**Auth:** none locally",
    ]
    if not auth:
        lines = ["**Tool:** `voice-forge` say"]
    return BANNER + "\n".join(lines + [
        "**Cost:** one local GPU run",
        "**Retire:** when a better voice lands",
        "",
    ])


class TheDryCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workers = Path(self.tmp.name)
        (self.workers / "voice.md").write_text(entry(), encoding="utf-8")
        self.old_workers = probe.WORKERS
        probe.WORKERS = self.workers
        self.addCleanup(setattr, probe, "WORKERS", self.old_workers)

    def dry(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = probe.main(["probe.py", "voice", "--dry"])
        return code, out.getvalue()

    def test_a_complete_entry_passes_dry(self) -> None:
        code, out = self.dry()
        self.assertEqual(code, 0, out)
        self.assertIn("tool, capability, auth, cost, retire", out)

    def test_a_missing_declaration_is_named_and_refused(self) -> None:
        (self.workers / "voice.md").write_text(entry(auth=False), encoding="utf-8")
        code, out = self.dry()
        self.assertEqual(code, 1, out)
        self.assertIn("missing: auth", out)


if __name__ == "__main__":
    unittest.main()
