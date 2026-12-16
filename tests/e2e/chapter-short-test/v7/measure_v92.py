#!/usr/bin/env python3
"""Measurements for the airy restored short v9.2 (short-v9-style amendment).

- ASR coverage: whole-file transcribe of the prologue narration (faster-
  whisper `small`, es, CPU int8 —the measure law), word coverage mapped
  per line by manifest spans;
- per-music-group wpm from the fragments manifest;
- F0 ramp smoothness spot: per-fragment median F0 (librosa pyin where
  available), max adjacent |ΔF0| overall and across emotional lines —
  the rendered counterpart of the ≤0.25 intent ramp;
- cue energy table: new tension cues (evidence/prologo-v7/cues-matched/)
  overall + first-5s RMS vs the exact v5-short cue set (v5 medieval-
  intrigue + v1 matched stems) as baseline;
- mix loudness (ffmpeg loudnorm) and narration/mix durations.

Run with the IndexTTS venv python:
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure_prologo.py
Writes evidence/prologo-v92/measurements-v92.json.
"""
import json
import re
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EV = HERE.parent / "evidence" / "prologo-v92"
BATHORY = ROOT / "tests" / "e2e" / "full-chapter-bathory"

# v9 reuses the v8 tension cues by (type,mood) group — the cue-energy baseline
# is that exact v8 set (delta 0 by construction; reported for the record).
V7_BASELINE_DIR = HERE.parent / "evidence" / "prologo-v8" / "cues-matched"
V7_BASELINE_CUES = [V7_BASELINE_DIR / f"cue{i}-tension.wav" for i in range(12)]


def norm_words(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def coverage(exp_words, hrd_words):
    if not exp_words:
        return 0.0
    inter = sum((Counter(exp_words) & Counter(hrd_words)).values())
    return inter / len(exp_words)


def loudnorm_measure(path):
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path),
                           "-af", "loudnorm=I=-18:TP=-1:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True)
    stats = json.loads(proc.stderr[proc.stderr.rfind("{", 0, proc.stderr.rfind("}")):proc.stderr.rfind("}") + 1])
    return {k: float(stats[k]) for k in ("input_i", "input_tp", "input_lra")}


def duration_s(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


def rms_db(path, head_s=None):
    cmd = ["ffmpeg", "-hide_banner", "-i", str(path)]
    if head_s:
        cmd += ["-t", str(head_s)]
    cmd += ["-af", "astats=metadata=1", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    hits = re.findall(r"RMS level dB:\s+(-?\d+\.\d+|-inf)", r.stderr)
    return float(hits[-1]) if hits else None


def f0_spot(frags_dir, lines):
    try:
        import librosa
    except Exception as exc:  # pragma: no cover - environment dependent
        return {"status": f"librosa unavailable: {exc}"}
    medians = []
    for i, line in enumerate(lines):
        wav = frags_dir / f"line-{i:04d}.wav"
        if not wav.is_file():
            medians.append(None)
            continue
        y, sr = librosa.load(str(wav), sr=16000, mono=True)
        f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
        vals = f0[voiced] if f0 is not None else np.array([])
        vals = vals[~np.isnan(vals)] if vals is not None and len(vals) else np.array([])
        medians.append(round(float(np.median(vals)), 2) if len(vals) else None)
    deltas = []
    for i in range(1, len(medians)):
        if medians[i] is not None and medians[i - 1] is not None:
            emo = lines[i].get("emotion") or lines[i - 1].get("emotion")
            deltas.append({"pair": [i, i + 1], "df0_hz": round(abs(medians[i] - medians[i - 1]), 2),
                           "emotional": bool(emo)})
    emo_deltas = [d["df0_hz"] for d in deltas if d["emotional"]]
    return {"status": "ok", "median_f0_per_line": medians,
            "max_adjacent_df0_hz": round(max((d["df0_hz"] for d in deltas), default=0.0), 2),
            "max_adjacent_df0_hz_emotional_pairs": round(max(emo_deltas, default=0.0), 2),
            "top5_deltas": sorted(deltas, key=lambda d: -d["df0_hz"])[:5]}


def main() -> int:
    from faster_whisper import WhisperModel
    import yaml

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    frags = manifest["fragments"]
    lines = yaml.safe_load((HERE.parent / "segmented-v92.yaml").read_text(encoding="utf-8"))["lines"]

    spans, cursor = [], 0.0
    for f in frags:
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((cursor, cursor + d))
        cursor += d

    groups = []
    for f, line in zip(frags, lines):
        key = (line["music"]["type"], line["music"].get("mood"))
        if not groups or groups[-1]["key"] != key:
            groups.append({"key": key, "lines": [], "words": 0, "speech_s": 0.0})
        groups[-1]["lines"].append(len(groups[-1]["lines"]) + 1 + sum(len(g["lines"]) for g in groups[:-1]))
        groups[-1]["words"] += len(norm_words(f["text"]))
        groups[-1]["speech_s"] += f["duration_s"]
    group_rows = []
    # rebuild line-number ranges cleanly
    start_no = 1
    for f_start in range(len(groups)):
        g = groups[f_start]
        n = len(g["lines"])
        group_rows.append({
            "group": f_start, "type": g["key"][0], "mood": g["key"][1],
            "lines": [start_no, start_no + n - 1], "words": g["words"],
            "wpm_speech": round(g["words"] / g["speech_s"] * 60, 1) if g["speech_s"] else 0})
        start_no += n

    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _info = model.transcribe(str(EV / "narration.wav"), language="es",
                                   beam_size=5, vad_filter=True)
    heard_segments = [{"start": round(s.start, 3), "end": round(s.end, 3),
                       "text": s.text.strip()} for s in segs]
    heard_words = norm_words(" ".join(s["text"] for s in heard_segments))
    asr_wall = round(time.time() - t0, 1)

    per_line_cov = []
    for i, (f, line) in enumerate(zip(frags, lines)):
        st, en = spans[i]
        local = norm_words(" ".join(s["text"] for s in heard_segments
                                     if s["end"] > st and s["start"] < en))
        per_line_cov.append({"n": i + 1, "scene": line["scene"],
                             "coverage": round(coverage(norm_words(line["text"]), local), 3)})
    whole_cov = coverage(norm_words(" ".join(l["text"] for l in lines)), heard_words)
    covs = [r["coverage"] for r in per_line_cov]

    loud = loudnorm_measure(HERE.parent / "evidence" / "prologo-v92" / "mezcla-v92.wav")
    f0 = f0_spot(EV / "fragments", lines)
    med = f0.get("median_f0_per_line") or []
    def _med(idxs):
        vals = [med[i] for i in idxs if i < len(med) and med[i] is not None]
        return round(float(np.mean(vals)), 2) if vals else None
    by_orig = {line.get("orig_line"): i for i, line in enumerate(lines)}
    f0["prologue_peak_orig27_28_median_hz"] = _med([by_orig[o] for o in (27, 28) if o in by_orig])  # angry 0.39-0.40 peak
    f0["bridge_orig35_median_hz"] = _med([by_orig[35]]) if 35 in by_orig else None                    # sole null bridge line into DOCUMENTOS (v9 kept only orig 35)

    cue_rows = []
    for i in range(len(groups)):
        cue = HERE.parent / "evidence" / "prologo-v8" / "cues-matched" / f"cue{i}-tension.wav"  # reused v8 cues
        cue_rows.append({"group": i, "file": cue.name,
                         "rms_db": rms_db(cue), "rms_first5s_db": rms_db(cue, 5)})
    baseline_rows = []
    for cue in V7_BASELINE_CUES:
        baseline_rows.append({"file": cue.name,
                              "rms_db": rms_db(cue) if cue.is_file() else None,
                              "rms_first5s_db": rms_db(cue, 5) if cue.is_file() else None})

    def mean(vals):
        vals = [v for v in vals if v is not None]
        return round(float(np.mean(vals)), 3) if vals else None

    cue_energy = {
        "new_cues": cue_rows, "v7_baseline_cues": baseline_rows,
        "mean_rms_new_db": mean([r["rms_db"] for r in cue_rows]),
        "mean_rms_v7_db": mean([r["rms_db"] for r in baseline_rows]),
        "mean_first5s_new_db": mean([r["rms_first5s_db"] for r in cue_rows]),
        "mean_first5s_v7_db": mean([r["rms_first5s_db"] for r in baseline_rows]),
    }
    cue_energy["delta_rms_db"] = round(cue_energy["mean_rms_new_db"] - cue_energy["mean_rms_v7_db"], 3) \
        if cue_energy["mean_rms_new_db"] is not None and cue_energy["mean_rms_v7_db"] is not None else None
    cue_energy["delta_first5s_db"] = round(cue_energy["mean_first5s_new_db"] - cue_energy["mean_first5s_v7_db"], 3) \
        if cue_energy["mean_first5s_new_db"] is not None and cue_energy["mean_first5s_v7_db"] is not None else None

    out = {
        "asr": {"model": "small", "language": "es", "device": "cpu-int8", "wall_s": asr_wall,
                "segments": len(heard_segments), "whole_coverage": round(whole_cov, 4),
                "coverage_mean": round(float(np.mean(covs)), 4),
                "coverage_min": round(float(np.min(covs)), 4), "per_line": per_line_cov},
        "groups_wpm": group_rows,
        "f0_spot": f0,
        "cue_energy_vs_v7": cue_energy,
        "narration_duration_s": round(duration_s(EV / "narration.wav"), 3),
        "mix_duration_s": round(duration_s(HERE.parent / "evidence" / "prologo-v92" / "mezcla-v92.wav"), 3),
        "mix_loudness": {"integrated_lufs_I-18measure": loud["input_i"],
                         "true_peak_dbtp": loud["input_tp"], "lra": loud["input_lra"]},
        "manifest_span_total_s": round(cursor, 3),
    }
    (HERE.parent / "evidence" / "prologo-v92" / "measurements-v92.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"ASR wall {asr_wall}s whole_cov={whole_cov:.4f} mean={out['asr']['coverage_mean']} "
          f"min={out['asr']['coverage_min']} mix {loud['input_i']} LUFS TP {loud['input_tp']}")
    print(f"F0 spot: {f0.get('status')} maxΔ={f0.get('max_adjacent_df0_hz')} Hz "
          f"(emotional pairs {f0.get('max_adjacent_df0_hz_emotional_pairs')} Hz)")
    print(f"Cue energy: new mean RMS {cue_energy['mean_rms_new_db']} dB vs v7 {cue_energy['mean_rms_v7_db']} dB "
          f"(Δ {cue_energy['delta_rms_db']}); first5s new {cue_energy['mean_first5s_new_db']} vs v7 {cue_energy['mean_first5s_v7_db']} (Δ {cue_energy['delta_first5s_db']})")
    for g in group_rows:
        print(f"group {g['group']} lines {g['lines'][0]}-{g['lines'][1]} words {g['words']} wpm {g['wpm_speech']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
