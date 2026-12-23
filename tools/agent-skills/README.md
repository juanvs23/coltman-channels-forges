# Agent skills (vendored)

Vendored copies of locally installed agent skills required by this project workflow.

Source machine path: `/home/juanvs23/.agents/skills/<name>/` (copied 2026-12-23).
No upstream git commit metadata was present in the local skill folders; versions below are from local SKILL.md when visible.

| Skill | Local source | Version/note |
|---|---|---|
| hyperframes | ~/.agents/skills/hyperframes | vendored local copy |
| hyperframes-cli | ~/.agents/skills/hyperframes-cli | vendored local copy |
| hyperframes-registry | ~/.agents/skills/hyperframes-registry | vendored local copy |
| media-use | ~/.agents/skills/media-use | vendored local copy |
| impeccable | ~/.agents/skills/impeccable | v4.0.4 (from SKILL.md) |
| reverse-any-video | ~/.agents/skills/reverse-any-video | vendored local copy |
| style-sampling | ~/.agents/skills/style-sampling | vendored local copy |

Requested but not found locally: `blender` (no skill folder in ~/.agents/skills or ~/.claude/skills).

Note: vendored here as project reference; they are not auto-registered in OpenCode/Claude runtime unless installed/registered.

## Blender (added 2026-12-23)
- `blender-text-to-blender/SKILL.md` — vendored from https://github.com/roble3/cc-blender-skill (plugin/skills/text-to-blender/SKILL.md), fetched 2026-12-23. Full plugin has companion skills/references; see upstream.
- `finn-x-blender-mcp/SKILL.md` — vendored from https://github.com/picazo-star/finn-x-blender-mcp (commit `e6f5fb2`), fetched 2026-12-23.
- `blender-animation/SKILL.md` — vendored from https://github.com/dcc-mcp/dcc-mcp-blender (commit `f2680f2`, `src/dcc_mcp_blender/skills/blender-animation/SKILL.md`), fetched 2026-12-23.
- `scenario-blender-animation/SKILL.md` — vendored from https://github.com/scenario-labs/skills (commit `2089362`, `skills/dcc/blender/scenario-blender-animation/SKILL.md`), fetched 2026-12-23.
- Other relevant skills found: `i-smiling-buddha/ai-blender-animation-skill`, `sandraschi/blender-mcp` blender-expert.
- Local Blender: `/usr/bin/blender` (5.2.4 LTS). Blender Lab MCP registered in OpenCode config (`blender` MCP) and documented in `workers/blender.md`.
