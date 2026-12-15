#!/usr/bin/env python3
"""V2-vs-v3 measurements for the prose-register-v3 proof (T3).

Same-method comparison, measured here not remembered:

- **F0 median per line** (librosa `pyin`, voiced frames) on the v2 and v3
  fragment wavs —the consecutive-line |delta F0| jump is the abrupt-emotion
  proxy the operator heard; v2 is recomputed from its own fragments with
  the identical settings, never copied from a table;
- **wpm per line** from each fragments manifest (words / duration);
- **ASR coverage for v3** (faster-whisper `small`, es, CPU int8 —the same
  fallback law as measure.py; v2 coverage is read from the committed
  measurements-v2.json v2 run produced);
- **mix loudness** for the v3 final mix (ffmpeg loudnorm, as measure.py).

Run with the IndexTTS venv python (librosa + faster-whisper live there):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_v3.py
Writes evidence/v3/measurements-v3.json.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
V2 = EV / "v2"
V3 = EV / "v3"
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

    v2_rows = fragment_rows(V2 / "fragments", "v2")
    v3_rows = fragment_rows(V3 / "fragments", "v3")

    v2_meas = json.loads((V2 / "measurements-v2.json").read_text(encoding="utf-8"))
    v2_cov = {r["index"]: r["coverage_v2"] for r in v2_meas["lines"]}

    model = WhisperModel("small", device="cpu", compute_type="int8")
    manifest3 = json.loads((V3 / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    for row, frag in zip(v3_rows, manifest3["fragments"]):
        segs, _ = model.transcribe(str(V3 / "fragments" / frag["file"]),
                                   language="es", beam_size=5, vad_filter=True)
        heard = " ".join(s.text.strip() for s in segs)
        cov, tail = coverage(frag["text"], heard)
        row["coverage"] = round(cov, 3)
        row["tail_last5"] = round(tail, 3)
        row["heard"] = heard
        print(f"v3 L{frag['index'] + 1} cov={cov:.2f} tail={tail:.2f}", flush=True)

    lines = []
    for r2, r3 in zip(v2_rows, v3_rows):
        lines.append({
            "index": r2["index"],
            "f0_v2_hz": r2["f0_median_hz"], "f0_v3_hz": r3["f0_median_hz"],
            "f0_delta_hz": (round(r3["f0_median_hz"] - r2["f0_median_hz"], 2)
                            if r2["f0_median_hz"] is not None and r3["f0_median_hz"] is not None else None),
            "wpm_v2": r2["wpm"], "wpm_v3": r3["wpm"],
            "words_v2": r2["words"], "words_v3": r3["words"],
            "coverage_v2": v2_cov.get(r2["index"]), "coverage_v3": r3.get("coverage"),
            "tail_v3": r3.get("tail_last5"), "heard_v3": r3.get("heard"),
            "duration_v2_s": r2["duration_s"], "duration_v3_s": r3["duration_s"],
        })

    loud = loudnorm_measure(V3 / "episodio-mezcla.wav")
    mix = {"integrated_lufs": loud["input_i"], "true_peak_dbtp": loud["input_tp"],
           "loudness_range_lu": loud["input_lra"]}

    jump2, jump3 = max_jump(v2_rows), max_jump(v3_rows)
    print(f"F0 jump v2: max {jump2['max_abs_delta_hz']} Hz at L{jump2['at_line']} "
          f"(mean {jump2['mean_abs_delta_hz']}) | v3: max {jump3['max_abs_delta_hz']} Hz "
          f"at L{jump3['at_line']} (mean {jump3['mean_abs_delta_hz']})")
    print(f"MIX v3 {mix['integrated_lufs']} LUFS TP {mix['true_peak_dbtp']} dBTP")
    print(f"COV mean v2 {np.mean([l['coverage_v2'] for l in lines]):.3f} "
          f"v3 {np.mean([l['coverage_v3'] for l in lines]):.3f}")

    (V3 / "measurements-v3.json").write_text(json.dumps({
        "method": "librosa.pyin fmin=50 fmax=400 frame=2048 hop=512, voiced-frame median; "
                  "v2 recomputed from evidence/v2/fragments with identical settings; "
                  "coverage v3 faster-whisper small es CPU int8 (measure.py law), "
                  "v2 coverage from evidence/v2/measurements-v2.json",
        "lines": lines,
        "f0_jump": {"v2": jump2, "v3": jump3},
        "mix_v3": mix,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
