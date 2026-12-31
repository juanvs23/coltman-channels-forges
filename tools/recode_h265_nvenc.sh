#!/usr/bin/env bash
# Recode a rendered master (H.264, 8M bitrate cap) into an H.265/HEVC delivery
# file using the GPU NVENC encoder (NVIDIA). This is the standard delivery step
# for every video (AGENTS.md §9 "Peso de exportación con tope"):
#
#   render master (--video-bitrate 8M, H.264)  ->  this script  ->  upload H.265
#
# Why NVENC: ~30x faster than CPU libx265 (measured 2026-12-24 on RTX 4060:
# 10s vs 321s per 60s), keeps the film grain faithfully, and still cuts ~30%
# weight vs the 8M master. YouTube accepts H.265 without issue.
#
# Serialized policy: run ONE file at a time (consumer GPUs cap concurrent NVENC
# sessions; the pipeline is render -> recode -> upload per video, in order).
#
# Usage:
#   tools/recode_h265_nvenc.sh <input.mp4> <output.mp4> [cq]
#
#   cq  quality target (default 23). Lower = more faithful grain / bigger file,
#       higher = smaller / softer grain. Measured on grainy 1080p30 (RTX 4060):
#       cq 22 ~ -18% vs the 8M master, cq 23 ~ -31%, cq 24+ shrinks more but
#       softens grain. Review the first re-coded video; drop to 22 if the grain
#       looks soft, push to 24 if you want it smaller. Audio is copied (masters
#       are AAC); no audio re-encode.
set -euo pipefail

IN="${1:?usage: recode_h265_nvenc.sh <input.mp4> <output.mp4> [cq]}"
OUT="${2:?usage: recode_h265_nvenc.sh <input.mp4> <output.mp4> [cq]}"
CQ="${3:-23}"

command -v ffmpeg >/dev/null 2>&1 || { echo "ffmpeg not found" >&2; exit 1; }
# Capture into a variable: piping `ffmpeg -encoders | grep -q` would make grep
# exit early on the first match, SIGPIPE-killing ffmpeg (exit 141); under
# `pipefail` that non-zero would masquerade as "encoder missing".
ENCODERS="$(ffmpeg -hide_banner -loglevel error -encoders 2>/dev/null || true)"
if [[ "$ENCODERS" != *hevc_nvenc* ]]; then
  echo "hevc_nvenc not available (no NVIDIA GPU / NVENC build?)" >&2
  exit 1
fi

echo "recoding (NVENC hevc, cq=${CQ}): ${IN} -> ${OUT}"
ffmpeg -y -i "$IN" \
  -c:v hevc_nvenc -preset p6 -tune hq -rc vbr -cq "$CQ" -b:v 0 \
  -tag:v hvc1 \
  -c:a copy \
  -movflags +faststart \
  "$OUT"

echo "done: ${OUT}"
ls -lh "$OUT" | awk '{print "  size:", $5}'
