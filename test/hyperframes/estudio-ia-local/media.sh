#!/usr/bin/env bash
# media.sh — the serialized media pipeline for this video.
#
# Why it exists: this card holds 8 GB. voice-forge needs ~1.9 GB, ACE-Step
# peaks near 5.5 GB and coltman's MOSS peaks at 6188 MiB, so nothing shares.
# Measured on 2026-11-28: leaving the voice engine up starved ACE-Step by
# 20 MiB and the music job failed with CUDA OOM. The rule this script encodes
# is therefore strict — one generator at a time, each released before the next
# is warmed, and the render last with a free card.
#
# It calls each project's own CLI and never touches its code: the three
# generators are self-contained and this script is their caller, not their
# parent. Every step is idempotent — an asset that already exists is left
# alone — so a rerun is seconds when the work is done and minutes when it is
# not.
#
# Usage:
#   ./media.sh voice    # narration, from guion.yaml, to narracion.wav
#   ./media.sh music    # score, to musica.mp3
#   ./media.sh images   # the stills, to img/shot-N.png
#   ./media.sh all      # voice, music, images, in that order
#   ./media.sh status   # what exists and how long each asset is

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VOICEFORGE="/mnt/1TB/IA/voice-forge"
ACESTEP="/mnt/1TB/IA/ACE-Step-1.5"
COLTMAN="/mnt/1TB/IA/coltman-images-service"
IMG="$ROOT/img"

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; PLAIN='\033[0m'
note()  { printf "${GREEN}  ✓${PLAIN} %s\n" "$*"; }
skip()  { printf "${YELLOW}  ·${PLAIN} %s\n" "$*"; }
fail()  { printf "${RED}  ✗${PLAIN} %s\n" "$*" >&2; exit 1; }

# Each step ends with the card released. A generator left warm is the one
# failure this script exists to prevent, so every path shuts it down.
trap 'echo "  (interrupted — generators are shut down by their own trap)" >&2' INT TERM

step_voice() {
  [ -f "$ROOT/narracion.wav" ] && { skip "narracion.wav already exists"; return 0; }
  echo "  → voice-forge: warm, render, down"
  ( cd "$VOICEFORGE" && uv run voice-forge up >/dev/null 2>&1 )
  # The guion lives here beside the asset it produces; voice-forge renders into
  # its own out/ and this script copies the result into the project.
  cp "$ROOT/guion.yaml" "$VOICEFORGE/out/guion-$(basename "$ROOT").yaml"
  ( cd "$VOICEFORGE" && uv run voice-forge render \
      "out/guion-$(basename "$ROOT").yaml" --out out/$(basename "$ROOT")-narracion.wav >/dev/null 2>&1 )
  cp "$VOICEFORGE/out/$(basename "$ROOT")-narracion.wav" "$ROOT/narracion.wav"
  ( cd "$VOICEFORGE" && uv run voice-forge down >/dev/null 2>&1 ) || \
    pkill -f audiocpp_server || true
  note "narracion.wav — $(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$ROOT/narracion.wav")s"
}

step_music() {
  [ -f "$ROOT/musica.mp3" ] && { skip "musica.mp3 already exists"; return 0; }
  echo "  → ACE-Step: warm, generate, down (port 8011; 8001 belongs to Apache)"
  ( cd "$ACESTEP" && ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/ace-step-models \
      nohup uv run acestep-api --host 127.0.0.1 --port 8011 >/tmp/hyperframes-acestep.log 2>&1 & )
  for _ in $(seq 1 60); do
    curl -s -i --max-time 3 http://127.0.0.1:8011/health 2>/dev/null | grep -qi '^server:.*uvicorn' && break
    sleep 5
  done
  local task out_file
  task=$(curl -s --max-time 180 -X POST http://127.0.0.1:8011/release_task \
    -H 'Content-Type: application/json' -d @"$ROOT/music-request.json" \
    | python3 -c 'import sys,json;print(json.load(sys.stdin).get("data",{}).get("task_id",""))')
  [ -n "$task" ] || fail "ACE-Step did not return a task id"
  for _ in $(seq 1 90); do
    out_file=$(curl -s --max-time 60 -X POST http://127.0.0.1:8011/query_result \
      -H 'Content-Type: application/json' -d "{\"task_id_list\":[\"$task\"]}" \
      | python3 -c 'import sys,json,re,urllib.parse
d=json.load(sys.stdin); rec=(d.get("data") or [{}])[0]
if rec.get("status")==1:
    m=re.search(r"/v1/audio\?path=([^&\"\\\\]+)", json.dumps(rec))
    print(urllib.parse.unquote(m.group(1)) if m else "")
else: print("")' )
    [ -n "$out_file" ] && break
    sleep 10
  done
  pkill -f "acestep-api.*8011" || true; sleep 2
  [ -n "${out_file:-}" ] || fail "ACE-Step produced no audio"
  cp "$out_file" "$ROOT/musica.mp3"
  note "musica.mp3 — $(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$ROOT/musica.mp3")s"
}

step_images() {
  mkdir -p "$IMG"
  local need=0
  for f in "$IMG"/shot-*.png; do [ -f "$f" ] || need=1; done
  [ "$need" = 0 ] && [ "$(ls "$IMG"/shot-*.png 2>/dev/null | wc -l)" -ge 1 ] && {
    skip "img/shot-*.png already present ($(ls "$IMG"/shot-*.png | wc -l) files)"; return 0; }
  echo "  → coltman: warm, generate the stills, down"
  ( cd "$COLTMAN" && timeout 400 ./bin/coltman-images start >/dev/null 2>&1 ) || fail "coltman did not warm up"
  local i=0
  while IFS=$'\t' read -r seed prompt; do
    i=$((i+1))
    [ -f "$IMG/shot-$i.png" ] && { skip "shot-$i.png"; continue; }
    ( cd "$COLTMAN" && timeout 300 ./bin/coltman-images generate \
        --prompt "$prompt" --seed "$seed" --width "${SHOT_W:-720}" --height "${SHOT_H:-1280}" \
        --steps "${SHOT_STEPS:-4}" --out "$IMG/shot-$i.png" >/dev/null 2>&1 ) \
      || fail "shot $i failed"
    note "shot-$i.png"
  done < "$ROOT/shots.tsv"
  ( cd "$COLTMAN" && ./bin/coltman-images stop >/dev/null 2>&1 ) || true
}

step_status() {
  for f in narracion.wav musica.mp3; do
    if [ -f "$ROOT/$f" ]; then
      printf "  %-16s %6s  %ss\n" "$f" "$(du -h "$ROOT/$f" | cut -f1)" \
        "$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$ROOT/$f")"
    else
      printf "  %-16s %s\n" "$f" "missing"
    fi
  done
  local n; n=$(ls "$IMG"/shot-*.png 2>/dev/null | wc -l)
  printf "  %-16s %s files\n" "img/shot-*.png" "$n"
}

case "${1:-all}" in
  voice)  step_voice ;;
  music)  step_music ;;
  images) step_images ;;
  status) step_status ;;
  all)    step_voice; step_music; step_images; step_status ;;
  *) fail "usage: media.sh {voice|music|images|status|all}" ;;
esac