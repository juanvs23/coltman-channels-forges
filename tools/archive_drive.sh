#!/usr/bin/env bash
# Archive a closed episode folder to Google Drive (via rclone).
# Always runs `rclone copy` followed by `rclone check`. Never deletes local files
# unless `--prune-local` is explicitly passed AND the check succeeds.
#
# Usage:
#   tools/archive_drive.sh <episode_dir> [remote:prefix] [--prune-local]
#
# Example:
#   tools/archive_drive.sh channels/tecnologia-sin-humo/wireguard-vpn gdrive:channel-studio

set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <episode_dir> [remote:prefix] [--prune-local]" >&2
  exit 2
fi

EP_DIR="$1"
shift

REMOTE_PREFIX="gdrive:channel-studio"
PRUNE_LOCAL=0

for arg in "$@"; do
  if [[ "$arg" == "--prune-local" ]]; then
    PRUNE_LOCAL=1
  else
    REMOTE_PREFIX="$arg"
  fi
done

if [[ ! -d "$EP_DIR" ]]; then
  echo "Error: episode directory not found: $EP_DIR" >&2
  exit 1
fi

if ! command -v rclone >/dev/null 2>&1; then
  echo "Error: rclone is not installed. Install it and run 'rclone config' once to authorize Google Drive." >&2
  exit 1
fi

EP_DIR_ABS="$(cd "$EP_DIR" && pwd)"
EP_NAME="$(basename "$EP_DIR_ABS")"
CH_NAME="$(basename "$(dirname "$EP_DIR_ABS")")"
DEST="${REMOTE_PREFIX%/}/${CH_NAME}/${EP_NAME}"

echo "Archiving: $EP_DIR_ABS -> $DEST"
rclone copy "$EP_DIR_ABS" "$DEST" \
  --exclude "composition*/assets/**" \
  --exclude "*-master.mp4" \
  --progress

echo "Verifying integrity with rclone check..."
rclone check "$EP_DIR_ABS" "$DEST" \
  --exclude "composition*/assets/**" \
  --exclude "*-master.mp4" \
  --one-way

if [[ "$PRUNE_LOCAL" -eq 1 ]]; then
  echo "Check passed. Pruning heavy local media (renders/ and audio/)..."
  rm -rf "$EP_DIR_ABS/renders"/*.mp4 "$EP_DIR_ABS/audio"/*.wav "$EP_DIR_ABS/audio-v2"/*.wav
  echo "Local heavy media pruned; script/, sources/, qa-v*/, and publication.json kept."
else
  echo "Archive verified. Local files kept intact (pass --prune-local to remove heavy local media)."
fi
