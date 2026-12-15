#!/usr/bin/env python3
"""R3 second half: loudness-match cues to -18 LUFS (constant gain, -1 dBTP
limiter, as v4 match_cues) recording before/after into cues.json, then
per-(type,mood)-group music_mix (duck 12 dB, attack 15 / release 600 per
pasado-oscuro profile) with 1 s acrossfade seams -> evidence/render/mezcla.wav.
Adaptation of full-episode-pasado-oscuro/{match_cues_v4,mix_groups}.py with
grouping by consecutive (type, mood) instead of type alone."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EV = HERE / "evidence" / "render"
TARGET_LUFS = -18.0
CEILING_DBLIN = 10 ** (-1.0 / 20)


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


def match_cues(meta):
    out_dir = EV / "cues-matched"
    out_dir.mkdir(parents=True, exist_ok=True)
    for cue in meta:
        src = EV / "cues" / cue["file"]
        before = loudnorm_measure(src)
        gain_db = TARGET_LUFS - before["lufs"]
        gain_lin = 10 ** (gain_db / 20)
        dst = out_dir / cue["file"]
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
             f"volume={gain_lin:.6f},alimiter=limit={CEILING_DBLIN:.6f}:attack=1:release=50:level=false:latency=true",
             "-c:a", "pcm_s16le", str(dst)])
        after = loudnorm_measure(dst)
        cue["loudness_before"] = before
        cue["applied_gain_db"] = round(gain_db, 2)
        cue["loudness_after"] = after
        cue["matched_file"] = f"cues-matched/{cue['file']}"
        print(f"cue{cue['group']} {cue['type']}: {before['lufs']:.2f} LUFS TP {before['true_peak_dbtp']:.2f} -> gain {gain_db:+.2f} dB -> {after['lufs']:.2f} LUFS TP {after['true_peak_dbtp']:.2f}")
    (EV / "cues.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def mix(meta):
    import yaml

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
    assert len(groups) == len(meta), (len(groups), len(meta))
    crossfade_s = 1.0
    total_s = groups[-1]["end"]
    parts = []
    for i, g in enumerate(groups):
        seg_end = g["end"]
        if i < len(groups) - 1:
            seg_end = min(g["end"] + crossfade_s, total_s)
        seg = EV / f"seg{i}-{g['type']}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(EV / "narration.wav"),
             "-ss", f"{g['start']:.3f}", "-t", f"{seg_end - g['start']:.3f}", str(seg)])
        mixp = EV / f"mix{i}-{g['type']}.wav"
        run([sys.executable, str(ROOT / "tools" / "music_mix.py"),
             "--music", str(EV / "cues-matched" / f"cue{i}-{g['type']}.wav"),
             "--narration", str(seg), "--out", str(mixp),
             "--duck-db", "12", "--duck-attack-ms", "15", "--duck-release-ms", "600"])
        parts.append(mixp)
        print(f"group {i} {g['type']} mood={g['mood']!r}: {g['start']:.3f}..{g['end']:.3f}s -> {mixp.name}")
    inputs = []
    for p in parts:
        inputs += ["-i", str(p)]
    chain = "[0:a][1:a]acrossfade=d=1.000:c1=tri:c2=tri[x1]"
    prev = "x1"
    for i in range(2, len(parts)):
        chain += f";[{prev}][{i}:a]acrossfade=d=1.000:c1=tri:c2=tri[x{i}]"
        prev = f"x{i}"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", chain,
         "-map", f"[{prev}]", "-c:a", "pcm_s16le", str(EV / "mezcla.wav")])
    print(f"final mix: {EV / 'mezcla.wav'} (seams: {len(parts)-1} x 1s acrossfade)")


if __name__ == "__main__":
    meta = json.loads((EV / "cues.json").read_text(encoding="utf-8"))
    if "loudness_before" not in meta[0]:
        match_cues(meta)
    else:
        print("cues already loudness-matched; skipping match")
    if "--match-only" in sys.argv:
        sys.exit(0)
    mix(meta)
