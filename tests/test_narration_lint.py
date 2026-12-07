"""tools/narration_lint.py: the breathing and hook guards, counted instead of promised.

The real chapter-2 segmentation is the data: the review of 2026-12-07 counted by
hand 51 sentences over 22 words and 11 long lines with no mark inside, and the tool
must find exactly those.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "tests" / "e2e" / "segmenter-cap2" / "evidence" / "segmented-cap2.yaml"
sys.path.insert(0, str(ROOT / "tools"))
import narration_lint  # noqa: E402


def line(text: str, scene: str = "context", claims: list | None = None) -> dict:
    return {"scene": scene, "text": text, "voice": "narration", "speaker": None,
            "pause_after_ms": 600, "claims": claims or [], "gap": None, "cta": None}


class TheRealChapterCase(unittest.TestCase):
    def test_it_finds_what_the_review_counted_by_hand(self) -> None:
        found = narration_lint.lint(yaml.safe_load(REAL.read_text(encoding="utf-8")))
        self.assertEqual(sum(1 for f in found if ": ceiling" in f), 51)
        self.assertEqual(sum(1 for f in found if ": breath" in f), 11)

    def test_the_command_exits_1_on_violations_and_names_the_line(self) -> None:
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(REAL)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout, r"line \d+: ceiling")
        self.assertIn("violation(s)", result.stdout)


class TheRulesCase(unittest.TestCase):
    def test_a_clean_chapter_passes(self) -> None:
        data = {"lines": [line("En 1610, el palatino abre la investigación, por orden del rey.", "hook", ["c1"]),
                          line("Casi trescientas personas declaran, y la mayoría no vio nada.")]}
        self.assertEqual(narration_lint.lint(data), [])

    def test_a_sentence_over_the_ceiling_is_found(self) -> None:
        long_sentence = " ".join(["palabra,"] * 23).rstrip(",") + "."
        found = narration_lint.lint({"lines": [line(long_sentence, "hook", ["c1"])]})
        self.assertTrue(any("ceiling" in f and "23 words" in f for f in found))

    def test_a_long_line_with_no_mark_inside_is_found_and_a_short_one_is_not(self) -> None:
        unmarked = "El notario escribe con la cara dentro de esa luz y el resto de la casa en sombra."
        self.assertTrue(any("breath" in f for f in narration_lint.lint({"lines": [line(unmarked, "hook", ["c1"])]})))
        self.assertEqual(narration_lint.lint({"lines": [line("El notario escribe.", "hook", ["c1"])]}), [])

    def test_a_hook_with_no_claim_in_its_first_two_lines_is_found(self) -> None:
        atmosphere = {"lines": [line("Hay frío, y la puerta está abierta.", "hook"),
                                line("Una vela de sebo, sin luz que alcance.", "hook"),
                                line("Un dato, por fin.", "hook", ["c1"])]}
        self.assertIn("hook: none of the first two lines carries a claim", narration_lint.lint(atmosphere))

    def test_a_chapter_with_no_lines_is_unreadable_not_clean(self) -> None:
        with self.assertRaises(ValueError):
            narration_lint.lint({"lines": []})


class TheFlagsCase(unittest.TestCase):
    def test_the_ceiling_is_a_flag_not_a_constant(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.yaml"
            path.write_text(yaml.safe_dump({"lines": [line("Uno, dos, tres, cuatro, cinco, seis.", "hook", ["c1"])]}), encoding="utf-8")
            run = lambda *extra: subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(path), *extra], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--ceiling", "4").returncode, 1)


if __name__ == "__main__":
    unittest.main()
