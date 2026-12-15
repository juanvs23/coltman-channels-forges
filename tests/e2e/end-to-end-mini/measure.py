#!/usr/bin/env python3
"""P4.1 end-to-end mini measurements (feature full-stack-audio-pipeline).

Adapted from tests/e2e/index-tts-prototype/measure.py (same norm_words /
coverage / tail law, copied here -- never imported across test dirs), extended
for the wired chain:

- per-line wpm: words (from the manifest text) / manifest fragment duration
  (voice-forge render --fragments manifest.json; durations are post-trim)
- ASR coverage/tail per fragment: faster-whisper `small`, CPU int8,
  language="es", beam 5, VAD on (voice-forge `verify-lines` needs whisper.cpp,
  absent on this box -- same fallback as the P1 smoke)
- final mix: duration, sample rate, integrated LUFS + true peak (one ffmpeg
  loudnorm measure pass)
- ducking depth estimate on the first line by least-squares residual, because
  the mix during speech is voice + ducked music in the same band. The voice's
  effective gain inside the mix is MEASURED (regression of each mix channel
  on the narration over the L1 window), not assumed: the first attempt assumed
  the music_mix pass-2 gain and got a negative energy difference, which is
  recorded here rather than hidden -- the amix/limiter path scales the voice
  by ~0.79, not by the applied gain. Residual (mix - coef*narration) is the
  ducked-music estimate; rest level = music input at the same timeline
  position * the effective rest gain measured in the settled tail of the
  pause after L1 (music only, narration silent there, compressor released),
  which agrees with the applied pass-2 gain. Assumptions, stated: a constant
  voice coefficient over the window (the pass-2 limiter is near-transparent
  at L1's peaks); the music starts at mix t=0, so the L1 windows map 1:1 onto
  the music file (both sit inside its first 60 s, before any loop wrap). The
  estimate averages over the whole line, internal speech pauses included, so
  it reads below the nominal depth that holds only under active voice.

Run with the index-tts venv python (numpy + faster-whisper live there):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure.py
Writes evidence/measurements.json (gitignored) and prints the table.
"""

import argparse
import json
import math
import re
import subprocess
import sys
import unicodedata
import wave
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
DEFAULT_MUSIC = "/mnt/1TB/IA/ACE-Step-1.5/outputs/background-tests/suspenso-v1.wav"


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(expected, heard):
    exp, hrd = norm_words(expected), norm_words(heard)
    if not exp:
        return 0.0, 0.0, hrd
    inter = sum((Counter(exp) & Counter(hrd)).values())
    tail_exp = exp[-5:]
    tail = sum((Counter(tail_exp) & Counter(hrd)).values())
    return inter / len(exp), tail / len(tail_exp), hrd


def read_wav(path):
    """PCM16 wav -> (sample_rate, (frames, channels) float array, channels)."""
    with wave.open(str(path)) as w:
        sr, n, ch, width = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    if width != 2:
        raise SystemExit(f"{path}: expected PCM16, got sampwidth {width}")
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    return sr, x.reshape(-1, ch), ch


def rms(x):
    return float(np.sqrt(np.mean(x**2))) if len(x) else 0.0


def window(x, sr, t0, t1):
    """Rows (frames) between t0 and t1 seconds; channels stay together."""
    return x[int(t0 * sr):int(t1 * sr)]


def loudnorm_measure(path):
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path),
         "-af", "loudnorm=I=-18:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    err = proc.stderr
    stats = json.loads(err[err.rfind("{", 0, err.rfind("}")):err.rfind("}") + 1])
    return {k: float(stats[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh")}


def applied_gain_db(log_path):
    """music_mix prints 'applied <g> dB toward target' on stderr (kept in the log)."""
    m = re.search(r"applied (-?[\d.]+) dB toward target", Path(log_path).read_text(encoding="utf-8"))
    return float(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", default=str(EVIDENCE))
    ap.add_argument("--music", default=DEFAULT_MUSIC)
    ap.add_argument("--model", default="small")
    args = ap.parse_args()
    ev = Path(args.evidence)

    from faster_whisper import WhisperModel

    manifest = json.loads((ev / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = manifest["fragments"]

    # Timeline in the joined narration: fragment durations + per-line pauses.
    starts, cursor = [], 0.0
    for f in frags:
        starts.append(cursor)
        cursor += f["duration_s"] + f["pause_after_ms"] / 1000.0
    timeline = [
        {"start_s": round(s, 3), "end_s": round(s + f["duration_s"], 3),
         "pause_after_s": f["pause_after_ms"] / 1000.0}
        for s, f in zip(starts, frags)
    ]

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    rows = []
    for f, tl in zip(frags, timeline):
        wav_path = ev / "fragments" / f["file"]
        sr, x, _ch = read_wav(wav_path)
        words = len(norm_words(f["text"]))
        segs, _info = model.transcribe(str(wav_path), language="es", beam_size=5, vad_filter=True)
        heard = " ".join(s.text.strip() for s in segs)
        cov, tail, _ = coverage(f["text"], heard)
        wpm = words / f["duration_s"] * 60 if f["duration_s"] > 0 else 0.0
        rows.append({
            "index": f["index"], "file": f["file"], "words": words,
            "duration_s": f["duration_s"], "wpm_manifest": round(wpm, 1),
            "sample_rate": sr,
            "peak": int(round(float(np.max(np.abs(x))) * 32768)),
            "rms": round(rms(x), 5),
            "pause_after_ms": f["pause_after_ms"],
            "coverage": round(cov, 3), "tail_last5": round(tail, 3),
            "heard": heard, **tl,
        })
        print(f"L{f['index'] + 1}  {f['duration_s']:6.3f}s  {words} words  {wpm:6.1f} wpm  "
              f"cov={cov:.2f} tail={tail:.2f}  peak={rows[-1]['peak']}")

    # Final mix + narration + music input basics.
    mix_sr, mix_x, mix_ch = read_wav(ev / "episodio-mini-mezcla.wav")
    narr_sr, narr_x, _nch = read_wav(ev / "narration.wav")
    mus_sr, mus_x, _mch = read_wav(args.music)
    narr_dur = len(narr_x) / narr_sr
    mix_dur = len(mix_x) / mix_sr
    loud = loudnorm_measure(ev / "episodio-mini-mezcla.wav")

    # Ducking estimate on line 1 (see docstring for the method).
    gain_db = applied_gain_db(ev / "music-mix-log.txt")
    duck = {"method": "least-squares voice regression over L1 window, residual = ducked music; "
                      "rest gain measured in settled pause tail after L1"}
    l1, l1_tl = frags[0], timeline[0]
    if gain_db is not None and mix_sr == narr_sr == mus_sr:
        b0, b1 = l1_tl["start_s"] + 1.0, l1_tl["end_s"]            # during L1, past the 0.5 s fade-in
        a0, a1 = l1_tl["end_s"] + 0.60, l1_tl["end_s"] + l1_tl["pause_after_s"]  # settled tail of the 800 ms pause after L1 (release 600 ms)
        mix_b = window(mix_x, mix_sr, b0, b1)
        narr_b = window(narr_x, narr_sr, b0, b1).ravel()
        coefs = [float(mix_b[:, c] @ narr_b / (narr_b @ narr_b)) for c in range(mix_b.shape[1])]
        resid = np.stack([mix_b[:, c] - coefs[c] * narr_b for c in range(mix_b.shape[1])], axis=1)
        ducked_b = rms(resid)
        mix_a = rms(window(mix_x, mix_sr, a0, a1))
        narr_a = rms(window(narr_x, narr_sr, a0, a1))
        music_in_a = rms(window(mus_x, mus_sr, a0, a1))
        rest_gain = mix_a / music_in_a if music_in_a > 0 else 0.0
        music_rest_b = rms(window(mus_x, mus_sr, b0, b1)) * rest_gain
        def db(a, b):
            return round(20 * math.log10(a / b), 2) if a > 0 and b > 0 else None
        duck.update({
            "applied_gain_db": gain_db,
            "effective_voice_coef_in_mix": [round(c, 4) for c in coefs],
            "effective_rest_gain_pause_tail": round(rest_gain, 4),
            "region_during_l1_s": [round(b0, 3), round(b1, 3)],
            "region_pause_tail_s": [round(a0, 3), round(a1, 3)],
            "mix_rms_during_l1": round(rms(mix_b), 6),
            "narration_rms_during_l1": round(rms(narr_b), 6),
            "music_ducked_rms_during_l1_residual": round(ducked_b, 6),
            "music_rest_rms_during_l1_from_input": round(music_rest_b, 6),
            "duck_depth_db": db(music_rest_b, ducked_b),
            "mix_rms_pause_tail_music_only": round(mix_a, 6),
            "narration_rms_pause_tail": round(narr_a, 8),
            "music_input_rms_pause_tail": round(music_in_a, 6),
        })
    else:
        duck["applied_gain_db"] = gain_db

    mix_block = {
        "file": "episodio-mini-mezcla.wav", "duration_s": round(mix_dur, 3),
        "sample_rate": mix_sr, "channels": mix_ch,
        "integrated_lufs": loud["input_i"], "true_peak_dbtp": loud["input_tp"],
        "loudness_range_lu": loud["input_lra"],
        "narration_duration_s": round(narr_dur, 3),
        "duration_diff_mix_minus_narration_s": round(mix_dur - narr_dur, 3),
        "ducking": duck,
    }
    print(f"\nMIX {mix_dur:.3f}s  {mix_sr} Hz  {mix_ch} ch  "
          f"{loud['input_i']:.2f} LUFS  TP {loud['input_tp']:.2f} dBTP")
    if duck.get("duck_depth_db") is not None:
        print(f"DUCK (L1 regression-residual, window-averaged) {duck['duck_depth_db']} dB "
              f"at nominal 12; voice coef {[round(c, 3) for c in duck['effective_voice_coef_in_mix']]}, "
              f"rest gain {duck['effective_rest_gain_pause_tail']:.4f}")

    out = ev / "measurements.json"
    out.write_text(json.dumps({"lines": rows, "mix": mix_block}, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
