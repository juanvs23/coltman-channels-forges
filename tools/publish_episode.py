#!/usr/bin/env python3
"""Deterministic YouTube publisher for channel-studio episodes.

Reads a publication.json manifest inside an episode folder, resolves the
channel alias to the configured YouTube channel/token, uploads scheduled
private videos (long first, then shorts), and writes video IDs back.

No secrets are printed. Tokens live under tools/youtube-multi/config/tokens/.
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys
from datetime import datetime, timezone
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

def _load_manifest(path: pathlib.Path) -> dict:
    text = path.read_text()
    if path.suffix in {'.yaml', '.yml'}:
        try:
            import yaml  # type: ignore
        except Exception as e:
            raise SystemExit('PyYAML required for publish.yaml (run with --with pyyaml)') from e
        return yaml.safe_load(text)
    return json.loads(text)

def _dump_manifest(path: pathlib.Path, data: dict) -> None:
    if path.suffix in {'.yaml', '.yml'}:
        import yaml  # type: ignore
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000))
    else:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

def _check_schedule(item: dict, force_immediate: bool, dry_run: bool) -> None:
    """Operator rule (AGENTS.md §9): videos are never published directly.

    A `publish_at` in the past makes YouTube publish the moment the upload
    finishes. That is only allowed with an explicit --force-immediate.
    """
    pa = item.get("publish_at")
    if not pa or force_immediate:
        return
    try:
        dt = datetime.fromisoformat(str(pa))
    except ValueError:
        return  # malformed: let the API report it
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if dt <= datetime.now(timezone.utc) and not dry_run:
        raise SystemExit(
            f"REFUSED: '{item.get('title', '?')}' has publish_at={pa} in the past — "
            "YouTube would publish it immediately. Operator rule: never publish "
            "directly; set a future publish_at (scheduled) or remove it to keep the "
            "video private for review. Override only with --force-immediate."
        )

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]
HERE = pathlib.Path(__file__).resolve().parent
CFG = pathlib.Path(os.environ.get("MCYT_CONFIG_DIR", HERE / "youtube-multi" / "config"))
TOK = CFG / "tokens"

AI_DISCLOSURE_DEFAULT = "⚠️ Declaración de IA: este video usa contenido generado/asistido por IA (voz, música e imágenes) y edición automatizada."


def _ai_disclosure_for_channel(alias: str) -> str:
    """Read optional `disclosure_suffix` from layout-contract.yaml without requiring PyYAML."""
    contract = HERE.parent / "channels" / alias / "layout-contract.yaml"
    if contract.exists():
        import re
        m = re.search(r'^disclosure_suffix:\s*["\']?(.+?)["\']?\s*$', contract.read_text(encoding="utf-8"), re.MULTILINE)
        if m and m.group(1).strip() not in ("null", "~", ""):
            return f"{AI_DISCLOSURE_DEFAULT} {m.group(1).strip()}"
    return AI_DISCLOSURE_DEFAULT


def load_accounts():
    data = json.loads((CFG / "accounts.json").read_text())
    acc = data.get("accounts", data)
    if isinstance(acc, dict):
        return {k: v for k, v in acc.items()}
    return {a["name"]: a for a in acc}


def get_creds(alias: str) -> Credentials:
    path = TOK / f"{alias}_upload.json"
    if not path.exists():
        path = TOK / f"{alias}.json"
    if not path.exists():
        raise SystemExit(f"Missing token for {alias}: {path}")
    creds = Credentials.from_authorized_user_file(str(path), SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            path.write_text(creds.to_json())
        else:
            raise SystemExit(f"Invalid/expired token without refresh for {alias}: {path}")
    return creds


def ensure_disclosure(desc: str, uses_ai: bool, alias: str = "") -> str:
    desc = (desc or "").strip()
    if uses_ai and "Declaración de IA" not in desc:
        disc = _ai_disclosure_for_channel(alias)
        desc = desc + "\n\n" + disc
    return desc


def _resolve_thumbnail(base: pathlib.Path, item: dict, auto_detect: bool = False) -> pathlib.Path | None:
    raw = item.get("thumbnail") or item.get("thumbnail_image")
    if raw:
        cand = pathlib.Path(raw)
        if not cand.is_absolute():
            cand = base / cand
        return cand
    if auto_detect:
        for rel in ("thumbnail/thumb-1280x720.png", "thumbnail.png", "thumbnail.jpg", "thumbnail/thumb-1280x720.jpg"):
            cand = base / rel
            if cand.exists():
                return cand
    return None


def upload_one(yt, base: pathlib.Path, item: dict, defaults: dict, dry_run: bool, force_immediate: bool = False,
               alias: str = "", is_long: bool = False, allow_no_thumbnail: bool = False) -> str | None:
    if item.get("video_id"):
        print(f"SKIP already uploaded: {item.get('title')} -> {item['video_id']}")
        return item["video_id"]
    _check_schedule(item, force_immediate, dry_run)
    file_path = base / item["file"]
    if not file_path.exists():
        raise SystemExit(f"Missing file: {file_path}")
    body = {
        "snippet": {
            "title": item["title"],
            "description": ensure_disclosure(item.get("description", ""), defaults.get("uses_ai", True), alias),
            "tags": item.get("tags", []),
            "categoryId": str(defaults.get("category_id", "24")),
            "defaultLanguage": defaults.get("language", "es"),
            "defaultAudioLanguage": defaults.get("language", "es"),
        },
        "status": {
            "privacyStatus": defaults.get("privacy", "private"),
            "selfDeclaredMadeForKids": False,
            # Disclose realistic Altered/Synthetic (A/S) content at upload so the
            # Studio toggle is already set. Optional + silent in the API: omitting
            # it ships the video undeclared. Driven by the manifest's uses_ai flag.
            "containsSyntheticMedia": bool(defaults.get("uses_ai", True)),
        },
    }
    if item.get("publish_at"):
        body["status"]["publishAt"] = item["publish_at"]
    print(f"UPLOAD {file_path.name} -> {item['title']}")
    thumb_path = _resolve_thumbnail(base, item, auto_detect=is_long)
    if is_long and not allow_no_thumbnail:
        if thumb_path is None or not thumb_path.exists():
            raise SystemExit(
                f"REFUSED: long-form upload '{item['title']}' has no thumbnail file "
                f"(checked thumbnail/thumbnail_image and defaults in {base}). "
                f"Create one or pass --allow-no-thumbnail explicitly."
            )
        if thumb_path.stat().st_size > 2 * 1024 * 1024:
            raise SystemExit(
                f"REFUSED: thumbnail {thumb_path.name} is {thumb_path.stat().st_size/1024/1024:.2f} MB "
                f"(YouTube limit is 2.00 MB). Compress it first."
            )
    if thumb_path and thumb_path.exists():
        print(f"  THUMBNAIL_READY={thumb_path.name} ({thumb_path.stat().st_size/1024:.0f} KB)")
    if dry_run:
        print("  DRY RUN")
        return None
    media = MediaFileUpload(str(file_path), chunksize=16 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  progress {int(status.progress()*100)}%")
    vid = resp["id"]
    print(f"  VIDEO_ID={vid}")
    item["video_id"] = vid
    item["url"] = f"https://youtu.be/{vid}"
    if thumb_path and thumb_path.exists():
        mt = "image/png" if thumb_path.suffix.lower() == ".png" else "image/jpeg"
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb_path), mimetype=mt)).execute()
            item["thumbnail_status"] = "uploaded"
            print(f"  THUMBNAIL={thumb_path.name}")
        except Exception as exc:
            item["thumbnail_status"] = f"failed: {exc}"
            print(f"  ERROR: thumbnail upload failed for {vid} ({thumb_path.name}): {exc}")
    elif is_long:
        item["thumbnail_status"] = "skipped_missing"
        print("  WARN: thumbnail missing (override active)")
    return vid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", help="Path to publish.yaml / publication.json")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force-immediate", action="store_true",
                    help="Allow a past/missing publish_at to publish immediately (operator override; default refuses)")
    ap.add_argument("--allow-no-thumbnail", action="store_true",
                    help="Allow uploading a long-form video without a thumbnail file (default refuses)")
    ap.add_argument("--allow-lint-fail", default="",
                    help="Allow uploading despite layout_lint violations; requires explicit reason string")
    args = ap.parse_args()
    manifest_path = pathlib.Path(args.manifest).resolve()
    base = manifest_path.parent
    m = _load_manifest(manifest_path)
    # Deterministic: manifest lives under channels/<alias>/...
    parts = manifest_path.parts
    inferred = None
    if "channels" in parts:
        i = parts.index("channels")
        if i + 1 < len(parts):
            inferred = parts[i+1]
    alias = m.get("channel_alias") or m.get("channel") or inferred
    if not alias:
        raise SystemExit("Missing channel/channel_alias and cannot infer from path")
    if inferred and alias != inferred:
        raise SystemExit(f"channel alias {alias} != folder channel {inferred}")
    m["channel_alias"] = alias
    m["channel"] = alias

    # Mandatory pre-upload gate (duration, plates, pacing, host, overlays, thumbnail, shorts)
    import re, shutil, subprocess
    py_for_tools = sys.executable
    try:
        import yaml as _y  # noqa: F401
    except Exception:
        py_for_tools = "/usr/bin/python3" if pathlib.Path("/usr/bin/python3").exists() else (shutil.which("python3") or sys.executable)

    # Integrity gate: long + shorts[] count + metadata + existing files (no lone-long uploads)
    shorts_expected = 3
    lc_path = HERE.parent / "channels" / alias / "layout-contract.yaml"
    if lc_path.exists():
        try:
            import yaml as _yaml  # type: ignore
            lc_data = _yaml.safe_load(lc_path.read_text(encoding="utf-8")) or {}
            shorts_expected = int((lc_data.get("rules") or {}).get("shorts_expected", 3))
        except Exception:
            pass
    integrity_errors: list[str] = []
    long_chk = m.get("long")
    if long_chk:
        for req_k in ("file", "title", "description"):
            val = str(long_chk.get(req_k) or "")
            if not val.strip():
                integrity_errors.append(f"long missing '{req_k}'")
            elif req_k in ("title", "description") and ("<" in val or ">" in val):
                integrity_errors.append(f"long '{req_k}' contains forbidden '<' or '>' (YouTube rejects with invalidDescription/invalidTitle)")
        lf = long_chk.get("file")
        if lf and not (base / lf).exists():
            integrity_errors.append(f"long file missing: {base / lf}")
    shorts_chk = m.get("shorts") or []
    if len(shorts_chk) < shorts_expected:
        integrity_errors.append(f"shorts count {len(shorts_chk)} < required {shorts_expected}")
    for i, s_chk in enumerate(shorts_chk, 1):
        for req_k in ("file", "title", "description"):
            val = str(s_chk.get(req_k) or "")
            if not val.strip():
                integrity_errors.append(f"short[{i}] missing '{req_k}'")
            elif req_k in ("title", "description") and ("<" in val or ">" in val):
                integrity_errors.append(f"short[{i}] '{req_k}' contains forbidden '<' or '>' (YouTube rejects with invalidDescription/invalidTitle)")
        sf = s_chk.get("file")
        if sf and not (base / sf).exists():
            integrity_errors.append(f"short[{i}] file missing: {base / sf}")
    if integrity_errors:
        print(f"FAIL manifest_integrity ({alias} / {base.name}): {len(integrity_errors)} error(s)")
        for e in integrity_errors:
            print(f"  - {e}")
        if args.allow_lint_fail.strip():
            print(f"WARN: --allow-lint-fail override active: {args.allow_lint_fail.strip()}")
        elif not args.dry_run:
            raise SystemExit(
                "REFUSED: publication manifest integrity failed (long + shorts + metadata must be complete). "
                "Fix all errors above, or pass --allow-lint-fail \"<reason>\" for an explicit override."
            )
        else:
            print("DRY-RUN: upload would be REFUSED without fixing errors above.")

    lint_script = HERE / "layout_lint.py"
    if lint_script.exists():
        lint_res = subprocess.run(
            [py_for_tools, str(lint_script), alias, str(base), "--stage", "pre-upload"],
            text=True, capture_output=True,
        )
        sys.stdout.write(lint_res.stdout)
        sys.stderr.write(lint_res.stderr)
        if lint_res.returncode != 0:
            if args.allow_lint_fail.strip():
                print(f"WARN: --allow-lint-fail override active: {args.allow_lint_fail.strip()}")
            elif not args.dry_run:
                raise SystemExit(
                    "REFUSED: layout_lint [pre-upload] failed. Fix all violations above, "
                    "or pass --allow-lint-fail \"<reason>\" for an explicit operator override."
                )
            else:
                print("DRY-RUN: upload would be REFUSED without fixing violations above.")
    accounts = load_accounts()
    if alias not in accounts:
        raise SystemExit(f"Unknown channel_alias {alias}. Known: {list(accounts.keys())}")
    channel_id = accounts[alias].get("channel_id") or accounts[alias].get("channelId")
    manifest_channel_id = m.get("channel_id") or m.get("channelId")
    if manifest_channel_id and channel_id and manifest_channel_id != channel_id:
        raise SystemExit(f"channel_id mismatch: manifest {manifest_channel_id} != accounts {channel_id}")
    m["channel_id"] = channel_id
    print(f"CHANNEL {alias} ({channel_id})")
    creds = get_creds(alias)
    yt = build("youtube", "v3", credentials=creds)
    defaults = {k: m.get(k) for k in ["uses_ai", "language", "category_id", "privacy"]}

    long_item = m.get("long")
    long_id = None
    if long_item:
        long_id = upload_one(yt, base, long_item, defaults, args.dry_run, args.force_immediate, alias,
                             is_long=True, allow_no_thumbnail=args.allow_no_thumbnail)
        if not args.dry_run:
            _dump_manifest(manifest_path, m)

    for s in m.get("shorts", []):
        if s.get("linked_long") and long_id:
            link = f"https://youtu.be/{long_id}"
            desc = s.get("description", "")
            if "Video completo: TBD" in desc:
                s["description"] = re.sub(r"Video completo:\s*TBD", f"Video completo: {link}", desc)
            elif link not in desc:
                s["description"] = (desc.rstrip() + f"\n\nVideo completo: {link}\n").strip()
        upload_one(yt, base, s, defaults, args.dry_run, args.force_immediate, alias)
        if not args.dry_run:
            _dump_manifest(manifest_path, m)

    # Always emit/refresh social-bundle (Reels H.264 + captions.md + first_comment with real URL)
    bundle_script = HERE / "export_social_bundle.py"
    if bundle_script.exists() and not args.dry_run and (m.get("shorts") or []):
        b_cmd = [py_for_tools, str(bundle_script), str(manifest_path)]
        if (base / "social-bundle" / "manifest.json").exists():
            b_cmd.append("--skip-encode")
        b_res = subprocess.run(b_cmd, text=True, capture_output=True)
        sys.stdout.write(b_res.stdout)
        sys.stderr.write(b_res.stderr)
        if b_res.returncode != 0:
            print("WARN: export_social_bundle failed (YouTube upload succeeded; rerun manually).")

    print("DONE")


if __name__ == "__main__":
    main()
