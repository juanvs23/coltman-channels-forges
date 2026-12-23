import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.fragments_to_srt import to_srt


class TestFragmentsToSrt(unittest.TestCase):
    def test_exports_srt_from_manifest_timings(self):
        manifest = {"fragments": [
            {"index": 0, "text": "hola", "duration_s": 1.5, "pause_after_ms": 500},
            {"index": 1, "text": "mundo", "duration_s": 2.0, "pause_after_ms": 0},
        ]}
        srt = to_srt(manifest)
        self.assertIn("1\n00:00:00,000 --> 00:00:01,500\nhola", srt)
        self.assertIn("2\n00:00:02,000 --> 00:00:04,000\nmundo", srt)


if __name__ == "__main__":
    unittest.main()
