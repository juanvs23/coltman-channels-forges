#!/usr/bin/env python3
"""Deterministic layout, pacing, duration & branding gate per channel.

Usage:
  python3 tools/layout_lint.py <channel_id> <episode_dir> [--stage pre-render|pre-upload]

Stages:
  pre-render  — check before spending GPU/NVENC: no test dirs inside channel, templates/fonts,
                duration of narration.wav against profile minimum, plate count & pacing,
                compiled visual style, recurring host presence, brand overlays, intro/outro plates.
  pre-upload  — everything in pre-render plus final delivery MP4 duration, thumbnail 1280x720
                <= 2 MB, and Shorts count / <= 90s cap. (Default for backward compatibility.)
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GLOBAL_MIN_DURATION_MIN = 9.0  # AGENTS.md §9 universal floor (clears 8:00 mid-roll)


def ffprobe_json(p: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_type",
         "-show_entries", "format=duration", "-of", "json", str(p)],
        text=True,
    )
    return json.loads(out)


def _load_yaml_safe(p: Path) -> dict:
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _find_long_delivery(ep_dir: Path) -> Path | None:
    renders = ep_dir / "renders"
    if not renders.exists():
        return None
    deliveries = sorted(renders.glob("*-delivery.mp4"))
    return deliveries[0] if deliveries else None


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic channel layout/pacing/duration gate.")
    ap.add_argument("channel_id")
    ap.add_argument("episode_dir")
    ap.add_argument("--stage", choices=("pre-render", "pre-upload"), default="pre-upload")
    args = ap.parse_args()

    channel_id = args.channel_id
    ep_dir = Path(args.episode_dir).resolve()
    ch_dir = ROOT / "channels" / channel_id
    contract_path = ch_dir / "layout-contract.yaml"
    profile_path = ch_dir / "profile.yaml"

    if not contract_path.exists() and not profile_path.exists():
        print(f"FAIL: missing both layout contract and profile.yaml for '{channel_id}'")
        return 1

    contract = _load_yaml_safe(contract_path)
    profile = _load_yaml_safe(profile_path)
    rules = contract.get("rules", {})
    violations: list[str] = []

    # Inherit universal/profile baselines when not explicitly overridden in layout-contract.yaml
    fmt = profile.get("format") or {}
    dur_range = fmt.get("duration_range_min") or []
    profile_min_dur = float(dur_range[0]) if len(dur_range) >= 1 else GLOBAL_MIN_DURATION_MIN
    min_duration_min = float(rules.get("min_duration_min", profile_min_dur))
    expected_style = (
        contract.get("default_style")
        or (profile.get("image") or {}).get("default_style")
        or ""
    )

    # 0. Forbid test/smoke/demo folders inside channels/ (Rule 11: tests live in tests/e2e/<name>/)
    bad_dir_tokens = ("style-test", "smoke-test", "demo-test", "test-", "smoke-", "demo-", "_test")
    for p in ep_dir.rglob("*"):
        if p.is_dir() and any(p.name.lower().startswith(tok) or p.name.lower() == tok for tok in bad_dir_tokens):
            violations.append(
                f"test/demo directory inside channel episode (move to tests/e2e/<name>/): {p.relative_to(ep_dir)}"
            )

    # 1. Templates & fonts exist (when contract declares them)
    if contract.get("templates_dir"):
        tdir = ROOT / contract["templates_dir"]
        if not tdir.exists():
            violations.append(f"templates_dir missing: {tdir}")
    for fp in contract.get("fonts", []):
        if not (ROOT / fp).exists():
            violations.append(f"required font missing: {fp}")

    # 2. Brand overlay PNGs & intro/outro plates
    ov_dir = ep_dir / "composition" / "brand-v3-overlays"
    if rules.get("require_brand_v3_overlays"):
        if not ov_dir.exists():
            violations.append(f"missing brand-v3-overlays dir: {ov_dir}")
        else:
            if not sorted(ov_dir.glob("mq_*.png")):
                violations.append("no brand marquee PNGs (mq_*.png) found")
            if not sorted(ov_dir.glob("loc_*.png")):
                violations.append("no brand location/callout PNGs (loc_*.png) found")

    if rules.get("require_intro_and_outro", False):
        has_intro = ov_dir.exists() and (
            (ov_dir / "_qa_kit_intro.png").exists() or bool(list(ov_dir.glob("*intro*.png")))
        )
        has_outro = ov_dir.exists() and (
            (ov_dir / "_qa_kit_outro.png").exists() or bool(list(ov_dir.glob("*outro*.png")))
        )
        if not has_intro:
            violations.append("missing intro plate PNG in composition/brand-v3-overlays/")
        if not has_outro:
            violations.append("missing outro plate PNG in composition/brand-v3-overlays/")

    # 3. Forbid plain .ass marquees / top-right Bug in episode renders
    if (rules.get("forbid_ass_marquees") or rules.get("forbid_top_right_bug")) and (ep_dir / "renders").exists():
        for ass_file in (ep_dir / "renders").rglob("*.ass"):
            txt = ass_file.read_text(encoding="utf-8", errors="ignore")
            if rules.get("forbid_top_right_bug") and ",Bug," in txt:
                violations.append(f"forbidden top-right Bug found in {ass_file.name}")
            if rules.get("forbid_ass_marquees") and "MqTitle" in txt:
                violations.append(f"plain .ass marquee found in {ass_file.name} (use brand HTML/PNG plates)")

    # 4. Archival low-res photos require Polaroid framing
    min_w = int(rules.get("require_polaroid_min_width_px", 0))
    if min_w > 0:
        arch_manifest = ep_dir / "assets" / "archival" / "manifest.json"
        if arch_manifest.exists():
            entries = json.loads(arch_manifest.read_text(encoding="utf-8"))
            polaroids = list(ov_dir.glob("*polaroid*.png")) if ov_dir.exists() else []
            for e in entries:
                if int(e.get("width", 9999)) < min_w and not polaroids:
                    violations.append(
                        f"low-res archival photo {e['file']} ({e.get('width')}px < {min_w}px) needs Polaroid plate"
                    )

    # 5. Duration gate (pre-render: narration.wav; pre-upload: delivery MP4 or narration.wav)
    gen_dir = ep_dir / "assets" / "generated"
    compiled_path = gen_dir / "compiled-prompts.json"
    compiled_meta = json.loads(compiled_path.read_text(encoding="utf-8")) if compiled_path.exists() else None
    has_override = bool(compiled_meta and compiled_meta.get("experiment"))

    dur_source = None
    delivery = _find_long_delivery(ep_dir)
    narr_wav = ep_dir / "audio" / "narration.wav"
    if args.stage == "pre-upload" and delivery is not None:
        dur_source = delivery
    elif narr_wav.exists():
        dur_source = narr_wav

    dur_s = 0.0
    if dur_source is not None:
        dur_s = float(ffprobe_json(dur_source)["format"]["duration"])
        if dur_s < min_duration_min * 60.0 and not has_override:
            violations.append(
                f"duration {dur_s / 60.0:.2f} min ({dur_source.name}) < minimum {min_duration_min:.1f} min"
            )

    # 6. Minimum plate budget, pacing & compiled style match (persistent-scene only; canvas uses Gate #9)
    visual_model = (profile.get("image") or {}).get("visual_model") or "persistent-scene"
    min_plates = int(rules.get("min_plates_long", 0))
    max_spp = float(rules.get("max_seconds_per_plate", 0.0))
    if visual_model != "persistent-canvas" and (min_plates > 0 or max_spp > 0):
        img_exts = {".png", ".jpg", ".jpeg", ".webp"}
        arch_dir = ep_dir / "assets" / "archival"
        plate_files = []
        for d in (gen_dir, arch_dir):
            if d.exists():
                plate_files += [f for f in d.iterdir() if f.is_file() and f.suffix.lower() in img_exts]

        if min_plates > 0 and len(plate_files) < min_plates and not has_override:
            violations.append(f"plate count {len(plate_files)} < min_plates_long ({min_plates})")
        if max_spp > 0 and dur_s > 0 and not has_override:
            req = math.ceil(dur_s / max_spp)
            if len(plate_files) < req:
                violations.append(
                    f"visual pacing too slow: {len(plate_files)} plates for {dur_s:.0f}s "
                    f"({dur_s / max(1, len(plate_files)):.1f}s/plate > {max_spp:.0f}s max; need >= {req})"
                )
        if compiled_meta and expected_style and compiled_meta.get("style") != expected_style and not has_override:
            violations.append(
                f"compiled style '{compiled_meta.get('style')}' != default_style '{expected_style}' "
                "(pass --experiment \"<reason>\" to override)"
            )

    # 7. Recurring host presence (supports 1 or multiple hosts via require_all_hosts)
    if rules.get("require_host_in_episode"):
        host_assets = contract.get("host_assets", [])
        host_basenames = [Path(h).name for h in host_assets]
        req_all = bool(rules.get("require_all_hosts", False))
        found_names: set[str] = set()
        if compiled_meta and int(compiled_meta.get("host_shot_count", 0)) > 0:
            for p_item in compiled_meta.get("prompts", []):
                if p_item.get("host") and p_item.get("reference_image"):
                    found_names.add(Path(p_item["reference_image"]).name)
            if not found_names and not req_all:
                found_names.update(host_basenames[:1])
        if host_basenames and (ep_dir / "renders").exists():
            for py in (ep_dir / "renders").glob("*.py"):
                txt = py.read_text(encoding="utf-8", errors="ignore")
                for bn in host_basenames:
                    if bn in txt:
                        found_names.add(bn)
        if not has_override:
            if req_all:
                missing_h = [bn for bn in host_basenames if bn not in found_names]
                if not host_basenames or missing_h:
                    violations.append(
                        f"require_all_hosts=true, missing presenter(s) in episode: {missing_h or host_assets}"
                    )
            elif not found_names:
                violations.append(
                    f"require_host_in_episode=true, but none of {host_basenames} were used in episode"
                )

    # 8. Pre-upload only: thumbnail 1280x720 <= 2 MB + Shorts count & <= 90s cap
    if args.stage == "pre-upload":
        if rules.get("require_thumbnail_1280x720", True):
            thumb = None
            for cand in ("thumbnail/thumb-1280x720.png", "thumbnail.png", "thumbnail.jpg", "thumbnail/thumb-1280x720.jpg"):
                p = ep_dir / cand
                if p.exists():
                    thumb = p
                    break
            if thumb is None:
                violations.append("missing thumbnail (1280x720)")
            else:
                mb = thumb.stat().st_size / (1024 * 1024)
                max_mb = float(rules.get("thumbnail_max_mb", 2.0))
                if mb > max_mb:
                    violations.append(f"thumbnail {thumb.name} is {mb:.2f} MB (> {max_mb} MB)")
                info = ffprobe_json(thumb)
                v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
                if (v.get("width"), v.get("height")) != (1280, 720):
                    violations.append(f"thumbnail {thumb.name} is {v.get('width')}x{v.get('height')} (expected 1280x720)")

        max_s = float(rules.get("short_max_duration_s", 90.0))
        shorts = sorted((ep_dir / "shorts").glob("s*/*-delivery.mp4")) if (ep_dir / "shorts").exists() else []
        exp_s = int(rules.get("shorts_expected", 0))
        if exp_s and len(shorts) < exp_s:
            violations.append(f"found {len(shorts)} delivery shorts (expected >= {exp_s})")
        for sp in shorts:
            sdur = float(ffprobe_json(sp)["format"]["duration"])
            if sdur > max_s:
                violations.append(f"short {sp.name} duration {sdur:.2f}s exceeds {max_s:.1f}s cap")

    # 9. Persistent-canvas gate: wire canvas_lint.py (density, narration sync, anti-calco, SFX)
    seg_candidates = [ep_dir / "script" / "segmented.yaml", ep_dir / "segmented.yaml"]
    seg_path = next((p for p in seg_candidates if p.exists()), None)
    if visual_model == "persistent-canvas" and not has_override:
        canvas_candidates = [
            ep_dir / "assets" / "canvas-timeline.yaml",
            ep_dir / "composition" / "canvas-timeline.yaml",
        ]
        canvas_path = next((p for p in canvas_candidates if p.exists()), None)
        if canvas_path is not None:
            c_cmd = [sys.executable, str(ROOT / "tools" / "canvas_lint.py"), channel_id, str(canvas_path)]
            if seg_path is not None:
                c_cmd += ["--segmented", str(seg_path)]
            sfx_cand = next(
                (p for p in (ep_dir / "audio" / "sfx-cues.yaml", ep_dir / "assets" / "sfx-cues.yaml") if p.exists()),
                None,
            )
            if sfx_cand is not None:
                c_cmd += ["--sfx-cues", str(sfx_cand)]
            if dur_s > 0:
                c_cmd += ["--duration-s", f"{dur_s:.2f}"]
            cr = subprocess.run(c_cmd, text=True, capture_output=True)
            if cr.returncode != 0:
                violations.append(f"canvas_lint failed on {canvas_path.relative_to(ep_dir)}: {cr.stdout.strip() or cr.stderr.strip()}")
        elif args.stage == "pre-render":
            violations.append(
                "persistent-canvas channel missing assets/canvas-timeline.yaml (run canvas_lint.py before render)"
            )

    # 10. Pre-render script gates: wire emotion_lint.py & narration_lint.py when segmented.yaml exists
    if args.stage == "pre-render" and seg_path is not None and not has_override:
        for tool_name, extra in (("emotion_lint.py", []), ("narration_lint.py", ["--channel", channel_id])):
            tool_path = ROOT / "tools" / tool_name
            if tool_path.exists():
                tr = subprocess.run([sys.executable, str(tool_path), str(seg_path), *extra], text=True, capture_output=True)
                if tr.returncode != 0:
                    msg = (tr.stdout.strip() or tr.stderr.strip()).splitlines()
                    summary = " | ".join(msg[:3]) if msg else "nonzero exit"
                    violations.append(f"{tool_name} failed on {seg_path.name}: {summary}")

    if violations:
        print(f"FAIL layout_lint [{args.stage}] ({channel_id} / {ep_dir.name}): {len(violations)} violation(s)")
        for v in violations:
            print(f"  - {v}")
        return 1

    print(f"PASS layout_lint [{args.stage}] ({channel_id} / {ep_dir.name}): 0 violations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
