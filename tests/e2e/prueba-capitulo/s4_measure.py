#!/usr/bin/env python3
"""S4 step 4a — measure the chapter bed: per-cue seeds/types/spans/RMS and
the final bed's integrated LUFS + true peak + duration alignment.

Reads evidence/s4/cues.json (seed/type/span/RMS/LUFS per cue), the matched
cues, and evidence/musica-capitulo.wav; writes evidence/s4/measure.json and
prints the tables. RMS is ffmpeg astats RMS_level over the whole cue; LUFS
is ffmpeg loudnorm integrated (the same measurement music_mix.py uses).
"""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"
S4 = EV / "s4"
CUES_DIR = EV / "cues"
MATCHED_DIR = EV / "cues-matched"
NARRATION = EV / "narration-capitulo.wav"
BED = EV / "musica-capitulo.wav"


def run(cmd: list) -> str:
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({r.returncode}): {' '.join(map(str, cmd))}\n{r.stderr[-1500:]}")
    return r.stderr + r.stdout


def loudnorm_stats(path: Path) -> dict:
    err = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
               "loudnorm=print_format=json", "-f", "null", "-"])
    for opening in range(len(err) - 1, -1, -1):
        if err[opening] == "{":
            try:
                stats = json.loads(err[opening:err.rfind("}") + 1])
            except json.JSONDecodeError:
                continue
            if "input_i" in stats and "input_tp" in stats:
                return {"lufs": float(stats["input_i"]),
                        "true_peak_dbtp": float(stats["input_tp"])}
    raise SystemExit(f"loudnorm printed no stats for {path}")


def rms_dbfs(path: Path) -> float:
    err = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "astats",
               "-f", "null", "-"])
    # overall (not per-channel) RMS level: the "Overall" astats block
    block = err.split("Overall")[1] if "Overall" in err else err
    for line in block.splitlines():
        if "RMS level dB:" in line:
            return float(line.split("RMS level dB:")[1].strip())
    raise SystemExit(f"astats printed no RMS for {path}")


def wav_info(path: Path) -> dict:
    err = run(["ffprobe", "-v", "error", "-show_entries",
               "stream=codec_name,sample_rate,channels", "-show_entries",
               "format=duration,size", "-of", "json", str(path)])
    data = json.loads(err)
    stream = data["streams"][0]
    return {"duration_s": float(data["format"]["duration"]),
            "size_bytes": int(data["format"]["size"]),
            "codec": stream["codec_name"], "sample_rate": int(stream["sample_rate"]),
            "channels": stream["channels"]}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    meta = json.loads((S4 / "cues.json").read_text(encoding="utf-8"))
    doc = json.loads((S4 / "groups.json").read_text(encoding="utf-8"))
    groups = {g["id"]: g for g in doc["groups"]}

    print(f"{'cue':>4} {'type':<14} {'seed':>5} {'lines':>9} {'span_s':>7} "
          f"{'dur_s':>6} {'rms_raw':>8} {'rms_matched':>11} {'lufs_raw':>9} {'lufs_m':>7}")
    cues_out = []
    for cue in sorted(meta, key=lambda e: e["group"]):
        g = groups[cue["group"]]
        raw = CUES_DIR / cue["file"]
        matched = MATCHED_DIR / cue["file"]
        rms_raw = rms_dbfs(raw)
        rms_matched = rms_dbfs(matched)
        lufs_raw = loudnorm_stats(raw)["lufs"]
        lufs_m = loudnorm_stats(matched)["lufs"]
        cues_out.append({
            "group": cue["group"], "type": cue["type"], "seed": cue["seed"],
            "lines": cue["lines"], "span_s": cue["span_s"],
            "span_duration_s": cue["span_duration_s"],
            "duration_param_s": cue["duration_param_s"],
            "rms_raw_dbfs": round(rms_raw, 2),
            "rms_matched_dbfs": round(rms_matched, 2),
            "lufs_raw": round(lufs_raw, 2), "lufs_matched": round(lufs_m, 2),
            "applied_gain_db": cue.get("applied_gain_db"),
            "file": cue["file"],
        })
        print(f"{cue['group']:>4} {cue['type']:<14} {cue['seed']:>5} "
              f"{cue['lines'][0]:>4}-{cue['lines'][1]:<4} "
              f"{cue['span_duration_s']:>7.1f} {cue['duration_param_s']:>6} "
              f"{rms_raw:>8.2f} {rms_matched:>11.2f} {lufs_raw:>9.2f} {lufs_m:>7.2f}")

    bed = wav_info(BED)
    narr = wav_info(NARRATION)
    bed_loud = loudnorm_stats(BED)
    delta = bed["duration_s"] - narr["duration_s"]
    print()
    print(f"bed: {bed['duration_s']:.6f}s ({bed['size_bytes']:,} B) "
          f"{bed['codec']} {bed['sample_rate']} Hz {bed['channels']}ch")
    print(f"narration: {narr['duration_s']:.6f}s — delta {delta:+.6f}s")
    print(f"bed loudness: {bed_loud['lufs']:.2f} LUFS integrated, "
          f"TP {bed_loud['true_peak_dbtp']:.2f} dBTP")
    print(f"bed sha256: {sha256(BED)}")

    out = {"cues": cues_out,
           "bed": {**bed, "integrated_lufs": round(bed_loud["lufs"], 2),
                   "true_peak_dbtp": round(bed_loud["true_peak_dbtp"], 2),
                   "sha256": sha256(BED)},
           "narration": narr, "duration_delta_s": round(delta, 6),
           "group_count": doc["group_count"]}
    (S4 / "measure.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {S4 / 'measure.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())