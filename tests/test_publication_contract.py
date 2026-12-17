"""Contract §8 (Publication) guard — the PublishPort's laws, enforced.

Run: python3 -m unittest discover -s tests

Drives tools/publish.py with a synthetic profile / seo_package / manifest and
checks the §8 laws this tool owns: private-first (L1), schedule sanity (L2),
platform flags from the profile (L3), a partial upload fails the run (L4),
multi-destination dispatch, chapters derived from scene starts, and the
publication artifact shape.

L5 (an archived run never touches the publishing port) is an ORCHESTRATOR
guarantee — publish.py is never invoked for an archived run — so it is out of
scope here by design; the orchestrator graph guard owns it.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PUBLISH = ROOT / "tools" / "publish.py"

# A synthetic, publication-only profile: two youtube destinations (the only
# registered medium) so multi-destination is exercised, and a schedule with a
# 24h buffer over fri/sun 19:00/21:00 America/Bogota.
PROFILE = {
    "publication": {
        "default_destination": "youtube-main",
        "destinations": [
            {"id": "youtube-main", "medium": "youtube", "category": "education",
             "video_language": "es", "made_for_kids": False,
             "paid_promotion": False, "uses_ai": True,
             "default_visibility": "private"},
            {"id": "youtube-alt", "medium": "youtube", "category": "education",
             "video_language": "es", "made_for_kids": False,
             "paid_promotion": False, "uses_ai": True,
             "default_visibility": "private"},
        ],
        "schedule": {"slots": ["19:00", "21:00"],
                     "timezone": "America/Bogota", "review_buffer_hours": 24,
                     "days": ["fri", "sun"]},
    }
}
SEO = {"agent": "seo", "stage": "seo_package", "title": "Título de prueba",
       "description": "Descripción del episodio.", "tags": ["a", "b"],
       "hashtags": ["#t"], "thumbnail_text": "TRES PALABRAS"}
MANIFEST = {"run": "t", "video": "/fake/v.mp4",
            "scenes": [{"scene": "hook", "start": "00:00:00.000"},
                       {"scene": "context", "start": "00:01:00.000"}],
            "duration_ms": 120000, "thumbnail": "/fake/t.png"}
NOW = "2026-12-17T12:00:00-05:00"  # a Thursday; +24h lands on Friday


def run_publish(tmp, *, destinations="default", mode="stage", seo=SEO,
                manifest=MANIFEST, profile=PROFILE, privacy=None, now=NOW):
    d = Path(tmp)
    (d / "profile.yaml").write_text(yaml.safe_dump(profile), encoding="utf-8")
    (d / "seo.json").write_text(json.dumps(seo), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    out = d / "publication.json"
    cmd = [sys.executable, str(PUBLISH),
           "--manifest", str(d / "manifest.json"),
           "--seo-package", str(d / "seo.json"),
           "--profile", str(d / "profile.yaml"),
           "--destinations", destinations, "--mode", mode,
           "--out", str(out), "--now", now]
    if privacy:
        cmd += ["--privacy", privacy]
    r = subprocess.run(cmd, capture_output=True, text=True)
    artifact = json.loads(out.read_text()) if out.is_file() else None
    return r, artifact


class TestPublicationContract(unittest.TestCase):

    def test_stage_succeeds_clean_and_is_private_first(self):
        """§8 L1 + the clean path: staged, private, no blockers, no fake id."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(a["blocked_by"], [])
            for p in a["platforms"]:
                self.assertEqual(p["privacy"], "private")
                self.assertEqual(p["status"], "staged")
                self.assertIsNone(p["video_id"])
                self.assertEqual(p["blocked_by"], [])

    def test_privacy_outside_the_medium_enum_blocks(self):
        """§8 L1: privacy must be one the platform allows; garbage fails."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp, privacy="viral")
            self.assertEqual(r.returncode, 1)
            self.assertTrue(any("privacy" in b
                                for b in a["platforms"][0]["blocked_by"]))

    def test_schedule_is_never_before_the_buffer(self):
        """§8 L2: the proposal is never before now + review_buffer_hours."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp)
            sched = a["platforms"][0]["scheduled_for"]
            self.assertIsNotNone(sched)
            earliest = datetime.fromisoformat(NOW) + timedelta(hours=24)
            self.assertGreaterEqual(datetime.fromisoformat(sched), earliest)

    def test_platform_flags_come_from_the_profile(self):
        """§8 L3: flags are the profile's, never invented in code."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp)
            p = a["platforms"][0]
            self.assertEqual(p["category"], "education")
            self.assertEqual(p["video_language"], "es")
            self.assertTrue(p["uses_ai"])
            self.assertFalse(p["made_for_kids"])
            self.assertFalse(p["paid_promotion"])

    def test_upload_without_credentials_fails_the_run(self):
        """§8 L4: a real push without the wired seam is a failure, not a fake."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp, mode="upload")
            self.assertEqual(r.returncode, 1)
            self.assertEqual(a["platforms"][0]["status"], "failed")
            self.assertTrue(a["platforms"][0]["blocked_by"])
            self.assertTrue(a["blocked_by"])

    def test_missing_metadata_blocks_the_run(self):
        """§8 L4 / upload craft guard: an incomplete package fails closed."""
        with tempfile.TemporaryDirectory() as tmp:
            seo = dict(SEO)
            seo.pop("thumbnail_text")
            r, a = run_publish(tmp, seo=seo)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(any("thumbnail_text" in b
                                for b in a["platforms"][0]["blocked_by"]))

    def test_multi_destination_yields_one_result_each(self):
        """A run may target several platforms; each gets its own result."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp, destinations="all")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(len(a["platforms"]), 2)
            self.assertEqual({p["destination"] for p in a["platforms"]},
                             {"youtube-main", "youtube-alt"})

    def test_chapters_are_derived_from_scene_starts(self):
        """Chapters come from the render manifest's scene starts, not SEO."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp)
            self.assertEqual(a["platforms"][0]["chapters"], 2)

    def test_artifact_shape(self):
        """The publication artifact carries the §8 fields, per platform."""
        with tempfile.TemporaryDirectory() as tmp:
            r, a = run_publish(tmp)
            self.assertEqual(a["agent"], "upload")
            self.assertEqual(a["stage"], "publish")
            for key in ("platforms", "blocked_by"):
                self.assertIn(key, a)
            for p in a["platforms"]:
                for key in ("destination", "medium", "privacy", "status",
                            "metadata", "blocked_by"):
                    self.assertIn(key, p)
                for key in ("title", "description", "tags", "thumbnail_text"):
                    self.assertIn(key, p["metadata"])


if __name__ == "__main__":
    unittest.main()