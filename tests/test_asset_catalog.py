"""Unit tests for tools/asset_catalog.py (sha256 dedup lookup/register)."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import asset_catalog  # noqa: E402


class AssetCatalogCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.index = self.tmp / "index.json"
        self.a = self.tmp / "track-a.wav"
        self.b_dup = self.tmp / "track-a-copy.wav"
        self.a.write_bytes(b"RIFF-fake-audio-payload")
        shutil.copy2(self.a, self.b_dup)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_register_dedupes_by_sha256_and_merges_tags(self) -> None:
        e1, created1 = asset_catalog.register(
            "music", self.a, tags=["tech", "minor"], channel="tecnologia-sin-humo", index_path=self.index
        )
        e2, created2 = asset_catalog.register(
            "music", self.b_dup, tags=["calm"], channel="dato-a-dato", index_path=self.index
        )
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(e1["sha256"], e2["sha256"])
        self.assertEqual(e2["tags"], ["calm", "minor", "tech"])
        self.assertEqual(e2["used_in"], ["tecnologia-sin-humo", "dato-a-dato"])

    def test_lookup_filters_by_kind_and_tokens(self) -> None:
        asset_catalog.register("music", self.a, tags=["ambient", "dark"], channel="el-umbral", index_path=self.index)
        hits = asset_catalog.lookup("music", "dark el-umbral", index_path=self.index)
        self.assertEqual(len(hits), 1)
        self.assertEqual(asset_catalog.lookup("sfx", "dark", index_path=self.index), [])
        self.assertEqual(asset_catalog.lookup("music", "nonexistent", index_path=self.index), [])


if __name__ == "__main__":
    unittest.main()
