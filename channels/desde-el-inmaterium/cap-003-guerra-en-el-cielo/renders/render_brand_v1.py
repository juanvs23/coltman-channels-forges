#!/usr/bin/env python3
"""Clean full-timeline Brand v1 render for Cap 003: La Guerra en el Cielo (v4).
- Original unbroken audio/narration.wav (1,620.6s) — ZERO audio cut inside the video!
- CC BY 4.0 Kevin MacLeod music beds matched semantically per movement with smooth crossfades.
- Intro plate overlaid with alpha fade RIGHT ON spoken 'Y aquí, en Desde el Inmaterium...' (71.58s).
- Outro End Screen (16.0s) cleanly appended at the end (uniform -g 30 GOP, ZERO -c copy splices).
- Official Brand v1 transparent PNG marquees & Bibliotecario moralejas.
- Single clean H.265 NVENC cq 23 delivery.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "desde-el-inmaterium" / "cap-003-guerra-en-el-cielo"
GEN = EP / "assets" / "generated"
OV = EP / "composition" / "brand-v3-overlays"
MUSIC = ROOT / "assets" / "music"
NARR_WAV = EP / "audio" / "narration.wav"
RENDERS = EP / "renders"
WORK = RENDERS / "work"
FULL_WAV = WORK / "master-mix-with-outro.wav"
OUT_DELIVERY = RENDERS / "guerra-en-el-cielo-v4-delivery.mp4"

OUTRO_DUR = 16.0


def probe_dur(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    )
    return float(out.strip())


# Semantic music beds (track relative to assets/music/, start_s, end_s, volume)
MUSIC_BEDS = [
    ("documentary-cold/ossuary-1-a-beginning.mp3", 0.0,    96.5,   0.13),
    ("documentary-cold/aftermath.mp3",             94.0,   500.5,  0.12),
    ("documentary-cold/darkest-child.mp3",         498.0,  585.5,  0.11),
    ("suspense-horror/distant-tension.mp3",        583.0,  1019.5, 0.12),
    ("documentary-cold/darkest-child.mp3",         1017.0, 1108.0, 0.11),
    ("epic-climax/interloper.mp3",                 1105.5, 1482.0, 0.11),
    ("documentary-cold/darkest-child.mp3",         1479.5, 1544.0, 0.11),
    ("documentary-cold/ossuary-1-a-beginning.mp3", 1541.5, 1636.6, 0.14),
]

# Visual segments (filename under assets/generated/ or OV, start_s, end_s, is_outro)
SCENES = [
    ("g10_immaterium_archive_library.png", 0.0,    94.9,   False),
    ("g01_dying_star_necropolis.png",      94.9,   240.0,  False),
    ("g02_scribe_plaza_necrontyr.png",     240.0,  360.0,  False),
    ("g03_biotransfer_furnaces.png",       360.0,  445.0,  False),
    ("g04_living_metal_legion.png",        445.0,  498.1,  False),
    ("g05_wooden_amulet_metal_floor.png",  498.1,  582.9,  False),
    ("g06_webway_gates.png",               582.9,  730.0,  False),
    ("g08_immaterium_rift.png",            730.0,  895.0,  False),
    ("g07_aeldari_ruined_citadel.png",     895.0,  1017.2, False),
    ("g10_immaterium_archive_library.png", 1017.2, 1105.5, False),
    ("g03_biotransfer_furnaces.png",       1105.5, 1265.0, False),
    ("g04_living_metal_legion.png",        1265.0, 1390.0, False),
    ("g09_lone_warrior_scarred_galaxy.png",1390.0, 1479.6, False),
    ("g05_wooden_amulet_metal_floor.png",  1479.6, 1541.8, False),
    ("g10_immaterium_archive_library.png", 1541.8, 1620.6, False),
]

# Brand v1 transparent PNG overlays (filename, start_s, duration_s)
OVERLAYS = [
    ("mq_00_prologo.png",        0.5,    6.5),
    # Exact spoken "Y aquí, en Desde el Inmaterium..." (71.58s)
    ("_qa_kit_intro.png",       70.4,    7.8),
    ("mq_01_relato1.png",       95.2,    6.6),
    ("loc_01_necrontyr.png",   103.0,    8.0),
    ("chr_01_sorekh.png",      113.0,    8.5),
    ("loc_02_biotransfer.png", 362.0,    8.0),
    # El Bibliotecario intervention 1 (498.1s)
    ("chr_04_bibliotecario.png", 498.6,  8.0),
    # Exact spoken Relato 1 moraleja (538.68-547.02s)
    ("loc_03_moraleja1.png",   538.4,    9.4),
    ("mq_02_relato2.png",      583.2,    6.6),
    ("chr_02_menkhur.png",     591.0,    8.5),
    ("loc_04_telarana.png",    602.0,    8.0),
    ("loc_05_plaga.png",       732.0,    8.0),
    # Exact spoken Relato 2 moraleja (1057.61-1066.13s)
    ("loc_06_moraleja2.png",  1057.3,    9.5),
    ("mq_03_relato3.png",     1105.8,    6.6),
    ("chr_03_ilyrae.png",     1113.6,    8.5),
    ("loc_07_fragmentacion.png", 1124.0, 8.0),
    # Exact spoken Relato 3 moraleja (1512.87-1524.25s)
    ("loc_08_moraleja3.png",  1512.6,   12.2),
    ("mq_04_epilogo.png",     1542.2,    6.6),
]


def build_audio_mix(orig_dur: float) -> float:
    total = round(orig_dur + OUTRO_DUR, 3)
    inputs = [
        "-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-i", str(NARR_WAV),
    ]
    fc = [
        "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[narr]",
    ]
    mix_labels = ["[0:a]", "[narr]"]
    for i, (rel, st, en, vol) in enumerate(MUSIC_BEDS):
        end_clamped = min(en, total)
        dur = end_clamped - st
        if dur <= 1.0:
            continue
        inputs += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(MUSIC / rel)]
        idx = i + 2
        delay_ms = int(round(st * 1000))
        fi = 2.0
        fo = 2.5 if end_clamped < total - 0.1 else 2.2
        lbl = f"m{i}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"lowpass=f=3200,volume={vol:.3f},"
            f"afade=t=in:st=0:d={fi:.2f},afade=t=out:st={max(0.0, dur-fo):.2f}:d={fo:.2f},"
            f"adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")

    fc.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"alimiter=limit=0.92[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fc),
        "-map", "[aout]", "-ar", "48000", "-ac", "2", "-t", f"{total:.3f}",
        str(FULL_WAV),
    ], check=True)
    print(f"AUDIO OK: {FULL_WAV.name} ({total:.2f}s, {FULL_WAV.stat().st_size / 1e6:.1f} MB)")
    return total


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    RENDERS.mkdir(parents=True, exist_ok=True)
    orig_dur = probe_dur(NARR_WAV)
    total_dur = build_audio_mix(orig_dur)

    # Ensure last scene matches exact orig_dur before appending Outro
    segs = [(GEN / fn, en - st, False) for fn, st, en, _ in SCENES[:-1]]
    last_fn, last_st, _, _ = SCENES[-1]
    segs.append((GEN / last_fn, orig_dur - last_st, False))
    segs.append((OV / "_qa_kit_outro.png", OUTRO_DUR, True))

    concat_list = WORK / "concat_v1.txt"
    lines = []
    for i, (img, dur, is_outro) in enumerate(segs):
        if not img.exists():
            raise FileNotFoundError(f"Missing visual plate: {img}")
        seg_mp4 = WORK / f"v1_seg_{i:02d}.mp4"
        if is_outro:
            fo = max(0.0, dur - 1.0)
            vf = (
                "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                f"fade=t=in:st=0:d=0.6,fade=t=out:st={fo:.2f}:d=1.0,"
                "setsar=1,fps=30,format=yuv420p"
            )
        else:
            # Slight top-biased crop trims faint bottom-corner model signature artifacts
            vf = (
                "crop=iw*0.90:ih*0.90:iw*0.05:ih*0.02,"
                "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                "eq=contrast=1.05:brightness=-0.02:saturation=0.94,"
                "setsar=1,fps=30,format=yuv420p"
            )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img),
            "-vf", vf,
            "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
            "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-an",
            str(seg_mp4),
        ], check=True)
        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/{len(segs)-1}: {img.name} ({dur:.1f}s)")
    concat_list.write_text("".join(lines), encoding="utf-8")

    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat_list), "-i", str(FULL_WAV)]
    fc_parts = []
    last = "[0:v]"
    for idx, (fname, st, dur) in enumerate(OVERLAYS):
        in_i = idx + 2
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-i", str(OV / fname)]
        ov_lbl = f"ov{idx}"
        out_lbl = f"v{idx}"
        fo_st = max(0.0, dur - 0.55)
        fc_parts.append(
            f"[{in_i}:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={fo_st:.2f}:d=0.55:alpha=1,"
            f"setpts=PTS-STARTPTS+{st:.2f}/TB[{ov_lbl}]"
        )
        fc_parts.append(
            f"{last}[{ov_lbl}]overlay=0:0:enable='between(t,{st:.2f},{st+dur:.2f})':eof_action=pass[{out_lbl}]"
        )
        last = f"[{out_lbl}]"

    tmp_out = RENDERS / "guerra-en-el-cielo-v4-delivery-tmp.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", last, "-map", "1:a",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-g", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}",
        "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)
    tmp_out.replace(OUT_DELIVERY)

    for f in WORK.glob("v1_seg_*.mp4"):
        f.unlink(missing_ok=True)
    concat_list.unlink(missing_ok=True)
    print(f"PERFECT FINAL OK: {OUT_DELIVERY} ({OUT_DELIVERY.stat().st_size / 1e6:.1f} MB, {total_dur:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
