#!/bin/bash
# yt-auto daily runner. Fired by launchd at 4 PM, or run by hand to test.
#
#   ./run.sh                 build today's short, then post it IF armed
#   ./run.sh --build-only    build only, never post (safe test of the maker)
#   ./run.sh --post <dir>    skip building; post an existing queue/<slug> dir
#
# Posting only happens when .env has  PIPELINE_ARMED=yes  — so an accidental
# launchd run can never post before you've tested the pipeline by hand.
set -uo pipefail

# --- make tools findable under launchd's bare environment ---
export PATH="/Users/ajay/.local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.nvm/versions/node/v22.23.1/bin"
PIPELINE="/Users/ajay/Downloads/YT/pipeline"
WORK="$HOME/yt-auto"
PY="/opt/homebrew/bin/python3"
CLAUDE="/Users/ajay/.local/bin/claude"

mkdir -p "$WORK"/{queue,published,logs}
DATE=$(date +%Y-%m-%d)
STAMP=$(date +%Y-%m-%d_%H%M%S)
LOG="$WORK/logs/$STAMP.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== yt-auto run $STAMP ==="

is_armed() { grep -qE '^PIPELINE_ARMED=yes' "$PIPELINE/.env" 2>/dev/null; }

post_dir() {
  local dir="$1"
  if [ ! -f "$dir/video.mp4" ] || [ ! -f "$dir/package.json" ]; then
    echo "ABORT: $dir is missing video.mp4 or package.json"; return 1
  fi
  if ! is_armed; then
    echo "NOT ARMED (PIPELINE_ARMED!=yes). Built video is staged at:"
    echo "  $dir"
    echo "Review it, then set PIPELINE_ARMED=yes in .env to enable posting."
    return 0
  fi
  echo "--- posting $dir ---"
  if grep -qE '^YT_REFRESH_TOKEN=.+' "$PIPELINE/.env"; then
    "$PY" "$PIPELINE/upload_youtube.py" "$dir" || echo "YouTube upload FAILED"
  else
    echo "Skipping YouTube (no YT_REFRESH_TOKEN in .env)"
  fi
  if grep -qE '^IG_ACCESS_TOKEN=.+' "$PIPELINE/.env"; then
    "$PY" "$PIPELINE/upload_instagram.py" "$dir" || echo "Instagram upload FAILED"
  else
    echo "Skipping Instagram (no IG_ACCESS_TOKEN in .env)"
  fi
  mkdir -p "$WORK/published"
  mv "$dir" "$WORK/published/" && echo "Archived to published/"
}

# ---- mode: post an existing dir ----
if [ "${1:-}" = "--post" ]; then
  [ -n "${2:-}" ] || { echo "usage: run.sh --post <dir>"; exit 1; }
  post_dir "$2"; exit $?
fi

# ---- build phase ----
SLUG_DIR="$WORK/queue/${DATE}"
i=2; while [ -e "$SLUG_DIR" ]; do SLUG_DIR="$WORK/queue/${DATE}-$i"; i=$((i+1)); done
mkdir -p "$SLUG_DIR"
echo "Building into: $SLUG_DIR"

# The headless build needs an authenticated Claude. An API key in .env is
# steadier for an unattended cron than the CLI's OAuth login (which expires).
AK=$(grep -E '^ANTHROPIC_API_KEY=.+' "$PIPELINE/.env" 2>/dev/null | head -1 | cut -d= -f2-)
[ -n "$AK" ] && export ANTHROPIC_API_KEY="$AK" && echo "Using ANTHROPIC_API_KEY from .env for the build."

PROMPT=$(sed "s|__SLUG_DIR__|$SLUG_DIR|g" "$PIPELINE/prompt.md")
echo "--- invoking Claude to build the short (this can take 20-60 min) ---"
"$CLAUDE" -p "$PROMPT" --permission-mode bypassPermissions 2>&1 || echo "claude exited non-zero"

if [ -f "$SLUG_DIR/ERROR.txt" ]; then
  echo "BUILD REPORTED AN ERROR:"; cat "$SLUG_DIR/ERROR.txt"; exit 1
fi
if [ ! -f "$SLUG_DIR/video.mp4" ]; then
  echo "BUILD PRODUCED NO video.mp4 — nothing to post. Dir: $SLUG_DIR"; exit 1
fi
echo "Build OK."

[ "${1:-}" = "--build-only" ] && { echo "--build-only: stopping before posting."; exit 0; }

post_dir "$SLUG_DIR"
echo "=== done $STAMP ==="
