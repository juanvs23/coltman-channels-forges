#!/usr/bin/env bash
# v5 stills pass (chapter-v5-polish addendum 3): regenerate ONLY the era
# offenders found in the v1 still review (01 plaque/modern coats, 05 modern
# suits, 09 crowned noble subject, 10 wall clock, 11 photographic modern
# window) into evidence/v5/images/. Kept stills are copied there by the
# caller; v1 originals in evidence/render/images/ stay untouched.
# Prompts tightened: explicit era anchors (period clothing, stone/timber,
# candle/oil light, no modern artifacts, no readable text/signage) and
# darker chiaroscuro intensity within channel limits (atmosphere and
# aftermath traces only —no gore, no torture depiction).
# flux2-klein test model, steps 8, serial —production-model redo deferred.
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to the era described in the scene; all elements are faithful to that single time period"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/full-chapter-bathory/evidence/v5/images
mkdir -p "$BASE"
LOG=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/full-chapter-bathory/evidence/v5/images-v5.log
: > "$LOG"
echo "=== start $(date -Is) ===" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
"$BIN" start --model flux2-klein-4b-gguf-q4 >> "$LOG" 2>&1; echo "start exit:$?" >> "$LOG"
curl -s localhost:8420/health >> "$LOG" 2>&1; echo >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
gen () {
  local out="$BASE/scene-$1.png"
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
gen 01 "Notary table inside a stone and timber winter village house in Hungary around 1610, a blank sheet of paper with faint illegible ink strokes, dry quill and inkwell, a waiting line of villagers in heavy wool winter coats, fur caps and scarves by an open plank door, cold daylight from a small window, oil lamp on the wall, looming dark timber beams, ominous chiaroscuro, no signs, no plaques, no readable writing anywhere, no framed pictures, no modern clothing" 7601
gen 05 "Notaries in a snow covered village street in Hungary around 1610 setting a rough wooden declaration table outside a stone house, men in long wool coats, fur hats and scarves carrying paper sheets under their arms, villagers watching in tense silence, winter overcast light, crowd tension, darker chiaroscuro, no modern clothing, no suits, no ties, no peaked caps, no readable writing, no signs" 7605
gen 09 "A peasant woman witness in a plain linen coif and simple dark wool dress seated on a rough bench at a declaration table inside a stone room in Hungary around 1610, one hand raised to swear, a blank sheet and quill before her, an empty wooden chair beside her, candle light, plain timber and stone interior, grave tense atmosphere, chiaroscuro, no crown, no noble clothing, no ornate palace, no readable writing" 7609
gen 10 "Village kitchen interior in Hungary around 1610, hands kneading dough on a rough wooden table beside an open hearth fire, clay pots and wooden bowls, a muddy road visible beyond an open plank door, men in simple wool work clothes and cloth caps, stone and timber walls, firelight chiaroscuro, no clocks, no lidded metal pots, no modern objects, no readable writing" 7610
gen 11 "An old printed book page with a black ink woodcut illustration and faded illegible letterpress texture lying on a rough wooden table beside a small leaded window, candle light, yellowed paper, ink illustration style throughout the whole frame, dark study interior in Hungary around 1610, no photograph, no modern window, no readable text, no letters, no garden view" 7611
echo "=== generated $(date -Is) ===" >> "$LOG"
ls -la "$BASE" >> "$LOG" 2>&1
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
echo "=== done $(date -Is) ===" >> "$LOG"
