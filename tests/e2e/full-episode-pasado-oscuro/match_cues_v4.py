#!/usr/bin/env python3
"""Loudness-match the v4 ACE cues to a common target BEFORE ducking (T3).

Each raw cue in evidence/v4/cues/ is measured with ffmpeg `loudnorm`
(gated integrated LUFS + true peak), then a CONSTANT gain moves it to
the common target (-18 LUFS, the voice-forge convention `music_mix.py`
normalises mixes to), guarded by a lookahead limiter at -1.0 dBTP so
the match can never push a peak over the ceiling. Gains and
before/after loudness are recorded into evidence/v4/cues.json;
matched files land in evidence/v4/cues-matched/ (raw cues untouched).
Constant gain only — no dynamic loudnorm processing, so each cue's
internal dynamics stay exactly as generated.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV4 = HERE / "evidence" / "v4"
TARGET_LUFS = -18.0
CEILING_DBLIN = 10 ** (-1.0 / 20)


def loudnorm_measure(path: Path) -> dict:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    for opening in range(len(r.stderr) - 1, -1, -1):
        if r.stderr[opening] == "{":
            try:
                stats = json.loads(r.stderr[opening:r.stderr.rfind("}") + 1])
            except json.JSONDecodeError:
                continue
            if "input_i" in stats and "input_tp" in stats:
                return {"lufs": float(stats["input_i"]), "true_peak_dbtp": float(stats["input_tp"])}
    raise SystemExit(f"loudnorm printed no stats for {path}: {r.stderr[-500:]}")


def main() -> int:
    meta = json.loads((EV4 / "cues.json").read_text(encoding="utf-8"))
    out_dir = EV4 / "cues-matched"
    out_dir.mkdir(parents=True, exist_ok=True)
    for cue in meta:
        src = EV4 / "cues" / cue["file"]
        before = loudnorm_measure(src)
        gain_db = TARGET_LUFS - before["lufs"]
        # Constant gain; the limiter caps at -1 dBTP if the gain would breach it.
        gain_lin = 10 ** (gain_db / 20)
        dst = out_dir / cue["file"]
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
             f"volume={gain_lin:.6f},alimiter=limit={CEILING_DBLIN:.6f}:attack=1:release=50:level=false:latency=true",
             "-c:a", "pcm_s16le", str(dst)], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"gain render failed for {cue['file']}: {r.stderr[-500:]}")
        after = loudnorm_measure(dst)
        cue["loudness_before"] = before
        cue["applied_gain_db"] = round(gain_db, 2)
        cue["loudness_after"] = after
        cue["matched_file"] = f"cues-matched/{cue['file']}"
        print(f"cue{cue['group']} {cue['type']}: {before['lufs']:.2f} LUFS "
              f"TP {before['true_peak_dbtp']:.2f} -> gain {gain_db:+.2f} dB -> "
              f"{after['lufs']:.2f} LUFS TP {after['true_peak_dbtp']:.2f}")
    (EV4 / "cues.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                   encoding="utf-8")
    print(f"target {TARGET_LUFS} LUFS (constant gain, -1.0 dBTP limiter); wrote {EV4 / 'cues.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
