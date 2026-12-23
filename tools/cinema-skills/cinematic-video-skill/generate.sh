#!/usr/bin/env bash
# cinematic-video / generate.sh
# Sends a finished shot prompt to the cheapest available video model, polls the
# async job, and saves the MP4 + a .prompt.txt sidecar to ~/Downloads.
#
# Usage:
#   ./generate.sh --prompt-file FILE --slug short-description [options]
#
# Options:
#   --prompt-file FILE   File containing the full prompt (required)
#   --slug TEXT          kebab-case description for the filename (required)
#   --image FILE         First-frame image — image-to-video (Path B)
#   --last-frame FILE    Final-frame image — Veo 3.1 interpolation (needs --image)
#   --aspect RATIO       16:9 | 9:16  (default 16:9)
#   --duration SECONDS   4 | 6 | 8 | 10 | 12 — clamped per model (default 8)
#   --resolution RES     720p | 1080p  (default 720p; 1080p is 16:9 only)
#   --negative TEXT      Negative prompt (replaces the default)
#   --negative-file FILE Negative prompt read from a file
#   --model NAME         auto | fast | lite | veo | sora | sora-pro | runway | <exact id>
#   --out-dir DIR        output directory (default ~/Downloads)
#   --timeout SECONDS    max wait for the job (default 900)
#   --dry-run            resolve provider/model, print the cost estimate, spend nothing
#
# Exit codes: 0 ok | 2 bad usage | 3 no provider available | 4 all providers failed
set -uo pipefail

PROMPT_FILE=""; SLUG=""; IMAGE=""; LAST_FRAME=""; ASPECT="16:9"; DURATION=8
RESOLUTION="720p"; MODEL="auto"; OUT_DIR="$HOME/Downloads"; TIMEOUT=900; DRY=0
NEGATIVE="subtitles, captions, burned-in text, watermark, logo, timestamp, split screen, montage, jump cut, morphing, warping faces, deformed hands, extra fingers, floating feet, cartoon, anime, video game render, CGI look, plastic skin, oversharpening, HDR halos"

while [ $# -gt 0 ]; do
  case "$1" in
    --prompt-file)   PROMPT_FILE="${2:-}"; shift 2 ;;
    --slug)          SLUG="${2:-}"; shift 2 ;;
    --image)         IMAGE="${2:-}"; shift 2 ;;
    --last-frame)    LAST_FRAME="${2:-}"; shift 2 ;;
    --aspect)        ASPECT="${2:-}"; shift 2 ;;
    --duration)      DURATION="${2:-}"; shift 2 ;;
    --resolution)    RESOLUTION="${2:-}"; shift 2 ;;
    --negative)      NEGATIVE="${2:-}"; shift 2 ;;
    --negative-file) NEGATIVE=$(cat "${2:-}" 2>/dev/null); shift 2 ;;
    --model)         MODEL="${2:-}"; shift 2 ;;
    --out-dir)       OUT_DIR="${2:-}"; shift 2 ;;
    --timeout)       TIMEOUT="${2:-}"; shift 2 ;;
    --dry-run)       DRY=1; shift ;;
    -h|--help)       sed -n '2,29p' "$0"; exit 0 ;;
    *) echo "ERROR: unknown argument '$1'" >&2; exit 2 ;;
  esac
done

# ---------- preflight ----------
command -v curl >/dev/null || { echo "ERROR: curl is required." >&2; exit 2; }
command -v jq   >/dev/null || { echo "ERROR: jq is required. Install with: brew install jq" >&2; exit 2; }
[ -n "$PROMPT_FILE" ] && [ -f "$PROMPT_FILE" ] || { echo "ERROR: --prompt-file must point to an existing file." >&2; exit 2; }
[ -s "$PROMPT_FILE" ] || { echo "ERROR: prompt file is empty." >&2; exit 2; }
[ -n "$SLUG" ] || { echo "ERROR: --slug is required." >&2; exit 2; }
[ -z "$IMAGE" ] || [ -f "$IMAGE" ] || { echo "ERROR: --image file not found: $IMAGE" >&2; exit 2; }
[ -z "$LAST_FRAME" ] || [ -f "$LAST_FRAME" ] || { echo "ERROR: --last-frame file not found: $LAST_FRAME" >&2; exit 2; }
[ -z "$LAST_FRAME" ] || [ -n "$IMAGE" ] || { echo "ERROR: --last-frame requires --image." >&2; exit 2; }
case "$ASPECT" in 16:9|9:16) ;; *) echo "ERROR: --aspect must be 16:9 or 9:16." >&2; exit 2 ;; esac
case "$RESOLUTION" in 720p|1080p) ;; *) echo "ERROR: --resolution must be 720p or 1080p." >&2; exit 2 ;; esac
case "$DURATION" in ''|*[!0-9]*) echo "ERROR: --duration must be a number." >&2; exit 2 ;; esac
case "$TIMEOUT" in ''|*[!0-9]*) echo "ERROR: --timeout must be a number." >&2; exit 2 ;; esac
[ "$DURATION" -ge 2 ] && [ "$DURATION" -le 12 ] || { echo "ERROR: --duration must be 2-12." >&2; exit 2; }
mkdir -p "$OUT_DIR" || { echo "ERROR: cannot create $OUT_DIR" >&2; exit 2; }

# 1080p is 16:9 only across every provider here.
[ "$ASPECT" = "9:16" ] && RESOLUTION="720p"

SLUG=$(printf '%s' "$SLUG" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9' '-' | sed -e 's/-\{2,\}/-/g' -e 's/^-//' -e 's/-$//')
[ -n "$SLUG" ] || SLUG="video"
STAMP=$(date +%Y%m%d-%H%M%S)

# base64 decode flag differs across BSD/GNU
if printf 'dGVzdA==' | base64 -d >/dev/null 2>&1; then B64D="-d"; else B64D="-D"; fi
b64enc() { base64 < "$1" | tr -d '\n'; }
mime_of() {
  case "$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')" in
    *.png) echo "image/png" ;; *.webp) echo "image/webp" ;; *) echo "image/jpeg" ;;
  esac
}

# ---------- per-model duration / size mapping ----------
# Each provider takes its own legal set; snap the request to the nearest one.
snap() {  # snap <value> <allowed...>  -> nearest allowed
  v="$1"; shift; best=""; bestd=999
  for a in "$@"; do d=$(( v > a ? v - a : a - v )); [ "$d" -lt "$bestd" ] && { bestd=$d; best=$a; }; done
  echo "$best"
}
VEO_DUR=$(snap "$DURATION" 4 6 8)
SORA_DUR=$(snap "$DURATION" 4 8 12)
# Runway's legal durations depend on the model: the Gen-family takes 5 or 10,
# its hosted veo3.x takes 4, 6 or 8. Verified against the API's validation errors.
runway_dur() {
  case "$1" in
    veo3*) snap "$DURATION" 4 6 8 ;;
    *)     [ "$DURATION" -gt 10 ] && echo 10 || echo "$DURATION" ;;   # Gen-family caps at 10s
  esac
}

if [ "$ASPECT" = "9:16" ]; then
  SORA_SIZE="720x1280"; SORA_PRO_SIZE="1024x1792"; RUNWAY_RATIO="720:1280"
else
  SORA_SIZE="1280x720"; SORA_PRO_SIZE="1792x1024"; RUNWAY_RATIO="1280:720"
fi

# ---------- provider chain ----------
# Ordered cheapest-capable first. Each entry: provider:model
CHAIN=""
have_g=0; have_o=0; have_r=0
[ -n "${GEMINI_API_KEY:-}" ] && have_g=1
[ -n "${OPENAI_API_KEY:-}" ] && have_o=1
[ -n "${RUNWAY_API_KEY:-}" ] && have_r=1

case "$MODEL" in
  auto)
    [ "$have_g" -eq 1 ] && CHAIN="google:veo-3.1-fast-generate-preview google:veo-3.1-generate-preview"
    # Sora has no working image-to-video path here (see gen_openai), so it only
    # joins the chain for text-to-video.
    [ "$have_o" -eq 1 ] && [ -z "$IMAGE" ] && CHAIN="$CHAIN openai:sora-2"
    [ "$have_r" -eq 1 ] && CHAIN="$CHAIN runway:gen4_turbo" ;;
  fast)     [ "$have_g" -eq 1 ] && CHAIN="google:veo-3.1-fast-generate-preview" ;;
  lite)     [ "$have_g" -eq 1 ] && CHAIN="google:veo-3.1-lite-generate-preview google:veo-3.1-fast-generate-preview" ;;
  veo)      [ "$have_g" -eq 1 ] && CHAIN="google:veo-3.1-generate-preview google:veo-3.1-fast-generate-preview" ;;
  sora|sora-pro)
    # Sora's /v1/videos rejects a plain multipart file for input_reference, so this
    # script has no working image-to-video path on it. Fail loudly rather than
    # silently generating from the text alone and handing back the wrong shot.
    [ -n "$IMAGE" ] && { echo "ERROR: --image is not supported on Sora here. Use --model veo (first frame + optional --last-frame) or --model runway." >&2; exit 2; }
    [ "$have_o" -eq 1 ] && { [ "$MODEL" = "sora" ] && CHAIN="openai:sora-2" || CHAIN="openai:sora-2-pro"; } ;;
  runway)   [ "$have_r" -eq 1 ] && { [ -n "$IMAGE" ] && CHAIN="runway:gen4_turbo" || CHAIN="runway:veo3.1"; } ;;
  veo-*)    [ "$have_g" -eq 1 ] && CHAIN="google:$MODEL" ;;
  sora-*)   [ -n "$IMAGE" ] && { echo "ERROR: --image is not supported on Sora here. Use --model veo or --model runway." >&2; exit 2; }
            [ "$have_o" -eq 1 ] && CHAIN="openai:$MODEL" ;;
  gen4*|gen3*|veo3*) [ "$have_r" -eq 1 ] && CHAIN="runway:$MODEL" ;;
  *) echo "ERROR: unknown --model '$MODEL'" >&2; exit 2 ;;
esac

if [ -z "${CHAIN// }" ]; then
  echo "NO_PROVIDER: no API key available for the requested model." >&2
  echo "Set GEMINI_API_KEY, OPENAI_API_KEY or RUNWAY_API_KEY, or use the prompt manually." >&2
  exit 3
fi

# Approximate USD per second of output. Verify against current provider pricing;
# these are here to keep the operator honest, not to be billed from.
cost_per_sec() {
  case "$1" in
    veo-3.1-generate-preview)      echo "0.40" ;;
    veo-3.1-fast-generate-preview) echo "0.15" ;;
    veo-3.1-lite-generate-preview) echo "0.10" ;;
    sora-2)                        echo "0.10" ;;
    sora-2-pro)                    echo "0.30" ;;
    gen4_turbo|gen3a_turbo)        echo "0.05" ;;
    veo3.1|veo3)                   echo "0.40" ;;
    *)                             echo "0.20" ;;
  esac
}
dur_for() {  # dur_for <provider> <model>
  case "$1" in google) echo "$VEO_DUR" ;; openai) echo "$SORA_DUR" ;; *) runway_dur "$2" ;; esac
}
est_for() {  # est_for <provider> <model>
  awk -v c="$(cost_per_sec "$2")" -v d="$(dur_for "$1" "$2")" 'BEGIN{printf "%.2f", c*d}'
}

FIRST_ENTRY="${CHAIN%% *}"
echo "Estimated cost if the first model succeeds: ~\$$(est_for "${FIRST_ENTRY%%:*}" "${FIRST_ENTRY#*:}") USD"

WORDS=$(wc -w < "$PROMPT_FILE" | tr -d ' ')
[ "$WORDS" -gt 380 ] && echo "WARNING: prompt is $WORDS words; Veo truncates past ~480 tokens (~350 words)." >&2

if [ "$DRY" -eq 1 ]; then
  echo "Would try, in order:"
  for e in $CHAIN; do
    p="${e%%:*}"; m="${e#*:}"
    printf '  - %-8s %-32s %ss  ~$%s\n' "$p" "$m" "$(dur_for "$p" "$m")" "$(est_for "$p" "$m")"
  done
  echo "Aspect: $ASPECT | Resolution: $RESOLUTION | Requested duration: ${DURATION}s"
  [ -n "$IMAGE" ] && echo "First frame: $IMAGE"
  [ -n "$LAST_FRAME" ] && echo "Last frame:  $LAST_FRAME"
  echo "Prompt words: $(wc -w < "$PROMPT_FILE" | tr -d ' ')  (keep under ~340 for Veo's 480-token limit)"
  echo "Out: $OUT_DIR"
  exit 0
fi

TMP=$(mktemp -d "${TMPDIR:-/tmp}/cinevideo.XXXXXX") || exit 2
trap 'rm -rf "$TMP"' EXIT
OUT="$TMP/out.mp4"

# ---------- providers ----------
# Each writes an MP4 to $OUT and returns 0, or sets ERRMSG and returns 1.

gen_google() {
  model="$1"
  args=(-n --rawfile p "$PROMPT_FILE" --arg ar "$ASPECT" --arg res "$RESOLUTION" \
        --arg neg "$NEGATIVE" --argjson dur "$VEO_DUR")
  filter='{instances:[{prompt:$p}],
           parameters:{aspectRatio:$ar, resolution:$res, durationSeconds:$dur}}'
  [ -n "$NEGATIVE" ] && filter="$filter"' | .parameters.negativePrompt = $neg'
  if [ -n "$IMAGE" ]; then
    args+=(--arg img "$(b64enc "$IMAGE")" --arg imt "$(mime_of "$IMAGE")")
    # NOT `imageBytes` — that is the Vertex/SDK spelling and the Gemini API rejects it.
    filter="$filter"' | .instances[0].image = {bytesBase64Encoded:$img, mimeType:$imt}'
  fi
  if [ -n "$LAST_FRAME" ]; then
    args+=(--arg lf "$(b64enc "$LAST_FRAME")" --arg lft "$(mime_of "$LAST_FRAME")")
    filter="$filter"' | .instances[0].lastFrame = {bytesBase64Encoded:$lf, mimeType:$lft}'
  fi
  jq "${args[@]}" "$filter" > "$TMP/req.json" || { ERRMSG="could not build request"; return 1; }

  code=$(curl -s -o "$TMP/op.json" -w '%{http_code}' --max-time 120 \
    "https://generativelanguage.googleapis.com/v1beta/models/$model:predictLongRunning" \
    -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
    -d @"$TMP/req.json")
  if [ "$code" != "200" ]; then
    ERRMSG=$(jq -r '.error.message // "HTTP '"$code"'"' "$TMP/op.json" 2>/dev/null | head -c 300); return 1
  fi
  op=$(jq -r '.name // empty' "$TMP/op.json")
  [ -n "$op" ] || { ERRMSG="no operation name returned"; return 1; }
  echo "  job: $op" >&2

  waited=0
  while [ "$waited" -lt "$TIMEOUT" ]; do
    sleep 10; waited=$((waited+10))
    curl -s --max-time 60 "https://generativelanguage.googleapis.com/v1beta/$op" \
      -H "x-goog-api-key: $GEMINI_API_KEY" > "$TMP/poll.json" || continue
    [ "$(jq -r '.done // false' "$TMP/poll.json")" = "true" ] && break
    printf '  ...%ss\n' "$waited" >&2
  done
  if [ "$(jq -r '.done // false' "$TMP/poll.json")" != "true" ]; then
    ERRMSG="timed out after ${TIMEOUT}s (job $op is still running)"; return 1
  fi
  err=$(jq -r '.error.message // empty' "$TMP/poll.json")
  [ -n "$err" ] && { ERRMSG="$err"; return 1; }
  rai=$(jq -r '[.response.generateVideoResponse.raiMediaFilteredReasons[]?] | join("; ")' "$TMP/poll.json" 2>/dev/null)

  uri=$(jq -r '[.response.generateVideoResponse.generatedSamples[]?.video.uri,
                .response.generatedVideos[]?.video.uri,
                .response.videos[]?.uri,
                .response.predictions[]?.video.uri] | map(select(. != null)) | first // empty' "$TMP/poll.json")
  if [ -n "$uri" ]; then
    case "$uri" in *alt=media*) ;; *?*) uri="$uri&alt=media" ;; *) uri="$uri?alt=media" ;; esac
    curl -sL --max-time 300 -o "$OUT" -H "x-goog-api-key: $GEMINI_API_KEY" "$uri" || { ERRMSG="download failed"; return 1; }
  else
    b64=$(jq -r '[.response.generateVideoResponse.generatedSamples[]?.video.bytesBase64Encoded,
                  .response.predictions[]?.bytesBase64Encoded] | map(select(. != null)) | first // empty' "$TMP/poll.json")
    [ -n "$b64" ] || { ERRMSG="${rai:-no video in response}"; return 1; }
    printf '%s' "$b64" | base64 $B64D > "$OUT" 2>/dev/null || { ERRMSG="decode failed"; return 1; }
  fi
  [ -s "$OUT" ] || { ERRMSG="${rai:-empty video file}"; return 1; }
}

gen_openai() {
  model="$1"
  case "$model" in sora-2-pro) size="$SORA_PRO_SIZE" ;; *) size="$SORA_SIZE" ;; esac
  # Text-to-video only; --image is rejected in preflight for this provider.
  jq -n --rawfile p "$PROMPT_FILE" --arg m "$model" --arg s "$size" --arg d "$SORA_DUR" \
    '{model:$m, prompt:$p, seconds:$d, size:$s}' > "$TMP/req.json" || { ERRMSG="could not build request"; return 1; }
  code=$(curl -s -o "$TMP/op.json" -w '%{http_code}' --max-time 120 \
    https://api.openai.com/v1/videos -H "Authorization: Bearer $OPENAI_API_KEY" \
    -H "Content-Type: application/json" -d @"$TMP/req.json")
  if [ "$code" != "200" ] && [ "$code" != "201" ]; then
    ERRMSG=$(jq -r '.error.message // "HTTP '"$code"'"' "$TMP/op.json" 2>/dev/null | head -c 300); return 1
  fi
  vid=$(jq -r '.id // empty' "$TMP/op.json")
  [ -n "$vid" ] || { ERRMSG="no video id returned"; return 1; }
  echo "  job: $vid" >&2

  waited=0; status=""
  while [ "$waited" -lt "$TIMEOUT" ]; do
    sleep 10; waited=$((waited+10))
    curl -s --max-time 60 "https://api.openai.com/v1/videos/$vid" \
      -H "Authorization: Bearer $OPENAI_API_KEY" > "$TMP/poll.json" || continue
    status=$(jq -r '.status // empty' "$TMP/poll.json")
    case "$status" in completed|failed) break ;; esac
    printf '  ...%ss (%s %s%%)\n' "$waited" "$status" "$(jq -r '.progress // 0' "$TMP/poll.json")" >&2
  done
  [ "$status" = "completed" ] || {
    ERRMSG=$(jq -r '.error.message // empty' "$TMP/poll.json" 2>/dev/null)
    ERRMSG="${ERRMSG:-${status:-timed out after ${TIMEOUT}s}}"; return 1; }

  code=$(curl -s -o "$OUT" -w '%{http_code}' --max-time 300 \
    "https://api.openai.com/v1/videos/$vid/content" -H "Authorization: Bearer $OPENAI_API_KEY")
  [ "$code" = "200" ] && [ -s "$OUT" ] || { ERRMSG="download failed (HTTP $code)"; return 1; }
}

gen_runway() {
  model="$1"
  if [ -n "$IMAGE" ]; then
    endpoint="image_to_video"
    jq -n --rawfile p "$PROMPT_FILE" --arg m "$model" --arg r "$RUNWAY_RATIO" \
      --argjson d "$(runway_dur "$model")" --arg img "data:$(mime_of "$IMAGE");base64,$(b64enc "$IMAGE")" \
      '{model:$m, promptImage:$img, promptText:$p, ratio:$r, duration:$d}' > "$TMP/req.json" || return 1
  else
    endpoint="text_to_video"
    jq -n --rawfile p "$PROMPT_FILE" --arg m "$model" --arg r "$RUNWAY_RATIO" \
      --argjson d "$(runway_dur "$model")" \
      '{model:$m, promptText:$p, ratio:$r, duration:$d}' > "$TMP/req.json" || return 1
  fi
  code=$(curl -s -o "$TMP/op.json" -w '%{http_code}' --max-time 120 \
    "https://api.dev.runwayml.com/v1/$endpoint" \
    -H "Authorization: Bearer $RUNWAY_API_KEY" -H "Content-Type: application/json" \
    -H "X-Runway-Version: 2024-11-06" -d @"$TMP/req.json")
  if [ "$code" != "200" ] && [ "$code" != "201" ]; then
    ERRMSG=$(jq -r '(.error // .message // "HTTP '"$code"'") | tostring' "$TMP/op.json" 2>/dev/null | head -c 300); return 1
  fi
  tid=$(jq -r '.id // empty' "$TMP/op.json")
  [ -n "$tid" ] || { ERRMSG="no task id returned"; return 1; }
  echo "  job: $tid" >&2

  waited=0; status=""
  while [ "$waited" -lt "$TIMEOUT" ]; do
    sleep 10; waited=$((waited+10))
    curl -s --max-time 60 "https://api.dev.runwayml.com/v1/tasks/$tid" \
      -H "Authorization: Bearer $RUNWAY_API_KEY" -H "X-Runway-Version: 2024-11-06" > "$TMP/poll.json" || continue
    status=$(jq -r '.status // empty' "$TMP/poll.json")
    case "$status" in SUCCEEDED|FAILED|CANCELLED) break ;; esac
    printf '  ...%ss (%s)\n' "$waited" "$status" >&2
  done
  [ "$status" = "SUCCEEDED" ] || {
    ERRMSG=$(jq -r '(.failure // .failureCode // empty) | tostring' "$TMP/poll.json" 2>/dev/null)
    ERRMSG="${ERRMSG:-${status:-timed out after ${TIMEOUT}s}}"; return 1; }
  url=$(jq -r '.output[0] // empty' "$TMP/poll.json")
  [ -n "$url" ] || { ERRMSG="no output url"; return 1; }
  curl -sL --max-time 300 -o "$OUT" "$url" || { ERRMSG="download failed"; return 1; }
  [ -s "$OUT" ] || { ERRMSG="empty video file"; return 1; }
}

# ---------- run the chain ----------
USED=""; USED_PROV=""; FAILLOG=""
for entry in $CHAIN; do
  prov="${entry%%:*}"; mdl="${entry#*:}"
  echo "Generating with $prov / $mdl ..." >&2
  ERRMSG=""
  case "$prov" in
    google) gen_google "$mdl" ;;
    openai) gen_openai "$mdl" ;;
    runway) gen_runway "$mdl" ;;
  esac
  if [ $? -eq 0 ]; then USED="$mdl"; USED_PROV="$prov"; break; fi
  FAILLOG="$FAILLOG
  $mdl: ${ERRMSG:-request failed}"
done

if [ -z "$USED" ]; then
  echo "ERROR: every available model failed.$FAILLOG" >&2
  exit 4
fi

DEST="$OUT_DIR/video-$SLUG-$STAMP.mp4"
mv "$OUT" "$DEST" || exit 4

FINAL_DUR=$(dur_for "$USED_PROV" "$USED")

# Prompt sidecar: keeps the prompt reusable without dumping it into the transcript.
SIDECAR="$OUT_DIR/video-$SLUG-$STAMP.prompt.txt"
{
  echo "model: $USED_PROV/$USED"
  echo "aspect: $ASPECT   resolution: $RESOLUTION   duration: ${FINAL_DUR}s"
  [ -n "$IMAGE" ] && echo "first frame: $IMAGE"
  [ -n "$LAST_FRAME" ] && echo "last frame: $LAST_FRAME"
  echo "generated: $STAMP"
  echo "--- prompt ---"
  cat "$PROMPT_FILE"
  [ -n "$NEGATIVE" ] && { echo; echo "--- negative ---"; echo "$NEGATIVE"; }
} > "$SIDECAR"

echo "Saved: $DEST"
echo "Prompt: $SIDECAR"
echo "Model: $USED_PROV/$USED  (${FINAL_DUR}s, ~\$$(est_for "$USED_PROV" "$USED"))"
# Resolve through the PATH shim so the hint points at a file that exists.
SELF="$0"; while [ -L "$SELF" ]; do l=$(readlink "$SELF"); case "$l" in /*) SELF="$l" ;; *) SELF="$(dirname "$SELF")/$l" ;; esac; done
echo "Next: $(cd "$(dirname "$SELF")" && pwd)/frames.sh \"$DEST\"   # extract frames and look at them"
[ -n "$FAILLOG" ] && echo "Fell back after:$FAILLOG" >&2
exit 0
