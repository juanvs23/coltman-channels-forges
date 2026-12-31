#!/usr/bin/env python3
"""Mix Episode #2 (`triangulo-de-las-bermudas`) v3 audio master from TTS fragments.

Reuses DSP helpers from `build_short_audio.py` (zero voice EQ, flat gain RMS match
with -1 dBFS peak guard, contextual bright<->sober dual bed over Flight 19 & USS Cyclops,
exact RMS-valley `words.json` for karaoke, `lipsync.json` 30 fps, and SFX mix).
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_short_audio import (  # noqa: E402
    MUSIC_MIX,
    SFX_MIX,
    _align_line_words,
    _build_contextual_bed,
    _compute_lipsync,
    _read_wav_mono_f32,
    _resample_linear,
    _trim_outer_silence,
    _write_wav_i16,
)

REPO_ROOT = HERE.parents[2]
EP_DIR = REPO_ROOT / "channels" / "dato-a-dato" / "triangulo-de-las-bermudas"


def _active_rms(x: np.ndarray) -> float:
    w = max(1, len(x) // 200)
    vals = []
    for i in range(0, len(x) - w + 1, w):
        seg = x[i : i + w]
        r = float(np.sqrt(np.mean(seg * seg)))
        if r > 0.015:
            vals.append(r)
    return float(np.median(vals)) if vals else max(1e-5, float(np.sqrt(np.mean(x * x))))


def _soft_limit(x: np.ndarray, ceil: float = 0.89125) -> np.ndarray:
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    if pk <= ceil:
        return x
    return np.tanh(x / ceil) * ceil


def main() -> None:
    audio_dir = EP_DIR / "audio"
    frag_dir = audio_dir / "fragments"
    seg = yaml.safe_load((EP_DIR / "segmented.yaml").read_text(encoding="utf-8"))
    man = json.loads((frag_dir / "manifest.json").read_text(encoding="utf-8"))
    lines = seg["lines"]
    frags = man["fragments"]
    assert len(lines) == len(frags), f"mismatch: {len(lines)} lines vs {len(frags)} fragments"

    sr_out = 48000
    loaded: list[tuple[np.ndarray, str, dict, dict]] = []
    for ln, fr in zip(lines, frags):
        raw, sr_in = _read_wav_mono_f32(frag_dir / fr["file"])
        clean, _, _ = _trim_outer_silence(raw, sr_in)
        c48 = _resample_linear(clean, sr_in, sr_out)
        loaded.append((c48, str(fr["voice"]), ln, fr))

    # Flat RMS level matching between DATO and MITO (zero EQ!)
    dato_rms = float(np.median([_active_rms(a) for a, v, _, _ in loaded if v == "res-f-joven-gruesa-152"]))
    mito_rms = float(np.median([_active_rms(a) for a, v, _, _ in loaded if v == "dato-mito-v3"]))
    mito_gain = min(2.0, max(0.5, dato_rms / max(1e-5, mito_rms)))
    print(f"FLAT GAIN: dato_rms={20*math.log10(dato_rms):.2f}dB mito_rms={20*math.log10(mito_rms):.2f}dB mito_gain={20*math.log10(mito_gain):+.2f}dB")

    parts: list[np.ndarray] = []
    items: list[dict] = []
    words_by_line: list[list[dict]] = []
    t_cur = 0.0
    for i, (c48, voice, ln, fr) in enumerate(loaded):
        if voice == "dato-mito-v3":
            c48 = _soft_limit(c48 * mito_gain, 0.89125)
        dur = len(c48) / sr_out
        st = t_cur
        en = st + dur
        pause_ms = int(ln.get("pause_after_ms", 420))
        items.append({
            "index": i,
            "file": fr["file"],
            "voice": voice,
            "scene": str(ln["scene"]),
            "text": str(ln["text"]),
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(dur, 3),
            "pause_after_ms": pause_ms,
        })
        words_by_line.append(_align_line_words(str(ln["text"]), c48, sr_out, st))
        parts.append(c48)
        parts.append(np.zeros(int(round(sr_out * pause_ms / 1000.0)), dtype=np.float32))
        t_cur = en + pause_ms / 1000.0

    voices = np.concatenate(parts)
    total_s = len(voices) / sr_out
    voices_wav = audio_dir / "voices-master.wav"
    _write_wav_i16(voices_wav, voices, sr_out, stereo=False)
    (audio_dir / "timings.json").write_text(
        json.dumps({"title": "triangulo-de-las-bermudas", "count": len(items), "total_s": round(total_s, 3), "items": items}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (audio_dir / "lipsync.json").write_text(json.dumps(_compute_lipsync(voices, sr_out, fps=30)), encoding="utf-8")
    (audio_dir / "words.json").write_text(json.dumps({"lines": words_by_line}, ensure_ascii=False), encoding="utf-8")

    # Contextual sober minor bed over s4 (Flight 19) & s5 (USS Cyclops)
    s4_items = [it for it in items if it["scene"] == "s4"]
    s5_items = [it for it in items if it["scene"] == "s5"]
    sober_spans = [(s4_items[0]["start_s"], s5_items[-1]["end_s"] + 0.6)] if s4_items and s5_items else []

    by_n = {i + 1: it for i, it in enumerate(items)}
    bed_wav = audio_dir / "music-contextual-bed.wav"
    dry_drop = (max(0.0, round(by_n[21]["start_s"] - 0.35, 3)), round(by_n[21]["start_s"] - 0.02, 3))
    _build_contextual_bed(total_s, sober_spans, dry_drop, bed_wav, sr=sr_out)

    mix_wav = audio_dir / "voice-music-mix.wav"
    subprocess.run([
        sys.executable, str(MUSIC_MIX),
        "--music", str(bed_wav), "--narration", str(voices_wav), "--out", str(mix_wav),
        "--duck-db", "14", "--target-lufs", "-18.0", "--ceiling-db", "-1.0",
        "--fade-in", "0.35", "--fade-out", "1.1",
    ], check=True)

    # Foley & SFX synced to key beats
    cues = [
        {"name": "pop", "at_s": by_n[1]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "pop", "at_s": by_n[2]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": by_n[3]["start_s"], "volume": 0.18, "offset_s": -0.08},
        {"name": "impact-bass-1", "at_s": by_n[6]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "click", "at_s": by_n[9]["start_s"] + 0.2, "volume": 0.18, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": by_n[11]["start_s"], "volume": 0.17, "offset_s": -0.08},
        {"name": "pop", "at_s": by_n[12]["start_s"], "volume": 0.18, "offset_s": 0.0},
        {"name": "pop", "at_s": by_n[14]["start_s"], "volume": 0.18, "offset_s": 0.0},
        {"name": "chime", "at_s": by_n[17]["start_s"], "volume": 0.18, "offset_s": 0.0},
        {"name": "impact-bass-1", "at_s": by_n[21]["start_s"], "volume": 0.22, "offset_s": 0.0},
        {"name": "ping", "at_s": by_n[24]["start_s"], "volume": 0.18, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": by_n[27]["start_s"], "volume": 0.14, "offset_s": -0.1},
        {"name": "whoosh-short", "at_s": by_n[35]["start_s"], "volume": 0.14, "offset_s": -0.1},
        {"name": "quake-rumble", "at_s": by_n[44]["start_s"], "volume": 0.26, "offset_s": 0.0},
        {"name": "ping", "at_s": by_n[44]["start_s"] + 0.4, "volume": 0.20, "offset_s": 0.0},
        {"name": "quake-rumble", "at_s": by_n[47]["start_s"], "volume": 0.24, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": by_n[51]["start_s"], "volume": 0.18, "offset_s": -0.08},
        {"name": "sparkle", "at_s": by_n[54]["start_s"], "volume": 0.16, "offset_s": 0.0},
        {"name": "riser", "at_s": max(0.0, round(by_n[58]["start_s"] - 10.03, 3)), "volume": 0.10, "offset_s": 0.0},
        {"name": "click", "at_s": by_n[59]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "click", "at_s": by_n[60]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "click", "at_s": by_n[61]["start_s"], "volume": 0.20, "offset_s": 0.0},
        {"name": "chime", "at_s": by_n[62]["start_s"], "volume": 0.22, "offset_s": 0.0},
    ]
    foley = {
        "wave1": {"at_s": by_n[44]["start_s"]},
        "wave2": {"at_s": by_n[47]["start_s"]},
        "wwf_hit": {"at_s": by_n[21]["start_s"]},
    }
    (audio_dir / "foley-sync.json").write_text(json.dumps(foley, indent=2) + "\n", encoding="utf-8")
    (audio_dir / "sfx-cues.yaml").write_text(yaml.safe_dump({"cues": cues}, sort_keys=False), encoding="utf-8")

    master_wav = audio_dir / "episode-master.wav"
    subprocess.run([
        sys.executable, str(SFX_MIX),
        "--base", str(mix_wav), "--cues", str(audio_dir / "sfx-cues.yaml"), "--out", str(master_wav),
        "--ceiling-db", "-1.0", "--sample-rate", str(sr_out),
    ], check=True)
    print(f"EP2 AUDIO OK: {master_wav} | {total_s:.2f}s ({total_s/60:.2f} min) | {len(cues)} SFX | sober_spans={sober_spans}")


if __name__ == "__main__":
    main()
