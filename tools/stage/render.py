#!/usr/bin/env python3
"""Deterministic theme bridge + Playwright-to-H.265-NVENC renderer for tools/stage/.

Zero channel names or colors hardcoded here: reads palette & identity dynamically from
channels/<channel_id>/layout-contract.yaml and profile.yaml.

Usage:
  uv run --with playwright --with pyyaml python3 tools/stage/render.py \
    --channel en-contexto --aspect 16:9 --duration 26 --fps 30 \
    --html tools/stage/preview.html --out out/smoke-stage.mp4 [--audio audio.wav] [--readcheck-only]
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import socketserver
import subprocess
import threading
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
RECODE_SH = ROOT / "tools" / "recode_h265_nvenc.sh"


def _is_light_hex(hex_color: str) -> bool:
    h = str(hex_color or "#0D1114").lstrip("#")
    if len(h) != 6:
        return False
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) > 150


def _wcag_contrast(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between two #RRGGBB colors (from readability.js blueprint)."""
    def _lum(hx: str) -> float:
        h = str(hx or "#000000").lstrip("#")
        if len(h) != 6:
            return 0.0
        rgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    l1, l2 = _lum(fg_hex), _lum(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def load_channel_theme(channel_id: str) -> dict:
    """Resolve a channel's pure visual theme payload from its YAML contracts."""
    ch_dir = ROOT / "channels" / channel_id
    lc_path = ch_dir / "layout-contract.yaml"
    prof_path = ch_dir / "profile.yaml"
    if not lc_path.exists():
        raise SystemExit(f"missing layout-contract.yaml for channel '{channel_id}'")
    lc = yaml.safe_load(lc_path.read_text(encoding="utf-8")) or {}
    prof = yaml.safe_load(prof_path.read_text(encoding="utf-8")) or {} if prof_path.exists() else {}
    raw_pal = lc.get("palette") or {}
    bg = raw_pal.get("bg", "#0D1114")
    # Normalize channel-specific token aliases into the neutral stage theme contract
    accent = (
        raw_pal.get("accent")
        or raw_pal.get("atlas_blue")
        or raw_pal.get("lime")
        or raw_pal.get("brass")
        or raw_pal.get("gold")
        or "#8BE02C"
    )
    accent2 = (
        raw_pal.get("accent2")
        or raw_pal.get("marker_yellow")
        or raw_pal.get("amber")
        or raw_pal.get("ochre")
        or "#F5B841"
    )
    danger = raw_pal.get("danger") or raw_pal.get("signal_red") or raw_pal.get("red_hype") or "#E85D4A"
    good = raw_pal.get("good") or raw_pal.get("good_green") or "#167A5B"
    ink = raw_pal.get("ink", "#F2F5F3")
    surface = raw_pal.get("surface", "#141A1F")
    cr_bg = _wcag_contrast(ink, bg)
    cr_sf = _wcag_contrast(ink, surface)
    if cr_bg < 4.5 or cr_sf < 4.5:
        print(f"WARN contrast ({channel_id}): ink/bg={cr_bg:.2f}, ink/surface={cr_sf:.2f} (WCAG AA recommends >= 4.5)")
    return {
        "channel": channel_id,
        "name": str(prof.get("name") or channel_id).upper(),
        "palette": {
            "bg": bg,
            "surface": raw_pal.get("surface", "#141A1F"),
            "surface_alt": raw_pal.get("surface_alt", "#1B2329"),
            "ink": raw_pal.get("ink", "#F2F5F3"),
            "ink_soft": raw_pal.get("ink_soft", "#9AA6A0"),
            "accent": accent,
            "accent2": accent2,
            "danger": danger,
            "good": good,
            "isLight": _is_light_hex(bg),
        },
        "short_endcard": lc.get("short_endcard") or {},
    }


def run_readcheck(page, dur: float, aspect: str, samples: int = 8) -> list[str]:
    issues: list[str] = []
    for i in range(samples):
        t = round(((i + 0.45) / samples) * dur, 2)
        snap = page.evaluate("(sec) => window.__EXPLAINER_READCHECK__(sec)", t)
        for box in snap.get("texts", []):
            if box.get("alpha", 1) < 0.45:
                continue
            if box["x0"] < 14 or box["x1"] > snap["width"] - 14 or box["y0"] < 14 or box["y1"] > snap["height"] - 14:
                issues.append(f"[{aspect} t={t}s] OUT_OF_BOUNDS: {box['text'][:32]}")
        texts = [b for b in snap.get("texts", []) if b.get("alpha", 1) >= 0.55 and b.get("role") != "stamp"]
        for a_i in range(len(texts)):
            for b_i in range(a_i + 1, len(texts)):
                a, b = texts[a_i], texts[b_i]
                ix = max(0, min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]))
                iy = max(0, min(a["y1"], b["y1"]) - max(a["y0"], b["y0"]))
                inter = ix * iy
                if inter > 0:
                    min_a = max(1, min((a["x1"] - a["x0"]) * (a["y1"] - a["y0"]), (b["x1"] - b["x0"]) * (b["y1"] - b["y0"])))
                    if inter / min_a > 0.32:
                        issues.append(f"[{aspect} t={t}s] OVERLAP {int(100*inter/min_a)}%: '{a['text'][:22]}' <-> '{b['text'][:22]}'")
    return issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", default="", help="Channel id to load pure theme from layout-contract.yaml")
    ap.add_argument("--html", default="tools/stage/preview.html", help="HTML path relative to repo root")
    ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--duration", type=float, default=0.0, help="Override stage window.DUR (0 = use stage value)")
    ap.add_argument("--audio", default="", help="Optional WAV/MP3 audio track to mux")
    ap.add_argument("--out", default="", help="Final H.265 delivery MP4 path")
    ap.add_argument("--cq", default="23", help="NVENC cq value (default 23)")
    ap.add_argument("--readcheck-only", action="store_true")
    args = ap.parse_args()

    w, h = (1080, 1920) if args.aspect == "9:16" else (1920, 1080)
    theme_json = json.dumps(load_channel_theme(args.channel), ensure_ascii=False) if args.channel else ""

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *a):
            pass

    handler = functools.partial(QuietHandler, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            errs: list[str] = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.on("console", lambda m: errs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

            if theme_json:
                page.add_init_script(f"window.__CHANNEL_THEME__ = {theme_json};")

            url = f"http://127.0.0.1:{port}/{args.html.lstrip('/')}?aspect={args.aspect}&capture=1"
            page.goto(url, wait_until="networkidle", timeout=25000)
            page.wait_for_function("() => window.READY === true && typeof window.__EXPLAINER_READCHECK__ === 'function'", timeout=12000)

            dur = float(args.duration or page.evaluate("() => window.DUR || 10"))
            issues = run_readcheck(page, dur, args.aspect)
            issues.extend([f"JS: {e}" for e in errs])
            if issues:
                print(f"FAIL readcheck ({args.aspect}): {len(issues)} issue(s)")
                for iss in issues:
                    print("  -", iss)
                browser.close()
                return 1
            print(f"OK readcheck ({args.aspect}, dur={dur:.2f}s): 0 issues")
            if args.readcheck_only:
                browser.close()
                return 0

            if not args.out:
                raise SystemExit("--out is required unless --readcheck-only is passed")
            out_path = Path(args.out).resolve()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            master_path = out_path.with_name(out_path.stem + "-master.mp4")

            total_frames = int(round(dur * args.fps))
            cmd = [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "image2pipe", "-vcodec", "png", "-r", str(args.fps), "-i", "-",
            ]
            if args.audio:
                cmd += ["-i", str(Path(args.audio).resolve())]
            cmd += [
                "-c:v", "libx264", "-preset", "veryfast", "-b:v", "8M", "-maxrate", "8M", "-bufsize", "16M",
                "-pix_fmt", "yuv420p", "-g", str(args.fps), "-movflags", "+faststart",
            ]
            if args.audio:
                cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest"]
            cmd += [str(master_path)]

            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            assert proc.stdin is not None
            for fi in range(total_frames):
                t = fi / args.fps
                page.evaluate("(sec) => window.__EXPLAINER_READCHECK__(sec)", t)
                proc.stdin.write(page.screenshot(type="png"))
            proc.stdin.close()
            rc = proc.wait()
            browser.close()
            if rc != 0:
                raise SystemExit(f"ffmpeg master failed rc={rc}")

            subprocess.run([str(RECODE_SH), str(master_path), str(out_path), str(args.cq)], check=True)
            if out_path.exists() and out_path.stat().st_size > 100_000:
                master_path.unlink(missing_ok=True)
            print(f"OK DELIVERY: {out_path} ({out_path.stat().st_size / (1024*1024):.1f} MB)")
            return 0
    finally:
        srv.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
