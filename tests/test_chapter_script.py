"""The first full chapter script at chapter scale (chapter-scale-seo T3).

tests/e2e/full-chapter-pasado-oscuro/segmented.yaml is the committed
script: 182 lines continuing the approved test universe (segmented-v3:
the bell without its striker piece, 1610, fifty years, the second night,
dawn, winter) expanded to a full chapter. These locks keep it honest
forever: chapter-scale size by the segmenter's own formula, the emotion
ramp the segmenter craft demands, per-line music/visual intent, and the
locked continuity facts —the things a future edit could silently break.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import narration_lint  # noqa: E402

CHAPTER = ROOT / "tests" / "e2e" / "full-chapter-pasado-oscuro" / "segmented.yaml"
PROFILE = ROOT / "channels" / "pasado-oscuro" / "profile.yaml"


class TheChapterScaleCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.segmented = yaml.safe_load(CHAPTER.read_text(encoding="utf-8"))
        cls.lines = cls.segmented["lines"]
        cls.profile = yaml.safe_load(PROFILE.read_text(encoding="utf-8"))
        cls.narrator = cls.profile["narrator"]

    def test_it_is_chapter_scale_by_the_segmenters_own_formula(self) -> None:
        # ~180-220 lines (contract T3), and the binding estimate —
        # speech words at articulation + the sum of authored pauses —
        # at or above the 27-minute floor the profile declares.
        self.assertTrue(180 <= len(self.lines) <= 220, len(self.lines))
        floor = self.profile["seo"]["chapter_floor_min"]
        self.assertEqual(floor, 27)
        self.assertEqual(
            narration_lint.lint_floor(self.lines, floor,
                                      self.narrator["articulation_wpm"],
                                      self.narrator["reading_rate_wpm"]), [])
        estimated_s, basis = narration_lint.estimate_duration_s(
            self.lines, self.narrator["articulation_wpm"])
        self.assertGreaterEqual(estimated_s, floor * 60, basis)
        # Recalibrated 2026-12-15 (short-v9-style T1, contract reason stated here
        # before the edit): the old 32-min ceiling was computed at the stale
        # Chatterbox articulation 198. At the measured IndexTTS-2.5 articulation
        # 152 this locked script estimates 35.04 min (2102.3 s), so the ceiling
        # is re-set to 36 min as a sanity lock against bloat — the SEO target
        # range itself is a per-chapter brief decision, not a forever lock.
        self.assertLessEqual(estimated_s, 36 * 60, basis)
        words = sum(narration_lint.spoken_words(line["text"]) for line in self.lines)
        self.assertGreater(words / self.narrator["reading_rate_wpm"], floor)

    def test_the_emotion_arc_is_ramp_valid_against_the_profile_policy(self) -> None:
        policy = self.narrator["emotion_policy"]
        ceilings = {name: (entry["emotion"], entry["intensity"])
                    for name, entry in policy["scenes"].items()}
        previous = None
        for number, line in enumerate(self.lines, 1):
            emotion = line.get("emotion")
            axis = emotion["emotion"] if emotion else None
            intensity = float(emotion["intensity"]) if emotion else 0.0
            if emotion:
                self.assertLessEqual(intensity, 0.6, f"line {number}")
                ceiling = ceilings.get(line["scene"])
                if ceiling:
                    self.assertEqual(axis, ceiling[0], f"line {number}")
                    self.assertLessEqual(intensity, ceiling[1], f"line {number}")
            if previous is not None:
                prev_axis, prev_intensity = previous
                self.assertLessEqual(abs(intensity - prev_intensity),
                                     policy["max_step"], f"line {number}")
                if axis and prev_axis and axis != prev_axis:
                    self.assertLessEqual(min(intensity, prev_intensity), 0.15,
                                         f"line {number}")
            previous = (axis, intensity)

    def test_every_line_carries_music_and_a_visual_shot(self) -> None:
        for number, line in enumerate(self.lines, 1):
            self.assertEqual(set(line.get("music") or {}), {"type", "mood"}, f"line {number}")
            visual = line.get("visual") or {}
            self.assertTrue(visual.get("shot", "").strip(), f"line {number}")
        types = {line["music"]["type"] for line in self.lines}
        self.assertEqual(types, {"suspense-dark", "tension", "calm-resolve", "neutral-bed"})

    def test_the_locked_test_universe_facts_survive_expansion(self) -> None:
        text = " ".join(line["text"] for line in self.lines).lower()
        for fact in ("sin la pieza que la hace sonar", "cincuenta años",
                     "mil seiscientos diez", "la segunda noche",
                     "antes de la medianoche", "al amanecer",
                     "la carta pedía no tocar nunca la campana sin esa pieza",
                     "fosa común, donde enterraban a todos juntos",
                     "tres golpes lentos contra la piedra fría",
                     "sin oraciones, sin ceremonia"):
            self.assertIn(fact, text)
        for line in self.lines:  # figures spelled in words, as the voice requires
            self.assertFalse(any(c.isdigit() for c in line["text"]), line["text"])

    def test_the_whole_chapter_lints_clean_at_the_floor(self) -> None:
        found = narration_lint.lint(
            self.segmented, floor_min=self.profile["seo"]["chapter_floor_min"],
            articulation_wpm=self.narrator["articulation_wpm"],
            reading_rate_wpm=self.narrator["reading_rate_wpm"])
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
