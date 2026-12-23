import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.montage_timings import build_timings


class TestMontageTimings(unittest.TestCase):
    def test_builds_cumulative_timings_from_manifest(self):
        manifest = {
            "title": "demo",
            "fragments": [
                {"index": 0, "file": "a.wav", "duration_s": 1.5, "pause_after_ms": 500, "text": "hola"},
                {"index": 1, "file": "b.wav", "duration_s": 2.0, "pause_after_ms": 0, "text": "mundo"},
            ],
        }
        result = build_timings(manifest)
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["items"][0]["start_s"], 0.0)
        self.assertEqual(result["items"][0]["end_s"], 1.5)
        self.assertEqual(result["items"][1]["start_s"], 2.0)
        self.assertEqual(result["items"][1]["end_s"], 4.0)
        self.assertEqual(result["total_s"], 4.0)

    def test_gap_fallback_used_when_pause_missing(self):
        manifest = {"fragments": [{"index": 0, "file": "a.wav", "duration_s": 1.0}, {"index": 1, "file": "b.wav", "duration_s": 1.0}]}
        result = build_timings(manifest, fallback_gap_ms=250)
        self.assertEqual(result["items"][0]["pause_after_ms"], 250)
        self.assertEqual(result["items"][1]["start_s"], 1.25)

    def test_rejects_empty_manifest(self):
        with self.assertRaises(ValueError):
            build_timings({"fragments": []})


if __name__ == "__main__":
    unittest.main()
