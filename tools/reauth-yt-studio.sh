#!/usr/bin/env bash
#
# reauth-yt-studio.sh — re-authenticate yt-studio-mcp (YouTube) on Linux.
#
# WHY THIS EXISTS
# yt-studio-mcp's `auth` flow has two bugs on Linux (dist/auth/oauth-flow.js):
#   1. It opens the browser with macOS `open`, which does not exist on Linux
#      -> the browser never opens -> nobody consents -> "OAuth callback timeout".
#   2. Its callback timeout is 60 s — too short for Google sign-in + 2FA +
#      consent, so even a manual URL open often misses the window.
# This script idempotently patches both in the installed package
# (xdg-open + a 300 s window), runs the auth flow, and verifies the result.
# RE-RUN IT AFTER `npm update -g yt-studio-mcp` — the patch is re-applied.
#
# USAGE
#   bash tools/reauth-yt-studio.sh            # re-auth (skips if already Valid)
#   YT_REAUTH_FORCE=1 bash tools/reauth-yt-studio.sh   # force re-auth
#   YT_REAUTH_TIMEOUT=600 bash tools/reauth-yt-studio.sh  # wider window (sec)
#
# REQUIRES
#   - yt-studio-mcp installed (npm install -g yt-studio-mcp)
#   - a Google OAuth *desktop* client with the YouTube Data API v3 enabled.
#     GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET are picked up from the live
#     opencode yt-studio MCP process when not exported in your shell. Their
#     values are never printed.
#   - You complete the Google consent in the browser that opens (your account).

set -euo pipefail

TIMEOUT_S="${YT_REAUTH_TIMEOUT:-300}"

# --- locate the installed package -----------------------------------------
BIN="$(command -v yt-studio-mcp 2>/dev/null || true)"
if [ -z "$BIN" ]; then
  echo "ERROR: yt-studio-mcp not in PATH (npm install -g yt-studio-mcp?)" >&2
  exit 1
fi
PKG="$(dirname "$(dirname "$(readlink -f "$BIN")")")"
FLOW="$PKG/dist/auth/oauth-flow.js"
if [ ! -f "$FLOW" ]; then
  echo "ERROR: oauth-flow.js not found under $PKG" >&2
  exit 1
fi
echo "package: $PKG"

# --- skip if already authenticated (unless forced) -------------------------
if [ "${YT_REAUTH_FORCE:-0}" != "1" ]; then
  if timeout 25 yt-studio-mcp auth --status 2>/dev/null | grep -q "Status: Valid"; then
    echo "Already Valid — nothing to do. (YT_REAUTH_FORCE=1 to re-auth anyway)"
    exit 0
  fi
fi

# --- idempotent Linux patch: open -> xdg-open, 60 s -> TIMEOUT_S ------------
if grep -q 'exec(`open "' "$FLOW"; then
  sed -i 's/exec(`open "/exec(`xdg-open "/' "$FLOW"
  sed -i "s/DEFAULT_TIMEOUT_MS = 60_000/DEFAULT_TIMEOUT_MS = $((TIMEOUT_S * 1000))/" "$FLOW"
  if node --check "$FLOW" 2>/dev/null; then
    echo "patched: browser -> xdg-open, callback timeout -> ${TIMEOUT_S}s (syntax OK)"
  else
    echo "ERROR: patch broke oauth-flow.js syntax — restoring your edit is on you" >&2
    exit 1
  fi
elif grep -q 'xdg-open' "$FLOW"; then
  echo "package already patched (xdg-open present)"
else
  echo "WARNING: oauth-flow.js matches neither pattern — inspect manually: $FLOW" >&2
fi

# --- credentials: env, else the live MCP process (values never printed) -----
if [ -z "${GOOGLE_CLIENT_ID:-}" ] || [ -z "${GOOGLE_CLIENT_SECRET:-}" ]; then
  PID="$(pgrep -f 'yt-studio-mcp' | head -1 || true)"
  if [ -n "$PID" ] && [ -r "/proc/$PID/environ" ]; then
    GOOGLE_CLIENT_ID="$(tr '\0' '\n' < "/proc/$PID/environ" | sed -n 's/^GOOGLE_CLIENT_ID=//p')"
    GOOGLE_CLIENT_SECRET="$(tr '\0' '\n' < "/proc/$PID/environ" | sed -n 's/^GOOGLE_CLIENT_SECRET=//p')"
    export GOOGLE_CLIENT_ID GOOGLE_CLIENT_SECRET
    echo "credentials taken from live MCP process (pid $PID) — values not printed"
  fi
fi
if [ -z "${GOOGLE_CLIENT_ID:-}" ] || [ -z "${GOOGLE_CLIENT_SECRET:-}" ]; then
  echo "ERROR: GOOGLE_CLIENT_ID/SECRET unavailable — export them in your shell," >&2
  echo "       or keep opencode's yt-studio MCP running so they can be picked up." >&2
  exit 1
fi

# --- run the auth flow (browser opens; approve within TIMEOUT_S) ------------
echo
echo "Starting YouTube auth — a browser window should open."
echo "Sign in with the channel's Google account and APPROVE the permissions."
echo "Window: ${TIMEOUT_S}s. If no browser opens, copy the URL it prints."
echo
yt-studio-mcp auth

# --- verify -----------------------------------------------------------------
echo
echo "=== post-auth status ==="
yt-studio-mcp auth --status