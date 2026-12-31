#!/usr/bin/env python3
"""R10 — Replace the 4 old scheduled La Peste Negra uploads with remake v3.

Explicit operator authorization received 2026-12-24:
"entonces sube los 4 videos y borra los viejos"

Strict safe order:
  1. Upload long-form first (private + exact future publishAt + containsSyntheticMedia=True)
  2. Upload Shorts 1..3 (descriptions updated to point to the NEW long-form URL)
  3. Copy old custom thumbnail to new long-form (best-effort)
  4. Verify all 4 new IDs via videos.list
  5. Save publication.json / shorts-publication.json
  6. Only after all 4 new uploads verify OK: delete the 4 old IDs
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parents[4]
REMAKE = Path(__file__).resolve().parent
BACKUP_PATH = REMAKE / "old-videos-backup.json"
DELIVERY = REMAKE / "renders" / "delivery"

os.environ["MCYT_CONFIG_DIR"] = str((ROOT / "tools" / "youtube-multi" / "config").resolve())
os.environ["MCYT_DATA_DIR"] = str((ROOT / "tools" / "youtube-multi" / "data").resolve())

from mcyt.auth import clients  # noqa: E402

PLAN = [
    ("long", "Z6Dpqg66VuU", DELIVERY / "peste-negra-v3.mp4"),
    ("short-1", "AZi24_wZouw", DELIVERY / "short-1.mp4"),
    ("short-2", "t0zmIuIhqTg", DELIVERY / "short-2.mp4"),
    ("short-3", "egn7U-6NtOc", DELIVERY / "short-3.mp4"),
]


def ensure_future(iso_utc: str) -> None:
    ts = dt.datetime.fromisoformat(iso_utc.replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    if ts <= now + dt.timedelta(minutes=10):
        raise SystemExit(f"REFUSING past/imminent publishAt: {iso_utc} (now={now.isoformat()})")


def upload_one(yt, file_path: Path, snippet: dict, publish_at: str) -> dict:
    ensure_future(publish_at)
    body = {
        "snippet": {
            "title": snippet["title"],
            "description": snippet["description"],
            "tags": snippet.get("tags", []),
            "categoryId": snippet.get("categoryId", "27"),
            "defaultLanguage": snippet.get("defaultLanguage", "es"),
            "defaultAudioLanguage": snippet.get("defaultAudioLanguage", "es"),
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": publish_at,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }
    media = MediaFileUpload(str(file_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"    upload {int(status.progress() * 100)}%", flush=True)
    return resp


def main() -> int:
    backup = {it["id"]: it for it in json.loads(BACKUP_PATH.read_text(encoding="utf-8"))}
    acc = clients.resolve("pasado-oscuro")
    yt = clients.service(acc, "youtube")

    # Verify channel identity before ANY mutation
    me = yt.channels().list(part="id,snippet", mine=True).execute()["items"][0]
    assert me["id"] == "UC5XoxEZfIXD2g43AUcztMYw", f"Unexpected channel: {me['id']}"
    print(f"Channel verified: {me['id']} ({me['snippet']['title']})", flush=True)

    new_ids: dict[str, str] = {}
    new_records: list[dict] = []
    old_long_id = "Z6Dpqg66VuU"
    new_long_id = ""

    # Step 1-2: Upload long-form first, then shorts 1..3
    for label, old_id, file_path in PLAN:
        assert file_path.exists() and file_path.stat().st_size > 0, f"Missing {file_path}"
        old = backup[old_id]
        snip = dict(old["snippet"])
        publish_at = old["status"]["publishAt"]
        if label != "long" and new_long_id:
            snip["description"] = snip["description"].replace(old_long_id, new_long_id)
        print(f"UPLOADING {label}: {file_path.name} ({file_path.stat().st_size // (1024*1024)} MB) -> {publish_at}", flush=True)
        resp = upload_one(yt, file_path, snip, publish_at)
        vid = resp["id"]
        st = resp.get("status", {})
        print(f"  OK {label} NEW_ID={vid} privacy={st.get('privacyStatus')} publishAt={st.get('publishAt')} synthetic={st.get('containsSyntheticMedia')}", flush=True)
        new_ids[label] = vid
        if label == "long":
            new_long_id = vid
            # Best-effort copy of old custom thumbnail
            thumbs = old["snippet"].get("thumbnails", {})
            t_url = (thumbs.get("maxres") or thumbs.get("standard") or thumbs.get("high") or {}).get("url")
            if t_url:
                try:
                    t_path = REMAKE / "thumb-copied.jpg"
                    urllib.request.urlretrieve(t_url, t_path)
                    yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(t_path), mimetype="image/jpeg")).execute()
                    print(f"  THUMB copied to {vid}", flush=True)
                except Exception as exc:
                    print(f"  THUMB copy skipped ({exc})", flush=True)
        new_records.append({
            "label": label,
            "old_id": old_id,
            "video_id": vid,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "studio_url": f"https://studio.youtube.com/video/{vid}/edit",
            "title": snip["title"],
            "privacy": st.get("privacyStatus"),
            "publish_at": st.get("publishAt"),
            "contains_synthetic_media_response": st.get("containsSyntheticMedia"),
            "render": str(file_path.relative_to(ROOT)),
        })

    # Step 4: Verify all 4 new IDs exist on YouTube before deleting ANYTHING
    all_new = [r["video_id"] for r in new_records]
    check = yt.videos().list(part="id,status", id=",".join(all_new)).execute().get("items", [])
    assert len(check) == 4, f"ABORT DELETE: expected 4 new videos verified, got {len(check)}"
    for it in check:
        st = it["status"]
        assert st.get("privacyStatus") == "private", f"ABORT: {it['id']} not private: {st}"
        assert st.get("publishAt"), f"ABORT: {it['id']} missing publishAt: {st}"
    print(f"VERIFIED all 4 new uploads private+scheduled: {all_new}", flush=True)

    # Step 5: Save new publication manifests
    pub_long = {
        "agent": "upload",
        "stage": "publish-remake-v3",
        "run": "pasado-oscuro/peste-negra/remake-v3",
        "channel_alias": "pasado-oscuro",
        "channel_id": "UC5XoxEZfIXD2g43AUcztMYw",
        "replaced_old_id": old_long_id,
        "uses_ai": True,
        **new_records[0],
    }
    (REMAKE / "publication.json").write_text(json.dumps(pub_long, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pub_shorts = {
        "agent": "upload",
        "stage": "publish-shorts-remake-v3",
        "parent_video_id": new_long_id,
        "parent_url": f"https://www.youtube.com/watch?v={new_long_id}",
        "uses_ai": True,
        "shorts": new_records[1:],
    }
    (REMAKE / "shorts" / "shorts-publication.json").write_text(json.dumps(pub_shorts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Step 6: Delete the 4 old IDs (explicitly authorized by operator)
    deleted = []
    for _, old_id, _ in PLAN:
        print(f"DELETING old video {old_id}...", flush=True)
        yt.videos().delete(id=old_id).execute()
        deleted.append(old_id)
        print(f"  DELETED {old_id}", flush=True)

    # Final verification that old IDs are gone
    rem = yt.videos().list(part="id", id=",".join(deleted)).execute().get("items", [])
    print(f"DONE new={all_new} deleted={deleted} old_remaining={len(rem)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
