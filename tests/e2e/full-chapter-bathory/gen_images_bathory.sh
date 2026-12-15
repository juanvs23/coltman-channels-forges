#!/usr/bin/env bash
# R4: one still per shot-group scene (12) via coltman-images socket.
# Prompts: shot rendered concrete in English + channel style NAME
# gothic-ink-wash + era-fidelity anchor (workers/images.md: the anchor
# travels, catalog prompt text never does). flux2-klein, steps 8, serial.
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to the era described in the scene; all elements are faithful to that single time period"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/full-chapter-bathory/evidence/render/images
mkdir -p "$BASE"
LOG=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/full-chapter-bathory/evidence/render/images.log
: > "$LOG"
echo "=== start $(date -Is) ===" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
"$BIN" start --model flux2-klein-4b-gguf-q4 >> "$LOG" 2>&1; echo "start exit:$?" >> "$LOG"
curl -s localhost:8420/health >> "$LOG" 2>&1; echo >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
gen () {
  local out="$BASE/scene-$1.png"
  if [ -f "$out" ]; then echo "skip existing $out"; return 0; fi
  echo "=== scene-$1 $(date -Is) ===" >> "$LOG"
  ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits >> "$LOG.vram" 2>/dev/null; sleep 5; done ) &
  local sampler=$!
  t0=$(date +%s)
  "$BIN" generate --prompt "$2, gothic ink wash illustration, $ANCHOR" --seed "$3" --width 1536 --height 864 --steps 8 --out "$out" --json >> "$LOG" 2>&1
  rc=$?; t1=$(date +%s)
  kill $sampler 2>/dev/null; wait $sampler 2>/dev/null
  echo "scene-$1 exit:$rc wall:$((t1-t0))s" >> "$LOG"
  if [ $rc -ne 0 ]; then echo "RETRY scene-$1" >> "$LOG"; "$BIN" generate --prompt "$2, gothic ink wash illustration, $ANCHOR" --seed "$3" --width 1536 --height 864 --steps 8 --out "$out" --json >> "$LOG" 2>&1; echo "retry exit:$?" >> "$LOG"; fi
}
gen 01 "Notary table in a winter village house, a sheet of paper, a dry quill and a waiting line of people by the door, cold daylight" 7301
gen 02 "Border castle on a hill at dawn, village below, muddy roads and kitchen smoke, 17th century Hungary" 7302
gen 03 "Cachtice castle on a hill at dusk with the village and estate fields below, grand but isolated" 7303
gen 04 "Peasant girl with a small bundle arriving at a castle yard at dawn, seen from far away, hopeful and small" 7304
gen 05 "Notaries walking winter villages carrying sheets under their arms, a declaration table set up in a great house" 7305
gen 06 "Castle on a winter night with armed men entering the courtyard, tense and hushed, no violence in frame" 7306
gen 07 "Cold tribunal hall in January with two doors, a high window and a table with a sealed act" 7307
gen 08 "January tribunal in session, a sealed act on the table, low light from a high window, grave stillness" 7308
gen 09 "Witness seated on a bench at a declaration table, hand raised, an empty chair beside her" 7309
gen 10 "Village kitchen with hands kneading dough by the fire, low conversation, a road visible beyond the door" 7310
gen 11 "Old printed page of a moralising history beside a high window, black ink on yellowed paper" 7311
gen 12 "Silent castle at dusk above a village, one high window unlit, closed door, quiet ruin" 7312
echo "=== generated $(date -Is) ===" >> "$LOG"
ls -la "$BASE" >> "$LOG" 2>&1
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
echo "=== done $(date -Is) ===" >> "$LOG"
