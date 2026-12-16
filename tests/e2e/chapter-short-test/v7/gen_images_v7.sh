#!/usr/bin/env bash
# v7 intense stills (myth-sell-first-v7, T4): NEW prologue/documents stills on
# the PRODUCTION model moss-dmd-int8 (workers/images.md roster; distinct from
# the flux2-klein test model used in v6), 1280x720 (the entry ceiling), steps 8.
# Subjects: vampiresa silhouette/portrait candlelit (seductive deadly), moonlit
# castle courtyard, corridor of empty beds, hearth kitchen, manuscript with red
# wax seal (bath legend), notary table with red wax seal (documents beat).
# HARD LIMITS in every prompt: no gore, no bathing scene, no torture, no minors
# in danger (backs/silhouettes only), era-1610 Hungary strict, no readable text.
# Scenes 07-11 reuse era-clean stills (assembled+graded by assemble_images_v7.py).
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to Hungary around 1610; candle and oil light only; no modern objects"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/v7/images-raw
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v7
mkdir -p "$BASE"
LOG="$EV/images-v7.log"
: > "$LOG"
echo "=== start $(date -Is) ===" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
"$BIN" start --model moss-dmd-int8 >> "$LOG" 2>&1; echo "start exit:$?" >> "$LOG"
curl -s localhost:8420/health >> "$LOG" 2>&1; echo >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
gen () {
  local out="$BASE/scene-$1.png"
  echo "=== scene-$1 $(date -Is) ===" >> "$LOG"
  t0=$(date +%s)
  "$BIN" generate --prompt "$2, dark gothic ink wash illustration, deep chiaroscuro, $ANCHOR" --seed "$3" --width 1280 --height 720 --steps 8 --out "$out" --json >> "$LOG" 2>&1
  rc=$?; t1=$(date +%s)
  echo "scene-$1 exit:$rc wall:$((t1-t0))s" >> "$LOG"
  if [ $rc -ne 0 ]; then echo "RETRY scene-$1" >> "$LOG"; "$BIN" generate --prompt "$2, dark gothic ink wash illustration, deep chiaroscuro, $ANCHOR" --seed "$3" --width 1280 --height 720 --steps 8 --out "$out" --json >> "$LOG" 2>&1; echo "retry exit:$?" >> "$LOG"; fi
}
gen 01 "Silhouette in profile of an adult noblewoman countess standing beside a high stone castle window at night in Hungary around 1610, seen from inside a candlelit great hall, her face half in shadow, dark red drape and black dress, one candle flame, full moon and dark clouds outside the window, seductive and deadly presence, ominous gothic atmosphere, no gore, no blood, no violence, no bathing, absolutely no readable writing, no modern objects" 8711
gen 02 "Great stone castle courtyard at night in Hungary around 1610 under a full moon, tall towers and high walls looming over a cobbled courtyard, low mist, one tower window lit by a candle, dark pine forest beyond the walls, ominous gothic atmosphere, empty courtyard, no people in danger, no violence, no readable writing, no modern objects" 8712
gen 03 "Long candlelit corridor inside a stone castle in Hungary around 1610 with a row of empty servants beds along the wall and small cloth bundles left on the beds, a distant arched doorway in darkness, two adult servant women seen only from behind far away carrying candles, stone walls and timber beams, deep chiaroscuro, no faces visible, no gore, no violence, no bathing, no readable writing, no modern objects" 8713
gen 04 "Village kitchen interior in Hungary around 1610 around an open hearth fire, an older woman kneading dough on a rough wooden table while two neighbours listen in fearful silence with lowered heads, clay pots and wooden bowls, stone and timber walls, firelight chiaroscuro, tense storytelling atmosphere, no violence, no readable writing, no modern objects" 8714
gen 05 "Old manuscript book open on a rough wooden table beside a burning candle in Hungary around 1610, a large red wax seal stamped on the thick parchment beside the book, yellowed pages with faded illegible ink strokes only, dark red drape behind, a small leaded window with moonlight, ink illustration, absolutely no readable letters or text anywhere, no gore, no blood, no bathing depiction, no violence" 8715
gen 06 "Notary table close view in Hungary around 1610 with stacked parchment sheets, quill and inkwell, a large red wax seal and sealing stamp beside a burning candle, a hand placing the seal, yellowed pages covered only with illegible faded ink texture, stone room in low candlelight, absolutely no readable letters or text anywhere, no gore, no violence, no modern objects" 8716
echo "=== generated $(date -Is) ===" >> "$LOG"
ls -la "$BASE" >> "$LOG" 2>&1
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
echo "=== done $(date -Is) ===" >> "$LOG"
