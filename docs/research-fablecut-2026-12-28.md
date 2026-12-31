# FableCut integration research (review gate before render)

- Date: 2026-12-28
- Scope: research only. No changes to `catalogs/`, `agents/`, or `workers/`.
- Target question: can FableCut act as a browser review/edit gate where an agent generates an editable project (audio + unique scenes/assets + SFX + captions referencing `master.mp4`, never recompressed H.265 `delivery.mp4`) -> operator opens visually in browser UI and cuts/moves/flags bad beats -> agent reads edits/notes back -> agent runs final H.264 8M -> H.265 NVENC cq 23 export once?

## Sources checked (primary, live/current)

| Source | URL | Date / version evidence | What it proves |
|---|---|---|---|
| GitHub repo (API) | https://api.github.com/repos/ronak-create/FableCut | fetched 2026-12-28; `"pushed_at":"2026-12-28T07:43:53Z"`, `"updated_at":"2026-12-28T07:43:57Z"`, default branch `main`, license SPDX `MIT`, 874 stars / 125 forks / 4 open issues (API snapshot) | Live repo identity, activity, license metadata |
| Latest release (API) | https://api.github.com/repos/ronak-create/FableCut/releases?per_page=5 | `v1.25.0` (id 498654926), `name: "FableCut 1.25.0"`, `published_at: "2026-12-26T17:09:00Z"`, `created_at: "2026-12-26T17:08:52Z"`, target commit `963d38c16fb25c42c4e214a6bdaa50ddbc5e8c0b`, asset `fablecut.mcpb` | Exact latest release/date/commit |
| Latest commit (API) | https://api.github.com/repos/ronak-create/FableCut/commits?per_page=3 | latest commit `76a514d725559428e2bd81e0423f58bf3e7d583c` (2026-12-28T07:43:50Z), "Fix WebVTT caption escaping on import and export (#206)" | Repo is current/active as of 2026-12-28 |
| LICENSE (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/LICENSE | "MIT License", "Copyright (c) 2026 ronak-create" | Exact license text |
| package.json (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/package.json | `"name": "fablecut"`, `"version": "1.25.0"`, `"license": "MIT"`, `"engines": { "node": ">=22" }`, `"mcpName": "io.github.ronak-create/fablecut"` | Version, Node engine, no runtime deps, MCP name |
| README (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/README.md | fetched 2026-12-28 | Install, system deps, MCP/REST/CLI claims, export model |
| CLAUDE.md (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/CLAUDE.md | fetched 2026-12-28 | Authoritative project schema/behavior/manual |
| server.js (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/server.js | fetched 2026-12-28 | Local HTTP server, API surface, ffmpeg gate, media/project model |
| export-jobs.js (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/export-jobs.js | fetched 2026-12-28 | Headless export queue / browser launch / job states |
| mcp-server.js (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/mcp-server.js | fetched 2026-12-28 | MCP tools, auto-start, project read/write, export call path |
| cli.js (raw) | https://raw.githubusercontent.com/ronak-create/FableCut/main/cli.js | fetched 2026-12-28 | CLI entry points |
| project.json docs (generated from CLAUDE.md) | https://raw.githubusercontent.com/ronak-create/FableCut/main/docs/docs/project-json/index.html | fetched 2026-12-28 (page states "FableCut v1.25.0") | Real field names / schema example |
| Export docs (generated from CLAUDE.md) | https://raw.githubusercontent.com/ronak-create/FableCut/main/docs/docs/export/index.html | fetched 2026-12-28 | Export engines, headless/agent export, encoding profiles |
| Repo tree (API) | https://api.github.com/repos/ronak-create/FableCut/git/trees/main?recursive=1 | fetched 2026-12-28 (452 files) | Confirms presence of mcp-server.js, cli.js, server.js, export-jobs.js, encode-profiles.json, docs |

## 1) Live/current source, license, compatibility, install, system deps

### Identity / freshness
- Repo: `ronak-create/FableCut` (public). Description (API): `"Zero-dependency browser video editor that AI agents can drive — JSON timeline, MCP + REST, live-reloading UI"`.
- Homepage: https://fablecut.space (package.json / repo API).
- Latest release: `v1.25.0` published 2026-12-26T17:09:00Z (release API). Latest commit on `main`: `76a514d725559428e2bd81e0423f58bf3e7d583c` 2026-12-28T07:43:50Z (commits API). This is current as of the research date.

### License (exact)
- MIT. LICENSE file: `MIT License` / `Copyright (c) 2026 ronak-create` (raw LICENSE). package.json: `"license": "MIT"`. Repo API: `"spdx_id": "MIT"`.

### System deps / runtime (from primary files)
- Node: package.json `"engines": { "node": ">=22" }`.
- Runtime npm deps: none declared (package.json has no `dependencies`; README badge states "zero-dependencies"; server is Node stdlib).
- ffmpeg: server.js detects it (`"ffmpeg powers optional niceties (faststart remux on upload, fast export). Everything else works without it."` and `spawnSync("ffmpeg", ["-version"])` sets `HAS_FFMPEG`). Export docs: "it needs ffmpeg on PATH" for Fast/agent export.
- Browser for UI: any modern browser (README "Quick start" opens `http://localhost:7777`). Headless export needs a Chromium-based browser: export-jobs.js `findBrowser()` looks for `FABLECUT_CHROME` or Chrome/Edge/Chromium (`google-chrome`, `google-chrome-stable`, `chromium`, `chromium-browser`, `microsoft-edge` on Linux; standard macOS/Windows paths).
- Optional: `POST /api/import-url` exists (server.js). README states "paste a media URL" (media workflow), but this audit did not fetch `import-url.js`/`yt-dlp` implementation; any `yt-dlp` dependency for URL import is **[UNVERIFIED]** here.
- Not evidenced by fetched source: no package-manager manifest for Linux distros; no Dockerfile/system package list observed in fetched files.

### Install steps (README / package.json / cli.js, verified)
- Run from source: `git clone https://github.com/ronak-create/FableCut && cd FableCut && node server.js` then open `http://localhost:7777` (README "Quick start").
- npm/CLI: package exposes `bin: { "fablecut": "cli.js" }`; `npx -y fablecut` starts editor (README/cli.js). `fablecut mcp` runs MCP stdio server (cli.js).
- MCP registration (README): `claude mcp add -s user fablecut -- npx -y fablecut mcp` (README also shows Claude Desktop JSON with `"command": "npx", "args": ["-y", "fablecut", "mcp"]`).

### Linux / Nobara compatibility (evidence-based)
- No "Nobara" string found in repo sources checked (README/CLAUDE.md/package.json/docs tree names). No Nobara-specific install doc evidenced.
- Linux-positive evidence: export-jobs.js explicitly supports Linux browser discovery: `"for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]) { ... }"` and also supports macOS/Windows paths. Server/CLI/MCP are plain Node.js (`node >=22`).
- Nobara being Fedora-based is an external fact (not from FableCut repo) — **[UNVERIFIED in repo]**. Practical expectation: should run on Nobara/Fedora if Node 22+, ffmpeg, and a Chromium browser are installed, but this is not upstream-documented/tested.

## 2) Project file format (real field names) + minimal example

### Format
- The edit is a JSON document (`project.json`) per README/CLAUDE.md: "edits videos by **editing `project.json`** (or calling the REST API / MCP tools) — the open browser UI live-reloads within ~150 ms via SSE."
- Server persists `./project.json` (`PROJECT_FILE`) and serves/accepts it (`GET/PUT /api/project`, MCP `get/set/patch`). Server default project: `{"name":"Untitled Project","width":1280,"height":720,"fps":30,"revision":0,"media":[],"clips":[]}`.
- No XML schema; no separate JSON Schema file in repo. The authoritative field contract is CLAUDE.md / generated docs (`docs/docs/project-json/index.html`, generated "from CLAUDE.md").

### Real top-level fields (from project-json docs / CLAUDE.md)
`name, width, height, fps, exportFrame, background, revision, panSchema, markers, inPoint, outPoint, folders, disabledTracks, lockedTracks, untargetedTracks, encodeProfile, delivery, outputs, master, tracks, buses, collections, comps, sequence, sequences, media, clips`.

### Real clip/media field names (from docs)
- Media item: `id, name, kind (video|audio|image|svg), src, duration, width, height, fps, codec, audioCodec, audioChannels, sampleRate, size, bitrate, favorite, tags, folderId, derivedFrom, denoise`.
- Clip: `id, mediaId, kind (video|audio|image|svg|text|adjust|shape|null|comp), track, start, in, duration, name, linkGroup, locked, disabled, unlinked, parent, props, keyframes, fx, transitionIn, transitionOut, compId (for comp clips)`.
- Markers: `{"t": 2.5}, {"t": 5.0, "label": "drop", "color": "red"}`; "beat/cue markers: diamonds on the ruler (label shown beside them), snap targets for clip edges. color: gold (default) · red · orange · green · cyan · blue · purple · pink."

### Minimal example (real field names; tailored to target workflow shape)

```json
{
  "name": "cap-001-review",
  "width": 1920,
  "height": 1080,
  "fps": 30,
  "revision": 0,
  "markers": [
    { "t": 12.5, "label": "bad beat", "color": "red" }
  ],
  "media": [
    {
      "id": "m_master",
      "name": "master.mp4",
      "kind": "video",
      "src": "/media/master.mp4",
      "duration": 1815.0,
      "width": 1920,
      "height": 1080
    },
    {
      "id": "m_vo",
      "name": "voice.wav",
      "kind": "audio",
      "src": "/media/voice.wav",
      "duration": 1815.0
    },
    {
      "id": "m_sfx",
      "name": "whoosh.wav",
      "kind": "audio",
      "src": "/media/sfx/whoosh.wav",
      "duration": 1.2
    }
  ],
  "clips": [
    {
      "id": "c_v1",
      "mediaId": "m_master",
      "kind": "video",
      "track": "V1",
      "start": 0,
      "in": 0,
      "duration": 1815.0,
      "name": "master"
    },
    {
      "id": "c_vo",
      "mediaId": "m_vo",
      "kind": "audio",
      "track": "A1",
      "start": 0,
      "in": 0,
      "duration": 1815.0,
      "name": "voice"
    },
    {
      "id": "c_sfx1",
      "mediaId": "m_sfx",
      "kind": "audio",
      "track": "A2",
      "start": 12.0,
      "in": 0,
      "duration": 1.0,
      "name": "whoosh"
    },
    {
      "id": "c_cap1",
      "mediaId": null,
      "kind": "text",
      "track": "V2",
      "start": 1.0,
      "in": 0,
      "duration": 3.0,
      "name": "caption",
      "props": { "text": "Example caption", "x": 0, "y": 380, "fontSize": 48, "fill": "#ffffff" }
    }
  ]
}
```

Notes grounded in schema: `src` is a path under `./media` or `./library` ("never a raw https:// URL"); captions/text can be `kind:"text"` clips; markers carry `t/label/color`; `revision` must be bumped on writes (CLAUDE.md).

## 3) CLI / API / headless export path (exists)

### Yes - MCP + REST + local server; headless export exists
- MCP server: `fablecut mcp` (cli.js) / `mcp-server.js`. MCP tools registered in code (mcp-server.js, verified): `fablecut_status, fablecut_docs, fablecut_get_project, fablecut_patch_project, fablecut_set_project, fablecut_frame, fablecut_analyze_reference, fablecut_import_media, fablecut_files, fablecut_encode_profiles, fablecut_normalize_audio, fablecut_auto_duck, fablecut_silence, fablecut_beats, fablecut_reframe, fablecut_highlights, fablecut_clips, fablecut_transcribe, fablecut_captions, fablecut_denoise, fablecut_projects, fablecut_versions, fablecut_workflows, fablecut_music, fablecut_proxy, fablecut_export, fablecut_scopes, fablecut_track` (28 tools). The file header comment lists a shorter subset; the code is authoritative.
- CLI (cli.js, verified): `fablecut` / `fablecut start` (start editor), `fablecut mcp` (MCP stdio), `fablecut -v|--version`, `fablecut -h|--help`.
- REST (server.js, verified): `GET /api/project`, `PUT /api/project`, `POST /api/upload`, `POST /api/import-url`, `POST /api/export/request`, `GET /api/export/job?id=...` (and action suffix), `GET /api/export/ffmpeg`, `GET /api/export/profiles`, `GET|POST /api/export/presets` and `POST /api/export/presets/delete`, `POST /api/export/begin`, `POST /api/export/frame`, `POST /api/export/audio`, `POST /api/export/end` (plus other non-export endpoints not fully enumerated here).
- Headless export: export-jobs.js states "otherwise a headless Chrome / Edge is started on `/?exportJob=<id>` and closed when the job ends." It finds browser via `FABLECUT_CHROME` or system Chrome/Edge/Chromium; launches with `--headless=new ...`. Request supports `where: auto|tab|headless` (export-jobs.js).
- Export docs (primary): "Agents export with `fablecut_export` (or `POST /api/export/request`). It is the same Fast export as the button - same compositor, audio mix and encoding profile - so it needs ffmpeg on PATH. The job goes to an open editor tab..., or, with none open, the server starts a headless Chrome / Edge on the editor and closes it when the file is written (`FABLECUT_CHROME` picks the browser)."
- Job lifecycle: export-jobs.js `pending -> running -> done | failed | cancelled`; `wait:false` returns job id; poll/cancel supported (docs/mcp behavior).

### Important export limitation (critical for this workflow)
- FableCut export is compositor-based, not a byte-preserving remux of source media. Export docs: "Fast export pipes **composited JPEG frames** from the browser (`-f image2pipe`), not `-i source.mp4`." and "Frames arrive as **JPEG (4:2:0)**..." (PNG path exists only for full-chroma outputs). WebCodecs export also re-encodes in browser (`VideoEncoder`).
- Therefore FableCut cannot "export once" while preserving an existing master bitstream untouched; it re-renders frames. This conflicts with "never recompressed H.265 delivery.mp4" if FableCut is asked to produce final video from that delivery, and also means even master.mp4 would be recomposited/re-encoded through browser frame pipeline unless a different final-render path is used.

## 4) Target workflow fit assessment

### Requested workflow
`agent generates editable project (audio + unique scenes/assets + SFX + captions referencing master.mp4, never recompressed H.265 delivery.mp4) -> operator opens visually in browser UI and cuts/moves/flags bad beats -> agent reads edits/notes back and runs final H.264 8M -> H.265 NVENC cq 23 export once.`

### What fits
- **Editable JSON project**: yes (`project.json`, real schema, MCP/REST get/set/patch). 
- **Local media references**: yes (`src` under `./media` or `./library`; media upload/import endpoints exist).
- **Audio + scenes/assets + SFX + captions**: yes as timeline clips/media (`video/audio/image/svg/text`, tracks, fx, transitions). Captions can be represented as `text` clips (schema-verified). Docs tree includes `docs/docs/captions/index.html` and MCP tool `fablecut_captions` exists (name verified), but captions doc content was not fully fetched in this audit; SRT/VTT behavior is **[PARTIALLY VERIFIED]** (tool/page exists, details not quoted).
- **Visual browser UI review**: yes (local browser editor, SSE live reload; server/README/CLAUDE evidence). 
- **Cuts/moves**: yes (timeline editing model; MCP patch/frame/tools exist). 
- **Flags bad beats**: partially/yes via `markers` (`t,label,color`) which are visible on ruler and machine-readable in project JSON (schema/docs verified). No dedicated "review comment/approval" object beyond markers/clip names/disabled/locked fields was evidenced.
- **Agent reads edits back**: yes (`fablecut_get_project` / `GET /api/project` return project JSON; revision/conflict handling documented). 
- **Headless/CLI/API path**: yes (MCP + REST + export job; headless Chrome/Edge auto-launch).

### Gaps / blockers
1. **Final export re-encodes through compositor (blocker for "never recompressed" / "export once" as stated).** FableCut Fast export renders composited JPEG/PNG frames in browser and ffmpeg encodes them; it is not a source-pass-through/remux editor. This cannot guarantee "never recompressed H.265 delivery.mp4" if used as final exporter, and it is not the same as HyperFrames/ffmpeg master pipeline.
2. **No native H.265 NVENC cq 23 preset/profile contract matching project rule.** Encoding profiles are user-editable ffmpeg arg lists (default examples include h264/draft/prores etc.; repo includes NVENC profiles by name in docs text, but exact profile args must be verified in `encoding-profiles.json`; regardless, export still goes through browser frame compositing). Project's required final path is already defined as `tools/recode_h265_nvenc.sh` master H.264 8M -> H.265 NVENC cq 23.
3. **"Never recompressed H.265 delivery.mp4" requires discipline.** FableCut can reference a local file under `./media`; referencing `master.mp4` is fine. But operator could accidentally import/use delivery mp4; tool won't enforce this policy by itself.
4. **Marker/notes model is lightweight.** Markers support label/color/time only; no threaded comments, assignee, status, or per-clip review verdict. "Bad beat" can be encoded as marker labels/colors, but review semantics would be convention-based.
5. **Browser+GPU/GUI dependency for headless export.** Headless export needs Chrome/Edge/Chromium plus ffmpeg; on a server/CI-like environment this is heavier than ffmpeg-only. On Nobara desktop it is plausible.
6. **Compositor fidelity/perf risk for long-form masters.** The editor is browser-canvas/WebCodecs based; long 30 min 1080p projects may be heavy (needs real benchmark). Export path is frame-by-frame browser render.
7. **License is fine (MIT), but integration still means new worker/socket design.** AGENTS.md requires replaceable socket under `workers/`, never hardcoded in catalogs/agents.

## 5) Verdict

**Verdict: Conditional (go only as a review/gate UI, not as final render/export engine).**

- **Go for:** generating a FableCut `project.json` + `./media/` bundle referencing `master.mp4` (H.264 master or mezzanine, not H.265 delivery), letting operator review/cut/move/mark bad beats in browser, then agent reads project JSON back and translates edits/markers into the existing HyperFrames/ffmpeg pipeline.
- **No-go for:** using FableCut as the final export path for the project's delivery rule (`H.264 8M -> H.265 NVENC cq 23`, "never recompressed H.265 delivery"). FableCut's export recomposites frames and re-encodes.

### Top blockers (must resolve before integration)
1. **Recomposition/re-encode export model** conflicts with "never recompressed" and the canonical final NVENC delivery path (primary: export docs "pipes composited JPEG frames... not -i source.mp4"; export-jobs headless browser render).
2. **No policy guard preventing H.265 delivery.mp4 as source**; integration must enforce "reference master.mp4 only".
3. **Review semantics are minimal** (markers only) - need a small convention for "bad beat / cut / move / approve" notes.
4. **Performance/scale unproven for 28-32 min episodes** in this environment (needs a pilot with real master.mp4 on Nobara).
5. **Integration boundary missing**: would require a new replaceable `workers/fablecut.md`/socket and no catalog/agent hardcoding (per AGENTS.md §4).

## Suggested integration shape (if adopted)

- Agent emits `review/project.json` + symlinks/copies only required assets into `review/media/` (including `master.mp4`, voice wav, SFX wav, image assets). Never include `*-delivery.mp4`.
- Operator reviews in FableCut UI; uses markers `color:red,label:"bad beat"` (or agreed convention) and timeline cuts/moves.
- Agent reads back via `fablecut_get_project`/REST and computes an edit decision list (EDL-like JSON) for the real pipeline.
- Final render stays canonical: HyperFrames/ffmpeg produces H.264 8M master, then `tools/recode_h265_nvenc.sh <master.mp4> <delivery.mp4> 23` once. FableCut is not used for final delivery encode.
- Pilot acceptance: 1 real 30-min episode, verify no delivery.mp4 referenced, marker round-trip, and that edit decisions map cleanly to existing pipeline.
