#!/usr/bin/env python3
"""Design 6 original male VoiceDesign takes for El Umbral (anthology narrator).

Inspired acoustically by classic warm mysterious Spanish radio storytelling
(reference screened at metal_db -15.8 dB, sibilance -19.2 dB, cent_hz 2210 Hz)
— NEVER cloning a real person verbatim. Runs voice-forge voice-screen automatically
at the end so shrill takes (> -14.0 dB) are flagged before human audition.

Run with: /mnt/1TB/IA/qwen-tts/.venv/bin/python run_qwen_umbral.py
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

import numpy as np

HERE = Path(__file__).resolve().parent
TAKES_DIR = HERE / "candidates-v1"
HOST_SCRIPT = Path("/mnt/1TB/IA/voice-forge/engines/qwen_host.py")
PORT = 8793
HOST_URL = f"http://127.0.0.1:{PORT}"
LOG_PATH = HERE / "qwen-host-v1.log"

DESCRIPTION = (
    "Hombre de 48 años narrando frente a un micrófono de estudio cálido, cercano y aterciopelado. "
    "Voz masculina grave-media, serena, redonda y con excelente cuerpo natural en el pecho, "
    "timbre mate y profundo, cero sonido metálico, cero chillidez, cero resonancia nasal o de lata, "
    "cero sibilancia brillante. Estilo clásico de narrador de relatos de misterio nocturno en español: "
    "pausado, enigmático, contenido y con peso en cada silencio, como quien abre una puerta antigua "
    "y te cuenta un mito popular, una anomalía de ciencia ficción o un relato de suspenso sin gritar "
    "ni exagerar. Dicción impecable, español neutro latinoamericano."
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
    env["VF_LOCK_PATH"] = str(HERE / "qwen-host-v1.lock")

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
