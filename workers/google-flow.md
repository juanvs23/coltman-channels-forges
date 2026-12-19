# google-flow — image/video generation (Google Flow)

**Tool:** `gflow` (gflow-cli, https://github.com/ffroliva/gflow-cli) · socket via `tools/gflow/run.sh`
**Status:** unofficial (automates Flow UI with user's own Google session).

**What it does:** generate images (Nano Banana/Imagen) and video (Veo/Omni) on
Google Flow; download/manage media. MCP server (`gflow mcp run`) or CLI.

**Auth:** browser login once (`gflow auth login --browser chrome`) into the local
Chrome profile. No secrets in repo.

**Cost/risk:** video spends Flow credits; images count against a daily quota (no
Veo credits). Subject to Google ToS; UI automation can break; content policy may
block some prompts. Prefer dry-run / `--no-spend` for smoke tests.

**Project role:** optional image source (character/protagonist consistency) and/or
video source. MOSS remains the local fallback. Audio stays local. This is a
replaceable socket — catalogs never name the tool.
