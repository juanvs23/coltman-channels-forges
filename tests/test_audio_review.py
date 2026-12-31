"""Unit tests for tools/audio_review.py (HTTP 206 Range seeking + review persistence)."""

from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.audio_review import make_handler, parse_range_header


def _post_json(url: str, payload: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        assert resp.status == 200
        return json.loads(resp.read().decode("utf-8"))


class AudioReviewTests(unittest.TestCase):
    def test_parse_range_header(self) -> None:
        self.assertIsNone(parse_range_header(None, 100))
        self.assertEqual(parse_range_header("bytes=0-9", 100), (0, 9))
        self.assertEqual(parse_range_header("bytes=50-", 100), (50, 99))
        self.assertEqual(parse_range_header("bytes=-10", 100), (90, 99))
        self.assertEqual(parse_range_header("bytes=100-120", 100), "invalid")
        self.assertEqual(parse_range_header("bytes=20-10", 100), "invalid")

    def test_serves_206_and_persists_flags_and_finish_summary(self) -> None:
        with TemporaryDirectory() as tmp:
            ep = Path(tmp) / "ep-test"
            audio = ep / "audio"
            audio.mkdir(parents=True)
            data = bytes(range(256))
            (audio / "episode-master.wav").write_bytes(data)
            (audio / "timings.json").write_text(json.dumps({
                "total_s": 5.0,
                "items": [
                    {"index": 1, "voice": "v1", "text": "Prueba FEMA en ShakeAlert.", "start_s": 0.0, "end_s": 2.0},
                    {"index": 2, "voice": "v1", "text": "Segunda línea con ruido.", "start_s": 2.6, "end_s": 4.8},
                ],
            }), encoding="utf-8")

            server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(ep, ["Prueba"]))
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
                    self.assertEqual(resp.status, 200)
                    body = resp.read().decode("utf-8")
                    self.assertIn("HTTP 206 Range", body)
                    self.assertIn("Finalizar revisión", body)
                    self.assertIn("FEMA", body)

                req = urllib.request.Request(
                    f"http://127.0.0.1:{port}/audio/episode-master.wav",
                    headers={"Range": "bytes=10-25"},
                )
                with urllib.request.urlopen(req) as resp:
                    self.assertEqual(resp.status, 206)
                    self.assertEqual(resp.headers["Accept-Ranges"], "bytes")
                    self.assertEqual(resp.headers["Content-Range"], "bytes 10-25/256")
                    self.assertEqual(resp.read(), data[10:26])

                bad = urllib.request.Request(
                    f"http://127.0.0.1:{port}/audio/episode-master.wav",
                    headers={"Range": "bytes=500-600"},
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(bad)
                self.assertEqual(ctx.exception.code, 416)
                ctx.exception.close()

                saved = _post_json(f"http://127.0.0.1:{port}/api/flags", {
                    "flags": [
                        {"n": 1, "category": "corte_pop", "note": "click al final"},
                        {"n": 2, "category": "corte_pop", "note": "mismo click"},
                        {"n": 999, "category": "otro", "note": "invalid line ignored"},
                    ],
                })
                self.assertEqual(saved["status"], "in_progress")
                self.assertEqual(saved["summary"]["total_flags"], 2)
                self.assertEqual(saved["summary"]["repeated_patterns"], {"corte_pop": 2})

                finished = _post_json(f"http://127.0.0.1:{port}/api/finish", {
                    "flags": [
                        {"n": 1, "category": "corte_pop", "note": "click al final"},
                        {"n": 2, "category": "corte_pop", "note": "mismo click"},
                    ],
                })
                self.assertEqual(finished["status"], "completed")
                self.assertIsNotNone(finished["finished_at"])

                disk = json.loads((audio / "review-flags.json").read_text(encoding="utf-8"))
                self.assertEqual(disk["status"], "completed")
                self.assertEqual(len(disk["flags"]), 2)
                self.assertEqual(disk["flags"][0]["text"], "Prueba FEMA en ShakeAlert.")
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
