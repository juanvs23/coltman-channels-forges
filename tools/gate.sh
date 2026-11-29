#!/usr/bin/env bash
# The montage gate: a composition that fails the law does not render.
# Usage: tools/gate.sh <project-dir>
#
# The checker is HyperFrames'. Where it lives depends on which harness installed
# it —OpenCode, Claude Code, or a global CLI— so this script asks the
# environment first and searches the known places second. It refuses when it
# cannot find one: a gate that silently passes because it could not run is
# worse than no gate.
set -euo pipefail
DIR="${1:?project directory}"

find_cli() {
  if [ -n "${HYPERFRAMES_CLI:-}" ]; then echo "$HYPERFRAMES_CLI"; return 0; fi
  for candidate in \
    "$HOME/.config/opencode/skills/hyperframes/scripts/plugin-cli.mjs" \
    "$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs" \
    "$HOME/.agents/skills/hyperframes/scripts/plugin-cli.mjs"; do
    [ -f "$candidate" ] && { echo "$candidate"; return 0; }
  done
  command -v hyperframes >/dev/null 2>&1 && { echo "hyperframes"; return 0; }
  return 1
}

CLI_PATH=$(find_cli) || {
  echo "gate: REFUSED — no HyperFrames checker found." >&2
  echo "  set HYPERFRAMES_CLI to the plugin-cli.mjs of any harness." >&2
  exit 1
}

cd "$DIR"
if [ "$CLI_PATH" = "hyperframes" ]; then
  hyperframes check --json >/dev/null 2>&1 || true
else
  node "$CLI_PATH" check --json >/dev/null 2>&1 || true
fi
REPORT=$(ls -t .hyperframes/artifacts/checks/*.json | head -1)
python3 - "$REPORT" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
blocking = {"dead_stretch","first_frame_empty","content_overlap",
            "outside_safe_zone","film_silent","requestanimationframe_in_composition"}
found = []
for sec in ("lint","runtime","layout","motion","contrast","craft","audio"):
    for f in d[sec].get("findings", []):
        if f.get("code") in blocking and f.get("severity") in ("error","warning"):
            found.append(f"{sec}:{f['code']} — {str(f.get('message'))[:90]}")
if not d.get("ok") or found:
    print("GATE: REFUSED — the montage law is not satisfied")
    for line in found: print("  ✗", line)
    sys.exit(1)
print("GATE: PASS — the composition may render")
PY
