#!/usr/bin/env bash
# Wrapper: runs gflow (gflow-cli, Google Flow MCP/CLI) as a channel-studio socket.
# No secrets printed. Auth is browser-based (gflow auth login) and stays in the
# user's local gflow/chrome profile; this wrapper does NOT store credentials.
set -euo pipefail
exec uvx --from gflow-cli gflow "$@"
