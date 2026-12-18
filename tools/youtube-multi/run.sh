#!/usr/bin/env bash
# Wrapper: runs multi-channel-youtube-mcp (mcyt) with config/data rooted in
# channel-studio (tools/youtube-multi/). No secrets are printed.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MCYT_CONFIG_DIR="${MCYT_CONFIG_DIR:-$HERE/config}"
export MCYT_DATA_DIR="${MCYT_DATA_DIR:-$HERE/data}"
exec uvx --from git+https://github.com/mohamedabubasith/multi-channel-youtube-mcp mcyt "$@"
