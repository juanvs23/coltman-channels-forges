#!/usr/bin/env python3
"""T1 diagnosis for music-voice-fixes-v4: where does the v3 voice sound cut?

Reads the v3 fragments + manifest (evidence/v3/fragments/) — the exact
takes the operator heard — and measures, per fragment:

- **interior silences**: runs of exact digital zeros >= 80 ms, and runs below
  -55 dBFS RMS (5 ms windows) >= 100 ms, with durations. The upstream
  low-VRAM path (`indextts/infer_v2_5.py` at synthesis time) joins its
  >40-char punctuation segments with an inserted 200 ms silence tensor, so
  a cluster of ~200 ms exact-zero runs flanked by speech is its signature.
- **predicted joins**: the upstream `split_text_by_punctuation(text, 40)`
  replicated here — its segment count minus one is the number of joins the
  low-VRAM path must have inserted into that line.
- **discontinuity at each interior zero run**: sample-to-sample step into
  and out of the run (normalised), RMS of the 10 ms immediately before the
  run versus the 50 ms before it (an unnaturally loud last-10-ms means the
  segment was cut while still speaking, not decaying into its pause), and
  a within-speech baseline (99.9th percentile absolute step outside zero
  runs) for comparison.
- **head/tail tightness** (trimmer owner check): ms from either end to the
  first/last sample above -40 dBFS, RMS of the first/last 10 ms, and the
  max step in the first/last 50 ms. The voice-forge trimmer keeps a 30 ms
  margin plus a 10 ms fade (`ffmpeg_trimmer.py`), so a healthy end shows
  ~30 ms before -40 dBFS speech and a quiet first/last 10 ms.
- **joined narration** (fragment-join owner check): the same exact-zero
  runs on evidence/v3/narration.wav (48 kHz, so the 200 ms signature is a
  ~9600-sample run plus resampling smear) and the step at each authored
  pause boundary from the manifest spans.

Attribution rules (stated here, applied mechanically in the JSON):
  interior exact-zero run 150-280 ms flanked by speech -> index-host-join
    (counted against the predicted joins for that line);
  other interior silences -> model-take pause;
  head/tail -40 dBFS onset/offset < 15 ms, or first/last-10ms RMS within
    6 dB of the speech RMS -> trimmer-risk end;
  joins between fragments are covered by the authored 600/800 ms pauses.

Also measured per fragment (the before/after gate metrics):

- **exact-200 runs**: interior exact-zero runs of 195-215 ms — an unmerged
  inserted upstream silence is exactly 200.0 ms, so this count is the
  cleanest join signature (merged runs, where the segment's own trailing
  zeros extend the insert, fall in the 150-280 ms band above);
- **near-silence gaps**: runs of 5 ms windows below -55 dBFS RMS lasting
  >= 150 ms in the interior — the *perceived* cut length at a join (model
  segment tail + inserted 200 ms + next segment head), which is what the
  operator hears, regardless of exact-zero substructure.

Run with the IndexTTS venv python (numpy lives there; stdlib wave only):
  /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python diagnose_v4.py
      [--fragments-dir DIR] [--narration FILE] [--out FILE]
Defaults read the v3 evidence; the v4 run passes the v4 evidence dir so
the same metrics recompute on the fixed takes (gate: exact-200 count and
near-silence gap total must drop vs the v3 baseline).
"""

import argparse
import json
import re
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V3 = HERE / "evidence" / "v3"
OUT = HERE / "evidence" / "v4"


def read_wav(path: Path) -> tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as handle:
        rate = handle.getframerate()
        frames = handle.readframes(handle.getnframes())
        width = handle.getsampwidth()
        channels = handle.getnchannels()
    assert width == 2, f"{path}: expected int16, got width {width}"
    x = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32768.0
    if channels > 1:
        x = x.reshape(-1, channels).mean(axis=1)
    return rate, x


def split_text_by_punctuation(text: str, max_chars: int = 40) -> list[str]:
    """Verbatim replication of the upstream low-VRAM splitter."""
    parts = re.split(r"(?<=[，。！？、；：,\.!\?;:\n])", text)
    segments, current = [], ""
    for part in parts:
        if not part:
            continue
        if len(current) + len(part) <= max_chars:
            current += part
        else:
            if current:
                segments.append(current)
            current = part
    if current:
        segments.append(current)
    return segments


def zero_runs(x: np.ndarray, min_ms: float, rate: int) -> list[tuple[int, int]]:
    """[start, end) sample ranges of exact zeros >= min_ms."""
    is_zero = x == 0.0
    if not is_zero.any():
        return []
    edges = np.diff(np.concatenate(([0], is_zero.view(np.int8), [0])))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    minimum = int(rate * min_ms / 1000.0)
    return [(int(s), int(e)) for s, e in zip(starts, ends) if e - s >= minimum]


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x * x))) if x.size else 0.0


def dbfs(value: float) -> float:
    return round(20 * np.log10(value), 1) if value > 0 else -999.0


def analyze_fragment(path: Path, text: str) -> dict:
    rate, x = read_wav(path)
    n = len(x)
    steps = np.abs(np.diff(x))
    # Baseline: steps strictly inside speech (away from any zero run).
    mask = np.ones(max(n - 1, 0), dtype=bool)
    for s, e in zero_runs(x, 5, rate):
        mask[max(0, s - 2): min(n - 1, e + 1)] = False
    baseline = float(np.percentile(steps[mask], 99.9)) if mask.any() else 0.0

    predicted = split_text_by_punctuation(text, 40)
    runs = []
    for s, e in zero_runs(x, 80, rate):
        dur_ms = (e - s) / rate * 1000.0
        interior = s > int(0.15 * rate) and e < n - int(0.15 * rate)
        w10 = int(0.010 * rate)
        w50 = int(0.050 * rate)
        pre10 = rms(x[max(0, s - w10):s])
        pre50 = rms(x[max(0, s - w50):s])
        post10 = rms(x[e:e + w10])
        post50 = rms(x[e:e + w50])
        runs.append({
            "at_s": round(s / rate, 3),
            "duration_ms": round(dur_ms, 1),
            "interior": bool(interior),
            "step_in": round(float(abs(x[s] - x[s - 1])), 4) if 0 < s < n else 0.0,
            "step_out": round(float(abs(x[e] - x[e - 1])), 4) if 0 < e < n else 0.0,
            "rms_pre10_dbfs": dbfs(pre10),
            "rms_pre50_dbfs": dbfs(pre50),
            "rms_post10_dbfs": dbfs(post10),
            "rms_post50_dbfs": dbfs(post50),
            "pre_last10_vs_50_db": round(dbfs(pre10) - dbfs(pre50), 1) if pre50 > 0 and pre10 > 0 else None,
        })

    speech_rms = rms(x[np.abs(x) > 0.01]) if (np.abs(x) > 0.01).any() else 0.0
    loud = np.flatnonzero(np.abs(x) >= 10 ** (-40 / 20))
    head_ms = (int(loud[0]) / rate * 1000.0) if loud.size else None
    tail_ms = ((n - 1 - int(loud[-1])) / rate * 1000.0) if loud.size else None
    w10, w50 = int(0.010 * rate), int(0.050 * rate)
    head = {
        "onset_to_minus40db_ms": round(head_ms, 1) if head_ms is not None else None,
        "rms_first10_dbfs": dbfs(rms(x[:w10])),
        "speech_rms_dbfs": dbfs(speech_rms),
        "max_step_first50ms": round(float(steps[:w50].max()), 4) if n > 1 else 0.0,
    }
    tail = {
        "offset_to_minus40db_ms": round(tail_ms, 1) if tail_ms is not None else None,
        "rms_last10_dbfs": dbfs(rms(x[-w10:])),
        "speech_rms_dbfs": dbfs(speech_rms),
        "max_step_last50ms": round(float(steps[-w50:].max()), 4) if n > 1 else 0.0,
    }

    join_runs = [r for r in runs if r["interior"] and 150 <= r["duration_ms"] <= 280]
    exact200 = [r for r in runs if r["interior"] and 195 <= r["duration_ms"] <= 215]

    # Near-silence gaps: 5 ms RMS windows below -55 dBFS, >= 150 ms, interior.
    win = int(rate * 0.005)
    nwin = n // win
    win_rms = np.sqrt(np.mean(x[: nwin * win].reshape(nwin, win) ** 2, axis=1)) if nwin else np.array([])
    quiet = win_rms < 10 ** (-55 / 20) if nwin else np.array([], dtype=bool)
    gaps: list[dict] = []
    i = 0
    while i < nwin:
        if quiet[i]:
            j = i
            while j < nwin and quiet[j]:
                j += 1
            dur_ms = (j - i) * 5
            start_s = i * 0.005
            if dur_ms >= 150 and start_s > 0.3 and (i * win) < n - int(0.3 * rate):
                gaps.append({"at_s": round(start_s, 3), "duration_ms": dur_ms})
            i = j
        else:
            i += 1

    return {
        "predicted_segments": predicted,
        "predicted_joins": len(predicted) - 1,
        "zero_runs_ge80ms": runs,
        "join_signature_runs_150_280ms_interior": len(join_runs),
        "exact200_runs_195_215ms_interior": len(exact200),
        "near_silence_gaps_ge150ms_interior": gaps,
        "near_silence_gap_total_ms": sum(g["duration_ms"] for g in gaps),
        "max_step_in_joins": max((r["step_in"] for r in join_runs), default=0.0),
        "max_step_out_joins": max((r["step_out"] for r in join_runs), default=0.0),
        "baseline_step_p999": round(baseline, 4),
        "head": head,
        "tail": tail,
    }


def boundary_steps(narration: Path, manifest: dict) -> list[dict]:
    rate, x = read_wav(narration)
    rows, t = [], 0.0
    spans = []
    for frag in manifest["fragments"]:
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur))
        t += dur
    for i in range(len(spans) - 1):
        split_at = spans[i][1] - manifest["fragments"][i]["pause_after_ms"] / 1000.0
        idx = int(split_at * rate)
        w50 = int(0.050 * rate)
        rows.append({
            "between_lines": [i + 1, i + 2],
            "at_s": round(split_at, 3),
            "pause_ms": manifest["fragments"][i]["pause_after_ms"],
            "rms_before50_dbfs": dbfs(rms(x[max(0, idx - w50):idx])),
            "abs_max_around_boundary_sample": round(float(np.abs(x[idx - 1])), 4) if idx > 0 else 0.0,
        })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fragments-dir", default=str(V3 / "fragments"))
    parser.add_argument("--narration", default=str(V3 / "narration.wav"))
    parser.add_argument("--out", default=str(OUT / "diagnosis-v3.json"))
    args = parser.parse_args()
    frag_dir = Path(args.fragments_dir)
    out_path = Path(args.out)

    manifest = json.loads((frag_dir / "manifest.json").read_text(encoding="utf-8"))
    lines = []
    for frag in manifest["fragments"]:
        row = analyze_fragment(frag_dir / frag["file"], frag["text"])
        row.update({"index": frag["index"], "line": frag["index"] + 1,
                    "chars": len(frag["text"]), "duration_s": frag["duration_s"],
                    "trimmed_ms": frag.get("trimmed_ms")})
        lines.append(row)
        sig = row["join_signature_runs_150_280ms_interior"]
        print(f"L{row['line']:2d} chars={row['chars']:3d} pred_joins={row['predicted_joins']:2d} "
              f"zero>=80ms={len(row['zero_runs_ge80ms']):2d} join_sig={sig:2d} "
              f"exact200={row['exact200_runs_195_215ms_interior']:2d} "
              f"neargaps={len(row['near_silence_gaps_ge150ms_interior']):2d} "
              f"neartotal={row['near_silence_gap_total_ms']:5d}ms "
              f"maxstep_in={row['max_step_in_joins']:.4f} out={row['max_step_out_joins']:.4f} "
              f"base_p999={row['baseline_step_p999']:.4f} "
              f"head_on={row['head']['onset_to_minus40db_ms']}ms "
              f"tail_off={row['tail']['offset_to_minus40db_ms']}ms "
              f"head10={row['head']['rms_first10_dbfs']}dB tail10={row['tail']['rms_last10_dbfs']}dB",
              flush=True)
        for r in row["zero_runs_ge80ms"]:
            print(f"    zero @{r['at_s']:7.3f}s {r['duration_ms']:7.1f}ms interior={r['interior']} "
                  f"step_in={r['step_in']:.4f} step_out={r['step_out']:.4f} "
                  f"pre10={r['rms_pre10_dbfs']}dB pre50={r['rms_pre50_dbfs']}dB "
                  f"pre10-50={r['pre_last10_vs_50_db']}dB post10={r['rms_post10_dbfs']}dB post50={r['rms_post50_dbfs']}dB")

    bounds = boundary_steps(Path(args.narration), manifest) if Path(args.narration).is_file() else []
    for b in bounds:
        print(f"boundary L{b['between_lines'][0]}->L{b['between_lines'][1]} @{b['at_s']}s "
              f"pause={b['pause_ms']}ms rms_before50={b['rms_before50_dbfs']}dB "
              f"|x[-1]|={b['abs_max_around_boundary_sample']}")

    total_pred = sum(r["predicted_joins"] for r in lines)
    total_sig = sum(r["join_signature_runs_150_280ms_interior"] for r in lines)
    total_exact200 = sum(r["exact200_runs_195_215ms_interior"] for r in lines)
    total_neargaps = sum(len(r["near_silence_gaps_ge150ms_interior"]) for r in lines)
    total_neartotal = sum(r["near_silence_gap_total_ms"] for r in lines)
    print(f"TOTAL predicted low-VRAM joins={total_pred} | interior 150-280ms exact-zero runs={total_sig} | "
          f"exact200={total_exact200} | near-silence gaps>=150ms={total_neargaps} total={total_neartotal}ms | "
          f"max join step_in={max(r['max_step_in_joins'] for r in lines):.4f} "
          f"step_out={max(r['max_step_out_joins'] for r in lines):.4f} | "
          f"worst baseline p999={max(r['baseline_step_p999'] for r in lines):.4f}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({
        "source": f"{frag_dir} + {args.narration} (takes as rendered)",
        "attribution_rules": "interior exact-zero 150-280ms flanked by speech = index-host-join "
                             "(upstream low-VRAM 200ms inserted silence); other interior silences = "
                             "model-take pause; head/tail -40dBFS onset/offset <15ms or first/last-10ms "
                             "RMS within 6dB of speech RMS = trimmer-risk end (trimmer design margin "
                             "is 30ms + 10ms fade); fragment boundaries are covered by authored pauses.",
        "lines": lines,
        "fragment_boundaries_on_joined_narration": bounds,
        "totals": {"predicted_joins": total_pred, "join_signature_runs": total_sig,
                   "exact200_runs": total_exact200,
                   "near_silence_gaps_ge150ms": total_neargaps,
                   "near_silence_gap_total_ms": total_neartotal,
                   "max_step_in_joins": max(r["max_step_in_joins"] for r in lines),
                   "max_step_out_joins": max(r["max_step_out_joins"] for r in lines)},
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
