"""store contracts: one log call is one transaction.

Run: python3 -m unittest discover -s tests

Contracts under test (tools/store.py): an artifact is committed only when its
file exists and its SHA-256 matches any asserted digest; one log call commits
every record or none; and a duplicate stage for a run is refused so a resume
cannot render it twice. The database is a temp file — never the real .store.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import store  # noqa: E402


class TheStoreCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.old_database, self.old_store = store.DATABASE, store.STORE
        store.DATABASE = tmp / "studio.db"
        store.STORE = tmp
        self.addCleanup(setattr, store, "DATABASE", self.old_database)
        self.addCleanup(setattr, store, "STORE", self.old_store)
        self.artifact = tmp / "artifact.txt"
        self.artifact.write_text("first cut\n", encoding="utf-8")
        self.assertEqual(store.main(["init"]), 0)

    def log(self, *extra: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = store.main(["log", "run-1", "--stage", "script", *extra])
        return code, out.getvalue(), err.getvalue()

    def rows(self, sql: str, args: tuple = ()) -> list[dict]:
        connection = store.connect()
        try:
            return [dict(row) for row in connection.execute(sql, args).fetchall()]
        finally:
            connection.close()

    def test_one_log_commits_every_record(self) -> None:
        digest = hashlib.sha256(self.artifact.read_bytes()).hexdigest()
        code, out, err = self.log(
            "--channel", "pasado-oscuro", "--regime", "dramatic-history",
            "--kind", "script", "--path", str(self.artifact), "--sha256", digest,
            "--claim", '{"text": "a claim"}', "--gap", "a gap",
        )
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertEqual(payload["artifact_committed"], True)
        self.assertEqual(payload["artifact_sha256"], digest)
        self.assertEqual(len(self.rows("SELECT * FROM runs")), 1)
        self.assertEqual(len(self.rows("SELECT * FROM artifacts")), 1)
        self.assertEqual(len(self.rows("SELECT * FROM claims")), 1)
        self.assertEqual(len(self.rows("SELECT * FROM gaps")), 1)

    def test_a_sha_mismatch_is_refused_and_commits_nothing(self) -> None:
        code, _, err = self.log(
            "--channel", "pasado-oscuro", "--regime", "dramatic-history",
            "--kind", "script", "--path", str(self.artifact),
            "--sha256", "0" * 64, "--claim", '{"text": "a claim"}',
        )
        self.assertEqual(code, 2)
        self.assertIn("hashes to", err)
        self.assertEqual(self.rows("SELECT * FROM runs"), [])
        self.assertEqual(self.rows("SELECT * FROM artifacts"), [])
        self.assertEqual(self.rows("SELECT * FROM claims"), [])

    def test_a_duplicate_stage_on_resume_is_refused(self) -> None:
        base = ("--channel", "pasado-oscuro", "--regime", "dramatic-history",
                "--kind", "script", "--path", str(self.artifact))
        self.assertEqual(self.log(*base)[0], 0)
        code, _, err = self.log(*base)
        self.assertEqual(code, 2)
        self.assertIn("already committed", err)
        self.assertEqual(len(self.rows("SELECT * FROM artifacts")), 1)


if __name__ == "__main__":
    unittest.main()
