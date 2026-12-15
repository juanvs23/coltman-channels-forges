#!/usr/bin/env python3
"""V1-vs-v2 measurements for the emotion-visual-v2 proof (T4).

Same-method comparison, measured here not remembered:

- **F0 median per line** (librosa `pyin`, voiced frames) on the v1 and v2
  fragment wavs —the consecutive-line |delta F0| jump is the abrupt-emotion
  proxy the operator heard; v1 is recomputed from its own fragments with
  the identical settings, never copied from a table;
- **wpm per line** from each fragments manifest (words / duration);
- **ASR coverage for v2** (faster-whisper `small`, es, CPU int8 —the same
  fallback law as measure.py; v1 coverage is read from the committed
  measurements.json v1 run produced);
- **mix loudness** for the v2 final mix (ffmpeg loudnorm, as measure.py).

Run with the IndexTTS venv python (librosa + faster-whisper live there):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_v2.py
Writes evidence/v2/measurements-v2.json.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
V2 = EV / "v2"
sys.path.insert(0, str(HERE))
from measure import coverage, loudnorm_measure, norm_words, read_wav  # noqa: E402


def f0_median(path: Path) -> float:
    import librosa

    sr, x, _ = read_wav(path)
    mono = x.mean(axis=1).astype(np.float32)
    f0, voiced, _ = librosa.pyin(mono, fmin=50.0, fmax=400.0, sr=sr,
                                 frame_length=2048, hop_length=512)
    vals = f0[voiced] if f0 is not None else np.array([])
    vals = vals[~np.isnan(vals)]
    return round(float(np.median(vals)), 2) if len(vals) else None


def fragment_rows(fragments_dir: Path, label: str) -> list[dict]:
    manifest = json.loads((fragments_dir / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for frag in manifest["fragments"]:
        path = fragments_dir / frag["file"]
        words = len(norm_words(frag["text"]))
        rows.append({
            "index": frag["index"],
            "words": words,
            "duration_s": frag["duration_s"],
            "wpm": round(words / frag["duration_s"] * 60, 1) if frag["duration_s"] else 0.0,
            "f0_median_hz": f0_median(path),
        })
        print(f"{label} L{frag['index'] + 1} {frag['duration_s']:6.3f}s {words}w "
              f"{rows[-1]['wpm']:6.1f}wpm F0={rows[-1]['f0_median_hz']} Hz", flush=True)
    return rows


def max_jump(rows: list[dict]) -> dict:
    deltas = []
    for a, b in zip(rows, rows[1:]):
        if a["f0_median_hz"] is not None and b["f0_median_hz"] is not None:
            deltas.append((abs(b["f0_median_hz"] - a["f0_median_hz"]), b["index"] + 1))
    worst, at = max(deltas)
    return {"max_abs_delta_hz": round(worst, 2), "at_line": at,
            "mean_abs_delta_hz": round(float(np.mean([d for d, _ in deltas])), 2)}


def main() -> int:
    from faster_whisper import WhisperModel

    v1_rows = fragment_rows(EV / "fragments", "v1")
    v2_rows = fragment_rows(V2 / "fragments", "v2")

    v1_meas = json.loads((EV / "measurements.json").read_text(encoding="utf-8"))
    v1_cov = {r["index"]: r["coverage"] for r in v1_meas["lines"]}

    model = WhisperModel("small", device="cpu", compute_type="int8")
    manifest2 = json.loads((V2 / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    for row, frag in zip(v2_rows, manifest2["fragments"]):
        segs, _ = model.transcribe(str(V2 / "fragments" / frag["file"]),
                                   language="es", beam_size=5, vad_filter=True)
        heard = " ".join(s.text.strip() for s in segs)
        cov, tail = coverage(frag["text"], heard)
        row["coverage"] = round(cov, 3)
        row["tail_last5"] = round(tail, 3)
        row["heard"] = heard
        print(f"v2 L{frag['index'] + 1} cov={cov:.2f} tail={tail:.2f}", flush=True)

    lines = []
    for r1, r2 in zip(v1_rows, v2_rows):
        lines.append({
            "index": r1["index"],
            "f0_v1_hz": r1["f0_median_hz"], "f0_v2_hz": r2["f0_median_hz"],
            "f0_delta_hz": (round(r2["f0_median_hz"] - r1["f0_median_hz"], 2)
                            if r1["f0_median_hz"] is not None and r2["f0_median_hz"] is not None else None),
            "wpm_v1": r1["wpm"], "wpm_v2": r2["wpm"],
            "coverage_v1": v1_cov.get(r1["index"]), "coverage_v2": r2.get("coverage"),
            "tail_v2": r2.get("tail_last5"), "heard_v2": r2.get("heard"),
            "duration_v1_s": r1["duration_s"], "duration_v2_s": r2["duration_s"],
        })

    loud = loudnorm_measure(V2 / "episodio-mezcla.wav")
    mix = {"integrated_lufs": loud["input_i"], "true_peak_dbtp": loud["input_tp"],
           "loudness_range_lu": loud["input_lra"]}

    jump1, jump2 = max_jump(v1_rows), max_jump(v2_rows)
    print(f"F0 jump v1: max {jump1['max_abs_delta_hz']} Hz at L{jump1['at_line']} "
          f"(mean {jump1['mean_abs_delta_hz']}) | v2: max {jump2['max_abs_delta_hz']} Hz "
          f"at L{jump2['at_line']} (mean {jump2['mean_abs_delta_hz']})")
    print(f"MIX v2 {mix['integrated_lufs']} LUFS TP {mix['true_peak_dbtp']} dBTP")

    (V2 / "measurements-v2.json").write_text(json.dumps({
        "method": "librosa.pyin fmin=50 fmax=400 frame=2048 hop=512, voiced-frame median; "
                  "v1 recomputed from evidence/fragments with identical settings; "
                  "coverage v2 faster-whisper small es CPU int8 (measure.py law), "
                  "v1 coverage from evidence/measurements.json",
        "lines": lines,
        "f0_jump": {"v1": jump1, "v2": jump2},
        "mix_v2": mix,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
