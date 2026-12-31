#!/usr/bin/env python3
"""Rebuild a Dato vs Dato Short v3 audio master from existing TTS fragments.

Upgrades over v2 (zero GPU re-synthesis, zero voice EQ):
  - Trims outer dead silence & faint tail blips (rms > 0.015 active gate).
  - Tightens inter-line pauses (~320-480 ms) with a clean CTA hold tail.
  - Emits `audio/words.json` (clause-aligned RMS-valley + syllable-weighted
    word timestamps) for word-by-word karaoke captions.
  - Builds a contextual dual music bed (`electronica-suave-b` <->
    `electronica-sobria`, 1.6 s equal-power crossfade on `sad`/`afraid` beats)
    plus a crisp 0.35 s dry drop right before the major reveal (`L03` stamp).
  - Re-anchors `timings.json`, `lipsync.json` (30 fps), `foley-sync.json`, and
    `sfx-cues.yaml` (incl. subtle `riser` swell into the `01/02/03` climax),
    then mixes via `tools/music_mix.py` and `tools/sfx_mix.py`.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
MUSIC_DIR = REPO_ROOT / "channels" / "dato-a-dato" / "branding" / "audio" / "music"
BRIGHT_BED = MUSIC_DIR / "electronica-suave-b-60s.wav"
SOBER_BED = MUSIC_DIR / "electronica-sobria-60s.wav"
MUSIC_MIX = REPO_ROOT / "tools" / "music_mix.py"
SFX_MIX = REPO_ROOT / "tools" / "sfx_mix.py"


def _read_wav_mono_f32(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw != 2:
        raise ValueError(f"Expected 16-bit PCM WAV at {path}, got sample width {sw}")
    data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def _write_wav_i16(path: Path, samples: np.ndarray, sr: int, stereo: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.999, 0.999)
    pcm = (clipped * 32767.0).astype("<i2")
    if stereo and pcm.ndim == 1:
        pcm = np.column_stack([pcm, pcm]).ravel()
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2 if stereo else 1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _trim_outer_silence(
    audio: np.ndarray,
    sr: int,
    rms_thresh: float = 0.015,
    win_ms: float = 20.0,
    lead_pad_ms: float = 40.0,
    trail_pad_ms: float = 90.0,
) -> tuple[np.ndarray, float, float]:
    """Trim outer dead air and faint trailing TTS artifacts using RMS gating."""
    win = max(1, int(sr * win_ms / 1000.0))
    n_win = len(audio) // win
    if n_win < 2:
        return audio, 0.0, 0.0
    framed = audio[: n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(framed * framed, axis=1))
    active = np.where(rms > rms_thresh)[0]
    if active.size == 0:
        return audio, 0.0, 0.0

    start = max(0, int(active[0]) * win - int(sr * lead_pad_ms / 1000.0))
    end = min(len(audio), (int(active[-1]) + 1) * win + int(sr * trail_pad_ms / 1000.0))
    out = audio[start:end].copy()
    fade_in = min(len(out) // 4, int(sr * 0.008))
    fade_out = min(len(out) // 4, int(sr * 0.022))
    if fade_in > 1:
        out[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    if fade_out > 1:
        out[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)
    return out, start / sr, (len(audio) - end) / sr


def _resample_linear(audio: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return audio
    ratio = sr_out / float(sr_in)
    n_out = max(1, int(round(len(audio) * ratio)))
    x_in = np.linspace(0.0, 1.0, len(audio), endpoint=False)
    x_out = np.linspace(0.0, 1.0, n_out, endpoint=False)
    return np.interp(x_out, x_in, audio).astype(np.float32)


def _estimate_word_weight(word: str) -> float:
    clean = re.sub(r"[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ0-9]", "", word)
    vowels = len(re.findall(r"[aeiouáéíóúüAEIOUÁÉÍÓÚÜ]", clean))
    base = max(1.0, vowels + 0.35 * max(0, len(clean) - vowels))
    # Slight lengthening on punctuation so active highlight holds naturally
    if word.endswith((",", ";", ":")):
        base += 0.9
    elif word.endswith((".", "!", "?")):
        base += 0.7
    return base


def _find_internal_pauses(audio: np.ndarray, sr: int, thresh_db: float = -36.0, min_s: float = 0.085) -> list[tuple[float, float]]:
    win = max(1, int(sr * 0.020))
    n_win = len(audio) // win
    if n_win < 4:
        return []
    framed = audio[: n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(framed * framed, axis=1))
    db = 20.0 * np.log10(np.maximum(1e-7, rms))
    silent = db < thresh_db
    pauses: list[tuple[float, float]] = []
    i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]:
                j += 1
            st = i * win / sr
            en = j * win / sr
            if en - st >= min_s and st > 0.12 and en < (len(audio) / sr) - 0.12:
                pauses.append((st, en))
            i = j
        else:
            i += 1
    return pauses


def _align_line_words(text: str, audio: np.ndarray, sr: int, line_start: float) -> list[dict]:
    """Distribute words over active speech clauses anchored to detected RMS valleys."""
    words = [w for w in text.split() if w.strip()]
    if not words:
        return []
    dur = len(audio) / sr
    # Detect active speech span inside already-trimmed fragment
    win = max(1, int(sr * 0.015))
    n_win = len(audio) // win
    if n_win >= 2:
        rms = np.sqrt(np.mean(audio[: n_win * win].reshape(n_win, win) ** 2, axis=1))
        act = np.where(rms > 0.012)[0]
        sp_start = (int(act[0]) * win / sr) if act.size else 0.0
        sp_end = ((int(act[-1]) + 1) * win / sr) if act.size else dur
    else:
        sp_start, sp_end = 0.0, dur

    pauses = _find_internal_pauses(audio, sr)
    # Identify clause breaks (punctuation indices inside line)
    breaks = [idx for idx, w in enumerate(words[:-1]) if w.endswith((",", ".", "!", "?", ";", ":"))]
    total_w = sum(_estimate_word_weight(w) for w in words)

    # Match punctuation breaks greedily to closest strong internal pause
    anchors: list[tuple[int, float, float]] = []  # (word_idx_before_pause, pause_start, pause_end)
    if breaks and pauses:
        used: set[int] = set()
        cum = 0.0
        word_ratios = []
        for idx, w in enumerate(words):
            cum += _estimate_word_weight(w)
            if idx in breaks:
                word_ratios.append((idx, cum / total_w))
        for b_idx, ratio in word_ratios:
            exp_t = sp_start + ratio * (sp_end - sp_start)
            best_j = -1
            best_d = 0.65
            for j, (ps, pe) in enumerate(pauses):
                if j in used:
                    continue
                d = abs((ps + pe) * 0.5 - exp_t)
                if d < best_d:
                    best_d = d
                    best_j = j
            if best_j >= 0:
                used.add(best_j)
                anchors.append((b_idx, pauses[best_j][0], pauses[best_j][1]))
        anchors.sort(key=lambda x: x[0])

    # Build contiguous segments [(w_start, w_end, t_start, t_end)]
    segs: list[tuple[int, int, float, float]] = []
    w_cur = 0
    t_cur = sp_start
    for b_idx, ps, pe in anchors:
        if b_idx >= w_cur and ps > t_cur + 0.05:
            segs.append((w_cur, b_idx + 1, t_cur, ps))
            w_cur = b_idx + 1
            t_cur = pe
    if w_cur < len(words):
        segs.append((w_cur, len(words), t_cur, max(t_cur + 0.05, sp_end)))

    out = []
    for ws, we, ts, te in segs:
        sub = words[ws:we]
        ws_weights = [_estimate_word_weight(w) for w in sub]
        wsum = sum(ws_weights) or 1.0
        cur = ts
        for w, wt in zip(sub, ws_weights):
            d = (te - ts) * (wt / wsum)
            out.append({
                "w": w,
                "s": round(line_start + cur, 3),
                "e": round(line_start + cur + d, 3),
            })
            cur += d
    return out


def _loop_to_length(bed: np.ndarray, target_n: int, sr: int, xfade_s: float = 2.0) -> np.ndarray:
    if len(bed) >= target_n:
        return bed[:target_n].copy()
    xf = min(int(sr * xfade_s), len(bed) // 4)
    out = bed.copy()
    while len(out) < target_n + xf:
        t = np.linspace(0.0, math.pi * 0.5, xf, dtype=np.float32)
        fade_out = np.cos(t)
        fade_in = np.sin(t)
        if out.ndim == 2:
            fade_out = fade_out[:, None]
            fade_in = fade_in[:, None]
        overlap = out[-xf:] * fade_out + bed[:xf] * fade_in
        out = np.concatenate([out[:-xf], overlap, bed[xf:]], axis=0)
    return out[:target_n]


def _build_contextual_bed(
    target_s: float,
    sober_spans: list[tuple[float, float]],
    dry_drop: tuple[float, float] | None,
    out_path: Path,
    sr: int = 48000,
) -> None:
    """Create equal-power crossfaded bright/sober music bed with optional dry reveal drop."""
    def load_stereo(p: Path) -> np.ndarray:
        with wave.open(str(p), "rb") as wf:
            ch = wf.getnchannels()
            fsr = wf.getframerate()
            raw = wf.readframes(wf.getnframes())
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        arr = arr.reshape(-1, ch)
        if ch == 1:
            arr = np.repeat(arr, 2, axis=1)
        if fsr != sr:
            c0 = _resample_linear(arr[:, 0], fsr, sr)
            c1 = _resample_linear(arr[:, 1], fsr, sr)
            arr = np.column_stack([c0, c1])
        return arr

    target_n = int(round(target_s * sr))
    bright = _loop_to_length(load_stereo(BRIGHT_BED), target_n, sr)
    sober = _loop_to_length(load_stereo(SOBER_BED), target_n, sr)

    # Smooth equal-power sober mask (0 = bright, 1 = sober)
    mask = np.zeros(target_n, dtype=np.float32)
    xf_n = int(1.6 * sr)
    for st, en in sober_spans:
        i0 = max(0, int(st * sr) - xf_n // 2)
        i1 = min(target_n, int(en * sr) + xf_n // 2)
        if i1 <= i0:
            continue
        seg = np.ones(i1 - i0, dtype=np.float32)
        ramp_in = min(xf_n, len(seg) // 2)
        ramp_out = min(xf_n, len(seg) // 2)
        if ramp_in > 1:
            seg[:ramp_in] = np.linspace(0.0, 1.0, ramp_in, dtype=np.float32)
        if ramp_out > 1:
            seg[-ramp_out:] = np.linspace(1.0, 0.0, ramp_out, dtype=np.float32)
        mask[i0:i1] = np.maximum(mask[i0:i1], seg)

    ang = mask * (math.pi * 0.5)
    bed = bright * np.cos(ang)[:, None] + sober * np.sin(ang)[:, None]

    # Dry reveal drop (quick duck to -26 dB for tension right before the stamp hit)
    if dry_drop is not None:
        d_st, d_en = dry_drop
        a = max(0, int(d_st * sr))
        b = min(target_n, int(d_en * sr))
        if b > a:
            env = np.ones(target_n, dtype=np.float32)
            dn = min(int(0.06 * sr), (b - a) // 3)
            up = min(int(0.04 * sr), (b - a) // 3)
            env[a:b] = 0.05  # ~-26 dB
            if dn > 1:
                env[a : a + dn] = np.linspace(1.0, 0.05, dn, dtype=np.float32)
            if up > 1:
                env[b - up : b] = np.linspace(0.05, 1.0, up, dtype=np.float32)
            bed *= env[:, None]

    _write_wav_i16(out_path, bed, sr, stereo=True)


def _compute_lipsync(audio: np.ndarray, sr: int, fps: int = 30) -> dict:
    hop = int(round(sr / float(fps)))
    n_frames = max(1, int(math.ceil(len(audio) / float(hop))))
    rms_vals = np.zeros(n_frames, dtype=np.float32)
    for k in range(n_frames):
        seg = audio[k * hop : (k + 1) * hop]
        if seg.size:
            rms_vals[k] = float(np.sqrt(np.mean(seg * seg)))
    p95 = float(np.percentile(rms_vals[rms_vals > 0.005], 95)) if np.any(rms_vals > 0.005) else 0.1
    mouth = []
    for v in rms_vals:
        r = v / max(1e-5, p95)
        if r < 0.12:
            mouth.append(0)
        elif r < 0.36:
            mouth.append(1)
        elif r < 0.68:
            mouth.append(2)
        else:
            mouth.append(3)
    return {"fps": fps, "mouth": mouth}


def build_short_v3_audio(short_dir: Path, short_yaml: Path) -> None:
    sd = short_dir.resolve()
    audio_dir = sd / "audio"
    frag_dir = audio_dir / "fragments"
    man = json.loads((frag_dir / "manifest.json").read_text(encoding="utf-8"))
    doc = yaml.safe_load(short_yaml.read_text(encoding="utf-8"))
    lines = doc["lines"]
    frags = man["fragments"]
    assert len(lines) == len(frags), f"mismatch: {len(lines)} lines vs {len(frags)} fragments"

    sr_out = 48000
    parts: list[np.ndarray] = []
    items: list[dict] = []
    words_by_line: list[list[dict]] = []
    t_cur = 0.0
    trimmed_total = 0.0

    for i, (ln, fr) in enumerate(zip(lines, frags)):
        wav_p = frag_dir / fr["file"]
        raw, sr_in = _read_wav_mono_f32(wav_p)
        clean, t_lead, t_trail = _trim_outer_silence(raw, sr_in)
        trimmed_total += t_lead + t_trail
        clean_48 = _resample_linear(clean, sr_in, sr_out)

        dur = len(clean_48) / sr_out
        line_start = t_cur
        line_end = line_start + dur

        # Snappy Shorts pacing: tighter pauses, slight breaths at turns/nuance/climax
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        if nxt is None:
            pause_ms = 1250
        elif int(ln["n"]) == 2:
            pause_ms = 400  # beat before official rejection reveal (L03)
        elif (nxt.get("emotion") or {}).get("emotion") == "sad":
            pause_ms = 460  # breath into sober adobe nuance
        elif int(nxt["n"]) == 14:
            pause_ms = 440  # anticipation beat into 01/02/03 climax
        elif nxt.get("voice") != ln.get("voice"):
            pause_ms = 340  # crisp speaker handoff
        else:
            pause_ms = 280

        items.append({
            "index": i,
            "file": fr["file"],
            "voice": fr["voice"],
            "text": str(ln["text"]),
            "start_s": round(line_start, 3),
            "end_s": round(line_end, 3),
            "duration_s": round(dur, 3),
            "pause_after_ms": pause_ms,
        })
        words_by_line.append(_align_line_words(str(ln["text"]), clean_48, sr_out, line_start))

        parts.append(clean_48)
        parts.append(np.zeros(int(round(sr_out * pause_ms / 1000.0)), dtype=np.float32))
        t_cur = line_end + pause_ms / 1000.0

    voices = np.concatenate(parts)
    total_s = len(voices) / sr_out
    voices_wav = audio_dir / "voices-master.wav"
    _write_wav_i16(voices_wav, voices, sr_out, stereo=False)

    # Save updated timings, lipsync, and word timings
    (audio_dir / "timings.json").write_text(
        json.dumps({"title": doc.get("episode") or sd.name, "count": len(items), "total_s": round(total_s, 3), "items": items}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (audio_dir / "lipsync.json").write_text(
        json.dumps(_compute_lipsync(voices, sr_out, fps=30)),
        encoding="utf-8",
    )
    (audio_dir / "words.json").write_text(
        json.dumps({"lines": words_by_line}, ensure_ascii=False),
        encoding="utf-8",
    )

    # Contextual sober spans (for Short 1: L12-L13 adobe nuance) + 0.35 s dry drop before DESCARTADO
    sober_spans: list[tuple[float, float]] = []
    for ln, tm in zip(lines, items):
        emo = (ln.get("emotion") or {}).get("emotion")
        if emo == "sad" or (int(ln["n"]) == 13 and sd.name == "s1"):
            sober_spans.append((tm["start_s"], tm["end_s"] + 0.4))

    # For s1, reveal stamp lands at L03 end ("...lo descartan.") ~ line[2].start + 4.3 s
    l3_st = items[2]["start_s"]
    l3_dur = items[2]["duration_s"]
    desc_at = round(l3_st + l3_dur - 0.85, 3)  # right on "descartan"
    dry_drop = (round(desc_at - 0.38, 3), round(desc_at - 0.03, 3)) if sd.name == "s1" else None

    bed_wav = audio_dir / "music-bed-v3.wav"
    _build_contextual_bed(total_s, sober_spans, dry_drop, bed_wav, sr=sr_out)

    mix_wav = audio_dir / "voice-music-mix.wav"
    subprocess.run([
        sys.executable, str(MUSIC_MIX),
        "--music", str(bed_wav),
        "--narration", str(voices_wav),
        "--out", str(mix_wav),
        "--duck-db", "14",
        "--target-lufs", "-18.0",
        "--ceiling-db", "-1.0",
        "--fade-in", "0.35",
        "--fade-out", "0.9",
    ], check=True)

    # Re-anchor Short 1 SFX cues + foley sync points (all aligned to tightened timings)
    l6 = items[5]["start_s"]   # waves S
    l7 = items[6]["start_s"]   # sofa slides
    l8 = items[7]["start_s"]   # glass, lamps, shelves
    l9 = items[8]["start_s"]   # NZ bars
    l11 = items[10]["start_s"] # MITO realizes
    l12 = items[11]["start_s"] # adobe warning
    l14 = items[13]["start_s"] # 01 / 02 / 03 climax

    # Word anchors for L08 glass/lamp/shelf visuals & foley
    w_l8 = words_by_line[7]
    def find_word_t(wlist: list[dict], substr: str, fallback: float) -> float:
        for w in wlist:
            if substr in w["w"].lower():
                return w["s"]
        return fallback

    glass_t = round(find_word_t(w_l8, "vidrio", l8 + 2.0), 3)
    lamp_t = round(find_word_t(w_l8, "lámpara", l8 + 2.8), 3)
    shelf_t = round(find_word_t(w_l8, "estanter", l8 + 3.5), 3)
    step1_t = round(find_word_t(words_by_line[13], "agáchate", l14 + 2.2), 3)
    step2_t = round(find_word_t(words_by_line[13], "cúbrete", l14 + 3.1), 3)
    step3_t = round(find_word_t(words_by_line[13], "sujétate", l14 + 3.9), 3)

    usgs_t = round(l3_st + 0.15, 3)
    fema_t = round(find_word_t(words_by_line[2], "fema", l3_st + 2.4), 3)
    red_t = round(find_word_t(words_by_line[2], "cruz", l3_st + 3.2), 3)

    foley = {
        "quake": {"at_s": round(l6, 3)},
        "crash": {"at_s": round(l7 + 0.50, 3)},
        "glass": {"at_s": glass_t},
        "lamp": {"at_s": lamp_t},
        "shelf": {"at_s": shelf_t},
        "reject": {"at_s": desc_at},
        "logos": {"usgs": usgs_t, "fema": fema_t, "red": red_t},
        "steps": {"s1": step1_t, "s2": step2_t, "s3": step3_t, "ok": round(step3_t + 0.65, 3)},
    }
    (audio_dir / "foley-sync.json").write_text(json.dumps(foley, indent=2) + "\n", encoding="utf-8")

    # Note: riser.mp3 is 10.03s build peaking at the very end -> trigger at (l14 - 10.03)
    riser_at = max(0.0, round(l14 - 10.03, 3))
    cues = [
        {"name": "whoosh-short", "at_s": round(items[1]["start_s"], 3), "volume": 0.16, "offset_s": -0.08},
        {"name": "pop", "at_s": usgs_t, "volume": 0.22, "offset_s": 0.0},
        {"name": "pop", "at_s": fema_t, "volume": 0.22, "offset_s": 0.0},
        {"name": "pop", "at_s": red_t, "volume": 0.22, "offset_s": 0.0},
        {"name": "impact-bass-1", "at_s": desc_at, "volume": 0.22, "offset_s": 0.0},
        {"name": "error", "at_s": desc_at, "volume": 0.18, "offset_s": 0.02},
        {"name": "whoosh-short", "at_s": round(items[3]["start_s"], 3), "volume": 0.18, "offset_s": -0.08},
        {"name": "quake-rumble", "at_s": round(l6, 3), "volume": 0.28, "offset_s": 0.0},
        {"name": "object-crash", "at_s": round(l7 + 0.50, 3), "volume": 0.26, "offset_s": 0.0},
        {"name": "glass-break", "at_s": glass_t, "volume": 0.24, "offset_s": 0.0},
        {"name": "wood-creak", "at_s": round(l12 + 0.35, 3), "volume": 0.20, "offset_s": 0.0},
        {"name": "ping", "at_s": round(l9, 3), "volume": 0.20, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": round(l11, 3), "volume": 0.18, "offset_s": -0.08},
        {"name": "riser", "at_s": riser_at, "volume": 0.10, "offset_s": 0.0},
        {"name": "click", "at_s": step1_t, "volume": 0.20, "offset_s": 0.0},
        {"name": "click", "at_s": step2_t, "volume": 0.20, "offset_s": 0.0},
        {"name": "click", "at_s": step3_t, "volume": 0.20, "offset_s": 0.0},
        {"name": "chime", "at_s": round(step3_t + 0.65, 3), "volume": 0.25, "offset_s": 0.0},
    ]
    (audio_dir / "sfx-cues.yaml").write_text(yaml.safe_dump({"cues": cues}, sort_keys=False), encoding="utf-8")

    master_wav = audio_dir / "short-master.wav"
    subprocess.run([
        sys.executable, str(SFX_MIX),
        "--base", str(mix_wav),
        "--cues", str(audio_dir / "sfx-cues.yaml"),
        "--out", str(master_wav),
        "--ceiling-db", "-1.0",
        "--sample-rate", str(sr_out),
    ], check=True)

    print(
        f"SHORT v3 AUDIO OK: {master_wav} | {total_s:.2f}s (trimmed {trimmed_total:.2f}s dead air) | "
        f"{len(cues)} SFX | reject_drop={dry_drop} | riser_at={riser_at}"
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 build_short_audio.py <short-dir> <short-yaml>")
    build_short_v3_audio(Path(sys.argv[1]), Path(sys.argv[2]))
