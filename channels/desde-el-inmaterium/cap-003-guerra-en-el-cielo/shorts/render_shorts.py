#!/usr/bin/env python3
"""Render 3 self-contained 9:16 Shorts (85-88s, <= 90s cap) with genuine spoken subscribe CTA (L256)
for Cap 003: La Guerra en el Cielo (desde-el-inmaterium).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
CH = ROOT / "channels" / "desde-el-inmaterium"
EP = CH / "cap-003-guerra-en-el-cielo"
FONTS = CH / "branding" / "fonts"
LOGOS = CH / "branding" / "logos"
GEN = EP / "assets" / "generated"
FRAG = EP / "audio" / "fragments"
MUSIC = ROOT / "assets" / "music"
SHORTS_DIR = EP / "shorts"

CTA_WAV = FRAG / "line-0256.wav"  # "Si quieres seguir abriendo estos archivos antiguos conmigo, suscríbete a Desde el Inmaterium."

FONT_CSS = f"""
@font-face {{ font-family: 'Cinzel'; src: url('file://{FONTS}/cinzel-700-normal-latin.woff2') format('woff2'); font-weight: 700; font-display: block; }}
@font-face {{ font-family: 'Cinzel'; src: url('file://{FONTS}/cinzel-900-normal-latin.woff2') format('woff2'); font-weight: 900; font-display: block; }}
@font-face {{ font-family: 'IM Fell English'; src: url('file://{FONTS}/imfellenglish-400-italic-latin.woff2') format('woff2'); font-weight: 400; font-style: italic; font-display: block; }}
"""

SHORTS = [
    {
        "dir": "s1",
        "out": "guerra-en-el-cielo-s1-sorekh-enemigo-delivery.mp4",
        "start_s": 320.17,
        "end_s": 401.39,
        "bg": "g02_scribe_plaza_necrontyr.png",
        "music": "documentary-cold/aftermath.mp3",
        "hook": "EL ODIO QUE UNIÓ<br/>A UNA ESPECIE",
        "kicker": "La Guerra en el Cielo · I",
        "char_role": "Relato I · Necrontyr",
        "char_name": "SOREKH",
        "char_ep": "Escriba de los sepulcros bajos",
        "emblem": "emblema-archivo-v1.jpg",
        "accent": "#D4AF37",
    },
    {
        "dir": "s2",
        "out": "guerra-en-el-cielo-s2-menkhur-hornos-delivery.mp4",
        "start_s": 773.57,
        "end_s": 854.92,
        "bg": "g03_biotransfer_furnaces.png",
        "music": "suspense-horror/distant-tension.mp3",
        "hook": "ENTRARON HUMANOS.<br/>SALIÓ METAL.",
        "kicker": "La Guerra en el Cielo · II",
        "char_role": "Relato II · Forja y ceniza",
        "char_name": "MENKHUR",
        "char_ep": "Testigo de la biotransferencia",
        "emblem": "emblema-mechanicus-generado-v1.jpg",
        "accent": "#5D7F73",
    },
    {
        "dir": "s3",
        "out": "guerra-en-el-cielo-s3-tres-espejos-delivery.mp4",
        "start_s": 1479.60,
        "end_s": 1561.28,
        "bg": "g09_lone_warrior_scarred_galaxy.png",
        "music": "documentary-cold/darkest-child.mp3",
        "hook": "NADIE GANÓ<br/>ESTA GUERRA",
        "kicker": "La Guerra en el Cielo · III",
        "char_role": "Narrador del archivo",
        "char_name": "EL BIBLIOTECARIO",
        "char_ep": "Custodio fuera del tiempo lineal",
        "emblem": "sello-lacre-v2.jpg",
        "accent": "#7A1F1C",
    },
]


def render_overlay_png(cfg: dict, out_png: Path) -> None:
    emb = LOGOS / cfg["emblem"]
    tmp = out_png.with_suffix(".html")
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1080px; height: 1920px; background: transparent; overflow: hidden; }}
    .top {{
      position: absolute; top: 155px; left: 64px; right: 150px;
      text-align: left;
    }}
    .kicker {{
      display: inline-block; background: #7A1F1C; color: #F2E8D5;
      font-family: 'Cinzel', Georgia, serif; font-size: 26px; font-weight: 700;
      letter-spacing: 0.18em; padding: 10px 24px; border: 2px solid #D4AF37;
      text-transform: uppercase; margin-bottom: 18px;
    }}
    .hook {{
      font-family: 'Cinzel', Georgia, serif; font-size: 68px; font-weight: 900;
      color: #F2E8D5; line-height: 1.04; letter-spacing: 0.02em;
      text-shadow: 0 8px 30px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.9);
      text-transform: uppercase;
    }}
    .char {{
      position: absolute; left: 56px; right: 170px; bottom: 420px;
      display: flex; align-items: center; gap: 22px;
      background: linear-gradient(90deg, rgba(20,18,16,0.96), rgba(30,27,24,0.88));
      border-left: 8px solid {cfg['accent']};
      border-top: 2px solid rgba(212,175,55,0.44);
      border-bottom: 2px solid rgba(212,175,55,0.44);
      padding: 20px 26px;
      box-shadow: 0 22px 54px rgba(0,0,0,0.85);
    }}
    .char img {{
      width: 108px; height: 108px; border-radius: 50%; object-fit: cover;
      border: 3px solid #D4AF37; flex: 0 0 108px;
    }}
    .r {{
      font-family: 'Cinzel', Georgia, serif; font-size: 21px; font-weight: 700;
      letter-spacing: 0.18em; color: #D4AF37; text-transform: uppercase;
    }}
    .n {{
      font-family: 'Cinzel', Georgia, serif; font-size: 46px; font-weight: 900;
      color: #F2E8D5; line-height: 1.05; margin-top: 2px;
    }}
    .e {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 28px; color: #E6D8B5; line-height: 1.2; margin-top: 4px;
    }}
    .brand {{
      position: absolute; left: 64px; right: 170px; bottom: 332px;
      font-family: 'Cinzel', Georgia, serif; font-size: 24px; font-weight: 700;
      letter-spacing: 0.22em; color: #D4AF37; text-transform: uppercase;
      text-shadow: 0 4px 14px rgba(0,0,0,0.95);
    }}
    </style></head><body>
      <div class="top">
        <div class="kicker">{cfg['kicker']}</div>
        <div class="hook">{cfg['hook']}</div>
      </div>
      <div class="char">
        <img src="file://{emb}" />
        <div>
          <div class="r">{cfg['char_role']}</div>
          <div class="n">{cfg['char_name']}</div>
          <div class="e">{cfg['char_ep']}</div>
        </div>
      </div>
      <div class="brand">DESDE EL INMATERIUM · VIDEO COMPLETO EN EL CANAL</div>
    </body></html>"""
    tmp.write_text(html, encoding="utf-8")
    subprocess.run([
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", "--default-background-color=00000000",
        "--window-size=1080,1920", f"--screenshot={out_png}", f"file://{tmp}",
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tmp.unlink(missing_ok=True)


def probe_dur(p: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip())


def build_short(cfg: dict) -> None:
    sdir = SHORTS_DIR / cfg["dir"]
    sdir.mkdir(parents=True, exist_ok=True)
    ov_png = sdir / "overlay-9x16.png"
    render_overlay_png(cfg, ov_png)

    narr_src = EP / "audio" / "narration.wav"
    body_dur = cfg["end_s"] - cfg["start_s"]
    cta_dur = probe_dur(CTA_WAV)
    gap = 0.35
    total = round(body_dur + gap + cta_dur, 2)
    assert total <= 90.0, f"{cfg['out']} exceeds 90s cap: {total:.2f}s"

    mix_wav = sdir / "_mix.wav"
    cta_delay = int(round((body_dur + gap) * 1000))
    fc_a = (
        f"[0:a]atrim={cfg['start_s']:.3f}:{cfg['end_s']:.3f},asetpts=PTS-STARTPTS,"
        f"aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d=0.15,"
        f"afade=t=out:st={body_dur-0.25:.3f}:d=0.25[body];"
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={cta_delay}|{cta_delay}[cta];"
        f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=3200,volume=0.14,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={total-1.6:.3f}:d=1.6[mus];"
        f"[body][cta][mus]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.92[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(narr_src),
        "-i", str(CTA_WAV),
        "-stream_loop", "-1", "-t", f"{total:.3f}", "-i", str(MUSIC / cfg["music"]),
        "-filter_complex", fc_a,
        "-map", "[aout]", "-t", f"{total:.3f}", "-ar", "48000", "-ac", "2",
        str(mix_wav),
    ], check=True)

    out_mp4 = sdir / cfg["out"]
    bg_img = GEN / cfg["bg"]
    # Trim bottom-corner model signature before 9:16 vertical crop
    fc_v = (
        f"[0:v]crop=iw*0.90:ih*0.90:iw*0.05:ih*0.02,"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"eq=contrast=1.08:brightness=-0.06:saturation=0.94,setsar=1,fps=30,format=yuv420p[bg];"
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1[ov];"
        f"[bg][ov]overlay=0:0,fade=t=in:st=0:d=0.3,fade=t=out:st={total-0.6:.3f}:d=0.6[vout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{total:.3f}", "-i", str(bg_img),
        "-loop", "1", "-t", f"{total:.3f}", "-i", str(ov_png),
        "-i", str(mix_wav),
        "-filter_complex", fc_v,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-g", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total:.3f}",
        "-movflags", "+faststart",
        str(out_mp4),
    ], check=True)
    mix_wav.unlink(missing_ok=True)
    print(f"OK {out_mp4.name} ({total:.2f}s, {out_mp4.stat().st_size / 1e6:.1f} MB)")


def main() -> int:
    for cfg in SHORTS:
        build_short(cfg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
