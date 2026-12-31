#!/usr/bin/env python3
"""M7.1 — Multi-platform social bundle exporter (zero external approvals, $0).

Reads an episode's `publication.json`, verifies every Short is <= 90.0s, optionally
transcodes each HEVC Short into Meta/TikTok-safe H.264 MP4 (1080x1920, 30 fps,
yuv420p, aac 48 kHz, +faststart), and writes platform-specific captions with
baked-in funnel & AI-disclosure rules into `<episode>/social-bundle/`.

Platform rules enforced (docs/research-multiplatform-2026-12-25.md & 2026-12-28):
  - Facebook Reels : <= 90s; clickable YouTube link placed in `first_comment`
  - Instagram Reels: <= 90s; no dead URL in caption -> bio link pointer
  - TikTok         : > 60s & <= 90s; channel search + YT button pointer, is_aigc=true
  - Threads        : <= 500 chars
  - X (Twitter)    : NO URL in main post (avoids 13x $0.20 vs $0.015 API spike); URL in reply

Usage:
  python3 tools/export_social_bundle.py <publication.json> [--dry-run] [--skip-encode]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS_YAML = ROOT / "workers" / "platforms.yaml"
AI_LINE = "Contenido asistido por IA."
URL_RE = re.compile(r"https?://|youtu\.be/|www\.", re.IGNORECASE)


def load_short_platforms(registry_path: Path = PLATFORMS_YAML) -> tuple[dict[str, dict], float]:
    """Load non-YouTube short-capable platforms and tightest max_short_s cap."""
    raw = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
    all_p = raw.get("platforms") or {}
    caps = [
        float(cfg["max_short_s"])
        for cfg in all_p.values()
        if isinstance(cfg, dict) and "short" in (cfg.get("formats") or []) and cfg.get("max_short_s")
    ]
    max_short_s = min(caps) if caps else 90.0
    targets = {
        pid: cfg
        for pid, cfg in all_p.items()
        if pid != "youtube" and isinstance(cfg, dict) and "short" in (cfg.get("formats") or [])
    }
    return targets, max_short_s


def probe_video(p: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_name,codec_type",
         "-show_entries", "format=duration,size", "-of", "json", str(p)],
        text=True,
    )
    info = json.loads(out)
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    fmt = info.get("format", {})
    return {
        "duration_s": float(fmt.get("duration", 0.0)),
        "size_mb": float(fmt.get("size", 0.0)) / (1024 * 1024),
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "codec": str(vs.get("codec_name", "")),
    }


def _strip_hashtags(text: str) -> str:
    return " ".join(w for w in text.split() if not w.startswith("#")).strip()


def validate_platform_copy(pid: str, cfg: dict, text: str) -> list[str]:
    """Enforce declarative workers/platforms.yaml guardrails on generated copy."""
    errs: list[str] = []
    max_chars = cfg.get("max_caption_chars")
    if max_chars and len(text) > int(max_chars):
        errs.append(f"{pid}: caption length {len(text)} > max_caption_chars ({max_chars})")
    if cfg.get("forbid_url_in_caption") and URL_RE.search(text):
        errs.append(f"{pid}: forbidden URL found in caption (forbid_url_in_caption=true)")
    for word in (cfg.get("forbid_words_in_caption") or []):
        if re.search(rf"\b{re.escape(str(word))}\b", text, re.IGNORECASE):
            errs.append(f"{pid}: forbidden word '{word}' found in caption")
    return errs


def build_platform_copy(
    channel_name: str,
    short_item: dict,
    long_url: str,
    uses_ai: bool,
    platforms: dict[str, dict] | None = None,
) -> dict:
    if platforms is None:
        platforms, _ = load_short_platforms()

    title = _strip_hashtags(short_item.get("title", "")).strip()
    desc_lines = (short_item.get("description") or "").splitlines()
    desc_first = desc_lines[0].strip() if desc_lines else ""
    tags = [t.replace(" ", "") for t in (short_item.get("tags") or []) if t.lower() != "shorts"][:4]
    htags = " ".join(f"#{t}" for t in tags)
    ai = f" ({AI_LINE})" if uses_ai else ""
    url_hint = long_url if (long_url and "TBD" not in long_url) else "<URL_VIDEO_LARGO>"

    out: dict[str, dict] = {}
    violations: list[str] = []

    for pid, cfg in platforms.items():
        policy = str(cfg.get("link_policy") or "search_prompt")
        max_chars = int(cfg["max_caption_chars"]) if cfg.get("max_caption_chars") else None
        ai_field = str(cfg.get("ai_flag_field") or "disclosure_text")
        req_ai = bool(cfg.get("requires_ai_flag", True))
        forbid_words = {str(w).lower() for w in (cfg.get("forbid_words_in_caption") or [])}
        source_hint = channel_name if "youtube" in forbid_words else f"YouTube: {channel_name}"

        entry: dict = {}
        if policy == "first_comment":
            main_text = f"{title}\n\n{desc_first}\nVideo completo en {channel_name} (link en el primer comentario).{ai}\n\n{htags}".strip()
            entry["caption"] = main_text[:max_chars] if max_chars else main_text
            entry["first_comment"] = f"Video completo: {url_hint}"
            text_key = "caption"
        elif policy == "bio":
            main_text = f"{title}\n\n{desc_first}\nVideo completo en el link del perfil ({channel_name}).{ai}\n\n{htags}".strip()
            entry["caption"] = main_text[:max_chars] if max_chars else main_text
            text_key = "caption"
        elif policy == "reply":
            main_text = f"{title}\n\n{desc_first}{ai}".strip()
            entry["post_text"] = main_text[:max_chars] if max_chars else main_text
            entry["reply_text"] = f"Video completo en {channel_name}: {url_hint}"
            text_key = "post_text"
        elif policy == "description":
            main_text = f"{title}\n\n{desc_first}\nVideo completo: {url_hint}{ai}\n\n{htags}".strip()
            entry["caption"] = main_text[:max_chars] if max_chars else main_text
            text_key = "caption"
        elif pid == "tiktok":
            main_text = f"{title} — Video completo en {source_hint}.{ai} {htags} #shorts".strip()
            entry["title"] = main_text[:2200]
            text_key = "title"
        else:
            main_text = f"{title}. {desc_first} (Completo en {source_hint}){ai}".strip()
            entry["text"] = main_text[:max_chars] if max_chars else main_text
            text_key = "text"

        if req_ai and ai_field != "disclosure_text":
            entry[ai_field] = bool(uses_ai)

        violations.extend(validate_platform_copy(pid, cfg, str(entry[text_key])))
        out[pid] = entry

    if violations:
        raise ValueError("Platform policy violations:\n  - " + "\n  - ".join(violations))
    return out


def transcode_h264(src: Path, dst: Path) -> None:
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(src),
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "6M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(dst),
    ], check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Export multi-platform H.264 Shorts bundle + copy.")
    ap.add_argument("publication_json")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-encode", action="store_true")
    args = ap.parse_args()

    pub_path = Path(args.publication_json).resolve()
    ep_dir = pub_path.parent
    data = json.loads(pub_path.read_text(encoding="utf-8"))
    channel_id = data.get("channel") or ep_dir.parent.name
    channel_name = channel_id.replace("-", " ").title()
    uses_ai = bool(data.get("uses_ai", True))
    long_url = (data.get("long") or {}).get("url") or "TBD"
    shorts = data.get("shorts") or []
    if not shorts:
        raise SystemExit(f"FAIL: no shorts[] found in {pub_path}")

    platforms, max_short_s = load_short_platforms()
    bundle_dir = ep_dir / "social-bundle"
    if not args.dry_run:
        bundle_dir.mkdir(parents=True, exist_ok=True)

    manifest_items = []
    md_lines = [
        f"# Social Bundle — {ep_dir.name} (`{channel_id}`)",
        "",
        f"- **Long URL:** `{long_url}`",
        f"- **AI disclosure:** `{'ON' if uses_ai else 'OFF'}`",
        f"- **Shorts:** `{len(shorts)}`",
        f"- **Platforms (from `workers/platforms.yaml`):** {', '.join(f'`{p}`' for p in platforms)}",
        "",
    ]

    for idx, s in enumerate(shorts, 1):
        src = ep_dir / s["file"]
        if not src.exists():
            raise SystemExit(f"FAIL: missing short file: {src}")
        meta = probe_video(src)
        if meta["duration_s"] > max_short_s:
            raise SystemExit(
                f"FAIL: {src.name} is {meta['duration_s']:.2f}s (> {max_short_s:.1f}s cap from workers/platforms.yaml)"
            )
        out_name = f"s{idx}-{src.stem.replace('-delivery', '')}-h264.mp4"
        out_mp4 = bundle_dir / out_name
        copy = build_platform_copy(channel_name, s, long_url, uses_ai, platforms=platforms)

        if args.dry_run:
            print(f"[DRY-RUN] s{idx}: {src.name} ({meta['duration_s']:.2f}s, {meta['codec']}, {meta['width']}x{meta['height']}, {meta['size_mb']:.1f} MB) -> {out_name}")
        else:
            if not args.skip_encode and not out_mp4.exists():
                if meta["codec"] == "h264" and meta["width"] == 1080 and meta["height"] == 1920:
                    import os
                    os.link(src, out_mp4)
                    print(f"  LINK {out_name} (already H.264 1080x1920, {meta['size_mb']:.1f} MB)", flush=True)
                else:
                    print(f"ENCODE H.264: {src.name} -> {out_name}...", flush=True)
                    transcode_h264(src, out_mp4)
                    print(f"  OK {out_name} ({out_mp4.stat().st_size / (1024*1024):.1f} MB)", flush=True)
            else:
                print(f"SKIP encode: {out_name}")

        manifest_items.append({
            "index": idx,
            "source_file": str(s["file"]),
            "h264_file": out_name,
            "duration_s": round(meta["duration_s"], 2),
            "source_codec": meta["codec"],
            "platforms": copy,
        })

        md_lines += [f"## Short {idx} — `{out_name}` ({meta['duration_s']:.2f} s)", ""]
        for pid, cfg in platforms.items():
            label = cfg.get("label") or pid
            p_data = copy[pid]
            text_val = p_data.get("caption") or p_data.get("title") or p_data.get("post_text") or p_data.get("text") or ""
            meta_bits = []
            if cfg.get("max_caption_chars"):
                meta_bits.append(f"{len(text_val)}/{cfg['max_caption_chars']} chars")
            ai_field = cfg.get("ai_flag_field")
            if ai_field and ai_field in p_data:
                meta_bits.append(f"{ai_field}={p_data[ai_field]}")
            if cfg.get("status") == "manual":
                meta_bits.append("MANUAL")
            suffix = f" (`{' · '.join(meta_bits)}`)" if meta_bits else ""
            md_lines += [f"**{label}**{suffix}:", f"```text\n{text_val}\n```"]
            if p_data.get("first_comment"):
                md_lines.append(f"Primer comentario: `{p_data['first_comment']}`")
            if p_data.get("reply_text"):
                md_lines.append(f"Reply: `{p_data['reply_text']}`")
            md_lines.append("")

    if not args.dry_run:
        (bundle_dir / "manifest.json").write_text(
            json.dumps({"channel": channel_id, "episode": ep_dir.name, "long_url": long_url, "uses_ai": uses_ai, "shorts": manifest_items}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        (bundle_dir / "captions.md").write_text("\n".join(md_lines), encoding="utf-8")
        print(f"OK social bundle -> {bundle_dir}")
    else:
        print("[DRY-RUN] OK — all Shorts clear <= 90s cap and platform copy built.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
