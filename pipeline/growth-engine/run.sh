#!/bin/bash
# growth-engine runner — the DETERMINISTIC half of the loop.
#   bash run.sh            collect competitor Shorts -> rank by multiple-over-median -> score ideas
#   bash run.sh --min 2.0  pass a higher outlier threshold to rank.py
#
# This does the data: scrape + rank + score. The CREATIVE half (read the winners, write fresh
# candidate ideas into ideas.json, refresh the playbook + board, commit/push) is driven by the
# /yt-growth-engine skill, which calls this script first. Nothing here posts to any platform.
set -uo pipefail
export PATH="/opt/homebrew/bin:$HOME/.nvm/versions/node/v22.23.1/bin:$PATH"
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-python3}"

echo "=== growth-engine: collecting competitor Shorts (channels.json) ==="
"$PY" "$HERE/collect.py" "$@" 2>&1 | grep -vE '^$' || true

echo ""
echo "=== ranking by multiple-over-own-median ==="
"$PY" "$HERE/rank.py" "$@"

echo "=== scoring the candidate idea bank (ideas.json) ==="
"$PY" "$HERE/score.py"

echo "Done. Winners -> ranked.json ; scored ideas -> ranked-ideas.json"
echo "Next (skill does this): fold winners into ideas.json + viral-playbook.md + board.html, then commit/push."
