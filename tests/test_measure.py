"""measure plan contract: only mounted files count, hosts are not shots.

Run: python3 -m unittest discover -s tests

`tools/measure.py plan()` follows `data-composition-src` from index.html,
excludes host elements that mount a sub-composition, and counts graphics
shots longer than one second plus caption groups.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import measure  # noqa: E402


class ThePlanCase(unittest.TestCase):
    def test_plan_counts_only_mounted_shots_and_captions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "index.html").write_text(
                '<div data-composition-src="scene.html" data-track-kind="graphics"></div>\n',
                encoding="utf-8")
            (project / "scene.html").write_text("\n".join([
                '<div data-start="0" data-duration="4" data-track-kind="graphics"></div>',
                '<div data-start="5" data-duration="0.5" data-track-kind="graphics"></div>',
                '<div data-start="6" data-duration="10" data-track-kind="captions"></div>',
                '<div data-start="0" data-duration="100" data-track-kind="graphics" '
                'data-composition-src="other.html"></div>',
                "",
            ]), encoding="utf-8")
            (project / "other.html").write_text(
                '<div data-start="0" data-duration="99" data-track-kind="graphics"></div>\n',
                encoding="utf-8")

            plan = measure.plan(project)

        self.assertEqual(plan["mounted_files"], ["index.html", "scene.html"])
        self.assertEqual(plan["elements"], 4)
        self.assertEqual(plan["shots"], 1)
        self.assertEqual(plan["shot_durations"], [4.0])
        self.assertEqual(plan["mean_shot_s"], 4.0)
        self.assertEqual(plan["longest_shot_s"], 4.0)
        self.assertEqual(plan["caption_groups"], 1)
        self.assertTrue(plan["hook_at_frame_0"])


if __name__ == "__main__":
    unittest.main()
