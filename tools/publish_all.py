#!/usr/bin/env python3
"""Run deterministic publish for every episode manifest under channels/.

Usage:
  uvx --from google-api-python-client --with google-auth-oauthlib python tools/publish_all.py --dry-run
  ... --channel desde-el-inmaterium
  ... --manifest channels/desde-el-inmaterium/cap-001-la-inquisicion/publication.json
"""
from __future__ import annotations
import argparse, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--channel", help="Only this channel slug")
    ap.add_argument("--manifest", action="append", help="Specific manifest(s)")
    args = ap.parse_args()

    if args.manifest:
        manifests = [pathlib.Path(m).resolve() for m in args.manifest]
    else:
        manifests = sorted(list(ROOT.glob("channels/*/*/publish.yaml")) + list(ROOT.glob("channels/*/*/publication.json")))
        if args.channel:
            manifests = [m for m in manifests if f"channels/{args.channel}/" in str(m)]
    if not manifests:
        print("No publication.json manifests found.")
        return 1

    failed = []
    for m in manifests:
        print(f"\n=== {m.relative_to(ROOT)} ===")
        cmd = [sys.executable, str(HERE / "publish_episode.py"), str(m)]
        if args.dry_run:
            cmd.append("--dry-run")
        r = subprocess.run(cmd)
        if r.returncode != 0:
            failed.append(str(m))
    if failed:
        print("\nFAILED:")
        for f in failed:
            print(" -", f)
        return 1
    print("\nALL OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
