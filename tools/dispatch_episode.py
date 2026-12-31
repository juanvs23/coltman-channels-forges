#!/usr/bin/env python3
"""Unified factory exit dispatcher: publish -> bundle -> active platform adapters -> report.

Reads `workers/platforms.yaml` so adding a new destination (e.g. rumble, bluesky) never
breaks existing episodes. Platforms with `adapter: null` or not enabled via flags report
as MANUAL with the exact ready-to-upload H.264 MP4 + `captions.md` paths.

Usage:
  python3 tools/dispatch_episode.py <episode/publication.json> [--dry-run] [--enable-meta]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLATFORMS_YAML = ROOT / "workers" / "platforms.yaml"


def _system_python() -> str:
    try:
        import yaml as _y  # noqa: F401
        return sys.executable
    except Exception:
        return "/usr/bin/python3" if Path("/usr/bin/python3").exists() else (shutil.which("python3") or sys.executable)


def _load_platforms() -> dict:
    if not PLATFORMS_YAML.exists():
        raise SystemExit(f"FAIL: missing {PLATFORMS_YAML}")
    data = yaml.safe_load(PLATFORMS_YAML.read_text(encoding="utf-8")) or {}
    return data.get("platforms") or {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Dispatch an episode across all configured platforms.")
    ap.add_argument("publication_json")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--enable-meta", action="store_true", help="Invoke publish_meta.py when Meta App is Live")
    ap.add_argument("--allow-missing-shorts-script", default="",
                    help="Allow legacy episodes without script/shorts-scripts.yaml; requires explicit reason")
    args = ap.parse_args()

    pub_path = Path(args.publication_json).resolve()
    if not pub_path.exists():
        raise SystemExit(f"FAIL: missing {pub_path}")
    ep_dir = pub_path.parent
    pub = json.loads(pub_path.read_text(encoding="utf-8"))
    channel = pub.get("channel_alias") or pub.get("channel") or ep_dir.parent.name
    platforms = _load_platforms()
    py = _system_python()

    # Step 1: Shorts script lint (mandatory unless --allow-missing-shorts-script override)
    shorts_script = ep_dir / "script" / "shorts-scripts.yaml"
    script_lint_status = "skipped_override"
    if shorts_script.exists():
        res = subprocess.run([py, str(HERE / "shorts_script_lint.py"), str(shorts_script)],
                             text=True, capture_output=True)
        sys.stdout.write(res.stdout)
        sys.stderr.write(res.stderr)
        if res.returncode != 0 and not args.dry_run:
            raise SystemExit("REFUSED: shorts_script_lint failed.")
        script_lint_status = "pass" if res.returncode == 0 else "fail_dry_run"
    else:
        msg = f"WARN: missing {shorts_script} (expected 3 derived Short scripts from templates/episode/)"
        print(msg)
        if args.allow_missing_shorts_script.strip():
            print(f"WARN: --allow-missing-shorts-script override active: {args.allow_missing_shorts_script.strip()}")
        elif not args.dry_run:
            raise SystemExit(
                "REFUSED: missing script/shorts-scripts.yaml. Scaffold with tools/new_episode.py "
                "or pass --allow-missing-shorts-script \"<reason>\" for legacy episodes."
            )
        else:
            print("DRY-RUN: live dispatch would be REFUSED without script/shorts-scripts.yaml.")
            script_lint_status = "missing_would_refuse"

    # Step 2: YouTube publish (includes manifest_integrity + layout_lint + auto social-bundle)
    pub_cmd = [
        "uv", "run",
        "--with", "google-api-python-client",
        "--with", "google-auth-httplib2",
        "--with", "google-auth-oauthlib",
        "python3", str(HERE / "publish_episode.py"), str(pub_path),
    ]
    if args.dry_run:
        pub_cmd.append("--dry-run")
    print(f"DISPATCH [{channel} / {ep_dir.name}] dry_run={args.dry_run}")
    yt_res = subprocess.run(pub_cmd, text=True, capture_output=True)
    sys.stdout.write(yt_res.stdout)
    sys.stderr.write(yt_res.stderr)
    if yt_res.returncode != 0 and not args.dry_run:
        raise SystemExit(f"REFUSED: publish_episode.py exited {yt_res.returncode}")

    # Reload publication.json for live URLs
    pub = json.loads(pub_path.read_text(encoding="utf-8"))
    long_urls = dict(pub.get("long_urls") or {})
    yt_url = (pub.get("long") or {}).get("url") or ""
    if yt_url:
        long_urls["youtube"] = yt_url

    # Step 3: Ensure social-bundle exists (even in --dry-run preview check)
    bundle_dir = ep_dir / "social-bundle"
    bundle_manifest = bundle_dir / "manifest.json"
    if not bundle_manifest.exists() and not args.dry_run and (pub.get("shorts") or []):
        subprocess.run([py, str(HERE / "export_social_bundle.py"), str(pub_path)], check=False)

    # Step 4: Dispatch across every platform in workers/platforms.yaml
    report_platforms: dict[str, dict] = {}
    for pid, meta in platforms.items():
        if pid == "youtube":
            report_platforms[pid] = {
                "status": "DRY_RUN" if args.dry_run else ("UPLOADED" if yt_url else "PENDING"),
                "url": yt_url or None,
                "adapter": meta.get("adapter"),
            }
            continue
        if pid in ("facebook_reels", "instagram_reels") and args.enable_meta and bundle_manifest.exists():
            plat_flag = "fb" if pid == "facebook_reels" else "ig"
            m_cmd = [py, str(HERE / "publish_meta.py"), str(bundle_manifest), "--platform", plat_flag]
            if args.dry_run:
                m_cmd.append("--dry-run")
            mr = subprocess.run(m_cmd, text=True, capture_output=True)
            sys.stdout.write(mr.stdout)
            sys.stderr.write(mr.stderr)
            report_platforms[pid] = {
                "status": "DRY_RUN" if args.dry_run else ("SENT" if mr.returncode == 0 else "FAILED"),
                "adapter": meta.get("adapter"),
                "bundle_captions": str(bundle_dir / "captions.md") if bundle_manifest.exists() else None,
            }
            continue
        report_platforms[pid] = {
            "status": "MANUAL",
            "link_policy": meta.get("link_policy"),
            "adapter": meta.get("adapter"),
            "bundle_captions": str(bundle_dir / "captions.md") if bundle_manifest.exists() else None,
        }

    report = {
        "channel": channel,
        "episode": ep_dir.name,
        "dry_run": args.dry_run,
        "shorts_script_lint": script_lint_status,
        "long_urls": long_urls,
        "platforms": report_platforms,
    }
    if not args.dry_run and bundle_dir.exists():
        (bundle_dir / "dispatch-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    print("\n=== DISPATCH REPORT ===")
    for pid, info in report_platforms.items():
        extra = f" | {info.get('url')}" if info.get("url") else (f" | {info.get('bundle_captions')}" if info.get("bundle_captions") else "")
        print(f"  {pid:18s} {info['status']:8s}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
