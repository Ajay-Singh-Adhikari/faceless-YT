#!/bin/bash
# yt-auto runner. Fired by launchd at 9am and 5pm (two videos/day), or run by hand.
#
#   ./run.sh                 learn (once/day) -> build today's short -> post it IF armed
#   ./run.sh --build-only    build only, never post (safe test of the maker)
#   ./run.sh --no-analyze    skip the learn phase for this run
#   ./run.sh --post <dir>    skip building; post an existing queue/<slug> dir
#   ./run.sh --analyze-only  run only the learn phase (update docs from past performance)
#
# Posting only happens when .env has  PIPELINE_ARMED=yes.
set -uo pipefail

export PATH="/Users/ajay/.local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.nvm/versions/node/v22.23.1/bin"
PIPELINE="/Users/ajay/Downloads/YT/pipeline"
WORK="$HOME/yt-auto"
PY="/opt/homebrew/bin/python3"
CLAUDE="/Users/ajay/.local/bin/claude"

mkdir -p "$WORK"/{queue,published,logs,analysis}
DATE=$(date +%Y-%m-%d)
STAMP=$(date +%Y-%m-%d_%H%M%S)
LOG="$WORK/logs/$STAMP.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== yt-auto run $STAMP ==="

# The headless Claude uses an API key from .env if present, else the CLI login.
AK=$(grep -E '^ANTHROPIC_API_KEY=.+' "$PIPELINE/.env" 2>/dev/null | head -1 | cut -d= -f2-)
[ -n "${AK:-}" ] && export ANTHROPIC_API_KEY="$AK" && echo "Using ANTHROPIC_API_KEY from .env."

is_armed() { grep -qE '^PIPELINE_ARMED=yes' "$PIPELINE/.env" 2>/dev/null; }

run_claude() {  # $1 = prompt file, $2 = optional __SLUG_DIR__ value
  local pf="$1" slug="${2:-}"
  local prompt
  if [ -n "$slug" ]; then prompt=$(sed "s|__SLUG_DIR__|$slug|g" "$pf"); else prompt=$(cat "$pf"); fi
  "$CLAUDE" -p "$prompt" --permission-mode bypassPermissions 2>&1 || echo "claude exited non-zero"
}

analyze() {
  echo "--- LEARN phase: analyzing past uploads, updating docs ---"
  run_claude "$PIPELINE/prompt-analyze.md"
}

post_dir() {
  local dir="$1"
  [ -f "$dir/video.mp4" ] || { echo "ABORT: $dir has no video.mp4"; return 1; }
  if [ ! -f "$dir/youtube.json" ] && [ ! -f "$dir/instagram.json" ]; then
    echo "ABORT: $dir has neither youtube.json nor instagram.json"; return 1
  fi
  if ! is_armed; then
    echo "NOT ARMED (PIPELINE_ARMED!=yes). Built video is staged at: $dir"
    echo "Review it, then set PIPELINE_ARMED=yes in .env to enable posting."
    return 0
  fi
  echo "--- posting $dir ---"
  if [ -f "$dir/youtube.json" ] && grep -qE '^YT_REFRESH_TOKEN=.+' "$PIPELINE/.env"; then
    "$PY" "$PIPELINE/upload_youtube.py" "$dir" || echo "YouTube upload FAILED"
  else
    echo "Skipping YouTube (no youtube.json or no YT_REFRESH_TOKEN)"
  fi
  if [ -f "$dir/instagram.json" ] && grep -qE '^IG_ACCESS_TOKEN=.+' "$PIPELINE/.env"; then
    "$PY" "$PIPELINE/upload_instagram.py" "$dir" || echo "Instagram upload FAILED"
  else
    echo "Skipping Instagram (no instagram.json or no IG_ACCESS_TOKEN)"
  fi
  if [ -f "$dir/facebook.json" ] && grep -qE '^FB_PAGE_ACCESS_TOKEN=.+' "$PIPELINE/.env"; then
    "$PY" "$PIPELINE/upload_facebook.py" "$dir" || echo "Facebook upload FAILED"
  else
    echo "Skipping Facebook (no facebook.json or no FB_PAGE_ACCESS_TOKEN)"
  fi
  mv "$dir" "$WORK/published/" && echo "Archived to published/"
}

# ---- modes ----
if [ "${1:-}" = "--post" ]; then
  [ -n "${2:-}" ] || { echo "usage: run.sh --post <dir>"; exit 1; }
  post_dir "$2"; exit $?
fi
if [ "${1:-}" = "--analyze-only" ]; then analyze; exit 0; fi

# ---- learn once per day (whichever of the 9am/5pm runs is first does it) ----
if [ "${1:-}" != "--no-analyze" ] && [ ! -f "$WORK/analysis/$DATE.md" ]; then
  analyze
else
  echo "Learn phase skipped (already done today or --no-analyze)."
fi

# ---- build ----
SLUG_DIR="$WORK/queue/${DATE}_$(date +%H%M)"
mkdir -p "$SLUG_DIR"
echo "Building into: $SLUG_DIR"
echo "--- invoking Claude to build the short (can take 20-60 min) ---"
run_claude "$PIPELINE/prompt.md" "$SLUG_DIR"

if [ -f "$SLUG_DIR/ERROR.txt" ]; then echo "BUILD ERROR:"; cat "$SLUG_DIR/ERROR.txt"; exit 1; fi
if [ ! -f "$SLUG_DIR/video.mp4" ]; then echo "BUILD PRODUCED NO video.mp4. Dir: $SLUG_DIR"; exit 1; fi
echo "Build OK."

[ "${1:-}" = "--build-only" ] && { echo "--build-only: stopping before posting."; exit 0; }
post_dir "$SLUG_DIR"
echo "=== done $STAMP ==="
