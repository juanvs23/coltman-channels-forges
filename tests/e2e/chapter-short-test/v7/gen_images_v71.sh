#!/usr/bin/env bash
# v7.1 scene-05 correction (operator overruled the no-bathing-depiction limit
# for the LEGEND tableau): the empty stone basin with a dark red liquid
# surface MUST appear as a prop in the prologue still — empty, no person in
# it, no bathing act, no gore closeup; vampiresa silhouette + candlelight +
# red drape welcome. moss-dmd-int8 (production), 1280x720, steps 8.
# Takes (all compliant, kept in images-raw/v71-takes/):
#   take1 seed 8741 — SELECTED (basin centred, red liquid reflection clearest)
#   take2 seed 8742 — compliant alternate
#   take3 seed 8743 — compliant alternate
# Supersedes v7 take 3 (seed 8735, plain sealed book, no basin), which was
# kept only because takes 1-2 of v7 were rejected under the old limit for
# inventing an engraved bath basin. Grade applied by assemble_images_v7.py
# (contrast 1.22 / brightness -0.08 / saturation 1.00, vignette PI/3.9).
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/v7/images-raw/v71-takes
EV=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/chapter-short-test/evidence/prologo-v7
mkdir -p "$BASE"
LOG="$EV/images-v71.log"
"$BIN" start --model moss-dmd-int8 >> "$LOG" 2>&1; echo "start exit:$?" >> "$LOG"
genv71 () {
  local name="$1" seed="$2"
  "$BIN" generate --prompt "Dark gothic engraving style illustration, Hungary around 1610: a large empty oval stone basin trough standing in the centre of a candlelit stone chamber, its still dark red liquid surface reflecting candlelight, completely empty with nobody in it and nobody touching it, a burning candle and dark red drape beside it, moonlight through a leaded stone window, the distant silhouette of an adult noblewoman in profile standing far away by the drape in shadow, deep chiaroscuro, ominous legend atmosphere, every object belongs to Hungary around 1610, no readable writing, no letters, no modern objects" --seed "$seed" --width 1280 --height 720 --steps 8 --out "$BASE/$name.png" --json >> "$LOG" 2>&1
  echo "$name exit:$?" >> "$LOG"
}
genv71 take1 8741
genv71 take2 8742
genv71 take3 8743
"$BIN" stop >> "$LOG" 2>&1; echo "stop exit:$?" >> "$LOG"
