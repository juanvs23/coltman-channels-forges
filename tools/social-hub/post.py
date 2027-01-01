#!/usr/bin/env python3
"""Unified, zero-API, expandable browser-assisted publisher (tools/social-hub/).

Consumes `<episode>/social-bundle/manifest.json` + declarative `workers/platforms.yaml`
+ `tools/social-hub/drivers.yaml`. ZERO Meta Developer App / Graph API / Business Verification.

Safe human-in-the-loop contract:
  - Always visible Chromium (`headless=False`), never uses stealth/evasion, never solves CAPTCHAs.
  - Validates platform policy (max_caption_chars, forbid_url_in_caption, forbid_words_in_caption).
  - Idempotent via queue.py (skips already drafted/scheduled/published items unless --force).
  - Stops before final Publish/Schedule click and prints any follow-up comment/reply.

Usage:
  python3 tools/social-hub/post.py <social-bundle/manifest.json> \
      --platform <facebook_reels|tiktok> --short <1|2|3> [--page-id <ID>] [--dry-run] [--force]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLATFORMS_YAML = ROOT / "workers" / "platforms.yaml"
DRIVERS_YAML = HERE / "drivers.yaml"
AUTH_DIR = HERE / ".auth"
LOG_DIR = HERE / "logs"

sys.path.insert(0, str(HERE))
import ledger as qmod  # noqa: E402

URL_RE = re.compile(r"https?://|youtu\.be/|www\.", re.IGNORECASE)


def validate_policy(pid: str, pcfg: dict, text: str) -> list[str]:
    errs: list[str] = []
    max_chars = pcfg.get("max_caption_chars")
    if max_chars and len(text) > int(max_chars):
        errs.append(f"{pid}: caption {len(text)} > max_caption_chars ({max_chars})")
    if pcfg.get("forbid_url_in_caption") and URL_RE.search(text):
        errs.append(f"{pid}: forbidden URL in caption")
    for w in (pcfg.get("forbid_words_in_caption") or []):
        if re.search(rf"\b{re.escape(str(w))}\b", text, re.IGNORECASE):
            errs.append(f"{pid}: forbidden word '{w}' in caption")
    return errs


def load_job(manifest_path: Path, platform: str, short_idx: int) -> dict:
    platforms = (yaml.safe_load(PLATFORMS_YAML.read_text(encoding="utf-8")) or {}).get("platforms") or {}
    drivers = (yaml.safe_load(DRIVERS_YAML.read_text(encoding="utf-8")) or {}).get("drivers") or {}
    if platform not in platforms:
        raise SystemExit(f"FAIL: unknown platform '{platform}' in workers/platforms.yaml")
    if platform not in drivers:
        raise SystemExit(f"FAIL: no browser driver for '{platform}' in tools/social-hub/drivers.yaml (available: {sorted(drivers)})")
    if not manifest_path.exists():
        raise SystemExit(f"FAIL: missing manifest {manifest_path}")

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    item = next((s for s in (data.get("shorts") or []) if int(s.get("index", 0)) == short_idx), None)
    if item is None:
        raise SystemExit(f"FAIL: short index {short_idx} not found in {manifest_path}")

    mp4 = manifest_path.parent / str(item["h264_file"])
    if not mp4.exists():
        raise SystemExit(f"FAIL: missing H.264 file {mp4}")

    pcfg = platforms[platform]
    dcfg = drivers[platform]
    p_payload = (item.get("platforms") or {}).get(platform) or {}
    text = str(p_payload.get(dcfg["caption_key"]) or "").strip()
    if not text:
        raise SystemExit(f"FAIL: empty '{dcfg['caption_key']}' for {platform} s{short_idx}")

    policy_errs = validate_policy(platform, pcfg, text)
    if policy_errs:
        raise SystemExit("REFUSE policy violation:\n  - " + "\n  - ".join(policy_errs))

    followup = str(p_payload.get(dcfg["followup_key"]) or "").strip() if dcfg.get("followup_key") else ""
    channel = str(data.get("channel") or manifest_path.parent.parent.parent.name)
    episode = str(data.get("episode") or manifest_path.parent.parent.name)

    # Read publish_at from episode publication.json (by id/filename, fallback to positional index)
    pub_path = manifest_path.parent.parent / "publication.json"
    publish_at = ""
    if pub_path.exists():
        pub = json.loads(pub_path.read_text(encoding="utf-8"))
        pub_shorts = pub.get("shorts") or []
        for s in pub_shorts:
            if str(s.get("id") or "") == f"s{short_idx}" or str(s.get("file") or "").endswith(f"s{short_idx}-delivery.mp4"):
                publish_at = str(s.get("publish_at") or "")
                break
        if not publish_at and 1 <= short_idx <= len(pub_shorts):
            publish_at = str(pub_shorts[short_idx - 1].get("publish_at") or "")

    return {
        "key": qmod.make_key(channel, episode, short_idx, platform),
        "channel": channel,
        "episode": episode,
        "platform": platform,
        "short_idx": short_idx,
        "mp4": mp4,
        "duration_s": item.get("duration_s"),
        "publish_at": publish_at,
        "text": text,
        "followup": followup,
        "followup_label": dcfg.get("followup_label") or "FOLLOW-UP",
        "driver": dcfg,
    }


def _to_local_dt(iso_str: str, tz_name: str = "America/Panama") -> tuple[str, str] | None:
    if not iso_str:
        return None
    ts = dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=dt.timezone.utc)
    local_ts = ts.astimezone(ZoneInfo(tz_name))
    now_local = dt.datetime.now(ZoneInfo(tz_name))
    if local_ts <= now_local + dt.timedelta(minutes=25):
        return None
    return local_ts.strftime("%d/%m/%Y"), local_ts.strftime("%H:%M")


def _save_shot(page, key: str, tag: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    safe = key.replace("/", "_")
    out = LOG_DIR / f"{safe}-{tag}.png"
    try:
        page.screenshot(path=str(out), full_page=False)
    except Exception:
        pass
    return out


def _click_first_visible(page, patterns: list[str], use_last: bool = False) -> bool:
    for pat in patterns:
        loc = page.get_by_role("button", name=re.compile(pat, re.IGNORECASE))
        vis = [loc.nth(i) for i in range(loc.count()) if loc.nth(i).is_visible()]
        if vis:
            target = vis[-1] if use_last else vis[0]
            if target.is_enabled():
                target.click()
                return True
    for pat in patterns:
        loc = page.get_by_text(re.compile(pat, re.IGNORECASE))
        vis = [loc.nth(i) for i in range(loc.count()) if loc.nth(i).is_visible()]
        if vis:
            target = vis[-1] if use_last else vis[0]
            target.click()
            return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-API assisted social publisher.")
    ap.add_argument("manifest_json")
    ap.add_argument("--platform", required=True, help="Driver key (e.g. facebook_reels, tiktok)")
    ap.add_argument("--short", type=int, required=True, help="Short index (1, 2, or 3)")
    ap.add_argument("--page-id", default="", help="Optional Page/asset ID for drivers with page_param")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--auto-schedule", action="store_true",
                    help="Deterministically advance wizard, set date/time from publication.json, click Schedule, save QA screenshot")
    ap.add_argument("--publish-at", default="", help="Override ISO-8601 publish_at for --auto-schedule")
    ap.add_argument("--tz", default="America/Caracas", help="Local timezone for Business Suite date/time fields")
    ap.add_argument("--force", action="store_true", help="Ignore existing queue.json entry")
    args = ap.parse_args()

    job = load_job(Path(args.manifest_json).resolve(), args.platform, args.short)
    if args.publish_at.strip():
        job["publish_at"] = args.publish_at.strip()
    prev = qmod.get_entry(job["key"])
    if prev and prev.get("status") in {"drafted", "scheduled", "published"} and not args.force:
        print(f"SKIP {job['key']}: already '{prev['status']}' ({prev.get('updated_at')}). Pass --force to re-open.")
        return 0

    dcfg = job["driver"]
    print(f"=== SOCIAL-HUB [{dcfg['label']}] · {job['key']} ===")
    print(f"  MP4:  {job['mp4']} ({job['duration_s']}s)")
    print(f"  COPY:\n{job['text']}\n")
    if job["followup"]:
        print(f"  {job['followup_label']}: {job['followup']}\n")

    if args.dry_run:
        print("[DRY-RUN] OK — validated against workers/platforms.yaml & drivers.yaml.")
        return 0

    # Prefer per-channel session (<platform>__<channel>.json), fallback to shared (<platform>.json)
    per_ch_state = AUTH_DIR / f"{job['platform']}__{job['channel']}.json"
    shared_state = AUTH_DIR / f"{job['platform']}.json"
    state_file = per_ch_state if per_ch_state.exists() else shared_state
    if not state_file.exists():
        raise SystemExit(
            f"FAIL: missing browser session ({per_ch_state.name} or {shared_state.name})\n"
            f"Run once: uv run --with playwright --with pyyaml python3 tools/social-hub/auth_setup.py {job['platform']} --account {job['channel']}"
        )

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit(
            "Missing playwright package. Run with:\n"
            f"  uv run --with playwright python3 tools/social-hub/post.py ..."
        ) from exc

    target_url = str(dcfg["composer_url"])
    if args.page_id.strip() and dcfg.get("page_param"):
        target_url += f"?{dcfg['page_param']}={args.page_id.strip()}"

    with sync_playwright() as p:
        launch_kw = {"headless": False}
        if Path("/usr/bin/google-chrome").exists():
            launch_kw["channel"] = "chrome"
        browser = p.chromium.launch(**launch_kw)
        context = browser.new_context(storage_state=str(state_file))
        page = context.new_page()
        try:
            print(f"-> Opening {target_url}")
            page.goto(target_url, timeout=60_000)
            page.wait_for_timeout(4000)

            url_l = page.url.lower()
            if any(tok in url_l for tok in (dcfg.get("auth_block_tokens") or [])):
                raise SystemExit(
                    f"STOPPED: {job['platform']} requested login/2FA/verification.\n"
                    f"Complete it manually or re-run auth_setup.py {job['platform']}."
                )

            open_pats = dcfg.get("open_composer_text") or []
            if open_pats and not any(part in url_l for part in ("composer", "upload")):
                _click_first_visible(page, open_pats)
                page.wait_for_timeout(2500)

            file_inputs = page.locator("input[type='file']")
            if file_inputs.count() > 0:
                file_inputs.first.set_input_files(str(job["mp4"]))
                print(f"-> Uploaded {job['mp4'].name} via input[type=file]; waiting for composer...")
                page.wait_for_timeout(6000)
            else:
                uploaded = False
                for pat in (dcfg.get("upload_button_text") or []):
                    rx = re.compile(pat, re.IGNORECASE)
                    btn = page.get_by_role("button", name=rx)
                    target = btn.first if (btn.count() > 0 and btn.first.is_visible()) else None
                    if target is None:
                        txt_loc = page.get_by_text(rx)
                        if txt_loc.count() > 0 and txt_loc.first.is_visible():
                            target = txt_loc.first
                    if target is not None:
                        try:
                            with page.expect_file_chooser(timeout=10_000) as fc_info:
                                target.click()
                            fc_info.value.set_files(str(job["mp4"]))
                            uploaded = True
                            print(f"-> Uploaded {job['mp4'].name} via file chooser; waiting for composer...")
                            page.wait_for_timeout(8000)
                            break
                        except Exception as exc:
                            print(f"WARN: file chooser attempt failed for '{pat}': {exc}")
                if not uploaded:
                    print("WARN: file input / upload button not auto-detected — select video manually.")

            filled = False
            for sel in (dcfg.get("caption_selectors") or []):
                box = page.locator(sel)
                if box.count() > 0 and box.first.is_visible():
                    box.first.click()
                    page.keyboard.insert_text(job["text"])
                    page.wait_for_timeout(800)
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(500)
                    filled = True
                    print("-> Copy inserted.")
                    break
            if not filled:
                print("WARN: copy textbox not auto-detected — paste the COPY printed above.")

            if args.auto_schedule:
                # Deterministic wizard progression (Crear -> Editar -> Compartir)
                for step in range(2):
                    if _click_first_visible(page, dcfg.get("next_button_text") or [r"^(siguiente|next)$"], use_last=True):
                        print(f"-> Clicked Next (step {step + 1})")
                        page.wait_for_timeout(3500)
                        _save_shot(page, job["key"], f"step-{step + 1}")

                dt_pair = _to_local_dt(job["publish_at"], args.tz)
                if dt_pair is not None:
                    date_str, time_str = dt_pair
                    _click_first_visible(page, dcfg.get("schedule_option_text") or [r"^(programar|schedule)$"], use_last=False)
                    page.wait_for_timeout(2000)
                    d_inp = page.locator("input[placeholder*='dd' i], input[aria-label*='fecha' i], input[aria-label*='date' i]")
                    if d_inp.count() > 0 and d_inp.first.is_visible():
                        d_inp.first.click()
                        page.keyboard.press("Control+A")
                        page.keyboard.type(date_str)
                        page.keyboard.press("Enter")
                        page.wait_for_timeout(300)
                        print(f"-> Set date: {date_str}")
                    # Meta Business Suite time field is split into [HH]:[MM] masked inputs
                    hh, mm = time_str.split(":", 1)
                    h_inp = page.locator("input[aria-label*='hora' i], input[aria-label*='hour' i], input[placeholder*='hh' i]")
                    m_inp = page.locator("input[aria-label*='minuto' i], input[aria-label*='minute' i], input[placeholder*='mm' i]")
                    if h_inp.count() > 0 and h_inp.first.is_visible():
                        h_inp.first.click()
                        page.keyboard.press("Control+A")
                        page.keyboard.type(hh)
                        if m_inp.count() > 0 and m_inp.first.is_visible():
                            m_inp.first.click()
                            page.keyboard.press("Control+A")
                            page.keyboard.type(mm)
                        page.keyboard.press("Escape")
                        print(f"-> Set time: {hh}h (exact minute kept unless separate MM input)")
                    page.wait_for_timeout(1500)
                    shot_pre = _save_shot(page, job["key"], "pre-confirm")
                    print(f"-> QA screenshot (pre-confirm): {shot_pre}")
                    if _click_first_visible(page, dcfg.get("confirm_schedule_text") or [r"^(programar|schedule)$"], use_last=True):
                        page.wait_for_timeout(6000)
                        shot_ok = _save_shot(page, job["key"], "scheduled")
                        qmod.set_status(job["key"], "scheduled", note=f"{date_str} {time_str} {args.tz}")
                        print(f"OK AUTO-SCHEDULED {job['key']} ({date_str} {time_str}) | shot={shot_ok}")
                        return 0
                shot_err = _save_shot(page, job["key"], "needs-review")
                qmod.set_status(job["key"], "failed", note=f"auto-schedule stopped at confirm; shot={shot_err}")
                print(f"FAIL auto-schedule could not complete confirm — inspect {shot_err}")
                return 2

            print("\n=== HUMAN-IN-THE-LOOP CONFIRM ===")
            if dcfg.get("notes"):
                print(f"  NOTE: {dcfg['notes']}")
            if job["followup"]:
                print(f"  {job['followup_label']}: {job['followup']}")
            ans = input("\nMark status as [d]rafted / [s]cheduled / [p]ublished / [n]one (Enter=none): ").strip().lower()
            status_map = {"d": "drafted", "s": "scheduled", "p": "published"}
            if ans in status_map:
                qmod.set_status(job["key"], status_map[ans])
                print(f"OK queue updated: {job['key']} -> {status_map[ans]}")
        finally:
            browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
