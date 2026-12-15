#!/usr/bin/env python3
"""Per-group mix for the Báthory short test.

Groups consecutive lines by (music.type, music.mood) on the short narration
timeline (fragments manifest spans, never guessed), lays each group's cue
under its slice with tools/music_mix.py (--duck-db 12, attack 15 / release
600 —the single ducking owner), and concatenates the group mixes with the
v1/v5 1 s acrossfade seams (tri/tri), padding the tail silence so the final
mix duration equals the narration total exactly.

Cue map (all loudness-matched to −18 LUFS pre-duck by their source passes;
reused read-only, no new ACE generation):
  groups 0-2 (opening hook/context) -> v5 medieval-intrigue matched cues
  group 3 (tension, girls)          -> v1 matched cue3-tension
  group 4 (neutral, investigation)  -> v1 matched cue5-neutral-bed
  group 5 (tension, raid)           -> v1 matched cue6-tension
  group 6 (suspense-dark, reveal)   -> v1 matched cue7-suspense-dark
  group 7 (calm-resolve, closure)   -> v1 matched cue11-calm-resolve

Writes evidence/mix*-*.wav stems, evidence/mezcla-corto.wav, mix-report.json.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE / "evidence"
BATHORY = ROOT / "tests" / "e2e" / "full-chapter-bathory"

CUE_MAP = [
    BATHORY / "evidence/v5/cues-matched/cue0-medieval-intrigue.wav",
    BATHORY / "evidence/v5/cues-matched/cue1-medieval-intrigue.wav",
    BATHORY / "evidence/v5/cues-matched/cue2-medieval-intrigue.wav",
    BATHORY / "evidence/render/cues-matched/cue3-tension.wav",
    BATHORY / "evidence/render/cues-matched/cue5-neutral-bed.wav",
    BATHORY / "evidence/render/cues-matched/cue6-tension.wav",
    BATHORY / "evidence/render/cues-matched/cue7-suspense-dark.wav",
    BATHORY / "evidence/render/cues-matched/cue11-calm-resolve.wav",
]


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


def rms_db(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "astats=metadata=1", "-f", "null", "-"],
                       capture_output=True, text=True)
    hits = re.findall(r"RMS level dB:\s+(-?\d+\.\d+|-inf)", r.stderr)
    if not hits:
        raise SystemExit(f"astats printed no RMS for {path}")
    return float(hits[-1])


def main() -> int:
    import yaml

    manifest = json.loads((EV / "fragments" / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load((HERE / "segmented-short.yaml").read_text(encoding="utf-8"))["lines"]
    assert len(manifest["fragments"]) == len(lines), "manifest/segmented line count mismatch"
    narration = EV / "narration.wav"

    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, t + dur, line["music"]["type"], line["music"].get("mood")))
        t += dur
    total = t

    groups = []
    for start, end, ctype, mood in spans:
        if groups and (groups[-1]["type"], groups[-1]["mood"]) == (ctype, mood):
            groups[-1]["end"] = end
        else:
            groups.append({"start": start, "end": end, "type": ctype, "mood": mood})
    assert len(groups) == len(CUE_MAP), (len(groups), groups)
    for cue in CUE_MAP:
        if not cue.is_file():
            raise SystemExit(f"missing matched cue (read-only input): {cue}")

    cue_table = []
    parts = []
    for i, (g, cue) in enumerate(zip(groups, CUE_MAP)):
        seg = EV / f"seg{i}-{g['type']}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(narration),
             "-ss", f"{g['start']:.3f}", "-t", f"{g['end'] - g['start']:.3f}", str(seg)])
        mixp = EV / f"mix{i}-{g['type']}.wav"
        run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
             "--music", str(cue), "--narration", str(seg),
             "--out", str(mixp), "--duck-db", "12",
             "--duck-attack-ms", "15", "--duck-release-ms", "600"])
        cue_loud = loudnorm_measure(cue)
        cue_table.append({
            "group": i, "type": g["type"], "mood": g["mood"],
            "span_s": [round(g["start"], 3), round(g["end"], 3)],
            "cue": cue.name, "cue_source": str(cue.relative_to(ROOT)),
            "cue_lufs_pre_duck_matched": cue_loud["lufs"],
            "cue_rms_db": rms_db(cue),
        })
        parts.append(mixp)
        print(f"group {i} {g['type']}: {g['start']:.3f}..{g['end']:.3f}s cue={cue.name}")

    # 1 s acrossfade seams (tri/tri), then pad/tail-trim to the narration total.
    inputs = []
    for p in parts:
        inputs += ["-i", str(p)]
    chain = f"[0:a][1:a]acrossfade=d=1.000:c1=tri:c2=tri[x1]"
    prev = "x1"
    for i in range(2, len(parts)):
        chain += f";[{prev}][{i}:a]acrossfade=d=1.000:c1=tri:c2=tri[x{i}]"
        prev = f"x{i}"
    chain += f";[{prev}]apad=whole_dur={total:.3f},atrim=0:{total:.3f}[out]"
    out = EV / "mezcla-corto.wav"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", chain,
         "-map", "[out]", "-c:a", "pcm_s16le", str(out)])
    final = loudnorm_measure(out)
    report = {
        "groups": len(parts), "cue_table": cue_table,
        "final_mix": out.name, "final_loudness": final, "final_rms_db": rms_db(out),
        "narration_total_s": round(total, 3),
        "seams": f"{len(parts) - 1} x 1s acrossfade (tri/tri); tail padded/trimmed to narration total",
    }
    (EV / "mix-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
    print(f"final mix: {out} LUFS {final['lufs']:.2f} TP {final['true_peak_dbtp']:.2f} "
          f"RMS {report['final_rms_db']} total {total:.3f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
