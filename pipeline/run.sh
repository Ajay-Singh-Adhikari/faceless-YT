#!/bin/bash
# yt-auto runner. Fired by launchd at 9am and 5pm (two videos/day), or run by hand.
#
#   ./run.sh                 learn (once/day) -> build today's short -> schedule it IF armed
#   ./run.sh --build-only    build only, never schedule (safe test of the maker)
#   ./run.sh --no-analyze    skip the learn phase for this run
#   ./run.sh --post <dir>    skip building; schedule an existing staged <dir> for posting
#   ./run.sh --analyze-only  run only the learn phase (update docs from past performance)
#
# "Posting" now means SCHEDULING: the video is queued for the next free 9am/5pm IST
# slot and published by the post.yml GitHub Action — nothing goes public immediately.
# Scheduling only happens when .env has  PIPELINE_ARMED=yes.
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

# Schedule, don't post immediately: enqueue.py hosts the video, assigns it the next
# free 9am/5pm IST slot, and pushes a small queue entry to git. The post.yml GitHub
# Action publishes it (YouTube + Instagram + Facebook) when that slot arrives — so
# N videos fill the next ceil(N/2) days instead of all going public right now.
# enqueue --cleanup then deletes the local build (video lives on the host + git).
post_dir() {
  local dir="$1"
  [ -f "$dir/video.mp4" ] || { echo "ABORT: $dir has no video.mp4"; return 1; }
  if [ ! -f "$dir/youtube.json" ] && [ ! -f "$dir/instagram.json" ] && [ ! -f "$dir/facebook.json" ]; then
    echo "ABORT: $dir has no youtube.json / instagram.json / facebook.json"; return 1
  fi
  # Composed text-forward cover (packaging.md §3). Best-effort: never aborts posting — it keeps an
  # existing cover.jpg or falls back to a frame if it can't compose. Uses a clean plate if present.
  echo "--- composing cover (make_cover engine) ---"
  "$PY" "$PIPELINE/compose_cover.py" "$dir" || echo "compose_cover non-fatal error (continuing)"
  # Playback-integrity gate: never schedule a file with a frozen tail / dropped audio / truncation.
  if ! bash "$PIPELINE/qa_integrity.sh" "$dir/video.mp4"; then
    echo "ABORT: $dir/video.mp4 failed the integrity gate — NOT scheduling. Re-render and retry."; return 1
  fi
  if ! is_armed; then
    echo "NOT ARMED (PIPELINE_ARMED!=yes). Built video is staged at: $dir"
    echo "Review it, then set PIPELINE_ARMED=yes in .env to enable scheduling."
    return 0
  fi
  echo "--- scheduling $dir for the next free 9am/5pm IST slot ---"
  "$PY" "$PIPELINE/enqueue.py" "$dir" --cleanup || { echo "Enqueue FAILED"; return 1; }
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
