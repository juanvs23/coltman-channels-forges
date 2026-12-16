#!/usr/bin/env bash
# v8 narration test: render ONLY the 32 new/changed lines (guion-new.yaml).
# Unchanged lines reuse v7 fragments (41) / v9 tone fragments (2) at splice.
set -u
cd /mnt/1TB/IA/voice-forge
export VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v8test
LOG="$EV/voice-stage.log"
: > "$LOG"
snap () { echo "--- $1 $(date -Is) ---" >> "$LOG"; nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1; }
echo "=== up $(date -Is) ===" >> "$LOG"; snap before-up
uv run voice-forge up >> "$LOG" 2>&1; echo "up exit:$?" >> "$LOG"; snap after-up
echo "=== warm $(date -Is) ===" >> "$LOG"
uv run voice-forge warm >> "$LOG" 2>&1; echo "warm exit:$?" >> "$LOG"; snap after-warm
echo "=== render new lines $(date -Is) ===" >> "$LOG"
time uv run voice-forge render "$EV/guion-new.yaml" --fragments --trim --out "$EV/fragments-new" >> "$LOG" 2>&1; echo "render exit:$?" >> "$LOG"; snap after-render
echo "=== down $(date -Is) ===" >> "$LOG"
uv run voice-forge down >> "$LOG" 2>&1; echo "down exit:$?" >> "$LOG"; snap after-down
echo "=== done $(date -Is) ===" >> "$LOG"
