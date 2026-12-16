#!/usr/bin/env bash
# v9.2 narration (short-v9-style amendment): render ONLY the 17 restored
# lines (wired IndexTTS), reuse the 58 v9 fragments for kept lines, assemble
# one manifest with the new airy pauses (assemble_fragments_v92.py), join.
# up -> warm -> render restored --fragments --trim -> assemble -> join ->
# down. GPU snapshots at each stage; never kill.
set -u
cd /mnt/1TB/IA/voice-forge
export VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v92
GUION_RESTORED="$EV/guion-restored.yaml"
LOG="$EV/voice-stage.log"
: > "$LOG"
snap () { echo "--- $1 $(date -Is) ---" >> "$LOG"; nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1; }
echo "=== up $(date -Is) ===" >> "$LOG"; snap before-up
uv run voice-forge up >> "$LOG" 2>&1; echo "up exit:$?" >> "$LOG"; snap after-up
echo "=== warm $(date -Is) ===" >> "$LOG"
uv run voice-forge warm >> "$LOG" 2>&1; echo "warm exit:$?" >> "$LOG"; snap after-warm
echo "=== render restored-only $(date -Is) ===" >> "$LOG"
time uv run voice-forge render "$GUION_RESTORED" --fragments --trim --out "$EV/fragments-restored" >> "$LOG" 2>&1; echo "render exit:$?" >> "$LOG"; snap after-render
echo "=== assemble manifest (reuse v9 + restored, new pauses) $(date -Is) ===" >> "$LOG"
python3 /mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/v7/assemble_fragments_v92.py >> "$LOG" 2>&1; echo "assemble exit:$?" >> "$LOG"
echo "=== join $(date -Is) ===" >> "$LOG"
uv run voice-forge join "$EV/fragments/manifest.json" --no-master --out "$EV/narration.wav" >> "$LOG" 2>&1; echo "join exit:$?" >> "$LOG"; snap after-join
echo "=== down $(date -Is) ===" >> "$LOG"
uv run voice-forge down >> "$LOG" 2>&1; echo "down exit:$?" >> "$LOG"; snap after-down
echo "=== done $(date -Is) ===" >> "$LOG"
