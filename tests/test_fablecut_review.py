"""Unit tests for the optional FableCut review-gate adapter."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import fablecut_review  # noqa: E402


class TestFableCutReview(unittest.TestCase):
    def test_skip_writes_skipped_feedback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            rc = fablecut_review.main(["skip", str(ep), "--reason", "in_a_hurry"])
            self.assertEqual(rc, 0)
            fb = json.loads((ep / "review" / "feedback.json").read_text(encoding="utf-8"))
            self.assertEqual(fb["status"], "skipped")
            self.assertEqual(fb["reason"], "in_a_hurry")
            self.assertEqual(fb["markers"], [])

    def test_prepare_skip_flag_bypasses_master_requirement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            rc = fablecut_review.main(["prepare", str(ep), "--skip"])
            self.assertEqual(rc, 0)
            fb = json.loads((ep / "review" / "feedback.json").read_text(encoding="utf-8"))
            self.assertEqual(fb["status"], "skipped")
            self.assertFalse((ep / "review" / "project.json").exists())

    def test_prepare_refuses_delivery_mp4(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            bad = Path(tmp) / "wireguard-v4-delivery.mp4"
            bad.write_bytes(b"fake")
            rc = fablecut_review.main(["prepare", str(ep), "--master", str(bad)])
            self.assertEqual(rc, 2)
            self.assertFalse((ep / "review" / "project.json").exists())

    def test_prepare_and_collect_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "wireguard-vpn"
            ep.mkdir()
            master = ep / "master.mp4"
            voice = ep / "voice.wav"
            master.write_bytes(b"mp4")
            voice.write_bytes(b"wav")

            rc = fablecut_review.main(
                ["prepare", str(ep), "--master", str(master), "--voice", str(voice)]
            )
            self.assertEqual(rc, 0)
            proj_path = ep / "review" / "project.json"
            proj = json.loads(proj_path.read_text(encoding="utf-8"))
            self.assertEqual(len(proj["media"]), 2)
            self.assertEqual(proj["media"][0]["src"], "/media/master.mp4")
            self.assertTrue((ep / "review" / "media" / "master.mp4").is_file())

            # Simulate operator dropping markers in FableCut UI
            proj["revision"] = 3
            proj["markers"] = [
                {"t": 12.5, "color": "red", "label": "repeated diagram"},
                {"t": 44.0, "color": "orange", "label": "weird sibilant"},
                {"t": 60.0, "color": "cyan", "label": "trim 400ms"},
                {"t": 90.0, "color": "gold", "label": "nice transition"},
            ]
            proj_path.write_text(json.dumps(proj), encoding="utf-8")

            rc = fablecut_review.main(["collect", str(ep)])
            self.assertEqual(rc, 0)
            fb = json.loads((ep / "review" / "feedback.json").read_text(encoding="utf-8"))
            self.assertEqual(fb["status"], "reviewed")
            self.assertEqual(fb["revision"], 3)
            kinds = [m["kind"] for m in fb["markers"]]
            self.assertEqual(kinds, ["bad_beat", "audio", "trim", "note"])

    def test_prepare_option_a_multitrack_scenes_captions_and_sfx(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep"
            ep.mkdir()
            s1 = ep / "scene-01.mp4"
            s2 = ep / "scene-02.mp4"
            sfx = ep / "pop.wav"
            caps = ep / "captions.json"
            s1.write_bytes(b"s1")
            s2.write_bytes(b"s2")
            sfx.write_bytes(b"wav")
            caps.write_text(
                json.dumps([{"start": 1.2, "duration": 2.5, "text": "Editable title"}]),
                encoding="utf-8",
            )

            rc = fablecut_review.main(
                [
                    "prepare", str(ep),
                    "--scene", str(s1),
                    "--scene", str(s2),
                    "--captions", str(caps),
                    "--sfx", f"{sfx}@1.5",
                    "--sfx", f"{sfx}@4.0",
                ]
            )
            self.assertEqual(rc, 0)
            proj = json.loads((ep / "review" / "project.json").read_text(encoding="utf-8"))
            # s1, s2, and pop.wav deduplicated once in media
            self.assertEqual(len(proj["media"]), 3)
            tracks = [c["track"] for c in proj["clips"]]
            self.assertEqual(tracks, ["V1", "V1", "A3", "A3", "V2"])
            a3_starts = [c["start"] for c in proj["clips"] if c["track"] == "A3"]
            self.assertEqual(a3_starts, [1.5, 4.0])
            cap_clip = next(c for c in proj["clips"] if c["track"] == "V2")
            self.assertEqual(cap_clip["kind"], "text")
            self.assertEqual(cap_clip["props"]["text"], "Editable title")
