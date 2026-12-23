#!/usr/bin/env python3
"""Read-only YouTube analytics report per channel (Data API v3 basic stats).

No secrets printed. Tokens stored locally under config/tokens/ (gitignored).
Usage:
  uvx --from google-api-python-client --with google-auth-oauthlib python tools/youtube-multi/analytics_report.py --account pasado-oscuro
  ... --all
"""
from __future__ import annotations
import argparse, json, os, pathlib, sys
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]
HERE = pathlib.Path(__file__).resolve().parent
CFG = pathlib.Path(os.environ.get("MCYT_CONFIG_DIR", HERE / "config"))
TOK = CFG / "tokens"
TOK.mkdir(parents=True, exist_ok=True)

def load_accounts():
    data = json.loads((CFG / "accounts.json").read_text())
    if isinstance(data, dict) and "accounts" in data:
        acc = data["accounts"]
        if isinstance(acc, dict):
            return [{"name": k, "channelId": v.get("channel_id") or v.get("channelId"), **v} for k,v in acc.items()]
        return acc
    return data

def get_creds(alias):
    token_path = TOK / f"{alias}.json"
    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            client = CFG / "client_secret.json"
            if not client.exists():
                raise SystemExit(f"Missing {client}")
            flow = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json())
    return creds

def report(alias, channel_id):
    creds = get_creds(alias)
    yt = build("youtube", "v3", credentials=creds)
    ch = yt.channels().list(part="snippet,statistics,contentDetails", id=channel_id).execute()
    items = ch.get("items", [])
    if not items:
        print(f"# {alias}\n- No channel found for {channel_id}\n")
        return
    c = items[0]
    sn = c["snippet"]; st = c["statistics"]
    uploads = c["contentDetails"]["relatedPlaylists"]["uploads"]
    print(f"# {alias} — {sn.get('title')}")
    print(f"- Channel ID: {channel_id}")
    print(f"- Subs: {st.get('subscriberCount','hidden')} | Views: {st.get('viewCount')} | Videos: {st.get('videoCount')}")
    # list uploads
    vids=[]; page=None
    while True:
        resp = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=page).execute()
        for it in resp.get("items",[]):
            vids.append(it["contentDetails"]["videoId"])
        page = resp.get("nextPageToken")
        if not page: break
    print(f"\n## Videos ({len(vids)})")
    for i in range(0,len(vids),50):
        chunk=vids[i:i+50]
        vr = yt.videos().list(part="snippet,statistics,status,contentDetails", id=",".join(chunk)).execute()
        for v in vr.get("items",[]):
            s=v.get("statistics",{}); snv=v.get("snippet",{}); stt=v.get("status",{})
            dur=v.get("contentDetails",{}).get("duration","")
            print(f"- {snv.get('publishedAt','?')} | {stt.get('privacyStatus','?')} | {snv.get('title')} | id={v['id']} | views={s.get('viewCount','0')} | likes={s.get('likeCount','0')} | comments={s.get('commentCount','0')} | dur={dur}")
    print()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--account")
    ap.add_argument("--all", action="store_true")
    args=ap.parse_args()
    accounts=load_accounts()
    if args.all:
        for a in accounts:
            try: report(a["name"], a["channelId"])
            except Exception as e: print(f"# {a['name']}\n- ERROR: {e}\n")
    elif args.account:
        m = {a["name"]:a for a in accounts}
        if args.account not in m: raise SystemExit(f"Unknown account {args.account}")
        report(args.account, m[args.account]["channelId"])
    else:
        ap.error("use --account or --all")

if __name__=='__main__': main()
