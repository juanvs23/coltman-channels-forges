#!/usr/bin/env bash
# v9 tone pass: re-render ONLY the 8 affected lines (24/27/29/34/55/64/73/79)
# with the wired IndexTTS host, then splice into a COPY of the v7 fragments,
# update the manifest (text/duration per affected line) and re-join.
# The other 72 fragments and the v7 evidence stay read-only.
set -u
cd /mnt/1TB/IA/voice-forge
export VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v9
LOG="$EV/voice-tone-stage.log"
: > "$LOG"
snap () { echo "--- $1 $(date -Is) ---" >> "$LOG"; nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1; }
echo "=== up $(date -Is) ===" >> "$LOG"; snap before-up
uv run voice-forge up >> "$LOG" 2>&1; echo "up exit:$?" >> "$LOG"; snap after-up
echo "=== warm $(date -Is) ===" >> "$LOG"
uv run voice-forge warm >> "$LOG" 2>&1; echo "warm exit:$?" >> "$LOG"; snap after-warm
echo "=== render affected $(date -Is) ===" >> "$LOG"
time uv run voice-forge render "$EV/guion-affected.yaml" --fragments --trim --out "$EV/fragments-affected" >> "$LOG" 2>&1; echo "render exit:$?" >> "$LOG"; snap after-render
echo "=== down $(date -Is) ===" >> "$LOG"
uv run voice-forge down >> "$LOG" 2>&1; echo "down exit:$?" >> "$LOG"; snap after-down
echo "=== done $(date -Is) ===" >> "$LOG"
