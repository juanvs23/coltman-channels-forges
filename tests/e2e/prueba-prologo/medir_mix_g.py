#!/usr/bin/env python3
"""Measure + mix example G the same way as A–F (README "Music examples" v4).

Steps (identical to examples A–F):
  1. raw integrated LUFS + true peak via ffmpeg `loudnorm` print_format=json
     (full length);
  2. first-5 s RMS (channel-average (L+R)/2 mono, numpy dBFS) of the raw cue;
  3. constant gain to −18 LUFS pre-duck: gain = round(−18 − raw_i, 2);
  4. `tools/music_mix.py --duck-db 8 --duck-attack-ms 15 --duck-release-ms 600`
     with that gain as `--music-gain-db`;
  5. measure the mix (integrated LUFS + true peak), duration and size;
  6. write evidence/ejemplos/measure_G.json (same schema as measure_F.json).

Run with the ACE venv (needs numpy + soundfile):
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python \
    medir_mix_g.py --cue cues/G-epica-estridente-raw.wav \
      --narration evidence/ejemplos/narracion-90s.wav \
      --out evidence/ejemplos/G-epica-estridente.wav
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
# <root>/tools/music_mix.py  (HERE = <root>/tests/e2e/prueba-prologo)
MUSIC_MIX = HERE.parents[2] / "tools" / "music_mix.py"


def run(cmd: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def loudnorm_itp(path: Path) -> tuple[float, float]:
    _rc, _out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                          "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    d = json.loads(m.group(0))
    return float(d["input_i"]), float(d["input_tp"])


def first5s_rms(path: Path) -> float:
    data, sr = sf.read(str(path), dtype="float32", always_2d=True)
    seg = data[: sr * 5]
    mono = (seg[:, 0] + seg[:, 1]) / 2.0
    return float(20 * np.log10(np.sqrt(np.mean(mono.astype(np.float64) ** 2)) + 1e-12))


def ffprobe_info(path: Path) -> tuple[float, int]:
    _rc, out, _err = run(["ffprobe", "-hide_banner", "-v", "error",
                          "-show_entries", "stream=duration,channels,sample_rate",
                          "-show_entries", "format=duration,size",
                          "-of", "default=noprint_wrappers=1:nokey=0", str(path)])
    dur = size = None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("duration="):
            dur = float(line.split("=", 1)[1])   # format-level value comes last
        elif line.startswith("size="):
            size = int(line.split("=", 1)[1])
    return dur, size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cue", default=str(HERE / "evidence/ejemplos/cues/G-epica-estridente-raw.wav"))
    ap.add_argument("--narration",
                    default=str(HERE / "evidence/ejemplos/narracion-90s.wav"))
    ap.add_argument("--out", default=str(HERE / "evidence/ejemplos/G-epica-estridente.wav"))
    ap.add_argument("--measure-json",
                    default=str(HERE / "evidence/ejemplos/measure_G.json"))
    args = ap.parse_args()

    cue, narration, out = Path(args.cue), Path(args.narration), Path(args.out)

    raw_i, raw_tp = loudnorm_itp(cue)
    rms_raw = first5s_rms(cue)
    gain = round(-18.0 - raw_i, 2)
    rms_gain = round(rms_raw + gain, 2)
    print(f"raw_i={raw_i} raw_tp={raw_tp} gain={gain} rms_raw={round(rms_raw,2)} "
          f"rms_gain={rms_gain}")

    mix_cmd = [sys.executable, str(MUSIC_MIX),
               "--music", str(cue), "--narration", str(narration), "--out", str(out),
               "--music-gain-db", f"{gain}", "--duck-db", "8",
               "--duck-attack-ms", "15", "--duck-release-ms", "600"]
    mix = subprocess.run(mix_cmd, capture_output=True, text=True)
    if mix.returncode != 0:
        print(f"music_mix FAILED exit={mix.returncode}\n{mix.stderr}", file=sys.stderr)
        return mix.returncode or 1
    print(mix.stderr.strip())

    mix_i, mix_tp = loudnorm_itp(out)
    dur, size = ffprobe_info(out)
    rec = {
        "raw_i": round(raw_i, 2), "raw_tp": round(raw_tp, 2),
        "gain": gain, "rms_raw": round(rms_raw, 2), "rms_gain": rms_gain,
        "mix_exit": mix.returncode, "mix_stderr": mix.stderr.strip(),
        "mix_i": round(mix_i, 2), "mix_tp": round(mix_tp, 2),
        "dur": f"{dur:.6f}", "size": size,
    }
    Path(args.measure_json).write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")
    print(f"measure_G.json -> {args.measure_json}")
    print(json.dumps(rec, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())