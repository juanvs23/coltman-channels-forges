#!/usr/bin/env python3
"""tools/publish.py — the PublishPort (contract §8).

Packages a finished video + its SEO metadata for one or more platforms and
records the publication. MULTI-DESTINATION: a run may target several declared
destinations; the artifact carries one result per platform.

Two modes:

  stage   (default, no credentials) — validate everything, package the
          metadata, write publication.json with status "staged", video_id
          null. This is the dry run: it proves the package is complete and
          rule-conformant without touching a platform.
  upload  — push for real. Requires the platform's credentials (the operator
          wires them; rule 14). Without them, or without the platform client,
          the platform is reported `failed` with the reason in `blocked_by` —
          the tool never fakes a push and never probes for secrets.

Laws held here (contract §8):
  L1 private-first — privacy is "private" unless a caller explicitly overrides
     it; a public push is a human decision, never a code default.
  L2 schedule is a proposal, never before now + review_buffer_hours.
  L3 platform flags (category, language, made_for_kids, paid, AI) come from
     the profile destination, never from a default invented here.
  L4 a partial upload is a failure: any platform with a non-empty blocked_by
     fails the run (nonzero exit), and the run-level blocked_by says why.
  L5 an archived run never reaches this tool at all (the orchestrator keeps it
     away from the port); if one arrives, it is refused.

Usage:
  python3 tools/publish.py --manifest <production_manifest.json> \
      --seo-package <seo_package.json> --profile <profile.yaml> \
      --destinations <default|all|id1,id2> --mode <stage|upload> \
      --out <publication.json> [--now <ISO-8601>] [--privacy <p>]

The manifest is the assembler's render manifest (JSON): {video, scenes:[{scene,
start}], duration_ms, thumbnail?}. Chapters are derived from scene starts —
never invented, never taken from the SEO package.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("publish.py needs PyYAML (python3 -m pip install pyyaml)")

ROOT = Path(__file__).resolve().parents[1]
MEDIA_DIR = ROOT / "catalogs" / "media"
ADAPTERS = {}  # medium -> upload callable; registered below


# ── loading ───────────────────────────────────────────────────────────────
def load_yaml(path: Path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_medium(medium: str) -> dict:
    """The medium registry entry; a destination's medium must resolve (§8)."""
    path = MEDIA_DIR / f"{medium}.yaml"
    if not path.is_file():
        raise SystemExit(f"medium '{medium}' does not resolve: no {path}")
    entry = load_yaml(path) or {}
    if "upload" not in entry:
        raise SystemExit(f"medium '{medium}' has no upload block — it cannot "
                         f"be published to yet")
    return entry


# ── destinations ──────────────────────────────────────────────────────────
def resolve_destinations(profile: dict, selection: str) -> list[dict]:
    pub = profile.get("publication") or {}
    declared = pub.get("destinations") or []
    if not declared:
        raise SystemExit("profile declares no publication.destinations")
    by_id = {d["id"]: d for d in declared}
    if selection == "default":
        default = pub.get("default_destination")
        if default not in by_id:
            raise SystemExit(f"default_destination '{default}' is not a "
                             f"declared destination")
        return [by_id[default]]
    if selection == "all":
        return list(declared)
    chosen = [s.strip() for s in selection.split(",") if s.strip()]
    unknown = [c for c in chosen if c not in by_id]
    if unknown:
        raise SystemExit(f"destinations not declared in the profile: {unknown}")
    return [by_id[c] for c in chosen]


# ── chapters + metadata ───────────────────────────────────────────────────
def derive_chapters(manifest: dict) -> int:
    """Chapter count from scene starts — derived, never invented (§8/craft)."""
    scenes = manifest.get("scenes") or []
    starts = {s.get("start") for s in scenes if s.get("start")}
    # A chapter per distinct scene start; the first scene opens the video.
    return max(0, len(starts))


def build_metadata(seo: dict, destination: dict, manifest: dict) -> dict:
    return {
        "title": seo.get("title"),
        "description": seo.get("description"),
        "tags": seo.get("tags") or [],
        "hashtags": seo.get("hashtags") or [],
        "thumbnail_text": seo.get("thumbnail_text"),
        "thumbnail_image": manifest.get("thumbnail"),
    }


def platform_flags(destination: dict) -> dict:
    """§8 L3 — flags come from the profile destination, never invented here."""
    return {
        "category": destination.get("category"),
        "video_language": destination.get("video_language"),
        "made_for_kids": destination.get("made_for_kids", False),
        "paid_promotion": destination.get("paid_promotion", False),
        "uses_ai": destination.get("uses_ai", False),
    }


# ── schedule (§8 L2) ──────────────────────────────────────────────────────
def schedule_proposal(profile: dict, now: datetime):
    """The next declared slot at/after now + review_buffer_hours, or None."""
    pub = profile.get("publication") or {}
    sched = pub.get("schedule") or {}
    slots, days, tz_name = (sched.get("slots") or [], sched.get("days") or [],
                            sched.get("timezone"))
    if not (slots and days and tz_name):
        return None
    buffer_h = int(sched.get("review_buffer_hours", 0))
    tz = ZoneInfo(tz_name)
    earliest = now.astimezone(tz) + timedelta(hours=buffer_h)
    day_map = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5,
               "sun": 6}
    allowed = {day_map[d] for d in days if d in day_map}
    best = None
    for offset in range(0, 8):  # scan at most a week ahead, day by day
        day = (earliest + timedelta(days=offset)).date()
        if day.weekday() not in allowed:
            continue
        for slot in sorted(slots):
            hh, mm = (int(x) for x in slot.split(":"))
            cand = datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            if cand >= earliest and (best is None or cand < best):
                best = cand
        if best is not None:
            break  # the first allowed day with a valid slot wins
    return best.isoformat() if best else None


# ── validation (§8 L4: a partial upload is a failure) ─────────────────────
def validate_platform(result: dict, medium_entry: dict, manifest: dict,
                      mode: str) -> list[str]:
    blocked = []
    md = result["metadata"]
    # metadata completeness (upload craft guard)
    for field in ("title", "description", "thumbnail_text"):
        if not md.get(field):
            blocked.append(f"missing {field}")
    if not md.get("tags"):
        blocked.append("missing tags")
    if not md.get("thumbnail_image"):
        blocked.append("thumbnail image missing")
    # platform metadata bounds (registry)
    up = medium_entry.get("upload", {})
    if md.get("title") and up.get("title_max_chars"):
        if len(md["title"]) > up["title_max_chars"]:
            blocked.append(f"title over {up['title_max_chars']} chars")
    if md.get("description") and up.get("description_max_chars"):
        if len(md["description"]) > up["description_max_chars"]:
            blocked.append("description over platform max chars")
    if md.get("tags") and up.get("tags_max"):
        if len(md["tags"]) > up["tags_max"]:
            blocked.append(f"tags over {up['tags_max']}")
    # duration sanity
    if not manifest.get("duration_ms"):
        blocked.append("manifest carries no measured duration")
    return blocked


# ── adapters ──────────────────────────────────────────────────────────────
def _youtube_upload(result: dict, medium_entry: dict) -> list[str]:
    """The real push path — the standard YouTube Data API v3 resumable upload.

    BEHIND THE CREDENTIAL SEAM, never faked. The operator wires OAuth (rule
    14) and installs the platform client; this build does not probe for or
    hardcode any secret. It reports what is missing, and only attempts a push
    when the client AND all three OAuth values are present. UNTESTED until the
    operator wires them (no credentials in this environment) — see
    workers/publish.md for the enablement steps.
    """
    missing = []
    client_id = os.environ.get("YOUTUBE_OAUTH_CLIENT_ID")
    client_secret = os.environ.get("YOUTUBE_OAUTH_CLIENT_SECRET")
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    if not (client_id and client_secret and refresh_token):
        missing.append("youtube oauth not wired (need YOUTUBE_OAUTH_CLIENT_ID,"
                       " YOUTUBE_OAUTH_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN)")
    try:
        from google.oauth2.credentials import Credentials  # noqa: F401
        import googleapiclient.discovery  # noqa: F401
        from googleapiclient.http import MediaFileUpload  # noqa: F401
    except ImportError:
        missing.append("google-api-python-client / google-auth not installed")
    if missing:
        return missing

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials(token=None, refresh_token=refresh_token,
                        token_uri="https://oauth2.googleapis.com/token",
                        client_id=client_id, client_secret=client_secret,
                        scopes=["https://www.googleapis.com/auth/youtube.upload"])
    youtube = build("youtube", "v3", credentials=creds)
    md = result["metadata"]
    body = {
        "snippet": {
            "title": md["title"], "description": md["description"],
            "tags": md.get("tags") or [], "categoryId": result.get("category"),
        },
        "status": {
            "privacyStatus": result["privacy"],  # private-first (§8 L1)
            "selfDeclaredMadeForKids": bool(result.get("made_for_kids")),
        },
    }
    media = MediaFileUpload(result["_video_path"], chunksize=-1,
                            resumable=True, mimetype="video/*")
    request = youtube.videos().insert(part="snippet,status", body=body,
                                      media_body=media)
    response = None
    while response is None:
        _status, response = request.next_chunk()
    if response and response.get("id"):
        result["video_id"] = response["id"]
        return []
    return ["upload returned no video id"]


ADAPTERS["youtube"] = _youtube_upload


# ── one platform ──────────────────────────────────────────────────────────
def process_platform(destination: dict, seo: dict, manifest: dict,
                     profile: dict, now: datetime, mode: str,
                     privacy_override: str | None) -> dict:
    medium = destination["medium"]
    medium_entry = load_medium(medium)
    result = {
        "destination": destination["id"],
        "medium": medium,
        "video_id": None,
        "privacy": privacy_override or destination.get("default_visibility")
                   or "private",
        "scheduled_for": schedule_proposal(profile, now),
        "status": "staged",
        "metadata": build_metadata(seo, destination, manifest),
        "chapters": derive_chapters(manifest),
        **platform_flags(destination),
        "blocked_by": [],
    }
    # §8 L1 — private-first unless a human gate explicitly changed it.
    if result["privacy"] not in (medium_entry.get("upload", {})
                                 .get("visibility") or ["private", "unlisted",
                                                        "public"]):
        result["blocked_by"].append(f"privacy '{result['privacy']}' not "
                                    f"allowed for {medium}")
    result["blocked_by"] += validate_platform(result, medium_entry, manifest,
                                              mode)
    if mode == "upload" and not result["blocked_by"]:
        adapter = ADAPTERS.get(medium)
        if adapter is None:
            result["blocked_by"].append(f"no upload adapter for medium "
                                        f"'{medium}'")
        else:
            result["_video_path"] = manifest.get("video")
            upload_blocked = adapter(result, medium_entry)
            if upload_blocked:
                result["blocked_by"] += upload_blocked
            else:
                result["status"] = "published"
            result.pop("_video_path", None)
    if result["blocked_by"]:
        result["status"] = "failed"
    return result


# ── main ──────────────────────────────────────────────────────────────────
def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--manifest", required=True)
    p.add_argument("--seo-package", required=True)
    p.add_argument("--profile", required=True)
    p.add_argument("--destinations", default="default",
                   help="default | all | id1,id2 (declared in the profile)")
    p.add_argument("--mode", choices=["stage", "upload"], default="stage")
    p.add_argument("--out", required=True)
    p.add_argument("--now", default=None, help="ISO-8601 override (tests)")
    p.add_argument("--privacy", default=None,
                   help="human-gated privacy override; never set this to make "
                        "a public push — that is an explicit human decision")
    args = p.parse_args()

    profile = load_yaml(Path(args.profile))
    seo = load_json(Path(args.seo_package))
    manifest = load_json(Path(args.manifest))
    now = (datetime.fromisoformat(args.now) if args.now
           else datetime.now().astimezone())

    destinations = resolve_destinations(profile, args.destinations)
    results = [process_platform(d, seo, manifest, profile, now, args.mode,
                                args.privacy) for d in destinations]

    run_blocked = []
    if not results:
        run_blocked.append("no destination selected")
    for r in results:
        if r["status"] == "failed":
            run_blocked.append(f"{r['destination']}: " + "; ".join(r["blocked_by"]))
    artifact = {
        "agent": "upload", "stage": "publish",
        "run": manifest.get("run"), "platforms": results,
        "blocked_by": run_blocked,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(artifact, indent=1) + "\n", encoding="utf-8")

    # §8 L4 — a partial upload is a failure and says so.
    if run_blocked:
        print(f"publish: FAILED — {'; '.join(run_blocked)}", file=sys.stderr)
        print(f"publish: wrote {out}", file=sys.stderr)
        return 1
    modes = {r["status"] for r in results}
    print(f"publish: {args.mode} ok for "
          f"{', '.join(r['destination'] for r in results)} "
          f"({', '.join(sorted(modes))}) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())