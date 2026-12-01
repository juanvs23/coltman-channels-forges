#!/usr/bin/env bash
# The gate's four cases, as a test. The bug it guards against: the gate read the
# newest report without asking whether this run had produced it, so a checker
# that crashed —or never ran— left an older passing report in place and the
# gate passed a composition it had never checked. Worse than no gate.
#
# Usage: tests/test_gate.sh   (no arguments, no network, no model)
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
GATE="$ROOT/tools/gate.sh"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

PROJ="$TMP/proj"
ART="$PROJ/.hyperframes/artifacts/checks"
EMPTY="$TMP/empty-home"
mkdir -p "$ART" "$EMPTY"

pass=0; fail=0
check() { # name expected actual
  if [ "$2" = "$3" ]; then pass=$((pass+1)); echo "  ok   $1 (exit $3)"
  else fail=$((fail+1)); echo "  FAIL $1: expected $2, got $3"; fi
}

# Checkers. The gate runs whatever HYPERFRAMES_CLI names with node, as it runs
# HyperFrames' own; so a bash script there is a checker that does not run.
cat > "$TMP/ok.mjs" <<EOF
import {writeFileSync} from 'fs';
writeFileSync('$ART/report.json', JSON.stringify({ok:true,lint:{findings:[]},runtime:{findings:[]},layout:{findings:[]},motion:{findings:[]},contrast:{findings:[]},craft:{findings:[]},audio:{findings:[]}}));
EOF
cat > "$TMP/bad.mjs" <<EOF
import {writeFileSync} from 'fs';
writeFileSync('$ART/report.json', JSON.stringify({ok:false,lint:{findings:[{code:'dead_stretch',severity:'error',message:'x'}]},runtime:{findings:[]},layout:{findings:[]},motion:{findings:[]},contrast:{findings:[]},craft:{findings:[]},audio:{findings:[]}}));
EOF
echo '#!/bin/bash
exit 0' > "$TMP/noop.sh"
chmod +x "$TMP/noop.sh"

# A stale passing report is on disk before every run: the exact conditions of
# the reported bug.
stale() {
  python3 -c "import json;json.dump({'ok':True,'lint':{'findings':[]},'runtime':{'findings':[]},'layout':{'findings':[]},'motion':{'findings':[]},'contrast':{'findings':[]},'craft':{'findings':[]},'audio':{'findings':[]}},open('$ART/report.json','w'))"
  touch -d '2 hours ago' "$ART/report.json"
}

echo "1 · no checker anywhere: the gate refuses"
stale
HOME="$EMPTY" PATH=/usr/bin:/bin bash "$GATE" "$PROJ" >/dev/null 2>&1
check "no checker" 1 $?

echo "2 · the reported bug: a stale PASS on disk, the checker does not run"
stale
HOME="$EMPTY" PATH=/usr/bin:/bin HYPERFRAMES_CLI="$TMP/noop.sh" bash "$GATE" "$PROJ" >/dev/null 2>&1
check "no report, stale PASS waits" 1 $?

echo "3 · checker runs and reports NOT ok: the law refuses"
stale
HYPERFRAMES_CLI="$TMP/bad.mjs" bash "$GATE" "$PROJ" >/dev/null 2>&1
check "checker reports not-ok" 1 $?

echo "4 · checker runs and reports ok: the gate passes"
stale
HYPERFRAMES_CLI="$TMP/ok.mjs" bash "$GATE" "$PROJ" >/dev/null 2>&1
check "checker reports ok" 0 $?

echo "5 · checker overwrites the same report file and it is new: passes"
stale
HYPERFRAMES_CLI="$TMP/ok.mjs" bash "$GATE" "$PROJ" >/dev/null 2>&1
HYPERFRAMES_CLI="$TMP/ok.mjs" bash "$GATE" "$PROJ" >/dev/null 2>&1
check "second run, report overwritten" 0 $?

echo
echo "gate: $pass ok, $fail failed"
[ "$fail" -eq 0 ]