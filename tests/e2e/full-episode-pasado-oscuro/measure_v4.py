#!/usr/bin/env python3
"""V4 measurements for music-voice-fixes-v4 (T4), same methods as v3.

- **Cut metrics**: read from diagnose_v4.py's JSON outputs for the v3
  takes (`diagnosis-v3.json`, the T1 baseline) and the v4 takes
  (`diagnosis-v4.json`) — exact-200 inserted-silence runs, join-signature
  runs, and interior near-silence gap totals, before/after on the same
  11 lines. Recompute either side with diagnose_v4.py --fragments-dir.
- **Coverage/wpm per line** on the v4 fragments (faster-whisper `small`,
  es, CPU int8 — measure.py law), v3 coverage from its committed
  measurements-v3.json (gitignored evidence, read when present).
- **Mix loudness** (ffmpeg loudnorm) for the v4 final mix.
- **Seam continuity**: 10 ms RMS windows on the final mix; at each
  music-group seam, the whole-window energy-RMS level step between
  the windows 1.5-0.5 s before and 0.5-1.5 s after the seam (the
  seam sits on a line boundary, so this step is partly speech
  content — read it as "how much the overall level jumps across the
  seam", not as a bed-only measure), plus the max 10 ms
  window-to-window step inside the seam second. Computed identically
  on the v3 mix at its (old-timeline) seams for the comparison.

Run with the IndexTTS venv python:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_v4.py
Writes evidence/v4/measurements-v4.json.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
V3, V4 = EV / "v3", EV / "v4"
sys.path.insert(0, str(HERE))
from measure import coverage, loudnorm_measure, norm_words, read_wav  # noqa: E402


def seam_continuity(path: Path, seams_s: list[float]) -> list[dict]:
    sr, x, _ = read_wav(path)
    mono = x.mean(axis=1)
    win = int(sr * 0.010)
    n = len(mono) // win
    rms = np.sqrt(np.mean(mono[: n * win].reshape(n, win) ** 2, axis=1))

    def db(v):
        return round(20 * np.log10(v), 2) if v > 0 else None

    rows = []
    for t0 in seams_s:
        i0 = int(t0 * 100)  # 10 ms windows
        before = rms[max(0, i0 - 150): i0 - 50]
        after = rms[i0 + 50: i0 + 150]
        inside = rms[max(0, i0 - 50): i0 + 50]
        steps = np.abs(np.diff(inside)) if inside.size > 1 else np.array([0.0])

        def window_db(w):
            # Whole-window energy RMS (not a median of 10 ms RMS values,
            # which lands in inter-word gaps and is content-dominated).
            return db(float(np.sqrt(np.mean(w * w)))) if w.size else None

        rows.append({
            "seam_s": t0,
            "rms_before_dbfs": window_db(before),
            "rms_after_dbfs": window_db(after),
            "level_step_db": (round(window_db(after) - window_db(before), 2)
                              if before.size and after.size else None),
            "max_10ms_step_db": (round(float(np.max(20 * np.log10(np.maximum(steps, 1e-9) /
                             np.maximum(inside[:-1], 1e-9)))), 2) if inside.size > 1 else None),
        })
    return rows


def group_seams(fragments_dir: Path, segmented: Path) -> list[float]:
    import yaml

    manifest = json.loads((fragments_dir / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load(segmented.read_text(encoding="utf-8"))["lines"]
    seams, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        t += dur
        seams.append((t, line["music"]["type"]))
    return [round(seams[i][0], 3) for i in range(len(seams) - 1)
            if seams[i][1] != seams[i + 1][1]]


def main() -> int:
    from faster_whisper import WhisperModel

    diag3 = json.loads((V4 / "diagnosis-v3.json").read_text(encoding="utf-8"))
    diag4 = json.loads((V4 / "diagnosis-v4.json").read_text(encoding="utf-8"))

    manifest = json.loads((V4 / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    model = WhisperModel("small", device="cpu", compute_type="int8")
    rows = []
    for frag in manifest["fragments"]:
        path = V4 / "fragments" / frag["file"]
        segs, _ = model.transcribe(str(path), language="es", beam_size=5, vad_filter=True)
        heard = " ".join(s.text.strip() for s in segs)
        cov, tail = coverage(frag["text"], heard)
        words = len(norm_words(frag["text"]))
        wpm = round(words / frag["duration_s"] * 60, 1) if frag["duration_s"] else 0.0
        rows.append({"index": frag["index"], "words": words,
                     "duration_s": frag["duration_s"], "wpm": wpm,
                     "coverage": round(cov, 3), "tail_last5": round(tail, 3),
                     "heard": heard})
        print(f"v4 L{frag['index'] + 1} {frag['duration_s']:6.3f}s {words}w {wpm:6.1f}wpm "
              f"cov={cov:.2f} tail={tail:.2f}", flush=True)

    loud = loudnorm_measure(V4 / "episodio-mezcla.wav")
    mix = {"integrated_lufs": loud["input_i"], "true_peak_dbtp": loud["input_tp"],
           "loudness_range_lu": loud["input_lra"]}

    seams4 = group_seams(V4 / "fragments", HERE / "segmented-v3.yaml")
    seams3 = group_seams(V3 / "fragments", HERE / "segmented-v3.yaml")
    seam_rows4 = seam_continuity(V4 / "episodio-mezcla.wav", seams4)
    seam_rows3 = seam_continuity(V3 / "episodio-mezcla.wav", seams3)
    for r3, r4 in zip(seam_rows3, seam_rows4):
        print(f"seam v3 @{r3['seam_s']}s step {r3['level_step_db']}dB maxstep {r3['max_10ms_step_db']}dB | "
              f"v4 @{r4['seam_s']}s step {r4['level_step_db']}dB maxstep {r4['max_10ms_step_db']}dB")

    print(f"CUTS exact200 v3={diag3['totals']['exact200_runs']} -> v4={diag4['totals']['exact200_runs']} | "
          f"joinsig v3={diag3['totals']['join_signature_runs']} -> v4={diag4['totals']['join_signature_runs']} | "
          f"neargaps v3={diag3['totals']['near_silence_gaps_ge150ms']} ({diag3['totals']['near_silence_gap_total_ms']}ms) "
          f"-> v4={diag4['totals']['near_silence_gaps_ge150ms']} ({diag4['totals']['near_silence_gap_total_ms']}ms)")
    print(f"MIX v4 {mix['integrated_lufs']} LUFS TP {mix['true_peak_dbtp']} dBTP | "
          f"COV v4 mean {np.mean([r['coverage'] for r in rows]):.3f}")

    (V4 / "measurements-v4.json").write_text(json.dumps({
        "method": "coverage faster-whisper small es CPU int8 (measure.py law); "
                  "cut metrics from diagnose_v4.py diagnosis-v3.json (baseline) "
                  "and diagnosis-v4.json (fixed takes), same 11 lines; "
                  "mix loudnorm; seam continuity = whole-window energy RMS in "
                  "[seam-1.5,seam-0.5] vs [seam+0.5,seam+1.5] and max 10ms "
                  "window step inside the seam second, same method v3/v4",
        "cut_metrics_totals": {"v3_baseline": diag3["totals"], "v4_fixed": diag4["totals"]},
        "lines": rows,
        "mix_v4": mix,
        "seams": {"v3_hard_concat": seam_rows3, "v4_crossfaded": seam_rows4},
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {V4 / 'measurements-v4.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
