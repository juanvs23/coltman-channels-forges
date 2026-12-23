#!/usr/bin/env bash
# Wire the cinematic-video skill into every agent on this machine.
#
# Design: ONE canonical copy at ~/.agents/skills/cinematic-video. Everything else
# is a symlink or a short pointer, so editing the SKILL.md updates every agent at
# once. Nothing is duplicated, so nothing can drift.
#
# Safe to re-run. Each pointer lives between HTML comment markers; a re-run
# replaces the old block instead of appending a second one.
# To uninstall: ./install-everywhere.sh --remove
set -uo pipefail

SKILL_DIR="$HOME/.agents/skills/cinematic-video"
BEGIN="<!-- cinematic-video:begin -->"
END="<!-- cinematic-video:end -->"
REMOVE=0
[ "${1:-}" = "--remove" ] && REMOVE=1

[ -f "$SKILL_DIR/SKILL.md" ] || { echo "ERROR: canonical skill not found at $SKILL_DIR" >&2; exit 1; }

pointer_block() {
  cat <<EOF
$BEGIN
## Skill: cinematic video

When asked to generate or create a **video, clip or moving footage** that should look like
real live-action cinema ("make a video", "generate a clip", "Veo", "Sora", "Runway",
"animate this photo", "b-roll", "film scene", "product video") — read
\`$SKILL_DIR/SKILL.md\` first and follow it. Do not write the video prompt without it: it
defines the required 12-block shot contract, the Iron Law of one shot / one move / one
event, the draft-watch-fix loop, and the generator commands.

    $SKILL_DIR/generate.sh --prompt-file FILE --slug NAME [--image STILL] [--duration 8] [--model fast|veo|sora]
    $SKILL_DIR/frames.sh   VIDEO.mp4        # extract frames — you cannot read an MP4

(Also on PATH as \`cinematic-video\` and \`video-frames\`.) For a still image use the
photoreal-image skill instead; for video strategy or editing pipelines, proceed normally.
$END
EOF
}

# Strip any existing block, then drop trailing blank lines. Portable awk, no GNU deps.
strip_block() {
  awk -v b="$BEGIN" -v e="$END" '
    $0==b {skip=1} !skip {a[++n]=$0} $0==e {skip=0}
    END { last=n; while (last>0 && a[last]=="") last--; for (i=1;i<=last;i++) print a[i] }
  ' "$1"
}

wire() {  # wire <file> <label>
  file="$1"; label="$2"
  mkdir -p "$(dirname "$file")" 2>/dev/null
  # Follow symlinks so we edit the real file, not the link.
  target="$file"
  while [ -L "$target" ]; do
    link=$(readlink "$target")
    case "$link" in /*) target="$link" ;; *) target="$(dirname "$target")/$link" ;; esac
  done
  [ -f "$target" ] || : > "$target"
  if grep -qF "$BEGIN" "$target" 2>/dev/null; then
    strip_block "$target" > "$target.tmp" && mv "$target.tmp" "$target"
    action="updated"
  else
    action="added"
  fi
  if [ "$REMOVE" -eq 1 ]; then
    printf '  %-34s removed\n' "$label"
    return
  fi
  [ -s "$target" ] && printf '\n' >> "$target"
  pointer_block >> "$target"
  # Cursor rule files need frontmatter to be picked up when dropped into a project.
  case "$target" in
    *.mdc)
      if ! head -1 "$target" | grep -q '^---$'; then
        { printf -- '---\ndescription: Cinematic live-action video generation\nalwaysApply: true\n---\n\n'; cat "$target"; } > "$target.tmp" && mv "$target.tmp" "$target"
      fi ;;
  esac
  printf '  %-34s %s\n' "$label" "$action"
}

echo "Canonical skill: $SKILL_DIR"
echo
echo "Native skill discovery (no pointer needed):"
# Relative link, matching the style of the sibling skills already in that directory.
mkdir -p "$HOME/.claude/skills"
ln -sfn "../../.agents/skills/cinematic-video" "$HOME/.claude/skills/cinematic-video" 2>/dev/null \
  && printf '  %-34s linked\n' "Claude Code (~/.claude/skills)"
printf '  %-34s auto-scans ~/.agents/ and ~/.claude/\n' "OpenCode"
mkdir -p "$HOME/.local/bin"
if [ "$REMOVE" -eq 1 ]; then
  rm -f "$HOME/.local/bin/cinematic-video" "$HOME/.local/bin/video-frames" "$HOME/.claude/skills/cinematic-video"
  printf '  %-34s removed\n' "PATH shims + claude link"
else
  ln -sfn "$SKILL_DIR/generate.sh" "$HOME/.local/bin/cinematic-video"
  ln -sfn "$SKILL_DIR/frames.sh"   "$HOME/.local/bin/video-frames"
  printf '  %-34s ~/.local/bin/{cinematic-video,video-frames}\n' "Shell (any agent)"
fi

echo
echo "Pointer-based (single global instruction file):"
# ~/AGENTS.md is the cross-agent standard; on this machine CLAUDE.md and Agent.md
# are symlinks to the same file, so one edit covers all three names.
wire "$HOME/AGENTS.md"            "AGENTS.md (Codex/Cursor/Amp…)"
wire "$HOME/.codex/AGENTS.md"     "Codex global (~/.codex)"
wire "$HOME/.gemini/GEMINI.md"    "Gemini CLI (~/.gemini)"
wire "$HOME/.cursor/rules/cinematic-video.mdc" "Cursor user rules"

echo
if [ "$REMOVE" -eq 1 ]; then
  echo "Removed. The canonical skill at $SKILL_DIR was left in place."
else
  cat <<EOF
Done. To add another agent later, append its global instruction file to the
wire() list above and re-run. To pull everything out: $0 --remove

Not wireable from the CLI:
  - Cursor's built-in "User Rules" box (Settings > Rules) is stored in Cursor's
    own database. Paste the block from ~/.cursor/rules/cinematic-video.mdc there,
    or copy that file into a project's .cursor/rules/ directory as-is.
  - Web-based agents (ChatGPT, Claude.ai) have no filesystem access. Use a
    portable single-file export instead.
EOF
fi
