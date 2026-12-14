#!/usr/bin/env python3
"""Boxing-narration emotion demo (operator request 2026-12-14).

Same IndexTTS-2.5 setup as render.py; custom Spanish lines, emotion dial
varied per narrative beat. Outputs to evidence/boxing-*.wav; exact kwargs
appended to evidence/render-log.txt.
"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
MODELS = Path("/mnt/1TB/IA/voice-forge/models/IndexTTS-2.5")
REPO = Path("/mnt/1TB/IA/voice-forge/engines/index-tts/index-tts")
REF = EVIDENCE / "ref10.wav"
SEED = 1986

VEC = {
    "happy": [0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "angry": [0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "sad": [0.0, 0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0],
}

# (name, text, emo_name|None, alpha|None, duration_factor)
CELLS = [
    ("boxing-01-apertura-neutro",
     "Se apagan las luces del cuadrilátero y el estadio entero contiene la respiración.",
     None, None, 1.0),
    ("boxing-02-tension-happy0.3",
     "El primer derechazo cruza el aire y el público se pone de pie de un salto.",
     "happy", 0.3, 1.0),
    ("boxing-03-knockdown-happy1",
     "¡Lo derriba con un gancho imposible y el campeón cae sobre la lona ante un estadio enloquecido!",
     "happy", 1.0, 1.0),
    ("boxing-04-contraataque-angry0.6",
     "¡Se levanta tambaleándose, sangrando, y vuelve al ataque con la mirada encendida!",
     "angry", 0.6, 1.0),
    ("boxing-05-conteo-sad0.3",
     "El árbitro cuenta despacio mientras el silencio vuelve a caer sobre el ring.",
     "sad", 0.3, 1.0),
    ("boxing-03b-knockdown-neutro",
     "¡Lo derriba con un gancho imposible y el campeón cae sobre la lona ante un estadio enloquecido!",
     None, None, 1.0),
]


def main():
    os.environ.setdefault("USE_MODELSCOPE", "false")
    sys.path.insert(0, str(REPO))
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    import torch
    from indextts.infer_v2_5 import IndexTTS2

    tts = IndexTTS2(cfg_path=str(MODELS / "config.yaml"), model_dir=str(MODELS),
                    use_bf16=True, device="cuda:0")
    failures = 0
    for name, text, emo, alpha, df in CELLS:
        out = EVIDENCE / f"{name}.wav"
        kwargs = dict(spk_audio_prompt=str(REF), text=text, output_path=str(out),
                      lang="ES", duration_factor=df, verbose=False)
        if emo:
            kwargs["emo_vector"] = VEC[emo]
            kwargs["emo_alpha"] = alpha
        print(f"CELL {name} emo={emo} alpha={alpha} df={df}", flush=True)
        try:
            torch.manual_seed(SEED)
            torch.cuda.manual_seed_all(SEED)
            t1 = time.time()
            tts.infer(**kwargs)
            print(f"DONE {name} {time.time() - t1:.1f}s bytes={out.stat().st_size}", flush=True)
        except Exception as exc:
            failures += 1
            print(f"FAIL {name}: {type(exc).__name__}: {exc}", flush=True)
    print(f"BOXING_DONE cells={len(CELLS)} failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
