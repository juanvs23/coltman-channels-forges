#!/usr/bin/env bash
set -euo pipefail

EP_DIR="/mnt/1TB/IA/video-channels/channel-studio/channels/en-contexto/nvidia-chips-ia-china"
VF_DIR="/mnt/1TB/IA/voice-forge"
AUDIO_DIR="${EP_DIR}/audio"

cleanup() {
  echo "[voice-forge] shutting down..."
  (cd "${VF_DIR}" && uv run voice-forge down) || true
}
trap cleanup EXIT

cd "${VF_DIR}"
# Winner Q (greedy) GPT decoding + mandatory 25ms cosine tail fade-out (2026-12-26 ear verdict)
export VF_INDEXTTS_TEMPERATURE=0.1
export VF_INDEXTTS_TOP_P=0.2
export VF_INDEXTTS_TOP_K=1
echo "[voice-forge] starting host (Q greedy: temp=0.1 top_p=0.2 top_k=1)..."
uv run voice-forge up
uv run voice-forge warm

for NAME in long short-1 short-2 short-3; do
  if [[ "${NAME}" == "long" ]]; then
    SCRIPT="${AUDIO_DIR}/guion.yaml"
  else
    SCRIPT="${AUDIO_DIR}/guion_${NAME}.yaml"
  fi
  FRAGS="${AUDIO_DIR}/fragments_${NAME}"
  OUT_WAV="${AUDIO_DIR}/${NAME}-voices.wav"
  echo "[render] ${NAME} -> ${FRAGS}"
  mkdir -p "${FRAGS}"
  uv run voice-forge render "${SCRIPT}" --fragments --trim --out "${FRAGS}"
  echo "[join] ${NAME} -> ${OUT_WAV}"
  uv run voice-forge join "${FRAGS}/manifest.json" --rate 48000 --lufs -18 --out "${OUT_WAV}"
done

echo "[prosody] checking long fragments..."
uv run voice-forge prosody-check "${AUDIO_DIR}/fragments_long/manifest.json" --script "${AUDIO_DIR}/guion.yaml" --json > "${AUDIO_DIR}/prosody-long.json" || true
echo "[done] all 4 voice tracks rendered and joined."
