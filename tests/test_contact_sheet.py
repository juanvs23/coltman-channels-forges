import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.contact_sheet import sample


class TestContactSheet(unittest.TestCase):
    def test_samples_midpoints(self):
        manifest = {"fragments": [
            {"index": 0, "text": "hola", "duration_s": 2.0, "pause_after_ms": 0},
            {"index": 1, "text": "mundo", "duration_s": 2.0, "pause_after_ms": 0},
        ]}
        out = sample(manifest)
        mids = [s for s in out["samples"] if s["kind"] == "fragment_mid"]
        self.assertEqual([m["t_s"] for m in mids], [1.0, 3.0])


if __name__ == "__main__":
    unittest.main()
