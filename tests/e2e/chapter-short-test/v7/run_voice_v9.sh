#!/usr/bin/env bash
# v9 narration (wired IndexTTS host): up -> warm -> render --fragments --trim
# -> join --no-master -> down. GPU snapshots at each stage; never kill.
set -u
cd /mnt/1TB/IA/voice-forge
export VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v9
GUION=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v9/guion.yaml
LOG="$EV/voice-stage.log"
: > "$LOG"
snap () { echo "--- $1 $(date -Is) ---" >> "$LOG"; nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1; }
echo "=== up $(date -Is) ===" >> "$LOG"; snap before-up
uv run voice-forge up >> "$LOG" 2>&1; echo "up exit:$?" >> "$LOG"; snap after-up
echo "=== warm $(date -Is) ===" >> "$LOG"
uv run voice-forge warm >> "$LOG" 2>&1; echo "warm exit:$?" >> "$LOG"; snap after-warm
echo "=== render $(date -Is) ===" >> "$LOG"
time uv run voice-forge render "$GUION" --fragments --trim --out "$EV/fragments" >> "$LOG" 2>&1; echo "render exit:$?" >> "$LOG"; snap after-render
echo "=== join $(date -Is) ===" >> "$LOG"
uv run voice-forge join "$EV/fragments/manifest.json" --no-master --out "$EV/narration.wav" >> "$LOG" 2>&1; echo "join exit:$?" >> "$LOG"; snap after-join
echo "=== down $(date -Is) ===" >> "$LOG"
uv run voice-forge down >> "$LOG" 2>&1; echo "down exit:$?" >> "$LOG"; snap after-down
echo "=== done $(date -Is) ===" >> "$LOG"
