#!/usr/bin/env bash
set -u
BIN=/mnt/1TB/IA/coltman-images-service/bin/coltman-images
ANCHOR="every garment, building, tool and prop in this scene belongs exactly to the era described in the scene; all elements are faithful to that single time period"
BASE=/mnt/1TB/IA/video-channels/channel-studio/tests/e2e
gen () { echo "=== $1/$2 ==="; "$BIN" generate --prompt "$4, $ANCHOR" --seed "$3" --width 1536 --height 864 --steps 8 --out "$BASE/$1/images/$2.png" --json >/dev/null 2>&1; echo "exit=$? $2"; }
mkdir -p $BASE/full-episode-pasado-oscuro/images $BASE/full-episode-desde-el-inmaterium/images
gen full-episode-pasado-oscuro escena-1-hook 201 "Rural church tower at night with an old bell without a clapper under the moon, 17th century Spanish village, ink wash illustration"
gen full-episode-pasado-oscuro escena-2-context 202 "Bell ringer in period clothes looking at a taut rope and a worn wooden bell yoke inside a dark tower, ink wash illustration"
gen full-episode-pasado-oscuro escena-3-escalation 203 "Village gone dark with lamps extinguished one by one, church tower silhouetted against a stormy night sky, ink wash illustration"
gen full-episode-pasado-oscuro escena-4-reveal 204 "Hands opening the hollow of a wooden bell yoke finding a sealed letter by dawn candlelight, ink wash illustration"
gen full-episode-pasado-oscuro escena-5-closure 205 "Freshly turned earth beside a church tower at pale dawn, sleeping valley under a clear quiet sky, ink wash illustration"
gen full-episode-desde-el-inmaterium escena-1-hook 301 "Gothic warship sailing the void beside the corrupting light of the Immaterium, dark fantasy animated illustration"
gen full-episode-desde-el-inmaterium escena-2-context 302 "Dark starship corridors with a silent crew standing by sealed hatches in dim light, dark fantasy animated illustration"
gen full-episode-desde-el-inmaterium escena-3-escalation 303 "Starship bridge where instruments point toward an eye shaped light in the void, crew in alarm, dark fantasy animated illustration"
gen full-episode-desde-el-inmaterium escena-4-reveal 304 "Glowing protective field stretched like a net around a starship, gnawed from outside by shadowy shapes, dark fantasy animated illustration"
gen full-episode-desde-el-inmaterium escena-5-closure 305 "Starship sailing in darkness lit only by the faint pulse of its protective field, dark fantasy animated illustration"
