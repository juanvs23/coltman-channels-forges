#!/usr/bin/env python3
"""Per-candidate measurements for the Qwen3-TTS VoiceDesign feminine sweet-spot pass (v2).

Same method as tests/e2e/voz-qwen-femeninas/measure.py: F0 (librosa pyin,
50-400 Hz, 22050 Hz mono), robust span = p90-p10 of voiced frames >= 80 Hz,
spectral centroid, articulation wpm (faster-whisper small es CPU int8, word
timestamps; speech_sec = span minus inter-word gaps > 0.25 s), and ASR word
coverage of the 3 test lines (difflib.SequenceMatcher(autojunk=False) over
normalized tokens, the metric of tests/e2e/prueba-prologo/asr_e.py).

Scope here:
- designed reference clips (raw Qwen preview, no derive): qf-4..qf-7.
- joined IndexTTS renders of the narrated voices: qf-4..qf-7.
- per-line F0 of every fragment (emotion-dial check).

New in this pass: the register flag the operator asked for — MASCULINE-READING
(<150 Hz), SWEET-SPOT (170-250 Hz, clearly female), SHRILL (>280 Hz) — plus
the two borderline bands between them, flagged honestly rather than folded in.

Anchors carried for the comparison table (cited, not re-measured): the
reference character (voz-canal-v2 README T1), the current channel voice
(storyteller_grave), the male Qwen renders (voz-qwen/), and the v1 feminine
passes the operator judged by ear (qf-1 107 Hz reads male, qf-2 183 Hz female
but flat, qf-3 325 Hz shrill — voz-qwen-femeninas/).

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

# Operator-defined register bands for a clearly-female, grounded voice.
BANDS = [
    (0, 150, "MASCULINE-READING"),
    (150, 170, "LOW-MID (borderline: between male zone and sweet spot)"),
    (170, 250, "SWEET-SPOT"),
    (250, 280, "HIGH-MID (borderline: between sweet spot and shrill zone)"),
    (280, 10**9, "SHRILL"),
]


def flag(hz):
    if hz is None:
        return None
    for lo, hi, name in BANDS:
        if lo <= hz < hi:
            return name
    return None


# Anchors (cited): reference = voz-canal-v2 README T1 (re-verified v3);
# current = same table's storyteller_grave column; male Qwen = tests/e2e/voz-qwen/;
# v1 feminine = tests/e2e/voz-qwen-femeninas/ + operator's ear verdicts.
ANCHORS = {
    "reference": {
        "f0_median_hz": 79.0,
        "f0_range_semitones_p90_p10": 11.0,
        "spectral_centroid_mean_hz": 2200.0,
        "voiced_ratio": 0.76,
        "note": "open/mid/late 77.6-80.3 Hz, 10.6-12.1 st, 2158-2289 Hz, 0.75-0.78 (male reference character)",
    },
    "current_voice": {
        "slug": "storyteller_grave",
        "f0_median_hz": 94.4,
        "f0_range_semitones_p90_p10": 6.5,
        "spectral_centroid_mean_hz": 2359.0,
        "voiced_ratio": 0.64,
    },
    "qwen_male_voz_qwen": {
        "qw-a": {"f0_median_hz": 89.6, "robust_span_st": 5.0, "centroid_hz": 2862, "wpm": 172.0, "voiced_ratio": 0.616, "coverage_strict": 0.857},
        "qw-c": {"f0_median_hz": 92.8, "robust_span_st": 5.2, "centroid_hz": 2638, "wpm": 210.8, "voiced_ratio": 0.315, "coverage_strict": 0.878},
    },
    "v1_feminine_qwen_femeninas": {
        "qf-1": {"f0_median_hz": 107.2, "robust_span_st": 6.0, "centroid_hz": 2745, "wpm": 168.3, "voiced_ratio": 0.684, "coverage_strict": 0.878, "operator_ear": "reads MALE (too deep)"},
        "qf-2": {"f0_median_hz": 183.4, "robust_span_st": 5.5, "centroid_hz": 2587, "wpm": 158.8, "voiced_ratio": 0.584, "coverage_strict": 0.857, "operator_ear": "sounds female but emotionally flat"},
        "qf-3": {"f0_median_hz": 324.9, "robust_span_st": 6.0, "centroid_hz": 2651, "wpm": 128.1, "voiced_ratio": 0.728, "coverage_strict": 0.878, "operator_ear": "too high / shrill"},
    },
}

DESIGNS = ["qf-4", "qf-5", "qf-6", "qf-7"]
NARRATED = ["qf-4", "qf-5", "qf-6", "qf-7"]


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
            round(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2)
            if len(v)
            else None
        ),
        "robust_span_st_80hz": (
            round(12 * np.log2(np.percentile(v80, 90) / np.percentile(v80, 10)), 2)
            if len(v80)
            else None
        ),
        "voiced_ratio": round(float(voiced.mean()), 3) if len(voiced) else None,
        "spectral_centroid_mean_hz": round(cent, 0),
        "register_flag": flag(med),
    }


def main():
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    out = {"anchors": ANCHORS, "bands": {name: [lo, hi] for lo, hi, name in BANDS if hi < 10**9},
           "designs": {}, "narrated": {}}

    for s in DESIGNS:
        st = f0_stats(EV / "designs" / f"{s}.wav")
        out["designs"][s] = st
        print(json.dumps({f"design {s}": st}, ensure_ascii=False), flush=True)

    for s in NARRATED:
        entry = {}
        lines_out = []
        tot_m = tot_n = tot_words = 0
        tot_speech = 0.0
        for i, script in enumerate(LINES):
            frag = EV / "renders" / s / f"line-{i:04d}.wav"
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
        entry["coverage_total"] = round(tot_m / tot_n, 3)
        entry["pickable"] = bool(tot_m / tot_n >= 0.90)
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