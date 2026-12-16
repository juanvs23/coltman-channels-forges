#!/usr/bin/env bash
# v9 stills (short-v9-style T3): ALL 11 scene stills regenerated as dark-age
# ANIMATED illustration on the production model moss-dmd-int8.
#
# Diagnosis (why v8 came out photoreal): the v7/v8 generation scripts never
# passed a style name (the image service request vocabulary is prompt-only —
# no style field exists, workers/images.md) and their prompt suffix was the
# old ink-wash register ("dark gothic ink wash illustration" / "gothic
# engraving style illustration"), written before the operator's style switch
# to dark-fantasy-animated. Moss rendered those weak qualifiers as near-photo.
# A one-still test (seed 8911, kept in evidence/prologo-v9/images-raw-test/)
# proved the fix: with the explicit dark-fantasy-animated register (2D animated
# series, painterly cel-shading, bold angular ink outlines, hand-painted
# animation still) moss honors the animated look, so production stays.
#
# Subjects/compositions = the v8 approved set (01 vampiresa portrait, 02 moonlit
# castle courtyard, 03 corridor of empty beds, 04 hearth kitchen, 05 empty-basin
# prop tableau take-1 composition, 06 notary table + seal, 07 raid gate,
# 08 Bytca tribunal empty chair, 09 library shelves, 10 witness/empty chair,
# 11 silent castle). Era 1610 + hard limits unchanged in every prompt: no gore,
# no bathing act (empty basin prop only, nobody in/touching it), no minors in
# danger (backs/silhouettes only), no readable text, no modern objects.
# Grade (assemble_images_v9.py) = v8 grade. 1280x720, steps 8, seeds 8911-8921.
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANIM="dark fantasy 2D animated series illustration, painterly cel-shading with bold angular ink outlines and visible brush strokes, desaturated cold palette of slate blue and teal with warm orange rim lighting, overwhelming hard black shadows, extreme chiaroscuro, hand-painted animation still"
ANCHOR="every garment, building, tool and prop belongs exactly to Hungary around 1610, candle and oil light only, absolutely no readable writing, no text, no modern objects"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/v7/images-raw-v9
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v9
mkdir -p "$BASE"
LOG="$EV/images-v9.log"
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
  "$BIN" generate --prompt "$2, $ANIM, $ANCHOR" --seed "$3" --width 1280 --height 720 --steps 8 --out "$out" --json >> "$LOG" 2>&1
  rc=$?; t1=$(date +%s)
  echo "scene-$1 exit:$rc wall:$((t1-t0))s" >> "$LOG"
  if [ $rc -ne 0 ]; then echo "RETRY scene-$1" >> "$LOG"; "$BIN" generate --prompt "$2, $ANIM, $ANCHOR" --seed "$3" --width 1280 --height 720 --steps 8 --out "$out" --json >> "$LOG" 2>&1; echo "retry exit:$?" >> "$LOG"; fi
}
gen 01 "Silhouette in profile of an adult noblewoman countess standing beside a high stone castle window at night in Hungary around 1610, inside a candlelit great hall, face half in shadow, dark red drape and black dress, one candle flame, full moon and dark clouds outside the window, seductive and deadly presence, ominous atmosphere, no gore, no blood, no violence, no bathing" 8911
gen 02 "Great stone castle courtyard at night in Hungary around 1610 under a full moon, tall towers and high walls looming over a cobbled courtyard, low mist, one tower window lit by a candle, dark pine forest beyond the walls, ominous empty courtyard, no people, no violence" 8912
gen 03 "Long candlelit corridor inside a stone castle in Hungary around 1610 with a row of empty servants beds along the wall and small cloth bundles left on the beds, a distant arched doorway in darkness, two adult servant women seen only from behind far away carrying candles, stone walls and timber beams, no faces visible, no gore, no violence, no bathing" 8913
gen 04 "Village kitchen interior in Hungary around 1610 around an open hearth fire, an older woman kneading dough on a rough wooden table while two neighbours listen in fearful silence with lowered heads, clay pots and wooden bowls, stone and timber walls, firelight chiaroscuro, tense storytelling atmosphere, no violence" 8914
gen 05 "A large empty oval stone basin trough standing in the centre of a candlelit stone chamber in Hungary around 1610, its still dark red liquid surface reflecting candlelight, completely empty with nobody in it and nobody touching it, a burning candle and dark red drape beside it, moonlight through a leaded stone window, the distant silhouette of an adult noblewoman in profile standing far away by the drape in shadow, ominous legend atmosphere, no gore, no bathing person, no violence" 8915
gen 06 "Notary table close view in Hungary around 1610 with stacked parchment sheets, quill and inkwell, a large red wax seal and sealing stamp beside a burning candle, yellowed pages covered only with illegible faded ink texture, stone room in low candlelight, no gore, no violence" 8916
gen 07 "Stone castle gate at night in winter in Hungary around 1610, armed men with torches entering through the gate into a courtyard seen from behind in silhouette, heavy stone walls and towers, no violence in frame, no faces in danger, cold night air" 8917
gen 08 "Cold tribunal hall in January 1611 in Hungary, a long wooden table with a sealed act bearing a red wax seal, one empty high-backed chair at the head of the table, tall narrow window with pale winter light, stone walls, empty room with nobody seated, no readable text on the act, no violence" 8918
gen 09 "Old library shelves of leather-bound books in Hungary around 1610, a study table with a quill and inkwell and stacked books beside a burning candle, an old engraving on the stone wall with no readable letters, moonlight through a small leaded window, no violence" 8919
gen 10 "A seated woman witness on a bench at a declaration table in Hungary in 1611, one hand raised as if speaking, an empty chair beside her, low candlelight in a stone room, parchment sheets with only illegible ink texture on the table, seen respectfully from the side, no violence" 8920
gen 11 "Silent stone castle at dusk in Hungary around 1610 above a sleeping village, one high window unlit, closed wooden gate, low mist between dark hills, empty road, no people, no lit windows, no violence" 8921
echo "=== generated $(date -Is) ===" >> "$LOG"
ls -la "$BASE" >> "$LOG" 2>&1
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader >> "$LOG" 2>&1
echo "=== done $(date -Is) ===" >> "$LOG"
