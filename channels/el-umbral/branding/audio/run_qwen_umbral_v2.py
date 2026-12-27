#!/usr/bin/env python3
"""Design 6 deeper, darker male VoiceDesign takes (v2) for El Umbral.

Root-cause calibration from v1 vs reference (Nuestro Insolito Universo):
- Reference first 60s: F0_med=154.2 Hz, F0_p10=109.4 Hz, cent_hz=1861 Hz, metal_db=-15.8 dB
- Rejected v1 take-0:  F0_med=150.9 Hz, F0_p10=119.2 Hz, cent_hz=2129 Hz (+268 Hz brighter!)

Pushes age/body/darkness strongly while avoiding artificial harshness.
Run with: /mnt/1TB/IA/qwen-tts/.venv/bin/python run_qwen_umbral_v2.py
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAKES_DIR = HERE / "candidates-v2"
HOST_SCRIPT = Path("/mnt/1TB/IA/voice-forge/engines/qwen_host.py")
PORT = 8794
HOST_URL = f"http://127.0.0.1:{PORT}"
LOG_PATH = HERE / "qwen-host-v2.log"

DESCRIPTION = (
    "Hombre maduro de 60 años hablando muy cerca de un micrófono dinámico de radio clásica. "
    "Voz masculina grave, profunda y muy oscura, barítono bajo con fuerte resonancia en el pecho "
    "y textura aterciopelada opaca. Timbre oscuro y cálido sin ningún brillo en agudos, "
    "cero sibilancia, cero sonido metálico, cero nasalidad. Narrador clásico de relatos de "
    "misterio nocturno: ritmo pausado, solemne, enigmático y contenido, con autoridad serena "
    "y pausas profundas. Español neutro latinoamericano."
)
PREVIEW_TEXT = (
    "Esta noche la puerta no lleva a la historia de siempre. Cuando el llano se queda en silencio "
    "y el viento deja de mover los árboles, dicen que un silbido largo cruza la oscuridad. "
    "Parece lejano... pero quienes saben escucharlo entienden la regla demasiado tarde: "
    "si suena cerca, no hay peligro. Si suena lejos... ya está detrás de ti."
)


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
    TAKES_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["HF_HOME"] = str(Path.home() / ".cache" / "huggingface")
    env.pop("HF_HUB_OFFLINE", None)
    env["VF_LOCK_PATH"] = str(HERE / "qwen-host-v2.lock")

    log_f = open(LOG_PATH, "w", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, str(HOST_SCRIPT), "--port", str(PORT)],
        stdout=log_f, stderr=subprocess.STDOUT, env=env,
    )
    results = []
    try:
        wait_health(60)
        t_warm = time.time()
        print("WARM:", post_json("/warm", {"modes": ["design"]}, timeout=180), f"({time.time()-t_warm:.1f}s)", flush=True)
        for i in range(6):
            wav_path = TAKES_DIR / f"take-{i}.wav"
            t0 = time.time()
            resp = post_json(
                "/design",
                {"description": DESCRIPTION, "language": "Spanish", "candidates": 1, "preview_text": PREVIEW_TEXT},
                timeout=300,
            )
            cand = resp["candidates"][0]
            wav_path.write_bytes(base64.b64decode(cand["audio_b64"]))
            (TAKES_DIR / f"take-{i}.recipe.json").write_text(
                json.dumps(cand["recipe"], indent=2, ensure_ascii=False), encoding="utf-8"
            )
            with wave.open(str(wav_path), "rb") as w:
                dur = round(w.getnframes() / w.getframerate(), 2)
            rec = {"take": i, "wav": str(wav_path.relative_to(HERE)), "dur_s": dur, "sec": round(time.time() - t0, 1)}
            results.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
        (TAKES_DIR / "manifest.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        return 0
    finally:
        try:
            post_json("/shutdown", {}, timeout=5)
        except Exception:
            pass
        try:
            proc.terminate()
            proc.wait(timeout=15)
        except Exception:
            proc.kill()
        log_f.close()


if __name__ == "__main__":
    raise SystemExit(main())
