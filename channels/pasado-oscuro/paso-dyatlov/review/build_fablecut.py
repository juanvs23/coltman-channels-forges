#!/usr/bin/env python3
"""Build segmented FableCut project.json for Paso Dyatlov v3 (no baking)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "pasado-oscuro" / "paso-dyatlov"
BEATS_MANIFEST = EP / "audio" / "beats" / "manifest.json"
FRAG_MANIFEST = EP / "audio" / "fragments" / "manifest.json"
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
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return round(float(out), 3)


def main() -> None:
    MEDIA.mkdir(parents=True, exist_ok=True)
    beats_data = json.loads(BEATS_MANIFEST.read_text(encoding="utf-8"))
    frags_data = json.loads(FRAG_MANIFEST.read_text(encoding="utf-8"))
    total_dur = float(beats_data["source_duration_s"])

    media = []
    clips = []

    # 1. A1 — 60 segmented 48 kHz mono MP3 beat clips (editable spaces preserved!)
    for b in beats_data["beats"]:
        src = EP / "audio" / "beats" / b["file"]
        dst = MEDIA / b["file"]
        link_or_copy(src, dst)
        mid = f"m_beat_{b['index']:03d}"
        media.append({
            "id": mid,
            "name": b["file"],
            "kind": "audio",
            "src": f"/media/{b['file']}",
            "duration": b["duration_s"],
            "folderId": None,
            "size": dst.stat().st_size,
            "audioCodec": "mp3",
            "audioChannels": 1,
            "sampleRate": 48000,
            "bitrate": 128000,
        })
        clips.append({
            "id": f"c_beat_{b['index']:03d}",
            "mediaId": mid,
            "kind": "audio",
            "track": "A1",
            "start": b["start_s"],
            "in": 0,
            "duration": b["duration_s"],
            "name": f"beat-{b['index']:03d} (L{b['first_line']:03d}-{b['last_line']:03d})",
            "props": {**BASE_PROPS, "volume": 1.0},
        })

    # 2. A2 — Separate editable CC BY 4.0 music stems from assets/music/
    music_plan = [
        ("m_mus_ossuary", "documentary-cold/ossuary-1-a-beginning.mp3", 0.0, 188.06, 0.16, "Prólogo/Intro — Ossuary 1"),
        ("m_mus_crypto", "documentary-cold/crypto.mp3", 188.06, 204.07, 0.15, "Acto I — Crypto"),
        ("m_mus_aftermath", "documentary-cold/aftermath.mp3", 392.13, 192.73, 0.16, "Acto I/II — Aftermath"),
        ("m_mus_distant", "suspense-horror/distant-tension.mp3", 584.86, 227.94, 0.18, "Acto II — Distant Tension"),
        ("m_mus_anxiety", "suspense-horror/anxiety.mp3", 812.80, 110.92, 0.20, "Noche del desastre — Anxiety"),
        ("m_mus_chaos", "suspense-horror/controlled-chaos.mp3", 923.72, 180.0, 0.17, "Clímax hallazgo — Controlled Chaos"),
        ("m_mus_darkest", "documentary-cold/darkest-child.mp3", 1103.72, 238.68, 0.16, "Hipótesis — Darkest Child"),
        ("m_mus_outro", "documentary-cold/aftermath.mp3", 1342.40, max(10.0, total_dur - 1342.40), 0.16, "Epílogo/Cierre — Aftermath"),
    ]
    seen_media = set()
    for i, (mid, rel, start, dur, vol, label) in enumerate(music_plan):
        src = MUSIC_DIR / rel
        fname = src.name
        dst = MEDIA / fname
        if mid not in seen_media:
            link_or_copy(src, dst)
            full_dur = probe_duration(dst)
            media.append({
                "id": mid,
                "name": fname,
                "kind": "audio",
                "src": f"/media/{fname}",
                "duration": full_dur,
                "folderId": None,
                "size": dst.stat().st_size,
                "audioCodec": "mp3",
                "audioChannels": 2,
                "sampleRate": 44100,
                "bitrate": 192000,
            })
            seen_media.add(mid)
        clips.append({
            "id": f"c_mus_{i:02d}",
            "mediaId": mid,
            "kind": "audio",
            "track": "A2",
            "start": round(start, 3),
            "in": 0,
            "duration": round(dur, 3),
            "name": label,
            "props": {**BASE_PROPS, "volume": vol},
        })

    # 3. A3 — Subtle individual SFX accents
    sfx_plan = [
        ("impact-bass-1.mp3", 12.0, 0.30, "sfx_hook_lona"),
        ("whoosh-cinematic.mp3", 188.06, 0.25, "sfx_trans_acto1"),
        ("whoosh-short.mp3", 584.86, 0.25, "sfx_trans_acto2"),
        ("impact-bass-2.mp3", 812.80, 0.32, "sfx_desastre"),
        ("quake-rumble.mp3", 923.72, 0.25, "sfx_hallazgo"),
        ("whoosh-short.mp3", 1103.72, 0.25, "sfx_trans_hipotesis"),
    ]
    sfx_media = {}
    for i, (fname, start, vol, label) in enumerate(sfx_plan):
        src = SFX_DIR / fname
        if not src.exists():
            continue
        dst = MEDIA / fname
        if fname not in sfx_media:
            link_or_copy(src, dst)
            sdur = probe_duration(dst)
            mid = f"m_sfx_{fname.replace('.', '_').replace('-', '_')}"
            media.append({
                "id": mid,
                "name": fname,
                "kind": "audio",
                "src": f"/media/{fname}",
                "duration": sdur,
                "folderId": None,
                "size": dst.stat().st_size,
                "audioCodec": "mp3",
                "audioChannels": 2,
                "sampleRate": 48000,
                "bitrate": 128000,
            })
            sfx_media[fname] = (mid, sdur)
        mid, sdur = sfx_media[fname]
        clips.append({
            "id": f"c_sfx_{i:02d}",
            "mediaId": mid,
            "kind": "audio",
            "track": "A3",
            "start": start,
            "in": 0,
            "duration": sdur,
            "name": label,
            "props": {**BASE_PROPS, "volume": vol},
        })

    # 4. V2 — Editable synced captions (1 per fragment from voice-forge manifest)
    cursor = 0.0
    for f in frags_data["fragments"]:
        dur = float(f["duration_s"])
        pause_s = float(f.get("pause_after_ms", 0)) / 1000.0
        clips.append({
            "id": f"c_cap_{f['index']:03d}",
            "mediaId": None,
            "kind": "text",
            "track": "V2",
            "start": round(cursor, 3),
            "in": 0,
            "duration": round(dur, 3),
            "name": f"cap-{f['index']:03d}",
            "props": {
                **BASE_PROPS,
                "y": 410,
                "text": f["text"],
                "fontSize": 38,
                "color": "#F4F6F8",
                "fill": "#F4F6F8",
                "bgColor": "#080808",
                "bgOpacity": 0.58,
            },
        })
        cursor += dur + pause_s

    # 5. V3 — Act marquees
    acts = [
        (0.0, "PRÓLOGO — Lo que hallaron en la nieve"),
        (188.06, "ACTO I — La expedición"),
        (584.86, "ACTO II — La noche de la ladera"),
        (923.72, "ACTO III — Lo que dejó el expediente"),
        (1103.72, "ACTO IV — Las hipótesis"),
        (1342.40, "EPÍLOGO — Sesenta años después"),
    ]
    for i, (start, label) in enumerate(acts):
        clips.append({
            "id": f"c_act_{i:02d}",
            "mediaId": None,
            "kind": "text",
            "track": "V3",
            "start": start,
            "in": 0,
            "duration": 6.0,
            "name": f"marquesina-{i:02d}",
            "props": {
                **BASE_PROPS,
                "x": -560,
                "y": -420,
                "text": label,
                "fontSize": 34,
                "color": "#E6B86A",
                "fill": "#E6B86A",
                "align": "left",
                "letterSpacing": 2,
                "bgColor": "#0E0C0B",
                "bgOpacity": 0.65,
            },
        })

    project = {
        "name": "pasado-oscuro / Paso Dyatlov v3 (audio + CC BY)",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "background": "#0B0E12",
        "revision": 1,
        "panSchema": 1,
        "folders": [],
        "tracks": [
            {"id": "V3", "kind": "video"},
            {"id": "V2", "kind": "video"},
            {"id": "V1", "kind": "video"},
            {"id": "A1", "kind": "audio"},
            {"id": "A2", "kind": "audio", "gain": -9},
            {"id": "A3", "kind": "audio", "gain": -5},
        ],
        "media": media,
        "clips": clips,
        "markers": [],
        "inPoint": None,
        "outPoint": None,
        "disabledTracks": [],
    }
    out_file = REVIEW / "project.json"
    out_file.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {out_file} | media={len(media)} | clips={len(clips)} | dur={total_dur:.1f}s")


if __name__ == "__main__":
    main()
