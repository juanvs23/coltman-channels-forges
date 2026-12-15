#!/usr/bin/env bash
# Prologue-only v6 stills (myth-first-v6, narrowed scope): vampiresa/legend
# imagery ONLY — silhouette in castle window / candlelit hall, moonlit
# Čachtice, red drape accent, arriving girls seen from behind (no minors in
# danger, no violence), hearth storytelling, old manuscript, library of old
# books. HARD LIMITS: no gore closeups, no bathing depiction, no torture,
# aftermath/atmosphere only (channel law + YouTube borderline-safe). Era
# discipline as v5: Hungary around 1610, period dress/architecture/light,
# no modern objects, no readable text/signage. Scene 08 (silent castle at
# dusk) reuses the era-clean v5 short still — copied by caller, not regenerated.
# flux2-klein test model, steps 8, serial; server down after.
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to the era described in the scene; all elements are faithful to that single time period"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/prologo/images
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v6
mkdir -p "$BASE"
LOG="$EV/images-v6.log"
: > "$LOG"
echo "=== start $(date -Is) ===" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
"$BIN" start --model flux2-klein-4b-gguf-q4 >> "$LOG" 2>&1; echo "start exit:$?" >> "$LOG"
curl -s localhost:8420/health >> "$LOG" 2>&1; echo >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
gen () {
  local out="$BASE/scene-$1.png"
  echo "=== scene-$1 $(date -Is) ===" >> "$LOG"
  t0=$(date +%s)
  "$BIN" generate --prompt "$2, gothic ink wash illustration, $ANCHOR" --seed "$3" --width 1536 --height 864 --steps 8 --out "$out" --json >> "$LOG" 2>&1
  rc=$?; t1=$(date +%s)
  echo "scene-$1 exit:$rc wall:$((t1-t0))s" >> "$LOG"
  if [ $rc -ne 0 ]; then echo "RETRY scene-$1" >> "$LOG"; "$BIN" generate --prompt "$2, gothic ink wash illustration, $ANCHOR" --seed "$3" --width 1536 --height 864 --steps 8 --out "$out" --json >> "$LOG" 2>&1; echo "retry exit:$?" >> "$LOG"; fi
}
gen 01 "Silhouette of a noblewoman in a high stone castle window in Hungary around 1610 seen from outside at night, backlit by candlelight inside, dark red drape beside the window, full moon and clouds behind the castle silhouette, ominous gothic atmosphere, face not visible, no gore, no blood, no violence, no readable writing, no modern objects" 8611
gen 02 "Castle of Cachtice on a steep hill at night in Hungary around 1610 under a full moon, a small village with cooking smoke below, dark pine forest slopes, one tower window lit by a candle, mist over the valley, ominous gothic atmosphere, no people in danger, no violence, no readable writing, no modern objects" 8612
gen 03 "Candlelit great hall inside a stone castle in Hungary around 1610, a noblewoman silhouette standing far away beside a dark red drape, two servant women in plain linen coifs and dark wool dresses carrying candles in the foreground seen from behind, long wooden table, stone walls and timber beams, chiaroscuro, no gore, no violence, no readable writing, no modern objects" 8613
gen 04 "Young village women seen only from behind walking across a stone castle courtyard at dawn in Hungary around 1610 carrying cloth bundles on their shoulders, a great arched wooden door ahead, stone walls and a hay cart, morning mist, respectful distant view, no faces visible, no danger, no violence, no readable writing, no modern objects" 8614
gen 05 "Village kitchen interior in Hungary around 1610 around an open hearth fire, an older woman kneading dough on a rough wooden table while two neighbours listen with lowered heads, clay pots and wooden bowls, stone and timber walls, firelight chiaroscuro, storytelling atmosphere, no fearful violence, no readable writing, no modern objects" 8615
gen 06 "Old manuscript book open on a rough wooden table beside a burning candle in Hungary, yellowed pages with faded illegible ink strokes only, quill and inkwell, a small leaded window with moonlight behind, dark study atmosphere, ink illustration style, absolutely no readable letters or text anywhere, no gore, no violence" 8616
gen 07 "Old library shelf with leather-bound books and scrolls in Hungary, a wooden desk with an open empty book, quill and inkwell beside a candle, warm candlelight on dark wood shelves, centuries of old paper atmosphere, book pages blank or covered with illegible ink texture, no readable text, no modern objects, no people" 8617
echo "=== generated $(date -Is) ===" >> "$LOG"
ls -la "$BASE" >> "$LOG" 2>&1
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
echo "=== done $(date -Is) ===" >> "$LOG"
