#!/usr/bin/env bash
# The montage gate: a composition that fails the law does not render.
# Usage: tools/gate.sh <project-dir>
#
# The checker is HyperFrames'. Where it lives depends on which harness installed
# it —OpenCode, Claude Code, or a global CLI— so this script asks the
# environment first and searches the known places second. It refuses when it
# cannot find one: a gate that silently passes because it could not run is
# worse than no gate.
#
# The same rule applies to the report, and this is where the gate was broken
# before: it read the newest report without asking whether this run had
# produced it, so a checker that crashed —or never ran— left an older passing
# report in place, and the gate passed a composition it had never checked. The
# report must be new, written after this run started. No new report is a
# refusal, never a pass.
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
ART=".hyperframes/artifacts/checks"

# What exists before the run, and when the run started. A report that is not
# newer than this belongs to an earlier composition and proves nothing here.
BEFORE=$(ls -t "$ART"/*.json 2>/dev/null | head -1 || true)
START=$(date +%s)

set +e
if [ "$CLI_PATH" = "hyperframes" ]; then
  hyperframes check --json >/dev/null 2>&1
  CHECK_RC=$?
else
  node "$CLI_PATH" check --json >/dev/null 2>&1
  CHECK_RC=$?
fi
set -e

NOW=$(ls -t "$ART"/*.json 2>/dev/null | head -1 || true)
if [ -z "$NOW" ]; then
  echo "gate: REFUSED — the checker produced no report (exit $CHECK_RC)." >&2
  echo "  a gate that passes without checking is worse than no gate." >&2
  exit 1
fi
MTIME=$(stat -c %Y "$NOW" 2>/dev/null || stat -f %m "$NOW" 2>/dev/null || echo 0)
if [ "$MTIME" -lt "$START" ]; then
  echo "gate: REFUSED — the newest report is from an earlier run." >&2
  echo "  the checker did not write a report for this composition." >&2
  exit 1
fi

python3 - "$NOW" <<'PY'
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