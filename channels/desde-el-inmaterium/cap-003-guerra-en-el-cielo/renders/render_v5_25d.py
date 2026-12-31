#!/usr/bin/env python3
"""Full 2.5D v5 Brand v1 rebuild for Cap 003: La Guerra en el Cielo (desde-el-inmaterium).

- 26 distinct `dark-fantasy-animated` plates from `compiled-prompts.json` (incl. 5 El Bibliotecario host frames).
- 4K-supersampled sub-pixel 2.5D camera motion (alternating slow push-in, gentle pull-back, lateral drift).
- Real transparent deterministic particle layers (golden dust on archive/host, mineral ash on exterior/forge).
- Warm candlelight breathing pulse on all 5 El Bibliotecario host scenes.
- Unbroken original narration + CC BY 4.0 semantic music beds + synced SFX (whoosh-short / impact-bass-1).
- Official Brand v1 overlays (mq_00..04, chr_01..04, loc_01..08, Intro @ 71.58s spoken cue, 16s Outro).
- Single clean H.265 NVENC cq 23 delivery (uniform -g 30 GOP, ZERO -c copy splices).
"""
from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "desde-el-inmaterium" / "cap-003-guerra-en-el-cielo"
GEN = EP / "assets" / "generated"
OV = EP / "composition" / "brand-v3-overlays"
MUSIC = ROOT / "assets" / "music"
SFX_WHOOSH = ROOT / "assets" / "sfx" / "whoosh-short.mp3"
SFX_IMPACT = ROOT / "assets" / "sfx" / "impact-bass-1.mp3"
NARR_WAV = EP / "audio" / "narration.wav"
RENDERS = EP / "renders"
WORK = RENDERS / "work_v5"
FULL_WAV = WORK / "master-mix-v5.wav"
OUT_DELIVERY = RENDERS / "guerra-en-el-cielo-v4-delivery.mp4"

FPS = 30
W, H = 1920, 1080
OUTRO_DUR = 16.0

# 26 plates mapped to exact scene-timings.json windows (avg ~62s/plate, 0 slow holds!)
# (filename, start_s, end_s, motion_mode, particle_mode, is_host)
TIMELINE = [
    # PRÓLOGO (0.0 -> 94.9s)
    ("p01_host_prologo.jpg",           0.0,   52.0, "push",  "dust", True),
    ("p02_archive_codex_stars.jpg",   52.0,   94.9, "drift", "dust", False),
    # RELATO I — SOREKH / NECRONTYR (94.9 -> 498.1s)
    ("p03_necrontyr_necropolis.jpg",  94.9,  156.0, "drift", "ash",  False),
    ("p04_sorekh_scribe_tombs.jpg",  156.0,  214.0, "push",  "ash",  False),
    ("p05_dying_star_sky.jpg",       214.0,  270.0, "pull",  "ash",  False),
    ("p06_triarch_court_hall.jpg",   270.0,  320.2, "push",  "dust", False),
    ("p07_envoy_vessel_departure.jpg",320.2, 378.0, "drift", "ash",  False),
    ("p08_herald_plaza_proclamation.jpg",378.0,438.0,"push",  "ash",  False),
    ("p09_sorekh_new_tablet.jpg",    438.0,  498.1, "push",  "dust", False),
    # INTERVENCIÓN I — EL BIBLIOTECARIO (498.1 -> 582.9s)
    ("p10_host_intervencion_1.jpg",  498.1,  582.9, "push",  "dust", True),
    # RELATO II — MENKHUR / BIOTRANSFERENCIA (582.9 -> 1017.2s)
    ("p11_forge_city_ash.jpg",       582.9,  640.0, "drift", "ash",  False),
    ("p12_menkhur_hammer_bench.jpg", 640.0,  695.0, "push",  "dust", False),
    ("p13_star_god_emissary.jpg",    695.0,  750.0, "pull",  "dust", False),
    ("p14_furnace_march_queue.jpg",  750.0,  806.0, "push",  "ash",  False),
    ("p15_young_brother_amulet.jpg", 806.0,  858.0, "push",  "dust", False),
    ("p16_living_metal_exit.jpg",    858.0,  912.0, "drift", "ash",  False),
    ("p17_wooden_amulet_floor.jpg",  912.0,  964.0, "push",  "dust", False),
    ("p18_immortal_legions_plain.jpg",964.0,1017.2, "pull",  "ash",  False),
    # INTERVENCIÓN II — EL BIBLIOTECARIO (1017.2 -> 1105.5s)
    ("p19_host_intervencion_2.jpg", 1017.2, 1105.5, "push",  "dust", True),
    # RELATO III — ILYRAE / LA GUERRA QUE QUEMÓ EL CIELO (1105.5 -> 1479.6s)
    ("p20_webway_gates.jpg",        1105.5, 1180.0, "drift", "dust", False),
    ("p21_ilyrae_sentinel.jpg",     1180.0, 1254.0, "push",  "ash",  False),
    ("p22_immaterium_breach.jpg",   1254.0, 1330.0, "pull",  "ash",  False),
    ("p23_broken_altar_ruins.jpg",  1330.0, 1405.0, "drift", "ash",  False),
    ("p24_shattered_star_prison.jpg",1405.0,1479.6, "push",  "dust", False),
    # INTERVENCIÓN III — EL BIBLIOTECARIO (1479.6 -> 1541.8s)
    ("p25_host_intervencion_3.jpg", 1479.6, 1541.8, "push",  "dust", True),
    # EPÍLOGO — EL BIBLIOTECARIO (1541.8 -> 1620.6s)
    ("p26_host_epilogo_archive.jpg",1541.8, 1620.6, "pull",  "dust", True),
]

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

OVERLAYS = [
    ("mq_00_prologo.png",         0.6,    6.5),
    ("_qa_kit_intro.png",        70.4,    7.8),
    ("mq_01_relato1.png",        95.2,    6.6),
    ("loc_01_necrontyr.png",    103.0,    8.0),
    ("chr_01_sorekh.png",       113.0,    8.5),
    ("loc_02_biotransfer.png",  752.0,    8.0),
    ("chr_04_bibliotecario.png",498.6,    8.0),
    ("loc_03_moraleja1.png",    538.4,    9.4),
    ("mq_02_relato2.png",       583.2,    6.6),
    ("chr_02_menkhur.png",      591.0,    8.5),
    ("loc_04_telarana.png",    1107.0,    8.0),
    ("loc_05_plaga.png",       1256.0,    8.0),
    ("loc_06_moraleja2.png",   1057.3,    9.5),
    ("mq_03_relato3.png",      1105.8,    6.6),
    ("chr_03_ilyrae.png",      1182.0,    8.5),
    ("loc_07_fragmentacion.png",1407.0,   8.0),
    ("loc_08_moraleja3.png",   1512.6,   12.2),
    ("mq_04_epilogo.png",      1542.2,    6.6),
]

# Subtle synced SFX cues: (time_s, kind)
SFX_CUES = [
    (0.6, "whoosh"), (94.9, "impact"), (95.2, "whoosh"), (113.0, "whoosh"),
    (498.1, "impact"), (582.9, "impact"), (583.2, "whoosh"), (591.0, "whoosh"),
    (1017.2, "impact"), (1105.5, "impact"), (1105.8, "whoosh"), (1182.0, "whoosh"),
    (1479.6, "impact"), (1541.8, "impact"), (1542.2, "whoosh"),
]


def probe_dur(p: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip())


def gen_particle_loop(out_mov: Path, duration_s: float, mode: str) -> None:
    """Reusable deterministic 12s transparent particle loop (tiled seamlessly via -stream_loop -1)."""
    from PIL import Image, ImageDraw
    n_frames = int(round(duration_s * FPS))
    rng = random.Random(50101 if mode == "dust" else 50102)
    count = 85 if mode == "dust" else 120
    ps = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "r": rng.uniform(1.4, 3.6) if mode == "dust" else rng.uniform(1.2, 3.0),
        "vx": rng.uniform(-12, 12) if mode == "dust" else rng.uniform(-38, -14),
        "vy": rng.uniform(-22, -8) if mode == "dust" else rng.uniform(10, 28),
        "a": rng.uniform(0.16, 0.54) if mode == "dust" else rng.uniform(0.15, 0.45),
        "ph": rng.uniform(0, math.tau),
    } for _ in range(count)]
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(out_mov),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for f in range(n_frames):
        t = f / FPS
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        for p in ps:
            x = (p["x"] + p["vx"] * t + math.sin(t * math.tau / duration_s + p["ph"]) * 10.0) % W
            y = (p["y"] + p["vy"] * t) % H
            tw = 0.65 + 0.35 * math.sin(t * math.tau * 2 / duration_s + p["ph"])
            al = int(255 * p["a"] * tw)
            col = (232, 198, 118, al) if mode == "dust" else (205, 194, 174, al)
            r = p["r"]
            dr.ellipse((x - r, y - r, x + r, y + r), fill=col)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"particle loop failed: {mode}")
    print(f"OK particle loop ({mode}, {duration_s:.1f}s)")


def build_audio(orig_dur: float) -> float:
    total = round(orig_dur + OUTRO_DUR, 3)
    inputs = ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-i", str(NARR_WAV)]
    fc = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[narr]"]
    labels = ["[0:a]", "[narr]"]
    idx = 2
    for i, (rel, st, en, vol) in enumerate(MUSIC_BEDS):
        ec = min(en, total)
        dur = ec - st
        if dur <= 1.0:
            continue
        inputs += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(MUSIC / rel)]
        dm = int(round(st * 1000))
        lbl = f"m{i}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=3200,volume={vol:.3f},"
            f"afade=t=in:st=0:d=2.0,afade=t=out:st={max(0.0, dur-2.5):.2f}:d=2.5,adelay={dm}|{dm}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
        idx += 1
    for j, (st, kind) in enumerate(SFX_CUES):
        if st >= total - 0.5:
            continue
        src = SFX_WHOOSH if kind == "whoosh" else SFX_IMPACT
        vol = 0.20 if kind == "whoosh" else 0.16
        inputs += ["-i", str(src)]
        dm = int(round(st * 1000))
        lbl = f"s{j}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol:.3f},adelay={dm}|{dm}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
        idx += 1
    fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.92[aout]")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", ";".join(fc), "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-t", f"{total:.3f}", str(FULL_WAV),
    ], check=True)
    print(f"AUDIO OK: {FULL_WAV.name} ({total:.2f}s, {FULL_WAV.stat().st_size / 1e6:.1f} MB)")
    return total


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    RENDERS.mkdir(parents=True, exist_ok=True)
    orig_dur = probe_dur(NARR_WAV)
    total_dur = build_audio(orig_dur)

    dust_mov = WORK / "dust_loop.mov"
    ash_mov = WORK / "ash_loop.mov"
    if not dust_mov.exists():
        gen_particle_loop(dust_mov, 12.0, "dust")
    if not ash_mov.exists():
        gen_particle_loop(ash_mov, 12.0, "ash")

    concat_list = WORK / "concat_v5.txt"
    lines = []
    for i, (fn, st, en, mode, pmode, is_host) in enumerate(TIMELINE):
        img = GEN / fn
        if not img.exists():
            raise FileNotFoundError(f"Missing plate: {img}")
        end_t = orig_dur if i == len(TIMELINE) - 1 else en
        dur = end_t - st
        nf = max(1, int(round(dur * FPS)))
        seg_mp4 = WORK / f"v5_seg_{i:02d}.mp4"
        if mode == "push":
            zp = f"zoompan=z='1+0.065*(on/{nf})':x='iw/2-(iw/zoom/2)':y='ih*0.44-(ih/zoom*0.44)':d={nf}:s={W}x{H}:fps={FPS}"
        elif mode == "pull":
            zp = f"zoompan=z='1.065-0.060*(on/{nf})':x='iw/2-(iw/zoom/2)':y='ih*0.46-(ih/zoom*0.46)':d={nf}:s={W}x{H}:fps={FPS}"
        else:
            zp = f"zoompan=z='1.02+0.05*(on/{nf})':x='(iw/2-(iw/zoom/2))+(iw*0.03*(on/{nf}))':y='ih*0.46-(ih/zoom*0.46)':d={nf}:s={W}x{H}:fps={FPS}"
        grade = (
            "eq=brightness='0.012*sin(2*PI*t*1.8)+0.007*sin(2*PI*t*4.1)':contrast=1.04:saturation=1.02"
            if is_host else "eq=contrast=1.05:saturation=0.98"
        )
        pmov = dust_mov if pmode == "dust" else ash_mov
        fc = (
            f"[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,{zp},format=rgba,{grade}[bg];"
            f"[bg][1:v]overlay=0:0:shortest=1:format=auto,"
            f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45,"
            f"vignette=angle=PI/4.6,format=yuv420p[vout]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(img), "-stream_loop", "-1", "-i", str(pmov),
            "-filter_complex", fc, "-map", "[vout]",
            "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
            "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-t", f"{dur:.3f}", "-an",
            str(seg_mp4),
        ], check=True)
        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/26: {fn} ({dur:.1f}s, {mode}, {pmode}{' HOST' if is_host else ''})", flush=True)

    # Outro 16s segment
    outro_mp4 = WORK / "v5_seg_26_outro.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{OUTRO_DUR:.3f}", "-i", str(OV / "_qa_kit_outro.png"),
        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
               f"fade=t=in:st=0:d=0.6,fade=t=out:st={OUTRO_DUR-1.0:.2f}:d=1.0,setsar=1,fps={FPS},format=yuv420p",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-an",
        str(outro_mp4),
    ], check=True)
    lines.append(f"file '{outro_mp4}'\n")
    concat_list.write_text("".join(lines), encoding="utf-8")

    # Final pass: composite Brand v1 overlays onto continuous 2.5D video + unbroken audio mix
    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat_list), "-i", str(FULL_WAV)]
    fc_parts = []
    last = "[0:v]"
    for idx, (fname, st, dur) in enumerate(OVERLAYS):
        in_i = idx + 2
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-i", str(OV / fname)]
        ov_lbl, out_lbl = f"ov{idx}", f"v{idx}"
        fo_st = max(0.0, dur - 0.55)
        fc_parts.append(
            f"[{in_i}:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={fo_st:.2f}:d=0.55:alpha=1,"
            f"setpts=PTS-STARTPTS+{st:.2f}/TB[{ov_lbl}]"
        )
        fc_parts.append(
            f"{last}[{ov_lbl}]overlay=0:0:enable='between(t,{st:.2f},{st+dur:.2f})':eof_action=pass[{out_lbl}]"
        )
        last = f"[{out_lbl}]"

    tmp_out = RENDERS / "guerra-en-el-cielo-v5-tmp.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", last, "-map", "1:a",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-g", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}", "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)
    tmp_out.replace(OUT_DELIVERY)

    for f in WORK.glob("v5_seg_*.mp4"):
        f.unlink(missing_ok=True)
    concat_list.unlink(missing_ok=True)
    print(f"PERFECT V5 2.5D DELIVERY OK: {OUT_DELIVERY} ({OUT_DELIVERY.stat().st_size / 1e6:.1f} MB, {total_dur:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
