#!/usr/bin/env bash
set -euo pipefail

REPO="/mnt/1TB/IA/video-channels/channel-studio"
EP="${REPO}/channels/en-contexto/nvidia-chips-ia-china"
RECODE="${REPO}/tools/recode_h265_nvenc.sh"

mkdir -p "${EP}/renders" \
         "${EP}/shorts/short-1/renders" \
         "${EP}/shorts/short-2/renders" \
         "${EP}/shorts/short-3/renders"

render_one() {
  local COMP="$1"
  local MASTER="$2"
  local DELIVERY="$3"
  echo "=== [RENDER] ${COMP} -> ${MASTER} ==="
  __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia \
    hyperframes render "${COMP}" --gpu --video-bitrate 8M -o "${MASTER}"
  echo "=== [RECODE NVENC cq23] ${MASTER} -> ${DELIVERY} ==="
  bash "${RECODE}" "${MASTER}" "${DELIVERY}" 23
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels \
          -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 "${DELIVERY}"
}

render_one "${EP}/composition-16x9" \
           "${EP}/renders/pilot-master.mp4" \
           "${EP}/renders/pilot-delivery.mp4"

for SID in short-1 short-2 short-3; do
  render_one "${EP}/shorts/${SID}/composition" \
             "${EP}/shorts/${SID}/renders/${SID}-master.mp4" \
             "${EP}/shorts/${SID}/renders/${SID}-delivery.mp4"
done

echo "=== ALL 4 DELIVERY VIDEOS RENDERED AND VERIFIED ==="
