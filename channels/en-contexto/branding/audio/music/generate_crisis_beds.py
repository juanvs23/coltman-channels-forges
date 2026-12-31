"""Generate 2 STRONG epic cinematic conflict/war crisis beds (60 s) for En Contexto.

Uses /mnt/1TB/IA/ace-step-mcp lifecycle cleanly:
  start -> warm -> generate x2 -> normalize to -18 LUFS-I -> stop (verify VRAM freed).
"""

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, "/mnt/1TB/IA/ace-step-mcp")
import backend  # type: ignore
import pipeline  # type: ignore

OUT_DIR = Path(__file__).resolve().parent
SAMPLES = [
    {
        "slug": "epica-crisis-a",
        "out": OUT_DIR / "epica-crisis-a-60s.wav",
        "bpm": 96,
        "key_scale": "D minor",
        "duration": 60,
        "prompt": (
            "strong epic dark cinematic war march underscore, intense geopolitical conflict documentary music, "
            "heavy pounding taiko war drums and deep booming timpani, fierce driving low string staccato ostinato, "
            "bold powerful low brass horn swells and dramatic hits, serious imposing urgency from the very first second, "
            "tense dark dramatic orchestra, high impact news crisis energy, "
            "instrumental orchestral music only, no vocals, no lyrics, no soft ambient pads, "
            "no electronic chill beat, no cheerful major triumph, no pop"
        ),
    },
    {
        "slug": "epica-crisis-b",
        "out": OUT_DIR / "epica-crisis-b-60s.wav",
        "bpm": 108,
        "key_scale": "C minor",
        "duration": 60,
        "prompt": (
            "powerful urgent epic orchestral crisis underscore, dramatic breaking war news documentary tension, "
            "relentless heavy cinematic percussion hits and rhythmic snare march, aggressive fast string ensemble ostinato, "
            "soaring tense violin motif over dark massive brass stabs, sub-bass cinematic weight, "
            "strong commanding energy right from the start, serious high-stakes atmosphere, "
            "instrumental background music only, no vocals, no lyrics, no soft synth chill, "
            "no upbeat happy fanfare, no acoustic guitar"
        ),
    },
]


def normalize_to_lufs(src: Path, dst: Path, target_lufs: float = -18.0) -> dict:
    p = subprocess.run(
        ["ffmpeg", "-i", str(src), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    lufs = None
    for line in p.stderr.splitlines():
        if "I:" in line and "LUFS" in line:
            parts = line.split("I:")[1].strip().split()
            try:
                lufs = float(parts[0])
            except ValueError:
                pass
    if lufs is None:
        shutil.copy2(src, dst)
        return {"measured_lufs": None, "applied_gain_db": 0.0}
    gain = round(target_lufs - lufs, 2)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src),
            "-af", f"volume={gain}dB,alimiter=limit=0.891:level=disabled",
            "-ar", "48000", "-ac", "2", str(dst),
        ],
        capture_output=True, check=True,
    )
    return {"measured_lufs": lufs, "applied_gain_db": gain, "target_lufs": target_lufs}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove rejected soft march samples
    for old in ("marcha-crisis-a-60s.wav", "marcha-crisis-b-60s.wav"):
        p = OUT_DIR / old
        if p.exists():
            p.unlink()

    print("[1/4] Starting ACE-Step backend...")
    print(json.dumps(backend.start(), indent=2, default=str))
    try:
        print("[2/4] Warming models...")
        print(json.dumps(backend.warm(), indent=2, default=str))

        results = []
        for s in SAMPLES:
            print(f"[3/4] Generating {s['slug']} ({s['bpm']} BPM, {s['key_scale']})...")
            t0 = time.monotonic()
            res = pipeline.generate(
                prompt=s["prompt"],
                lyrics="",
                duration=s["duration"],
                vocal_language="en",
                bpm=s["bpm"],
                key_scale=s["key_scale"],
                audio_format="wav",
                save_to_library=True,
                postprocess_enabled=True,
            )
            elapsed = round(time.monotonic() - t0, 1)
            item = (res.get("songs") or res.get("items") or res.get("results") or [res])[0] if isinstance(res, dict) else {}
            lib_wav = Path(item.get("audio_file") or item.get("audio_path") or item.get("file") or item.get("path") or "")
            if not lib_wav.is_file():
                raise RuntimeError(f"Unexpected pipeline result: {res}")
            norm = normalize_to_lufs(lib_wav, s["out"], -18.0)
            results.append({
                "slug": s["slug"],
                "bpm": s["bpm"],
                "key_scale": s["key_scale"],
                "duration": s["duration"],
                "elapsed_s": elapsed,
                "library_wav": str(lib_wav),
                "copied_wav": str(s["out"]),
                "normalization": norm,
                "prompt": s["prompt"],
            })
            print(f"  -> {s['out'].name} in {elapsed}s (gain {norm['applied_gain_db']} dB)")

        (OUT_DIR / "manifest-crisis.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    finally:
        print("[4/4] Stopping ACE-Step backend and verifying VRAM freed...")
        print(json.dumps(backend.stop(), indent=2, default=str))


if __name__ == "__main__":
    main()
