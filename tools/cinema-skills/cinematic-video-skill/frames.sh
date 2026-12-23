#!/usr/bin/env bash
# cinematic-video / frames.sh
# You cannot read an MP4. This turns one into things you can read: a contact
# sheet, individual frames, and three automated checks that catch the failures
# a still frame hides — an inserted cut, a shot where nothing changes, and
# silent audio.
#
# Usage:
#   ./frames.sh VIDEO [--n 6] [--out-dir DIR] [--width 960]
#
# Output goes to <video-dir>/<video-name>-frames/ :
#   sheet.jpg      contact sheet — read this first
#   frame-01..NN   individual frames, in time order
#
# Exit codes: 0 ok | 2 bad usage
set -uo pipefail

VIDEO=""; N=6; OUT_DIR=""; WIDTH=960
while [ $# -gt 0 ]; do
  case "$1" in
    --n)       N="${2:-}"; shift 2 ;;
    --out-dir) OUT_DIR="${2:-}"; shift 2 ;;
    --width)   WIDTH="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    -*) echo "ERROR: unknown argument '$1'" >&2; exit 2 ;;
    *)  VIDEO="$1"; shift ;;
  esac
done

command -v ffmpeg  >/dev/null || { echo "ERROR: ffmpeg is required. Install with: brew install ffmpeg" >&2; exit 2; }
command -v ffprobe >/dev/null || { echo "ERROR: ffprobe is required (ships with ffmpeg)." >&2; exit 2; }
[ -n "$VIDEO" ] && [ -f "$VIDEO" ] || { echo "ERROR: pass a path to an existing video file." >&2; exit 2; }
case "$N" in ''|*[!0-9]*) echo "ERROR: --n must be a number." >&2; exit 2 ;; esac
[ "$N" -ge 2 ] && [ "$N" -le 24 ] || { echo "ERROR: --n must be 2-24." >&2; exit 2; }

BASE=$(basename "$VIDEO"); BASE="${BASE%.*}"
[ -n "$OUT_DIR" ] || OUT_DIR="$(dirname "$VIDEO")/$BASE-frames"
mkdir -p "$OUT_DIR" || { echo "ERROR: cannot create $OUT_DIR" >&2; exit 2; }

# ---------- container facts ----------
# One probe per field: ffprobe's multi-entry output order is not stable enough to split on.
VW=$(ffprobe -v error -select_streams v:0 -show_entries stream=width  -of csv=p=0 "$VIDEO" 2>/dev/null | head -1)
VH=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$VIDEO" 2>/dev/null | head -1)
VDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO" 2>/dev/null | head -1)
VFPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$VIDEO" 2>/dev/null | head -1)
ACODEC=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$VIDEO" 2>/dev/null | head -1)
[ -n "${VDUR:-}" ] || { echo "ERROR: could not read the video (is it a valid MP4?)" >&2; exit 2; }
FPS=$(awk -F/ 'NF==2 && $2>0 {printf "%.2f", $1/$2; exit} {print $0; exit}' <<<"${VFPS:-0}")

echo "File:       $VIDEO"
printf 'Video:      %sx%s  %ss  %s fps\n' "${VW:-?}" "${VH:-?}" "$(awk -v d="$VDUR" 'BEGIN{printf "%.1f", d}')" "${FPS:-?}"

# ---------- audio ----------
if [ -n "${ACODEC:-}" ]; then
  MEANVOL=$(ffmpeg -hide_banner -nostats -i "$VIDEO" -af volumedetect -f null - 2>&1 \
    | awk -F': ' '/mean_volume/{print $2; exit}')
  echo "Audio:      $ACODEC, mean ${MEANVOL:-unknown}"
  case "$MEANVOL" in
    *-9[0-9]*|*-inf*) echo "  ! SILENT — an audio track exists but carries nothing. Block 11 was ignored or the model dropped it." ;;
  esac
else
  echo "Audio:      none  (Veo 3.1 and Sora 2 render audio — if you wanted sound, this is a failure)"
fi

# ---------- extract frames ----------
i=1
while [ "$i" -le "$N" ]; do
  T=$(awk -v d="$VDUR" -v i="$i" -v n="$N" 'BEGIN{t=d*(i-1)/(n-1); if(t>d-0.06) t=d-0.06; if(t<0) t=0; printf "%.3f", t}')
  ffmpeg -hide_banner -loglevel error -y -ss "$T" -i "$VIDEO" -frames:v 1 \
    -vf "scale=$WIDTH:-2" -q:v 2 "$OUT_DIR/$(printf 'frame-%02d' "$i").jpg" 2>/dev/null
  TIMES="${TIMES:-}$(printf '%02d=%ss ' "$i" "$T")"
  i=$((i+1))
done

# ---------- contact sheet ----------
# Portrait frames are tall, so they get more columns and a narrower tile — the
# sheet has to stay small enough to read in one go.
if [ "${VW:-0}" -ge "${VH:-1}" ]; then COLS=2; TILEW=640; else COLS=3; TILEW=360; fi
ROWS=$(( (N + COLS - 1) / COLS ))
ffmpeg -hide_banner -loglevel error -y -start_number 1 -i "$OUT_DIR/frame-%02d.jpg" \
  -filter_complex "scale=$TILEW:-2,tile=${COLS}x${ROWS}:margin=6:padding=4:color=black" \
  -frames:v 1 -q:v 3 "$OUT_DIR/sheet.jpg" 2>/dev/null

# ---------- check 1: inserted cuts ----------
CUTS=$(ffmpeg -hide_banner -nostats -i "$VIDEO" -an -vf "select='gt(scene,0.4)',showinfo" -f null - 2>&1 \
  | awk 'match($0,/pts_time:[0-9.]+/){printf "%ss ", substr($0,RSTART+9,RLENGTH-9)}')
CUTS="${CUTS% }"

# ---------- check 2: did anything change? ----------
# PSNR between the first and last extracted frame. High PSNR = the tail frame is
# nearly identical to the head frame, i.e. there is no beat.
LAST=$(printf 'frame-%02d.jpg' "$N")
PSNR=$(ffmpeg -hide_banner -nostats -i "$OUT_DIR/frame-01.jpg" -i "$OUT_DIR/$LAST" \
  -lavfi psnr -f null - 2>&1 | awk 'match($0,/average:[0-9.a-z]+/){print substr($0,RSTART+8,RLENGTH-8); exit}')

# ---------- check 3: frozen stretches ----------
FREEZE=$(ffmpeg -hide_banner -nostats -i "$VIDEO" -an -vf "freezedetect=n=-55dB:d=1.5" -f null - 2>&1 \
  | awk 'match($0,/freeze_start: [0-9.]+/){print substr($0,RSTART+14,RLENGTH-14); exit}')

echo
echo "Checks"
if [ -n "${CUTS:-}" ]; then
  echo "  ! CUT DETECTED at $CUTS — the model inserted a shot change. One generation must be one take."
  echo "    Fix: remove every implied second angle from block 1/2/3, and shorten the beat."
else
  echo "  - continuity: one continuous take, no scene change detected"
fi
if [ -n "${PSNR:-}" ]; then
  echo "  - head-to-tail difference: $PSNR dB PSNR"
  # "inf" means the two frames are byte-identical; some awks parse it, some don't.
  case "$PSNR" in
    inf|Inf|INF|nan) STATIC=1 ;;
    *) STATIC=$(awk -v p="$PSNR" 'BEGIN{print (p+0>=34) ? 1 : 0}') ;;
  esac
  if [ "$STATIC" = "1" ]; then
    echo "  ! STATIC — the last frame is nearly the first frame. There is no beat; this is an animated photo."
    echo "    Fix: block 2 needs a turn, and block 3 needs a real move or a real subject action."
  fi
fi
[ -n "${FREEZE:-}" ] && echo "  ! FROZEN from ${FREEZE}s — the model ran out of motion before the clip ended."

echo
echo "Frames:     $TIMES"
echo "Read this first:  $OUT_DIR/sheet.jpg"
echo "Then head/tail:   $OUT_DIR/frame-01.jpg  and  $OUT_DIR/$LAST"
echo
echo "Now score against references/critique.md. Do not report the video until you have looked at it."
exit 0
