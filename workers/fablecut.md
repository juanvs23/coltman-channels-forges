# fablecut — optional browser review gate (pre-delivery)

**Tool:** `fablecut` (ronak-create/FableCut, MIT, v1.25.0, commit 76a514d — installed locally at `engines/fablecut/`, gitignored; research snapshot in `docs/research-fablecut-2026-12-28.md`). Requires Node >=22 and a modern browser for interactive review; ffmpeg is optional for upload/export helpers. Verified on this host: Node v26.9.0, ffmpeg/ffprobe, google-chrome.

**Use:** **optional** human review gate between a draft/master render and the final H.265 delivery encode. Never used as the final export engine (FableCut recomposites JPEG frames in the browser instead of remuxing, which conflicts with the canonical H.264 8M -> recode_h265_nvenc.sh cq 23 pipeline).

**Two operating modes (decided 2026-12-28):**
1. **Unattended mode (`skip`):** bypasses FableCut completely (`tools/fablecut_review.py skip <episode>` -> `status: "skipped"` in 0 s). Canonical pipeline goes straight to H.264 8M -> H.265 NVENC cq 23.
2. **Full-supervision mode (Option A default, Option B fallback):**
   - **Option A (segmented multi-track — default):** V1 receives static scene JPGs first for instant $0-GPU structure review, then animated per-scene clips (`--scene scene-00.mp4 ...`) once approved — never one baked 16-min MP4; V2 receives editable native text/caption clips (`--captions captions.json`); A1 voice stem; A2 music stem; A3 **SFX clips on emphatic animations only** (`--sfx path@seconds`, hardlinked from local `assets/sfx/` — gentle `fade-in`/opacity reveals carry **no SFX by default** to avoid ear fatigue; reserve SFX for `bounce`, `shake`, stamps, strike-throughs, terminal typing, and section/CRT switches). Operator can cut, reorder, edit text, and nudge/mute SFX. Only edited scenes are re-rendered.
   - **Option B (native fallback):** if Option A feels limiting or fails, place raw images/SVGs + native text/keyframes + audio stems directly in FableCut.

**Episode launch gate:** always confirm in one upfront step: **topic approved -> long-form publish date -> FableCut review (`yes` / `no`)**.

**Fast bypass (always supported):** the operator may skip this gate at any time with:

```bash
python3 tools/fablecut_review.py skip <episode>
# or:
python3 tools/fablecut_review.py prepare <episode> --skip
```

That writes `<episode>/review/feedback.json` with `status: "skipped"` and exits 0 immediately without starting Node, a browser, or FableCut.

**The cycle (optional review):**
1. **Prepare:** `python3 tools/fablecut_review.py prepare <episode> --master <master.mp4> [--voice <voice.wav>] [--music <music.wav>] [--sfx <file.wav> ...]` — hardlinks media into `<episode>/review/media/` (**refuses** any `*-delivery.mp4` file) and writes `<episode>/review/project.json`.
2. **Review:** operator opens the project in the local browser UI (`node server.js` in the FableCut clone or `npx -y fablecut` inside `<episode>/review/`), cuts/moves clips, and drops ruler markers:
   - `red` — `bad_beat` (rework visual/script beat)
   - `orange` — `audio` (re-synthesize line or fix prosody/level)
   - `cyan` — `trim` (cut or adjust pause/timing)
   - any other color — `note`
3. **Collect:** `python3 tools/fablecut_review.py collect <episode>` reads `<episode>/review/project.json` and writes `<episode>/review/feedback.json`.
4. **Patch & finalize:** agent fixes only the flagged beats/timestamps, renders the canonical H.264 8M master once, and encodes the single delivery file with `tools/recode_h265_nvenc.sh`.

**The port:** any replacement review UI takes `project.json` + local `./media/` assets (never recompressed H.265 delivery files) and returns structured `feedback.json` (`status: "reviewed" | "skipped"`, `markers[]`, `clips[]`). It rejects `*-delivery.mp4` inputs and supports an immediate zero-dependency `skip`.

**Auth / Cost:** local only, no API key, no paid quota (MIT open source).

**Risks/notes:** Nobara/Fedora is inferred to work via standard Node 22 + Chromium/Chrome (`[UNVERIFIED in repo]`). Long 28–32 min timeline performance in browser canvas must be benchmarked on the WireGuard pilot before making this gate default.

**Smoke:** `python3 tools/fablecut_review.py --help`

**Retire when:** another local review UI replaces it behind the same `prepare` / `collect` / `skip` contract, or the operator drops interactive review in favor of `preview.html` + automated QA gates.
