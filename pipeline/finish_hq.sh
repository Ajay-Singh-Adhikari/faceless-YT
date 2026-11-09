#!/bin/bash
# finish_hq.sh — turn a rendered short into a high-resolution upload master.
#
# Why: YouTube & Instagram give higher-resolution uploads a much bigger bitrate and a better
# codec (VP9/AV1 instead of SD H.264), so the re-compressed video viewers see is noticeably
# sharper than a plain 1080p upload — even on a phone. We render natively at 1080 (a GPU-less
# Mac can't render true 4K in reasonable time), then export a crisp 2160×3840 master to upload.
#
#   ./finish_hq.sh <in.mp4> [out.mp4] [2160|1440] [preset]
#
# Defaults: target 2160 (true 4K vertical, 9:16), x264 preset "slow", CRF 17, light sharpen.
set -euo pipefail
IN="${1:?usage: finish_hq.sh <in.mp4> [out.mp4] [2160|1440] [preset]}"
TARGET="${3:-2160}"
PRESET="${4:-slow}"
case "$TARGET" in
  2160) W=2160; H=3840 ;;
  1440) W=1440; H=2560 ;;
  *) echo "target must be 2160 or 1440"; exit 2 ;;
esac
OUT="${2:-${IN%.*}-${TARGET}p.mp4}"
command -v ffmpeg >/dev/null || { echo "ffmpeg not found"; exit 1; }

ffmpeg -y -i "$IN" \
  -vf "scale=${W}:${H}:flags=lanczos,unsharp=5:5:0.6:3:3:0.3,format=yuv420p" \
  -c:v libx264 -profile:v high -preset "$PRESET" -crf 17 \
  -x264-params "keyint=48:min-keyint=48:scenecut=0" \
  -c:a aac -b:a 192k -movflags +faststart "$OUT"

echo "wrote: $OUT"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$OUT"
echo "size: $(du -h "$OUT" | cut -f1)"
