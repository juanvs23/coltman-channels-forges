# blender — 3D inserts / renders

**Tool:** `/usr/bin/blender` (Blender 5.2.4 LTS installed) · official Blender Lab MCP (`projects.blender.org/lab/blender_mcp`, v1.0.3, GPL-3.0-or-later) installed under `/mnt/1TB/IA/blender-mcp` (operator tool).

**Use:** optional 3D/infographic inserts (maps, objects, data visuals, period objects) rendered to frames/MP4 and consumed by HyperFrames as media assets. Not part of the render port; an operator/tooling socket.

**The cycle (headless):** prepare a `.blend` (or template) + script → `blender -b <file.blend> -P <script.py> -o <out/frame_####> -F PNG -a` (or `-f <frame>` / MP4 encode after). Keep outputs inside the episode/channel assets folder, never `/tmp`.

**MCP mode (operator):** Blender Lab MCP runs as a Blender add-on + stdio MCP server joined by local TCP socket (port 9876). It executes Python in Blender as the invoking user (weak sandbox = guidance, not isolation): work on copies of `.blend`, use a dedicated output folder. Not registered in any harness by default; operator registers when needed.

**The port:** any replacement takes a scene/template + parameters (camera, objects, materials, frame range, output path) and answers rendered frames/video plus deterministic dimensions/fps. It rejects unknown keys.

**Risks/notes:** OpenColorIO 2.5/2.4 mismatch may print at start — verify color on first render. MCP docs tools have known upstream parser defect (see workers/README). Prefer headless subprocess for pipeline; MCP for interactive operator work.

**Retire when:** HyperFrames/fframes covers the needed 3D insert without Blender, or a safer registered adapter replaces this socket.
