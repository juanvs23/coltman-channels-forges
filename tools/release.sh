#!/usr/bin/env bash
# Wrapper: validate (dry-run) and optionally upload a finished episode.
# Usage:
#   tools/release.sh channels/<canal>/<video>/publish.yaml            # dry-run only
#   tools/release.sh channels/<canal>/<video>/publish.yaml --upload   # real upload (requires prior explicit auth)
set -euo pipefail
MANIFEST="${1:?uso: tools/release.sh <publish.yaml> [--upload]}"
MODE="${2:---dry-run}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMD=(uvx --from google-api-python-client --with google-auth-oauthlib --with pyyaml python "$HERE/publish_episode.py" "$MANIFEST")
if [ "$MODE" = "--upload" ]; then
  echo "== REAL UPLOAD =="
  "${CMD[@]}"
else
  echo "== DRY RUN (no sube) =="
  "${CMD[@]}" --dry-run
fi
