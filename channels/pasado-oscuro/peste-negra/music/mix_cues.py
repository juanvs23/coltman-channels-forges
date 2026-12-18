#!/usr/bin/env python3
"""Mix the seven La Peste Negra cues under the narration, per emotional moment.

Run AFTER generate_cues.py: python3 mix_cues.py

The narration (narracion-peste-negra.wav, 1955.58 s joined) is already joined.
This lays each cue under its act/scene span at bed rule v2 (--duck-db 6
--music-gain-db -10.46, attack 15 / release 600 / ratio 5.0 — the bed sits 50%
below the voice at any moment). Every cue is >= its span, so no loop seam.
Act 3 mixes as three moments (escalation / reveal / turn) at its declared
scene functions. Per-moment mixes concatenate into the full-episode bed;
everything is measured independently (ebur128).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # the episode's music/
PESTE = HERE.parent                             # channels/pasado-oscuro/peste-negra
# Repo root by marker walk-up, not by depth: a parents[N] index breaks
# silently when the episode folder moves (this class of defect is why).
ROOT = next(p for p in (PESTE, *PESTE.parents) if (p / "AGENTS.md").is_file())
NARRATION = PESTE / "narracion-peste-negra.wav"
MANIFEST = PESTE / "fragments" / "manifest.json"
CUES = HERE
MIXES = PESTE / "mixes"
MUSIC_MIX = ROOT / "tools" / "music_mix.py"

# Seven moments — (name, 0-based first line, 0-based last line, cue file).
# Act 3 splits at its declared scene functions in segmented-acto3.yaml:
# escalation (lines 1-28 of the act), reveal (29-44), turn (45-52).
MOMENTS = [
    ("prologo",          0,   22, "capa-1-prologo-impacto.wav"),
    ("act1-contexto",   23,   73, "capa-2-act1-contexto.wav"),
    ("act2-escalada",   74,  124, "capa-3-act2-escalada.wav"),
    ("act3-escalada",  125,  152, "capa-4-act3-escalada.wav"),
    ("act3-revelacion", 153, 168, "capa-5-act3-revelacion.wav"),
    ("act3-giro",       169, 176, "capa-6-act3-giro.wav"),
    ("epilogo",         177, 227, "capa-7-epilogo-cierre.wav"),
]

DUCK_DB, ATTACK_MS, RELEASE_MS, RATIO = "6", "15", "600", "5.0"
GAIN_DB = "-10.46"  # bed rule v2: 50% below the voice at any moment


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def measure(path: Path) -> dict:
    dur = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)])
    e = run(["ffmpeg", "-nostats", "-i", str(path),
             "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    m = re.search(r"Summary:.*?I:\s*([-0-9.]+)\s*LUFS", e.stderr, re.DOTALL)
    p = re.search(r"True peak:\s*Peak:\s*([-0-9.]+)\s*dBFS", e.stderr)
    return {"duration_s": float(dur.stdout.strip()) if dur.stdout.strip() else None,
            "integrated_lufs": m.group(1) if m else None,
            "true_peak_dbfs": p.group(1) if p else None}


def main():
    if not NARRATION.is_file():
        sys.exit(f"narration missing: {NARRATION}")
    if not MANIFEST.is_file():
        sys.exit(f"manifest missing: {MANIFEST}")
    fr = json.loads(MANIFEST.read_text())["fragments"]
    MIXES.mkdir(parents=True, exist_ok=True)

    report = {"duck_db": DUCK_DB, "music_gain_db": GAIN_DB, "attack_ms": ATTACK_MS,
              "release_ms": RELEASE_MS, "ratio": RATIO,
              "narration": measure(NARRATION), "moments": {}}

    cursor = 0.0
    lines = []
    for name, a, b, cue in MOMENTS:
        cue_path = CUES / cue
        if not cue_path.is_file():
            sys.exit(f"cue missing: {cue_path} (run generate_cues.py first)")
        span_s = sum(fr[i]["duration_s"] + fr[i]["pause_after_ms"] / 1000
                     for i in range(a, b + 1))
        start, end = cursor, cursor + span_s
        cursor = end
        span_wav = MIXES / f"span-{name}.wav"
        mix = MIXES / f"peste-mix-{name}.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-i", str(NARRATION),
                 "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-c", "copy",
                 str(span_wav)])
        if r.returncode != 0:
            sys.exit(f"span extraction failed for {name}: {r.stderr[:400]}")
        m = run([sys.executable, str(MUSIC_MIX),
                 "--music", str(cue_path), "--narration", str(span_wav),
                 "--out", str(mix), "--duck-db", DUCK_DB,
                 "--duck-attack-ms", ATTACK_MS, "--duck-release-ms", RELEASE_MS,
                 "--duck-ratio", RATIO, "--music-gain-db", GAIN_DB])
        entry = {"cue": cue, "lines": f"{a + 1}-{b + 1}", "span_s": round(span_s, 1),
                 "mix_stderr": m.stderr[-900:], "measurement": None}
        if m.returncode != 0:
            entry["error"] = m.stderr[-600:]
            sys.stderr.write(f"MIX FAILED {name}: {m.stderr[-300:]}\n")
        else:
            entry["measurement"] = measure(mix)
            lines.append(f"file '{mix}'")
        report["moments"][name] = entry
        print(f"mixed {name} ({span_s:.1f}s) -> {mix.name}", flush=True)

    if lines:
        cl = MIXES / "concat.txt"
        cl.write_text("\n".join(lines) + "\n")
        full = PESTE / "peste-musica.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(cl), "-c", "copy", str(full)])
        report["full_bed"] = {"path": str(full), "ok": r.returncode == 0,
                              "measurement": measure(full) if r.returncode == 0 else None}
        cl.unlink()
        print("concatenated:", full.name, flush=True)

    out = HERE / "mix-results.json"
    out.write_text(json.dumps(report, indent=1)[:60000])
    print("report:", out)


if __name__ == "__main__":
    main()
