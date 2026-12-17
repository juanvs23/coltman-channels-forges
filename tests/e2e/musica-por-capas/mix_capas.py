#!/usr/bin/env python3
"""Mix the layered cues under the Black Death narration, per act.

For each act span of tests/e2e/prueba-actos-v2/evidence/mini-episodio.wav:
extract the span, lay its cue under it with tools/music_mix.py at the
channel's declared bed depth (--duck-db 4 = bed_db -4) and the profile's
ducking envelope (attack 15 / release 600). Every cue is >= its span, so no
loop seam occurs. Then concatenate the act mixes into one full-episode
listening artifact and measure everything independently (duration, LUFS-I,
true peak via ffmpeg ebur128 — the tool's own report is not the evidence).

Run AFTER ace_capas_demo.py: python3 mix_capas.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # tests/e2e/musica-por-capas -> repo root
NARRATION = ROOT / "tests/e2e/prueba-actos-v2/evidence/mini-episodio.wav"
CUES = HERE / "evidence/music"
MIXES = HERE / "evidence/mixes"
MUSIC_MIX = ROOT / "tools/music_mix.py"

# Act spans from the delivered structure map (prueba-actos-v2 README);
# joined timeline = fragment speech + authored pauses, contiguous.
ACTS = [
    ("prologo", 0.0, 67.6, "capa-1-prologo-impacto.wav"),
    ("act1-contexto", 67.6, 218.0, "capa-2-act1-contexto.wav"),
    ("act2-escalada", 218.0, 366.7, "capa-3-act2-escalada.wav"),
    ("act3-revelacion", 366.7, 453.3, "capa-4-act3-revelacion.wav"),
    ("act3-giro", 453.3, 560.2, "capa-5-act3-giro.wav"),
    ("epilogo", 560.2, 688.5, "capa-6-epilogo-cierre.wav"),
]

DUCK_DB = "6"          # profile bed_db: -6 (positive convention) — duck target
                       # = voice - 6.02 dB = 50% of the voice (20*log10(0.5)),
                       # the operator's bed rule of 2026-12-17 (v2).
ATTACK_MS = "15"       # profile audio.ducking.attack
RELEASE_MS = "600"     # profile audio.ducking.release
RATIO = "5.0"          # profile audio.ducking.ratio (tool default is 10; the
                       # channel declares 5 — pass it, the tool accepts it)
GAIN_DB = "-10.46"     # profile audio.music.music_gain_db — operator rule
                       # 2026-12-17 (v2, MANDATORY): the bed must sit 50%
                       # below the voice AT ANY MOMENT. Static gain on the
                       # whole bed (x0.5 of the previous -4.44 rule, applied
                       # before ducking, pauses included) so the bed lands
                       # ~0.23x the voice — under the 50% ceiling with margin.


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def measure(path: Path) -> dict:
    """Independent measurement: duration + ebur128 integrated/true peak.

    Parse ONLY the ebur128 Summary block: per-frame lines carry their own
    `I:` values (early frames read -70.0 LUFS, the silence floor), so an
    unanchored search grabs those instead of the integrated loudness.
    ebur128 labels its true-peak output `dBFS` (it is the true-peak meter).
    """
    dur = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)])
    e = run(["ffmpeg", "-nostats", "-i", str(path),
             "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    summary = e.stderr
    m = re.search(r"Summary:.*?I:\s*([-0-9.]+)\s*LUFS", summary, re.DOTALL)
    integrated = m.group(1) if m else None
    m = re.search(r"True peak:\s*Peak:\s*([-0-9.]+)\s*dBFS", summary)
    peak = m.group(1) if m else None
    return {
        "duration_s": float(dur.stdout.strip()) if dur.stdout.strip() else None,
        "integrated_lufs": integrated,
        "true_peak_dbfs": peak,
    }


def main():
    if not NARRATION.is_file():
        sys.exit(f"narration missing: {NARRATION}")
    MIXES.mkdir(parents=True, exist_ok=True)
    report: dict = {"duck_db": DUCK_DB, "attack_ms": ATTACK_MS,
                    "release_ms": RELEASE_MS, "ratio": RATIO,
                    "music_gain_db": GAIN_DB, "acts": {}}
    concat_list = MIXES / "concat.txt"
    lines = []
    for name, start, end, cue in ACTS:
        cue_path = CUES / cue
        if not cue_path.is_file():
            sys.exit(f"cue missing: {cue_path} (run ace_capas_demo.py first)")
        span = MIXES / f"span-{name}.wav"
        mix = MIXES / f"capa-mix-{name}.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-i", str(NARRATION),
                 "-ss", f"{start}", "-to", f"{end}", "-c", "copy", str(span)])
        if r.returncode != 0:
            sys.exit(f"span extraction failed for {name}: {r.stderr[:400]}")
        m = run([sys.executable, str(MUSIC_MIX),
                 "--music", str(cue_path), "--narration", str(span),
                 "--out", str(mix), "--duck-db", DUCK_DB,
                 "--duck-attack-ms", ATTACK_MS,
                 "--duck-release-ms", RELEASE_MS,
                 "--duck-ratio", RATIO,
                 "--music-gain-db", GAIN_DB])
        entry = {"cue": cue, "span_s": round(end - start, 1),
                 "mix_stderr": m.stderr[-1200:], "measurement": None}
        if m.returncode != 0:
            entry["error"] = m.stderr[-800:]
            sys.stderr.write(f"MIX FAILED {name}: {m.stderr[-400:]}\n")
        else:
            entry["measurement"] = measure(mix)
            lines.append(f"file '{mix}'")
        report["acts"][name] = entry
        print(f"mixed {name} ({end - start:.1f}s span) -> {mix.name}",
              flush=True)

    if lines:
        concat_list.write_text("\n".join(lines) + "\n")
        full = MIXES / "mini-episodio-capas.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(concat_list), "-c", "copy", str(full)])
        report["full_episode"] = {
            "path": str(full),
            "ok": r.returncode == 0,
            "measurement": measure(full) if r.returncode == 0 else None,
        }
        concat_list.unlink()  # byproduct, regenerated every run
        print("concatenated:", full.name, flush=True)

    out = HERE / "evidence" / "mix-capas-results.json"
    out.write_text(json.dumps(report, indent=1)[:60000])
    print("report:", out)


if __name__ == "__main__":
    main()