"""Tests for tools/sfx_mix.py (global reusable SFX mixer)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "sfx_mix.py"


def _make_tone(path: Path, freq: int, duration_s: float, sample_rate: int = 48000) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={duration_s}:sample_rate={sample_rate}",
            "-ac", "2", str(path),
        ],
        check=True,
    )


def _probe(path: Path) -> tuple[float, int, int]:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=sample_rate,channels",
            "-of", "json", str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    dur = float(data["format"]["duration"])
    st = data["streams"][0]
    return dur, int(st["sample_rate"]), int(st["channels"])


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)


class TheSfxMixCase(unittest.TestCase):
    def test_mixes_cues_preserving_base_duration_and_rate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            base = d / "base.wav"
            sfx_wav = d / "beep.wav"
            manifest = d / "manifest.json"
            cues = d / "cues.json"
            out = d / "mixed.wav"
            _make_tone(base, 220, 3.0, 48000)
            _make_tone(sfx_wav, 880, 0.3, 48000)
            manifest.write_text(json.dumps({"beep": {"file": "beep.wav", "duration": 0.3, "description": "test"}}))
            cues.write_text(json.dumps({"cues": [
                {"name": "beep", "at_s": 0.5, "volume": 0.2},
                {"name": "beep", "at_s": 0.1, "offset_s": -0.5, "volume": 0.2},
            ]}))

            res = _run("--base", str(base), "--cues", str(cues), "--catalog", str(manifest), "--out", str(out))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("clamped to 0.0s", res.stderr)
            dur, sr, ch = _probe(out)
            self.assertAlmostEqual(dur, 3.0, delta=0.05)
            self.assertEqual(sr, 48000)
            self.assertEqual(ch, 2)

    def test_refuses_unknown_cue_bad_volume_overwrite_and_positive_ceiling(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            base = d / "base.wav"
            sfx_wav = d / "beep.wav"
            manifest = d / "manifest.json"
            out = d / "out.wav"
            _make_tone(base, 220, 1.0)
            _make_tone(sfx_wav, 880, 0.2)
            manifest.write_text(json.dumps({"beep": {"file": "beep.wav", "duration": 0.2, "description": "test"}}))

            bad_name = d / "bad_name.json"
            bad_name.write_text(json.dumps({"cues": [{"name": "nope", "at_s": 0.1}]}))
            r1 = _run("--base", str(base), "--cues", str(bad_name), "--catalog", str(manifest), "--out", str(out))
            self.assertNotEqual(r1.returncode, 0)
            self.assertFalse(out.exists())

            bad_vol = d / "bad_vol.json"
            bad_vol.write_text(json.dumps({"cues": [{"name": "beep", "at_s": 0.1, "volume": 0.9}]}))
            r2 = _run("--base", str(base), "--cues", str(bad_vol), "--catalog", str(manifest), "--out", str(out))
            self.assertNotEqual(r2.returncode, 0)
            self.assertFalse(out.exists())

            ok_cues = d / "ok.json"
            ok_cues.write_text(json.dumps({"cues": [{"name": "beep", "at_s": 0.1}]}))
            r3 = _run("--base", str(base), "--cues", str(ok_cues), "--catalog", str(manifest), "--out", str(base))
            self.assertNotEqual(r3.returncode, 0)

            r4 = _run("--base", str(base), "--cues", str(ok_cues), "--catalog", str(manifest), "--out", str(out), "--ceiling-db", "1.0")
            self.assertNotEqual(r4.returncode, 0)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
