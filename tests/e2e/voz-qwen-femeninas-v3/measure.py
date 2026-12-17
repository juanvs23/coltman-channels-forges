#!/usr/bin/env python3
"""Final measurements for the Qwen3-TTS VoiceDesign feminine dark/grave pass (v3).

Same method as tests/e2e/voz-qwen-femeninas-v2/measure.py: F0 (librosa pyin,
50-400 Hz, 22050 Hz mono), robust span = p90-p10 of voiced frames >= 80 Hz,
spectral centroid, articulation wpm (faster-whisper small es CPU int8, word
timestamps; speech_sec = span minus inter-word gaps > 0.25 s), and ASR word
coverage of the 3 test lines (difflib.SequenceMatcher(autojunk=False) over
normalized tokens).

New in this pass vs v2:
- the DARKNESS target: spectral centroid ~1800 Hz (darker than the male
  reference ~2200 and than qf-7's 2353). centroid_gap_vs_target is reported.
- the GRAVE-but-FEMALE target band: F0 150-185 Hz (deeper than qf-7's 193, but
  NOT <150, where qf-1's 107 Hz read masculine). f0_in_target_band is reported.
- anchors for qf-7 / qf-2 / the reference character, cited not re-measured.

Scope: whichever designs/renders exist under evidence/ are measured (auto
detected) — promote/narrate a slug and it appears here; skip one and it does not.

Run: /mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python measure.py
"""
import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence"

LINES = [
    "Castillo de Csejte. Mil seiscientos diez. La condesa recibe a una joven, y esa joven no sale nunca.",
    "Dicen que se baña en la sangre de las muchachas, para no envejecer. Eso lo cuenta el pueblo.",
    "¿Qué fue esa mujer de verdad? ¿La condesa de Csejte, o la vampiresa?",
]

# Operator register bands (v2-defined). The v3 target band 150-185 straddles
# LOW-MID (150-170, borderline) and SWEET-SPOT (170-250); both reported honestly.
BANDS = [
    (0, 150, "MASCULINE-READING"),
    (150, 170, "LOW-MID (borderline)"),
    (170, 250, "SWEET-SPOT"),
    (250, 280, "HIGH-MID (borderline)"),
    (280, 10**9, "SHRILL"),
]

TARGET_CENTROID = 1800.0
TARGET_F0_LO, TARGET_F0_HI = 150.0, 185.0


def flag(hz):
    if hz is None:
        return None
    for lo, hi, name in BANDS:
        if lo <= hz < hi:
            return name
    return None


# Anchors (cited, not re-measured): reference character = voz-canal-v2 README T1;
# current channel voice = storyteller_grave; v2 feminine sweet-spot pass =
# voz-qwen-femeninas-v2 (qf-7 darkest at 2353, qf-2 flat at 2587); v1 masculine
# read = qf-1 107 Hz.
ANCHORS = {
    "reference": {
        "f0_median_hz": 79.0,
        "f0_range_semitones_p90_p10": 11.0,
        "spectral_centroid_mean_hz": 2200.0,
        "voiced_ratio": 0.76,
        "note": "male reference character (voz-canal-v2 README T1)",
    },
    "current_voice": {
        "slug": "storyteller_grave",
        "f0_median_hz": 94.4,
        "f0_range_semitones_p90_p10": 6.5,
        "spectral_centroid_mean_hz": 2359.0,
        "voiced_ratio": 0.64,
    },
    "v2_feminine_qwen_femeninas_v2": {
        "qf-7": {"f0_median_hz": 193.2, "robust_span_st": 5.6, "centroid_hz": 2353, "wpm": 184.3, "voiced_ratio": 0.650, "coverage_strict": 0.837, "note": "v2 warmest/darkest, operator liked it"},
        "qf-2_v1": {"f0_median_hz": 183.4, "robust_span_st": 5.5, "centroid_hz": 2587, "wpm": 158.8, "voiced_ratio": 0.584, "coverage_strict": 0.857, "note": "v1 female but emotionally flat"},
        "qf-1_v1": {"f0_median_hz": 107.2, "centroid_hz": 2745, "note": "v1 reads MALE (too deep) — the zone to avoid"},
    },
}


def norm(s):
    s = s.lower()
    s = re.sub(r"[.,;:¿?¡!()«»\"'’‘—–\-]", "", s)
    return [t for t in s.split() if t]


def coverage(script, heard):
    a, b = norm(script), norm(heard)
    m = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    matched = sum(block.size for block in m.get_matching_blocks())
    return matched, len(a), (matched / len(a) if a else 0.0)


def f0_stats(path):
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=22050, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
    v = f0[voiced] if f0 is not None else np.array([])
    v = v[~np.isnan(v)] if len(v) else v
    v80 = v[v >= 80]
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    med = round(float(np.median(v)), 1) if len(v) else None
    return {
        "f0_median_hz": med,
        "f0_p10_hz": round(float(np.percentile(v, 10)), 1) if len(v) else None,
        "f0_p90_hz": round(float(np.percentile(v, 90)), 1) if len(v) else None,
        "f0_range_semitones_p90_p10": (
            round(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2) if len(v) else None
        ),
        "robust_span_st_80hz": (
            round(12 * np.log2(np.percentile(v80, 90) / np.percentile(v80, 10)), 2) if len(v80) else None
        ),
        "voiced_ratio": round(float(voiced.mean()), 3) if len(voiced) else None,
        "spectral_centroid_mean_hz": round(cent, 0),
        "centroid_gap_vs_target": round(cent - TARGET_CENTROID, 0),
        "f0_in_target_band": bool(med is not None and TARGET_F0_LO <= med <= TARGET_F0_HI),
        "register_flag": flag(med),
    }


def detect_slugs():
    designs = sorted(p.stem for p in (EV / "designs").glob("*.wav")) if (EV / "designs").is_dir() else []
    narrated = sorted(p.stem for p in (EV / "renders").glob("*.wav")) if (EV / "renders").is_dir() else []
    return designs, narrated


def main():
    import numpy as np  # noqa: F401  (kept for parity with v2 import surface)
    from faster_whisper import WhisperModel

    designs, narrated = detect_slugs()
    out = {
        "targets": {"centroid_hz": TARGET_CENTROID, "f0_band_hz": [TARGET_F0_LO, TARGET_F0_HI]},
        "anchors": ANCHORS,
        "bands": {name: [lo, hi] for lo, hi, name in BANDS if hi < 10**9},
        "designs": {},
        "narrated": {},
    }

    if designs:
        model = WhisperModel("small", device="cpu", compute_type="int8")
    else:
        model = None

    for s in designs:
        st = f0_stats(EV / "designs" / f"{s}.wav")
        out["designs"][s] = st
        print(json.dumps({f"design {s}": st}, ensure_ascii=False), flush=True)

    for s in narrated:
        entry = {}
        lines_out = []
        tot_m = tot_n = tot_words = 0
        tot_speech = 0.0
        for i, script in enumerate(LINES):
            frag = EV / "renders" / s / f"line-{i:04d}.wav"
            if not frag.exists():
                continue
            segs, _ = model.transcribe(str(frag), language="es", word_timestamps=True, vad_filter=False)
            words = []
            heard = []
            for seg in segs:
                heard.append(seg.text)
                for wd in (seg.words or []):
                    words.append((wd.start, wd.end))
            gaps = [words[j + 1][0] - words[j][1] for j in range(len(words) - 1)]
            speech = (words[-1][1] - words[0][0] - sum(g for g in gaps if g > 0.25)) if words else 0.0
            m, n, cov = coverage(script, " ".join(heard))
            tot_m += m
            tot_n += n
            tot_words += len(words)
            tot_speech += speech
            lines_out.append({
                "line": i,
                "coverage": round(cov, 3),
                "words_heard": len(words),
                "speech_sec": round(speech, 2),
                "wpm_articulation": round(len(words) / speech * 60, 1) if speech else None,
                "heard": " ".join(heard).strip(),
                "f0": f0_stats(frag),
            })
        entry["lines"] = lines_out
        entry["coverage_total"] = round(tot_m / tot_n, 3) if tot_n else None
        entry["pickable"] = bool(tot_n and tot_m / tot_n >= 0.90)
        entry["wpm_articulation_total"] = round(tot_words / tot_speech * 60, 1) if tot_speech else None
        entry["render_joined"] = f0_stats(EV / "renders" / f"{s}.wav")
        med = entry["render_joined"]["f0_median_hz"]
        entry["register_flag"] = flag(med)
        entry["depth_gap_vs_reference_hz"] = round(med - ANCHORS["reference"]["f0_median_hz"], 1) if med else None
        out["narrated"][s] = entry
        print(json.dumps({f"narrated {s}": entry}, ensure_ascii=False), flush=True)

    (EV / "candidates-measured.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("WROTE", EV / "candidates-measured.json")


if __name__ == "__main__":
    sys.exit(main())