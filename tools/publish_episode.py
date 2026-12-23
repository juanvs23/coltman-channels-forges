#!/usr/bin/env python3
"""Deterministic YouTube publisher for channel-studio episodes.

Reads a publication.json manifest inside an episode folder, resolves the
channel alias to the configured YouTube channel/token, uploads scheduled
private videos (long first, then shorts), and writes video IDs back.

No secrets are printed. Tokens live under tools/youtube-multi/config/tokens/.
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys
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

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]
HERE = pathlib.Path(__file__).resolve().parent
CFG = pathlib.Path(os.environ.get("MCYT_CONFIG_DIR", HERE / "youtube-multi" / "config"))
TOK = CFG / "tokens"

AI_DISCLOSURE = "⚠️ Declaración de IA: este video usa contenido generado/asistido por IA (voz, música e imágenes) y edición automatizada. No es material oficial de Games Workshop."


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


def ensure_disclosure(desc: str, uses_ai: bool) -> str:
    desc = (desc or "").strip()
    if uses_ai and "Declaración de IA" not in desc:
        desc = desc + "\n\n" + AI_DISCLOSURE
    return desc


def upload_one(yt, base: pathlib.Path, item: dict, defaults: dict, dry_run: bool) -> str | None:
    if item.get("video_id"):
        print(f"SKIP already uploaded: {item.get('title')} -> {item['video_id']}")
        return item["video_id"]
    file_path = base / item["file"]
    if not file_path.exists():
        raise SystemExit(f"Missing file: {file_path}")
    body = {
        "snippet": {
            "title": item["title"],
            "description": ensure_disclosure(item.get("description", ""), defaults.get("uses_ai", True)),
            "tags": item.get("tags", []),
            "categoryId": str(defaults.get("category_id", "24")),
            "defaultLanguage": defaults.get("language", "es"),
            "defaultAudioLanguage": defaults.get("language", "es"),
        },
        "status": {
            "privacyStatus": defaults.get("privacy", "private"),
            "selfDeclaredMadeForKids": False,
        },
    }
    if item.get("publish_at"):
        body["status"]["publishAt"] = item["publish_at"]
    print(f"UPLOAD {file_path.name} -> {item['title']}")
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
    return vid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest", help="Path to publish.yaml / publication.json")
    ap.add_argument("--dry-run", action="store_true")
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
        long_id = upload_one(yt, base, long_item, defaults, args.dry_run)
        if not args.dry_run:
            _dump_manifest(manifest_path, m)

    for s in m.get("shorts", []):
        if s.get("linked_long") and long_id:
            link = f"https://youtu.be/{long_id}"
            if link not in s.get("description", ""):
                s["description"] = (s.get("description", "").rstrip() + f"\n\nVideo completo: {link}\n").strip()
        upload_one(yt, base, s, defaults, args.dry_run)
        if not args.dry_run:
            _dump_manifest(manifest_path, m)

    print("DONE")


if __name__ == "__main__":
    main()
