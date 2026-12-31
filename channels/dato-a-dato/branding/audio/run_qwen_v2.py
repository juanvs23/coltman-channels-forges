#!/usr/bin/env python3
"""Run Qwen3-TTS VoiceDesign v2 (thicker/warmer voices for Dato vs Dato)."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAKES_DIR = HERE / "candidates-v2"
HOST_SCRIPT = Path("/mnt/1TB/IA/voice-forge/engines/qwen_host.py")
PORT = 8791
HOST_URL = f"http://127.0.0.1:{PORT}"
LOG_PATH = HERE / "qwen-host-v2.log"


def get_json(path: str, timeout: int = 10) -> dict:
    with urllib.request.urlopen(f"{HOST_URL}{path}", timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_json(path: str, payload: dict, timeout: int = 300) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{HOST_URL}{path}", data=data, headers={"content-type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_health(timeout_s: int = 60) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            if get_json("/health", timeout=3).get("status") == "up":
                return
        except Exception:
            pass
        time.sleep(1.0)
    raise RuntimeError(f"qwen_host did not start; see {LOG_PATH}")


def main() -> int:
    spec = json.loads((HERE / "designs_v2.json").read_text(encoding="utf-8"))
    language = spec.get("language", "Spanish")
    env = os.environ.copy()
    env["HF_HOME"] = str(Path.home() / ".cache" / "huggingface")
    env.pop("HF_HUB_OFFLINE", None)
    env["VF_LOCK_PATH"] = str(HERE / "qwen-host-v2.lock")

    log_f = open(LOG_PATH, "w", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, str(HOST_SCRIPT), "--port", str(PORT)],
        stdout=log_f, stderr=subprocess.STDOUT, env=env,
    )
    manifest = []
    try:
        wait_health(60)
        t_warm = time.time()
        print("WARM:", post_json("/warm", {"modes": ["design"]}, timeout=180), f"({time.time()-t_warm:.1f}s)", flush=True)
        for brief in spec["briefs"]:
            slug = brief["slug"]
            n_takes = int(brief["takes"])
            gender_key = "female" if "narradora" in slug else "male"
            preview = spec["preview_text"][gender_key]
            outdir = TAKES_DIR / slug
            outdir.mkdir(parents=True, exist_ok=True)
            for i in range(n_takes):
                wav_path = outdir / f"take-{i}.wav"
                if wav_path.exists() and wav_path.stat().st_size > 100_000:
                    continue
                t0 = time.time()
                resp = post_json(
                    "/design",
                    {"description": brief["description"], "language": language, "candidates": 1, "preview_text": preview},
                    timeout=300,
                )
                cand = resp["candidates"][0]
                wav_bytes = base64.b64decode(cand["audio_b64"])
                wav_path.write_bytes(wav_bytes)
                (outdir / f"take-{i}.recipe.json").write_text(
                    json.dumps(cand["recipe"], indent=2, ensure_ascii=False), encoding="utf-8"
                )
                rec = {"slug": slug, "take": i, "wav": str(wav_path.relative_to(HERE)), "bytes": len(wav_bytes), "seconds": round(time.time() - t0, 1)}
                manifest.append(rec)
                print(json.dumps(rec, ensure_ascii=False), flush=True)
        (TAKES_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"DONE: {len(manifest)} takes", flush=True)
        return 0
    finally:
        try:
            post_json("/shutdown", {}, timeout=5)
        except Exception:
            pass
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.terminate()
        log_f.close()
        (HERE / "qwen-host-v2.lock").unlink(missing_ok=True)
        print("HOST STOPPED", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
