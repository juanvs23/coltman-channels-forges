"""Unit tests for tools/emotion_lint.py (perspective-aware contextual emotion validation)."""

from __future__ import annotations

import unittest

from tools.emotion_lint import lint_emotions


class EmotionLintTests(unittest.TestCase):
    def test_happy_on_loss_requires_emotion_context_but_passes_when_justified(self) -> None:
        doc_missing = {
            "lines": [
                {"n": 1, "voice": "narration", "text": "La muerte del tirano liberó a la ciudad.", "emotion": {"emotion": "happy", "intensity": 0.22}},
            ]
        }
        errs = lint_emotions(doc_missing)
        self.assertEqual(len(errs), 1)
        self.assertIn("emotion_context", errs[0])

        doc_justified = {
            "lines": [
                {
                    "n": 1,
                    "voice": "narration",
                    "text": "La muerte del tirano liberó a la ciudad.",
                    "emotion": {"emotion": "happy", "intensity": 0.22},
                    "emotion_context": "alivio de las víctimas tras la caída del villano",
                },
            ]
        }
        self.assertEqual(lint_emotions(doc_justified), [])

    def test_ramp_and_bridge_are_checked_per_speaker(self) -> None:
        doc_ok = {
            "lines": [
                {"n": 1, "voice": "narration", "text": "Explicación.", "emotion": {"emotion": "sad", "intensity": 0.24}},
                {"n": 2, "voice": "dialogue", "speaker": "MITO", "text": "¿Cómo así?", "emotion": {"emotion": "surprised", "intensity": 0.24}},
                {"n": 3, "voice": "narration", "text": "Puente.", "emotion": None},
                {"n": 4, "voice": "narration", "text": "Cierre.", "emotion": {"emotion": "happy", "intensity": 0.22}},
            ]
        }
        self.assertEqual(lint_emotions(doc_ok), [])

        doc_bad = {
            "lines": [
                {"n": 1, "voice": "narration", "text": "Pérdida.", "emotion": {"emotion": "sad", "intensity": 0.25}},
                {"n": 2, "voice": "narration", "text": "Cierre.", "emotion": {"emotion": "happy", "intensity": 0.25}},
            ]
        }
        errs = lint_emotions(doc_bad)
        self.assertEqual(len(errs), 1)
        self.assertIn("bridge", errs[0])

        doc_jump = {
            "lines": [
                {"n": 1, "voice": "dialogue", "speaker": "MITO", "text": "Calma.", "emotion": None},
                {"n": 2, "voice": "dialogue", "speaker": "MITO", "text": "¡No puede ser!", "emotion": {"emotion": "surprised", "intensity": 0.45}},
            ]
        }
        errs_jump = lint_emotions(doc_jump)
        self.assertEqual(len(errs_jump), 1)
        self.assertIn("max_step", errs_jump[0])

    def test_compatible_pairs_skip_bridge_but_valence_switches_still_require_it(self) -> None:
        doc_ok = {
            "lines": [
                {"n": 1, "voice": "narration", "text": "Dato vivo.", "emotion": {"emotion": "happy", "intensity": 0.40}},
                {"n": 2, "voice": "narration", "text": "¿Qué pasa aquí?", "emotion": {"emotion": "surprised", "intensity": 0.38}},
                {"n": 3, "voice": "narration", "text": "Exacto.", "emotion": {"emotion": "happy", "intensity": 0.40}},
            ]
        }
        self.assertEqual(lint_emotions(doc_ok), [])

        doc_bad = {
            "lines": [
                {"n": 1, "voice": "narration", "text": "Dato vivo.", "emotion": {"emotion": "happy", "intensity": 0.40}},
                {"n": 2, "voice": "narration", "text": "Pérdidas graves.", "emotion": {"emotion": "sad", "intensity": 0.35}},
            ]
        }
        errs = lint_emotions(doc_bad)
        self.assertEqual(len(errs), 1)
        self.assertIn("bridge", errs[0])


if __name__ == "__main__":
    unittest.main()
