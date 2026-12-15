#!/usr/bin/env bash
# One still per visual intent (T7), via the documented image socket
# (workers/images.md). Prompt = concrete shot + the brief style's ANCHOR
# (anchor travels; catalog prompt text is never pasted here).
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
OUT=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e/narrator-intent-mini/images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to the era described in the scene; all elements are faithful to that single time period"
mkdir -p "$OUT"
gen () {
  local name="$1" seed="$2" prompt="$3"
  echo "=== $name seed=$seed ==="
  "$BIN" generate --prompt "$prompt, $ANCHOR" --seed "$seed" --width 1536 --height 864 --steps 8 --out "$OUT/$name.png" --json
  echo "exit=$? $name"
}
gen escena-1-hook 101 "Night street of a 17th century Spanish village, heavy wooden doors barred shut, oil lamps burning behind windows, empty cobblestone street sinking into gloom, ink wash illustration"
gen escena-2-context 102 "Rain damp sealed letters with no sender lying on a dark wooden table lit by a tallow candle, a hesitant hand above them, 17th century interior, ink wash illustration"
gen escena-3-escalation 103 "Motionless hooded figure watching a stone house from the darkness of a bell tower, village rooftops below in night fog, ink wash illustration"
gen escena-4-reveal 104 "An opened envelope holding an old iron key and a brief handwritten note with blurred running ink on a wooden table, candlelight, ink wash illustration"
gen escena-5-closure 105 "A shovel stuck in freshly turned earth at pale dawn, a quiet sleeping village behind, first grey light over rooftops, ink wash illustration"
