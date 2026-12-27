#!/usr/bin/env python3
"""Design 6 brand-new male VoiceDesign takes for Tecnologia Sin Humo.

Target persona (compiled from operator decisions, 2026-12-27):
- ByteByteGo clarity + subtle Fireship dry sarcasm (never exaggerated or clownish)
- Warm studio-mic proximity, medium-low body, zero metallic/nasal resonance
- Neutral Latin American Spanish, ~155 wpm natural conversational energy

Run with: /mnt/1TB/IA/voice-forge/.venv/bin/python run_qwen_tsh.py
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
PORT = 8792
HOST_URL = f"http://127.0.0.1:{PORT}"
LOG_PATH = HERE / "qwen-host-v1.log"

DESCRIPTION = (
    "Hombre de 35 años hablando frente a un micrófono de estudio cálido y cercano. "
    "Voz masculina clara, media-grave, con buen cuerpo natural en el pecho, timbre "
    "limpio y mate, cero sonido metálico, cero resonancia nasal o de lata, cero sibilancia "
    "brillante. Estilo de ingeniero senior pragmático explicando tecnología sin humo: "
    "seguro, ágil, conversacional y con un toque de humor seco e ironía fina sin exagerar "
    "ni perder seriedad. Dicción nítida, español neutro latinoamericano."
)
PREVIEW_TEXT = (
    "Vamos a ver cómo funciona este sistema por dentro, sin humo y con la documentación "
    "abierta. En líneas generales, la herramienta es excelente y resuelve el problema real "
    "en minutos. Pero ojo con este detalle: parece que esto se les cayó de la mesa porque "
    "simplemente no lo colocaron, y esta otra pieza, en cuanto la fuerzas un poco, se rompe "
    "como una galleta."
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


def measure(path: Path) -> dict:
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        y = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    spec = np.abs(np.fft.rfft(y * np.hanning(len(y))))
    freqs = np.fft.rfftfreq(len(y), 1.0 / sr)
    cent = float(np.sum(freqs * spec) / (np.sum(spec) + 1e-12))
    warm = float(np.sum(spec[(freqs >= 200) & (freqs <= 1000)] ** 2) + 1e-12)
    mid_hi = float(np.sum(spec[(freqs >= 2500) & (freqs <= 6000)] ** 2) + 1e-12)
    metal_db = float(10.0 * np.log10(mid_hi / warm))
    rms_db = float(20.0 * np.log10(float(np.sqrt(np.mean(y ** 2) + 1e-12))))
    return {"sr": sr, "dur_s": round(len(y) / sr, 2), "rms_db": round(rms_db, 1), "cent_hz": round(cent, 0), "metal_db": round(metal_db, 1)}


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
            wav_bytes = base64.b64decode(cand["audio_b64"])
            wav_path.write_bytes(wav_bytes)
            (TAKES_DIR / f"take-{i}.recipe.json").write_text(
                json.dumps(cand["recipe"], indent=2, ensure_ascii=False), encoding="utf-8"
            )
            stats = measure(wav_path)
            rec = {"take": i, "wav": str(wav_path.relative_to(HERE)), "sec": round(time.time() - t0, 1), **stats}
            results.append(rec)
            print(json.dumps(rec, ensure_ascii=False), flush=True)
        (TAKES_DIR / "manifest.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        best = min(results, key=lambda r: r["metal_db"])
        print("BEST_LOWEST_METAL:", json.dumps(best, ensure_ascii=False), flush=True)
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
