#!/usr/bin/env python3
"""v5 mix (chapter-v5-polish T3): loudness-match the regenerated opening
cues (groups 0-2) to -18 LUFS pre-duck exactly as v1 (constant gain, -1 dBTP
limiter), re-mix ONLY those groups with tools/music_mix.py (duck 12 dB,
attack 15 / release 600, over the unchanged v1 narration segment slices),
then assemble mezcla-v5.wav from the new stems 0-2 plus the unchanged v1
per-group stems mix3..mix11 (read-only in evidence/render/) with the same
1 s acrossfade seams as v1. The narration itself is reused untouched.

Writes evidence/v5/cues-matched/, evidence/v5/mix*.wav, mezcla-v5.wav,
mix-report.json; records loudness/RMS before+after into cues-v5.json.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE / "evidence" / "render"
V5 = HERE / "evidence" / "v5"
TARGET_LUFS = -18.0
CEILING_DBLIN = 10 ** (-1.0 / 20)
OPENING_GROUPS = [0, 1, 2]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({r.returncode}): {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def loudnorm_measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    for opening in range(len(r.stderr) - 1, -1, -1):
        if r.stderr[opening] == "{":
            try:
                stats = json.loads(r.stderr[opening:r.stderr.rfind("}") + 1])
            except json.JSONDecodeError:
                continue
            if "input_i" in stats and "input_tp" in stats:
                return {"lufs": float(stats["input_i"]), "true_peak_dbtp": float(stats["input_tp"])}
    raise SystemExit(f"loudnorm printed no stats for {path}")


def rms_dB(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "astats=metadata=1", "-f", "null", "-"],
                       capture_output=True, text=True)
    hits = re.findall(r"RMS level dB:\s+(-?\d+\.\d+|-inf)", r.stderr)
    if not hits:
        raise SystemExit(f"astats printed no RMS for {path}")
    last = hits[-1]
    return None if last == "-inf" else float(last)


def main() -> int:
    import yaml

    V5.mkdir(parents=True, exist_ok=True)
    meta = json.loads((V5 / "cues-v5.json").read_text(encoding="utf-8"))

    # --- groups (same derivation as v1 match_and_mix_bathory.py) ---
    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load((HERE / "segmented.yaml").read_text(encoding="utf-8"))["lines"]
    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"], line["music"].get("mood")))
        t += dur
    groups = []
    for start, end, ctype, mood in spans:
        if groups and (groups[-1]["type"], groups[-1]["mood"]) == (ctype, mood):
            groups[-1]["end"] = end
        else:
            groups.append({"start": start, "end": end, "type": ctype, "mood": mood})
    assert len(groups) == 12, len(groups)

    # --- loudness-match the new opening cues to -18 LUFS pre-duck ---
    matched_dir = V5 / "cues-matched"
    matched_dir.mkdir(parents=True, exist_ok=True)
    for cue in meta:
        src = V5 / "cues" / cue["file"]
        before = loudnorm_measure(src)
        cue["loudness_before"] = before
        cue["rms_before_db"] = rms_dB(src)
        gain_db = TARGET_LUFS - before["lufs"]
        gain_lin = 10 ** (gain_db / 20)
        dst = matched_dir / cue["file"]
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
             f"volume={gain_lin:.6f},alimiter=limit={CEILING_DBLIN:.6f}:attack=1:release=50:level=false:latency=true",
             "-c:a", "pcm_s16le", str(dst)])
        cue["loudness_after"] = loudnorm_measure(dst)
        cue["rms_after_db"] = rms_dB(dst)
        cue["applied_gain_db"] = round(gain_db, 2)
        cue["matched_file"] = f"cues-matched/{cue['file']}"
        print(f"cue{cue['group']}: {before['lufs']:.2f} LUFS RMS {cue['rms_before_db']} -> "
              f"gain {gain_db:+.2f} dB -> {cue['loudness_after']['lufs']:.2f} LUFS "
              f"RMS {cue['rms_after_db']} TP {cue['loudness_after']['true_peak_dbtp']:.2f}")
    (V5 / "cues-v5.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")

    # --- re-mix ONLY the regenerated groups (v1 seg slices, read-only) ---
    parts: list[Path] = []
    for i, g in enumerate(groups):
        if i in OPENING_GROUPS:
            cue = next(e for e in meta if e["group"] == i)
            seg = EV / f"seg{i}-{g['type']}.wav"
            if not seg.is_file():
                raise SystemExit(f"missing v1 narration segment for reuse: {seg}")
            mixp = V5 / f"mix{i}-medieval-intrigue.wav"
            run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
                 "--music", str(matched_dir / cue["file"]),
                 "--narration", str(seg), "--out", str(mixp),
                 "--duck-db", "12", "--duck-attack-ms", "15", "--duck-release-ms", "600"])
            parts.append(mixp)
            print(f"group {i} RE-MIXED (new cue) -> {mixp.name}")
        else:
            stem = EV / f"mix{i}-{g['type']}.wav"
            if not stem.is_file():
                raise SystemExit(f"missing unchanged v1 stem: {stem}")
            parts.append(stem)
            print(f"group {i} unchanged v1 stem reused: {stem.name}")

    # --- assemble mezcla-v5 with the v1 1 s acrossfade seams ---
    inputs = []
    for p in parts:
        inputs += ["-i", str(p)]
    chain = "[0:a][1:a]acrossfade=d=1.000:c1=tri:c2=tri[x1]"
    prev = "x1"
    for i in range(2, len(parts)):
        chain += f";[{prev}][{i}:a]acrossfade=d=1.000:c1=tri:c2=tri[x{i}]"
        prev = f"x{i}"
    out = V5 / "mezcla-v5.wav"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", chain,
         "-map", f"[{prev}]", "-c:a", "pcm_s16le", str(out)])
    final = loudnorm_measure(out)
    report = {
        "remixed_groups": OPENING_GROUPS,
        "reused_v1_stems": [p.name for p in parts],
        "final_mix": out.name,
        "final_loudness": final,
        "final_rms_db": rms_dB(out),
        "seams": "11 x 1s acrossfade (tri/tri), as v1",
        "narration": "evidence/render/narration.wav reused read-only via v1 seg slices",
    }
    (V5 / "mix-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"final mix: {out} LUFS {final['lufs']:.2f} TP {final['true_peak_dbtp']:.2f} "
          f"RMS {report['final_rms_db']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
