#!/usr/bin/env python3
"""Build El Silbon v3 HyperFrames composition + mixed 0.77x audio from review/project.json."""

from __future__ import annotations

import errno
import json
import os
import shutil
import subprocess
from pathlib import Path

BASE = Path("channels/el-umbral/el-silbon")
REV = BASE / "review"
COMP = BASE / "composition-v3"
ASSETS = COMP / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def render_track_wav(proj: dict, media_by_id: dict, total_dur: float, track_id: str, out_wav: Path) -> None:
    clips = sorted([c for c in proj["clips"] if c.get("track") == track_id], key=lambda x: float(x["start"]))
    if not clips:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
            "-i", f"anullsrc=r=48000:cl=stereo:d={total_dur:.3f}", str(out_wav)
        ])
        return
    inputs: list[str] = []
    fc: list[str] = []
    labels: list[str] = []
    # Put full-length silence FIRST so amix duration=first spans the entire timeline!
    inputs += ["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={total_dur:.3f}"]
    labels.append("[0:a]")
    for idx, c in enumerate(clips, start=1):
        m = media_by_id[c["mediaId"]]
        fp = REV / "media" / m["name"]
        inputs += ["-i", str(fp)]
        delay_ms = int(round(float(c["start"]) * 1000))
        dur = float(c["duration"])
        vol = float((c.get("props") or {}).get("volume", 1.0))
        lbl = f"a{idx}"
        fc.append(
            f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,volume={vol:.4f},adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
    fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0[out]")
    fc_path = COMP / f".fc_{track_id}.txt"
    fc_path.write_text(";\n".join(fc), encoding="utf-8")
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", *inputs,
        "-filter_complex_script", str(fc_path),
        "-map", "[out]", "-t", f"{total_dur:.3f}",
        "-ar", "48000", "-ac", "2", str(out_wav)
    ])
    fc_path.unlink(missing_ok=True)
    print(f"Rendered {track_id}: {len(clips)} clips -> {out_wav.name} ({out_wav.stat().st_size / 1e6:.1f} MB)", flush=True)


def main() -> None:
    proj = json.loads((REV / "project.json").read_text(encoding="utf-8"))
    media_by_id = {m["id"]: m for m in proj["media"]}
    total_dur = float(proj["outPoint"])

    # 1. Mix A1 + A2 + A3 with silence-first anchor (reuse if already built & exact length)
    mix_wav = ASSETS / "master-mix.wav"
    if not mix_wav.is_file() or mix_wav.stat().st_size < 100_000_000:
        a1, a2, a3 = COMP / "stem_a1.wav", COMP / "stem_a2.wav", COMP / "stem_a3.wav"
        render_track_wav(proj, media_by_id, total_dur, "A1", a1)
        render_track_wav(proj, media_by_id, total_dur, "A2", a2)
        render_track_wav(proj, media_by_id, total_dur, "A3", a3)
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(a1), "-i", str(a2), "-i", str(a3),
            "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92[out]",
            "-map", "[out]", "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2", str(mix_wav)
        ])
        for p in (a1, a2, a3):
            p.unlink(missing_ok=True)
    probed = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mix_wav)
    ], text=True).strip())
    print(f"master-mix.wav: {probed:.1f}s ({probed/60:.2f}m), {mix_wav.stat().st_size / 1e6:.1f} MB", flush=True)
    if abs(probed - total_dur) > 2.0:
        raise RuntimeError(f"duration mismatch: probed={probed:.1f}s vs expected={total_dur:.1f}s")

    # 2. Copy CSS kit + hardlink V1 images locally
    for fn in ("tokens.css", "components.css"):
        shutil.copy2(Path("channels/el-umbral/templates/components") / fn, ASSETS / fn)

    v1_clips = sorted([c for c in proj["clips"] if c.get("track") == "V1"], key=lambda x: float(x["start"]))
    v1_data = []
    for c in v1_clips:
        m = media_by_id[c["mediaId"]]
        if m["name"] == "bumper_intro_hook.jpg":
            # Option A (2026-12-29): keep animated SVG .eu-bumper only; avoid double logo
            if v1_data:
                v1_data[-1]["end"] = round(float(c["start"]) + float(c["duration"]), 3)
            continue
        src = REV / "media" / m["name"]
        dst = ASSETS / m["name"]
        if not dst.exists():
            try:
                os.link(src, dst)
            except OSError as exc:
                if exc.errno != errno.EXDEV:
                    raise
                shutil.copy2(src, dst)
        v1_data.append({
            "src": f"assets/{m['name']}",
            "start": round(float(c["start"]), 3),
            "end": round(float(c["start"]) + float(c["duration"]), 3),
        })

    v2_clips = sorted([c for c in proj["clips"] if c.get("track") == "V2"], key=lambda x: float(x["start"]))
    v2_data = [
        {
            "start": round(float(c["start"]), 3),
            "end": round(float(c["start"]) + float(c["duration"]), 3),
            "text": (c.get("props") or {}).get("text", ""),
        }
        for c in v2_clips
    ]

    v3_clips = sorted([c for c in proj["clips"] if c.get("track") == "V3"], key=lambda x: float(x["start"]))
    v3_data = []
    for c in v3_clips:
        raw_lbl = str((c.get("props") or {}).get("text", ""))
        if "—" in raw_lbl:
            eyebrow, title = [p.strip() for p in raw_lbl.split("—", 1)]
        else:
            eyebrow, title = "El Umbral", raw_lbl
        v3_data.append({
            "eyebrow": eyebrow,
            "title": title,
            "start": round(float(c["start"]), 3),
            "end": round(float(c["start"]) + float(c["duration"]), 3),
        })

    act1_start = v3_data[1]["start"] if len(v3_data) > 1 else 100.0
    bumper_data = {"start": round(max(0.0, act1_start - 4.5), 3), "end": round(act1_start, 3)}
    outro_data = {"start": round(max(0.0, total_dur - 18.0), 3), "end": round(total_dur, 3)}

    (COMP / "hyperframes.json").write_text(json.dumps({
        "name": "el-silbon-v3",
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "duration": round(total_dur, 3),
        "entry": "index.html",
    }, indent=2), encoding="utf-8")

    timeline_json = json.dumps({
        "duration": round(total_dur, 3),
        "v1": v1_data,
        "v2": v2_data,
        "v3": v3_data,
        "bumper": bumper_data,
        "outro": outro_data,
    }, ensure_ascii=False)

    html = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <title>El Silbón v3 — El Umbral</title>
  <link rel="stylesheet" href="assets/tokens.css" />
  <link rel="stylesheet" href="assets/components.css" />
  <style>
    html, body { margin: 0; padding: 0; width: 1920px; height: 1080px; overflow: hidden; background: #040404; }
    .eu-stage { width: 1920px; height: 1080px; border: none; border-radius: 0; aspect-ratio: auto; }
    .eu-frame { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; will-change: transform, opacity; }
    .eu-act-marquee { top: 64px; left: 72px; padding: 18px 34px 18px 26px; max-width: 860px; }
    .eu-act-eyebrow { font-size: 16px; }
    .eu-act-title { font-size: 36px; }
    .eu-caption-wrap { left: 160px; right: 160px; bottom: 72px; }
    .eu-caption { font-size: 36px; padding: 12px 26px; }
  </style>
</head>
<body>
  <div id="root" class="eu-stage" data-cat="mitos" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1920" data-height="1080">
    <audio id="master-audio" src="assets/master-mix.wav" data-start="0" data-duration="__DUR__"></audio>
    <div id="frames"></div>
    <div class="eu-bg-layer"></div>
    <div class="eu-grain"></div>
    <div class="eu-vignette"></div>

    <div class="eu-act-marquee" id="marquee" style="opacity:0">
      <div class="eu-act-eyebrow" id="mqEye"></div>
      <div class="eu-act-title" id="mqTitle"></div>
      <div class="eu-act-rule" id="mqRule"></div>
    </div>

    <div class="eu-bumper" id="bumper" style="opacity:0">
      <svg class="eu-arch-svg" viewBox="0 0 120 150" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path id="archPath" d="M22 142 V64 C22 30 40 12 60 12 C80 12 98 30 98 64 V142"
              stroke="#FF9500" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="360" stroke-dashoffset="360"/>
        <path d="M36 142 V68 C36 42 46 28 60 28 C74 28 84 42 84 68 V142"
              stroke="#F4EFE6" stroke-width="1.2" stroke-opacity="0.45"/>
        <line x1="12" y1="142" x2="108" y2="142" stroke="#FF9500" stroke-width="2" stroke-opacity="0.7"/>
      </svg>
      <div class="eu-bumper-eyebrow">Estás cruzando…</div>
      <div class="eu-bumper-title">El Umbral</div>
      <div class="eu-bumper-sub">Mitos · Sci-Fi · Terror &amp; Suspense</div>
    </div>

    <div class="eu-caption-wrap" id="capWrap" style="opacity:0">
      <div class="eu-caption" id="capText"></div>
    </div>

    <div class="eu-outro" id="outro" style="opacity:0">
      <div class="eu-outro-header">
        <div class="eu-outro-eyebrow">Siguiente historia</div>
        <div class="eu-outro-line">Esta puerta se cierra… pero otra ya está entreabierta.</div>
      </div>
      <div class="eu-outro-grid">
        <div class="eu-next-card">
          <div class="eu-next-label">Video siguiente</div>
          <div class="eu-next-title"></div>
        </div>
        <div class="eu-sub-slot">
          <div class="eu-sub-ring">Suscribirse</div>
        </div>
      </div>
      <div class="eu-outro-foot">El Umbral · Historias autoconclusivas</div>
    </div>
  </div>

  <script>
    const TL = __TL__;
    const framesBox = document.getElementById('frames');
    const imgs = TL.v1.map((s, idx) => {
      const el = document.createElement('img');
      el.className = 'eu-frame';
      el.src = s.src;
      el.dataset.idx = String(idx);
      framesBox.appendChild(el);
      return el;
    });
    const marquee = document.getElementById('marquee');
    const mqEye = document.getElementById('mqEye');
    const mqTitle = document.getElementById('mqTitle');
    const mqRule = document.getElementById('mqRule');
    const bumper = document.getElementById('bumper');
    const archPath = document.getElementById('archPath');
    const capWrap = document.getElementById('capWrap');
    const capText = document.getElementById('capText');
    const outro = document.getElementById('outro');

    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const easeOut = t => 1 - Math.pow(1 - clamp(t, 0, 1), 3);

    function renderAt(sec) {
      const t = clamp(sec, 0, TL.duration);

      for (let i = 0; i < TL.v1.length; i++) {
        const s = TL.v1[i];
        const el = imgs[i];
        const fade = 1.2;
        if (t >= s.start - fade && t <= s.end + fade) {
          const loc = clamp((t - s.start) / Math.max(0.1, s.end - s.start), 0, 1);
          const inOp = clamp((t - (s.start - fade)) / fade, 0, 1);
          const outOp = clamp(((s.end + fade) - t) / fade, 0, 1);
          el.style.opacity = String(Math.min(inOp, outOp));
          const dir = (i % 2 === 0) ? 1 : -1;
          el.style.transform = `scale(${1.02 + loc * 0.06}) translateX(${dir * loc * 18}px)`;
        } else {
          el.style.opacity = '0';
        }
      }

      let activeAct = null;
      for (const a of TL.v3) {
        if (t >= a.start && t <= a.end) { activeAct = a; break; }
      }
      if (activeAct) {
        const loc = (t - activeAct.start) / Math.max(0.1, activeAct.end - activeAct.start);
        const enter = easeOut(loc / 0.18);
        const exit = loc > 0.80 ? 1 - easeOut((loc - 0.80) / 0.20) : 1;
        mqEye.textContent = activeAct.eyebrow;
        mqTitle.textContent = activeAct.title;
        marquee.style.opacity = String(enter * exit);
        marquee.style.transform = `translateX(${(1 - enter) * -28}px)`;
        mqRule.style.transform = `scaleX(${easeOut((loc - 0.06) / 0.35)})`;
      } else {
        marquee.style.opacity = '0';
      }

      const b = TL.bumper;
      if (t >= b.start && t <= b.end) {
        const loc = (t - b.start) / Math.max(0.1, b.end - b.start);
        const op = easeOut(loc / 0.22) * (loc > 0.82 ? 1 - easeOut((loc - 0.82) / 0.18) : 1);
        bumper.style.opacity = String(op);
        archPath.style.strokeDashoffset = String(360 * (1 - easeOut(loc / 0.55)));
        bumper.style.transform = `scale(${0.96 + loc * 0.04})`;
      } else {
        bumper.style.opacity = '0';
      }

      let cap = null;
      for (const c of TL.v2) {
        if (t >= c.start && t <= c.end) { cap = c; break; }
        if (c.start > t) break;
      }
      if (cap && t < TL.outro.start && !(t >= b.start && t <= b.end)) {
        capText.textContent = cap.text;
        capWrap.style.opacity = '1';
      } else {
        capWrap.style.opacity = '0';
      }

      const o = TL.outro;
      if (t >= o.start) {
        const loc = clamp((t - o.start) / Math.max(0.1, o.end - o.start), 0, 1);
        outro.style.opacity = String(easeOut(loc / 0.15));
      } else {
        outro.style.opacity = '0';
      }
    }

    let _curTime = 0;
    const _tl = {
      paused: () => true,
      pause: () => _tl,
      play: () => _tl,
      duration: () => TL.duration,
      time: (v) => { if (v !== undefined) { _curTime = v; renderAt(v); } return _curTime; },
      seek: (v) => { _curTime = v; renderAt(v); return _tl; },
      totalTime: (v) => { if (v !== undefined) { _curTime = v; renderAt(v); } return _curTime; },
      progress: (p) => { if (p !== undefined) { _curTime = p * TL.duration; renderAt(_curTime); } return _curTime / TL.duration; },
      totalProgress: (p) => { if (p !== undefined) { _curTime = p * TL.duration; renderAt(_curTime); } return _curTime / TL.duration; },
      kill: () => {},
    };
    window.__timelines = window.__timelines || {};
    window.__timelines.main = _tl;
    window.hfSeek = (t) => _tl.seek(t);
    document.addEventListener('hf-seek', (e) => { if (e && e.detail && typeof e.detail.time === 'number') _tl.seek(e.detail.time); });
    renderAt(0);
  </script>
</body>
</html>
"""
    html = html.replace("__DUR__", f"{total_dur:.3f}").replace("__TL__", timeline_json)
    (COMP / "index.html").write_text(html, encoding="utf-8")
    print(f"DONE composition-v3/index.html: {len(v1_data)} frames, {len(v2_data)} captions, {len(v3_data)} act marquesinas, total={total_dur:.1f}s ({total_dur/60:.2f}m)", flush=True)


if __name__ == "__main__":
    main()
