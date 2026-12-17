#!/usr/bin/env python3
"""Join the new-voice fragments, recompute act spans, mix under the cues.

Run AFTER the fragments render finished:
  1. `voice-forge join` the fragments manifest into the full narration
     (authored pauses, -18 LUFS).
  2. Recompute the act spans from the NEW manifest with the allocation rule
     verified against the old one (span = sum of duration + pause_after for
     every line in the act, trailing pause included; the episode's last line
     contributes duration only). The old rule reproduced the published spans
     67.6/150.4/148.7/86.6/106.9/128.3 exactly.
  3. Check cue coverage (every span <= its cue duration; overages are
     reported, never silently looped — a longer cue is a decision).
  4. Mix each act span under its approved cue at the bed rule v2
     (--duck-db 6, --music-gain-db -10.46, attack 15 / release 600 /
     ratio 5.0), concatenate, and measure independently (ebur128).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # tests/e2e/episodio-qw-musica -> repo root
VF = Path("/mnt/1TB/IA/voice-forge")
EV = HERE / "evidence"
MANIFEST = EV / "fragments" / "manifest.json"
NARRATION = EV / "episodio-qw.wav"
MIXES = EV / "mixes"
# The episode carries its own cues (workers/music.md: episode inputs live
# with the episode): the two approved originals copied over + the four
# longer re-draws from ace_regen.py (same approved captions).
CUES = EV / "music"

# Act boundaries by 1-based line numbers (prueba-actos-v2 structure map).
# Durations are the cue files this episode carries (four re-drawn longer
# under the new voice's spans; two unchanged approved cues).
ACTS = [
    ("prologo", 1, 8, "capa-1-prologo-impacto.wav", 70),
    ("act1-contexto", 9, 26, "capa-2-act1-contexto.wav", 160),
    ("act2-escalada", 27, 44, "capa-3-act2-escalada.wav", 160),
    ("act3-revelacion", 45, 54, "capa-4-act3-revelacion.wav", 100),
    ("act3-giro", 55, 66, "capa-5-act3-giro.wav", 110),
    ("epilogo", 67, 82, "capa-6-epilogo-cierre.wav", 145),
]

DUCK_DB, ATTACK_MS, RELEASE_MS, RATIO = "6", "15", "600", "5.0"
GAIN_DB = "-10.46"  # bed rule v2: 50% below the voice at any moment
MUSIC_MIX = ROOT / "tools/music_mix.py"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def measure(path: Path) -> dict:
    dur = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "csv=p=0", str(path)])
    e = run(["ffmpeg", "-nostats", "-i", str(path),
             "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    m = re.search(r"Summary:.*?I:\s*([-0-9.]+)\s*LUFS", e.stderr, re.DOTALL)
    p = re.search(r"True peak:\s*Peak:\s*([-0-9.]+)\s*dBFS", e.stderr)
    return {
        "duration_s": float(dur.stdout.strip()) if dur.stdout.strip() else None,
        "integrated_lufs": m.group(1) if m else None,
        "true_peak_dbfs": p.group(1) if p else None,
    }


def main():
    if not MANIFEST.is_file():
        sys.exit(f"manifest missing: {MANIFEST} (render first)")
    fr = json.loads(MANIFEST.read_text())["fragments"]
    n_lines = len(fr)
    voices = sorted({f["voice"] for f in fr})
    print(f"manifest: {n_lines} fragments, voices: {voices}")
    if voices != ["narrador-qw-a"]:
        sys.exit(f"unexpected voices in manifest: {voices}")

    # 1. join
    if not NARRATION.is_file():
        j = run(["uv", "run", "voice-forge", "join", str(MANIFEST),
                 "--out", str(NARRATION), "--lufs", "-18"], cwd=str(VF))
        if j.returncode != 0:
            sys.exit(f"join failed: {j.stderr[-800:]}")
        print("joined:", NARRATION.name, measure(NARRATION))

    # 2. act spans — rule A, verified against the old manifest (it reproduced
    # the published spans exactly): every line contributes duration + its
    # trailing pause; the episode's LAST line contributes duration only
    # (its pause_after_ms is 0, subtracted defensively).
    spans = []
    for name, a, b, cue, cue_dur in ACTS:
        seg = fr[a - 1:b]
        span = sum(f["duration_s"] + f["pause_after_ms"] / 1000 for f in seg)
        if b == n_lines:
            span -= fr[-1]["pause_after_ms"] / 1000
        spans.append((name, span, cue, cue_dur))
    total = sum(s for _, s, _, _ in spans)
    print(f"spans: {[(n, round(s, 1)) for n, s, _, _ in spans]}  total={total:.1f}s")

    # 3. cue coverage
    over = [(n, round(s, 1), d) for n, s, _, d in spans if s > d]
    if over:
        print("COVERAGE OVERAGES (span > cue):", over)
        print("=> a longer cue is a decision; not auto-regenerated.")

    # 4. per-act mixes + concat
    MIXES.mkdir(parents=True, exist_ok=True)
    report = {"duck_db": DUCK_DB, "music_gain_db": GAIN_DB,
              "attack_ms": ATTACK_MS, "release_ms": RELEASE_MS,
              "ratio": RATIO, "narration": measure(NARRATION),
              "total_speech_s": round(total, 1), "acts": {}}
    cursor = 0.0
    lines = []
    for name, span, cue, _ in spans:
        cue_path = CUES / cue
        if not cue_path.is_file():
            sys.exit(f"cue missing: {cue_path}")
        start, end = cursor, cursor + span
        cursor = end
        span_wav = MIXES / f"span-{name}.wav"
        mix = MIXES / f"episodio-mix-{name}.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-i", str(NARRATION),
                 "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-c", "copy",
                 str(span_wav)])
        if r.returncode != 0:
            sys.exit(f"span extraction failed for {name}: {r.stderr[:400]}")
        m = run([sys.executable, str(MUSIC_MIX),
                 "--music", str(cue_path), "--narration", str(span_wav),
                 "--out", str(mix), "--duck-db", DUCK_DB,
                 "--duck-attack-ms", ATTACK_MS,
                 "--duck-release-ms", RELEASE_MS,
                 "--duck-ratio", RATIO, "--music-gain-db", GAIN_DB])
        entry = {"cue": cue, "span_s": round(span, 1),
                 "mix_stderr": m.stderr[-900:], "measurement": None}
        if m.returncode != 0:
            entry["error"] = m.stderr[-600:]
            sys.stderr.write(f"MIX FAILED {name}: {m.stderr[-300:]}\n")
        else:
            entry["measurement"] = measure(mix)
            lines.append(f"file '{mix}'")
        report["acts"][name] = entry
        print(f"mixed {name} ({span:.1f}s) -> {mix.name}", flush=True)

    if lines:
        cl = MIXES / "concat.txt"
        cl.write_text("\n".join(lines) + "\n")
        full = MIXES / "episodio-qw-musica.wav"
        r = run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(cl), "-c", "copy", str(full)])
        report["full_episode"] = {
            "path": str(full), "ok": r.returncode == 0,
            "measurement": measure(full) if r.returncode == 0 else None,
        }
        cl.unlink()
        print("concatenated:", full.name, flush=True)

    out = EV / "join-mix-results.json"
    out.write_text(json.dumps(report, indent=1)[:60000])
    print("report:", out)


if __name__ == "__main__":
    main()