#!/usr/bin/env python3
"""Per-candidate measurements for the voice-music-catalog pass.

For each Ming candidate: F0 (pyin, same settings as analyze.py) and
spectral centroid on the designed reference clip; articulation wpm
(faster-whisper small, es, CPU int8, word timestamps; speech_sec =
span minus inter-word gaps > 0.25 s); and ASR word coverage of the 3
test lines — fraction of script tokens matched by a
difflib.SequenceMatcher(autojunk=False) alignment of normalized tokens
(the metric of tests/e2e/prueba-prologo/asr_e.py). A candidate is
pickable at coverage >= 0.90 over all three lines.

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


def norm(s):
    s = s.lower()
    s = re.sub(r"[.,;:¿?¡!()«»\"'’‘—–\-]", "", s)
    return [t for t in s.split() if t]


def coverage(script, heard):
    a, b = norm(script), norm(heard)
    m = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    matched = sum(block.size for block in m.get_matching_blocks())
    return matched, len(a), (matched / len(a) if a else 0.0)


def main():
    import librosa
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    out = {}
    for x in "abc":
        entry = {}
        # designed reference clip: timbre read
        y, sr = librosa.load(str(EV / "candidates" / f"cand-{x}.wav"), sr=22050, mono=True)
        f0, voiced, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
        v = f0[voiced] if f0 is not None else np.array([])
        v = v[~np.isnan(v)] if len(v) else v
        entry["ref_clip"] = {
            "f0_median_hz": round(float(np.median(v)), 1) if len(v) else None,
            "f0_p10_hz": round(float(np.percentile(v, 10)), 1) if len(v) else None,
            "f0_p90_hz": round(float(np.percentile(v, 90)), 1) if len(v) else None,
            "f0_range_semitones": round(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)), 2) if len(v) else None,
            "spectral_centroid_mean_hz": round(float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))), 0),
        }
        # rendered lines: coverage + pace per fragment
        lines_out = []
        tot_m = tot_n = 0
        tot_words = 0
        tot_speech = 0.0
        for i, script in enumerate(LINES):
            frag = EV / "renders" / f"cand-{x}" / f"line-{i:04d}.wav"
            segs, _ = model.transcribe(str(frag), language="es", word_timestamps=True, vad_filter=False)
            words = []
            heard = []
            for s in segs:
                heard.append(s.text)
                for wd in (s.words or []):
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
            })
        entry["lines"] = lines_out
        entry["coverage_total"] = round(tot_m / tot_n, 3)
        entry["pickable"] = bool(tot_m / tot_n >= 0.90)
        entry["wpm_articulation_total"] = round(tot_words / tot_speech * 60, 1) if tot_speech else None
        yr, srr = librosa.load(str(EV / "renders" / f"cand-{x}.wav"), sr=22050, mono=True)
        f0r, vr, _ = librosa.pyin(yr, fmin=50, fmax=400, sr=srr)
        vr_f = f0r[vr] if f0r is not None else np.array([])
        vr_f = vr_f[~np.isnan(vr_f)] if len(vr_f) else vr_f
        entry["render_joined"] = {
            "f0_median_hz": round(float(np.median(vr_f)), 1) if len(vr_f) else None,
            "f0_range_semitones_p90_p10": round(12 * np.log2(np.percentile(vr_f, 90) / np.percentile(vr_f, 10)), 2) if len(vr_f) else None,
        }
        out[f"cand-{x}"] = entry
        print(json.dumps({f"cand-{x}": entry}, ensure_ascii=False), flush=True)
    (EV / "candidates-measured.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("WROTE", EV / "candidates-measured.json")


if __name__ == "__main__":
    sys.exit(main())
