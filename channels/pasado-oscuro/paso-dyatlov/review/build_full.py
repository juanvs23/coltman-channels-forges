#!/usr/bin/env python3
"""Assemble full ~28min Paso Dyatlov v3 (audio beats + 17 visuals + 4 SVG maps + CC BY music + SFX) into FableCut."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "pasado-oscuro" / "paso-dyatlov"
FULL_MANIFEST = EP / "audio" / "full-fragments" / "manifest.json"
NARRATION = EP / "audio" / "narration-full.wav"
BEATS_DIR = EP / "audio" / "beats-full"
ARCHIVAL_DIR = EP / "assets" / "archival"
GEN_DIR = EP / "assets" / "generated"
MUSIC_DIR = ROOT / "assets" / "music"
SFX_DIR = ROOT / "assets" / "sfx"
REVIEW = EP / "review"
MEDIA = REVIEW / "media"

BASE_PROPS = {
    "x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "volume": 1, "pan": 0,
    "anchorX": 0, "anchorY": 0, "trimStart": 0, "trimEnd": 100, "trimOffset": 0,
    "autoOrient": False, "pathOffset": 0, "pathAlign": "start", "motionBlur": 0,
    "motionBlurSamples": 8, "gain": 0, "channelMode": "stereo", "duck": 0, "speed": 1,
    "brightness": 100, "contrast": 100, "saturation": 100, "hue": 0, "blur": 0,
    "grayscale": 0, "sepia": 0, "invert": 0, "temperature": 0, "tint": 0, "vignette": 0,
    "filterPreset": "none", "fit": "cover", "cropL": 0, "cropT": 0, "cropR": 0, "cropB": 0,
    "flipH": False, "flipV": False, "cornerRadius": 0, "blend": "normal", "chromaKey": "",
    "chromaTolerance": 26, "chromaSoftness": 12, "bgRemove": False, "shake": 0,
    "shakeSpeed": 8, "rgbSplit": 0, "grain": 0, "text": "Title", "fontSize": 72,
    "color": "#ffffff", "color2": "", "font": "Segoe UI", "bold": True, "italic": False,
    "weight": 0, "align": "center", "letterSpacing": 0, "lineHeight": 1.2,
    "uppercase": False, "textShadow": 12, "glow": 0, "glowColor": "", "textAnim": "none",
    "wordRate": 0.15, "direction": "auto", "highlightColor": "#ffd166", "count": 0,
    "countDecimals": 0, "countSeparator": "", "strokeWidth": 0, "strokeColor": "#000000",
    "bgColor": "#000000", "bgOpacity": 0, "bgShape": "lines", "boxW": 0, "boxH": 0,
    "boxFit": False, "vAlign": "middle",
}


def link_or_copy(src: Path, dst: Path) -> None:
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def probe_duration(p: Path) -> float:
    return round(float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()), 3)


def main() -> None:
    BEATS_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)

    data = json.loads(FULL_MANIFEST.read_text(encoding="utf-8"))
    frags = data["fragments"]
    act4_idx = data["act4_start_idx"]
    epil_idx = data["epilogue_start_idx"]

    # Timeline calculation
    cursor = 0.0
    timed = []
    for f in frags:
        start = cursor
        dur = float(f["duration_s"])
        pause_s = float(f.get("pause_after_ms", 0)) / 1000.0
        timed.append({**f, "start_s": start, "end_s": start + dur, "pause_s": pause_s})
        cursor = start + dur + pause_s
    total_dur = round(cursor, 3)

    act4_t = timed[act4_idx]["start_s"]
    epil_t = timed[epil_idx]["start_s"]

    # 1. Slice narration-full.wav into ~15-24s 48kHz mono MP3 beat clips
    beats = []
    buf = []
    for f in timed:
        buf.append(f)
        span = buf[-1]["end_s"] - buf[0]["start_s"]
        if span >= 20.0 or (span >= 12.0 and f["pause_s"] >= 1.1) or f["index"] == frags[-1]["index"]:
            beats.append({
                "index": len(beats),
                "start_s": round(buf[0]["start_s"], 3),
                "end_s": round(buf[-1]["end_s"], 3),
                "duration_s": round(buf[-1]["end_s"] - buf[0]["start_s"], 3),
                "first_line": buf[0]["index"],
                "last_line": buf[-1]["index"],
                "file": f"full-beat-{len(beats):03d}.mp3",
            })
            buf = []

    for b in beats:
        dst = BEATS_DIR / b["file"]
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{b['start_s']:.3f}", "-i", str(NARRATION), "-t", f"{b['duration_s']:.3f}",
            "-ar", "48000", "-ac", "1", "-codec:a", "libmp3lame", "-b:a", "128k",
            str(dst),
        ], check=True)

    media = []
    clips = []

    # A1 — voice beats
    for b in beats:
        dst = MEDIA / b["file"]
        link_or_copy(BEATS_DIR / b["file"], dst)
        mid = f"m_fbeat_{b['index']:03d}"
        media.append({
            "id": mid, "name": b["file"], "kind": "audio", "src": f"/media/{b['file']}",
            "duration": b["duration_s"], "folderId": None, "size": dst.stat().st_size,
            "audioCodec": "mp3", "audioChannels": 1, "sampleRate": 48000, "bitrate": 128000,
        })
        clips.append({
            "id": f"c_fbeat_{b['index']:03d}", "mediaId": mid, "kind": "audio", "track": "A1",
            "start": b["start_s"], "in": 0, "duration": b["duration_s"],
            "name": f"beat-{b['index']:03d} (L{b['first_line']:03d}-{b['last_line']:03d})",
            "props": {**BASE_PROPS, "volume": 1.0},
        })

    # V1 — 17 visual beats (7 real archival photos + 10 vintage noir 1959 stills)
    visual_plan = [
        (ARCHIVAL_DIR / "dyatlov-tent-found-1959.jpg", 0.0, 95.0, "ARCHIVO 1959 · Tienda hallada"),
        (GEN_DIR / "g04_tent_night_slashed.jpg", 95.0, 188.0, "NOIR · Lona rajada desde adentro"),
        (GEN_DIR / "g01_sverdlovsk_station.jpg", 188.0, 290.0, "NOIR · Estación Sverdlovsk"),
        (ARCHIVAL_DIR / "auspiya-river-ivdel-urals.jpg", 290.0, 390.0, "ARCHIVO · Río Auspiya"),
        (GEN_DIR / "g02_forest_march.jpg", 390.0, 490.0, "NOIR · Marcha en los Urales"),
        (ARCHIVAL_DIR / "otorten-mountain-northern-urals.jpg", 490.0, 585.0, "ARCHIVO · Monte Otorten"),
        (GEN_DIR / "g03_digging_tent_platform.jpg", 585.0, 695.0, "NOIR · Plataforma en la ladera"),
        (GEN_DIR / "g05_barefoot_footprints.jpg", 695.0, 810.0, "NOIR · Huellas paralelas 1.5 km"),
        (GEN_DIR / "g06_cedar_tree_dark.jpg", 810.0, 925.0, "NOIR · Cedro siberiano"),
        (GEN_DIR / "g07_searchers_probes.jpg", 925.0, 1030.0, "NOIR · Rescatistas con sondas"),
        (ARCHIVAL_DIR / "view-from-otorten-mountain.jpg", 1030.0, 1130.0, "ARCHIVO · Vista desde la cresta"),
        (GEN_DIR / "g09_snow_slab_slope.jpg", 1130.0, act4_t, "NOIR · Losa de nieve local"),
        (GEN_DIR / "g08_secret_dossier_desk.jpg", act4_t, act4_t + 150.0, "NOIR · Expediente sellado 1959"),
        (ARCHIVAL_DIR / "dyatlov-group-grave-photos-yekaterinburg.jpg", act4_t + 150.0, epil_t, "ARCHIVO · Retratos del grupo"),
        (ARCHIVAL_DIR / "dyatlov-group-monument-mikhailovskoe-cemetery.jpg", epil_t, epil_t + 40.0, "ARCHIVO · Monumento Ekaterimburgo"),
        (ARCHIVAL_DIR / "dyatlov-group-memorial-mikhailovskoe-cemetery-2024.jpg", epil_t + 40.0, epil_t + 75.0, "ARCHIVO · Memorial 2024"),
        (GEN_DIR / "g10_empty_ridge_dawn.jpg", epil_t + 75.0, total_dur, "NOIR · Cresta al amanecer"),
    ]
    seen_img = {}
    for i, (src, st, en, label) in enumerate(visual_plan):
        if not src.exists():
            continue
        dur = max(2.0, round(en - st, 3))
        fname = src.name
        dst = MEDIA / fname
        if fname not in seen_img:
            link_or_copy(src, dst)
            mid = f"m_img_{i:02d}"
            media.append({
                "id": mid, "name": fname, "kind": "image", "src": f"/media/{fname}",
                "duration": dur, "folderId": None, "size": dst.stat().st_size,
            })
            seen_img[fname] = mid
        clips.append({
            "id": f"c_img_{i:02d}", "mediaId": seen_img[fname], "kind": "image", "track": "V1",
            "start": round(st, 3), "in": 0, "duration": dur, "name": label,
            "props": {**BASE_PROPS, "fit": "cover", "brightness": 94, "contrast": 108},
        })

    # A2 — Separate editable CC BY 4.0 music beds
    music_plan = [
        ("m_mus_ossuary", "documentary-cold/ossuary-1-a-beginning.mp3", 0.0, 188.06, 0.16, "Prólogo — Ossuary 1"),
        ("m_mus_crypto", "documentary-cold/crypto.mp3", 188.06, 204.07, 0.15, "Acto I — Crypto"),
        ("m_mus_aftermath", "documentary-cold/aftermath.mp3", 392.13, 192.73, 0.16, "Acto I/II — Aftermath"),
        ("m_mus_distant", "suspense-horror/distant-tension.mp3", 584.86, 227.94, 0.18, "Acto II — Distant Tension"),
        ("m_mus_anxiety", "suspense-horror/anxiety.mp3", 812.80, 110.92, 0.20, "Desastre — Anxiety"),
        ("m_mus_chaos", "suspense-horror/controlled-chaos.mp3", 923.72, 200.0, 0.17, "Barranco — Controlled Chaos"),
        ("m_mus_darkest", "documentary-cold/darkest-child.mp3", 1123.72, max(20.0, act4_t - 1123.72), 0.16, "Hipótesis — Darkest Child"),
        ("m_mus_act4", "documentary-cold/ossuary-1-a-beginning.mp3", act4_t, 188.06, 0.16, "Acto IV — Expediente sellado"),
        ("m_mus_epil", "documentary-cold/aftermath.mp3", epil_t, max(15.0, total_dur - epil_t), 0.16, "Epílogo — Aftermath"),
    ]
    seen_mus = set()
    for i, (mid, rel, start, dur, vol, label) in enumerate(music_plan):
        src = MUSIC_DIR / rel
        fname = src.name
        dst = MEDIA / fname
        if mid not in seen_mus:
            link_or_copy(src, dst)
            media.append({
                "id": mid, "name": fname, "kind": "audio", "src": f"/media/{fname}",
                "duration": probe_duration(dst), "folderId": None, "size": dst.stat().st_size,
                "audioCodec": "mp3", "audioChannels": 2, "sampleRate": 44100, "bitrate": 192000,
            })
            seen_mus.add(mid)
        clips.append({
            "id": f"c_mus_{i:02d}", "mediaId": mid, "kind": "audio", "track": "A2",
            "start": round(start, 3), "in": 0, "duration": round(dur, 3), "name": label,
            "props": {**BASE_PROPS, "volume": vol},
        })

    # A3 — Subtle SFX
    sfx_plan = [
        ("impact-bass-1.mp3", 12.0, 0.30, "sfx_hook_lona"),
        ("whoosh-cinematic.mp3", 188.06, 0.25, "sfx_acto1"),
        ("whoosh-short.mp3", 584.86, 0.25, "sfx_acto2"),
        ("impact-bass-2.mp3", 812.80, 0.32, "sfx_desastre"),
        ("quake-rumble.mp3", 923.72, 0.25, "sfx_barranco"),
        ("whoosh-cinematic.mp3", act4_t, 0.28, "sfx_acto4"),
        ("whoosh-short.mp3", epil_t, 0.25, "sfx_epilogo"),
    ]
    sfx_cache = {}
    for i, (fname, start, vol, label) in enumerate(sfx_plan):
        src = SFX_DIR / fname
        if not src.exists():
            continue
        dst = MEDIA / fname
        if fname not in sfx_cache:
            link_or_copy(src, dst)
            sdur = probe_duration(dst)
            mid = f"m_sfx_{fname.replace('.', '_').replace('-', '_')}"
            media.append({
                "id": mid, "name": fname, "kind": "audio", "src": f"/media/{fname}",
                "duration": sdur, "folderId": None, "size": dst.stat().st_size,
                "audioCodec": "mp3", "audioChannels": 2, "sampleRate": 48000, "bitrate": 128000,
            })
            sfx_cache[fname] = (mid, sdur)
        mid, sdur = sfx_cache[fname]
        clips.append({
            "id": f"c_sfx_{i:02d}", "mediaId": mid, "kind": "audio", "track": "A3",
            "start": round(start, 3), "in": 0, "duration": sdur, "name": label,
            "props": {**BASE_PROPS, "volume": vol},
        })

    # V2 — 253 editable captions
    for f in timed:
        clips.append({
            "id": f"c_cap_{f['index']:03d}", "mediaId": None, "kind": "text", "track": "V2",
            "start": round(f["start_s"], 3), "in": 0, "duration": round(float(f["duration_s"]), 3),
            "name": f"cap-{f['index']:03d}",
            "props": {
                **BASE_PROPS, "y": 410, "text": f["text"], "fontSize": 38,
                "color": "#F4F6F8", "fill": "#F4F6F8", "bgColor": "#080808", "bgOpacity": 0.60,
            },
        })

    # V3 — 6 act marquees
    acts = [
        (0.0, "PRÓLOGO — Lo que hallaron en la nieve"),
        (188.06, "ACTO I — La expedición"),
        (584.86, "ACTO II — La noche de la ladera"),
        (923.72, "ACTO III — Hipótesis y física"),
        (act4_t, "ACTO IV — El expediente sellado (1959)"),
        (epil_t, "EPÍLOGO — Sesenta años después"),
    ]
    for i, (st, label) in enumerate(acts):
        clips.append({
            "id": f"c_act_{i:02d}", "mediaId": None, "kind": "text", "track": "V3",
            "start": round(st, 3), "in": 0, "duration": 6.5, "name": f"marquesina-{i:02d}",
            "props": {
                **BASE_PROPS, "x": -560, "y": -420, "text": label, "fontSize": 34,
                "color": "#E6B86A", "fill": "#E6B86A", "align": "left", "letterSpacing": 2,
                "bgColor": "#0E0C0B", "bgOpacity": 0.68,
            },
        })

    project = {
        "name": "pasado-oscuro / Paso Dyatlov v3 (FULL ~28 min · archivo + noir + CC BY)",
        "width": 1920, "height": 1080, "fps": 30, "background": "#0B0E12",
        "revision": 2, "panSchema": 1, "folders": [],
        "tracks": [
            {"id": "V3", "kind": "video"}, {"id": "V2", "kind": "video"}, {"id": "V1", "kind": "video"},
            {"id": "A1", "kind": "audio"}, {"id": "A2", "kind": "audio", "gain": -9}, {"id": "A3", "kind": "audio", "gain": -5},
        ],
        "media": media, "clips": clips, "markers": [], "inPoint": None, "outPoint": None, "disabledTracks": [],
    }
    (REVIEW / "project.json").write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK FableCut FULL: beats={len(beats)} | visuals={len(visual_plan)} | media={len(media)} | clips={len(clips)} | dur={total_dur:.1f}s ({total_dur/60:.2f} min)")


if __name__ == "__main__":
    main()
