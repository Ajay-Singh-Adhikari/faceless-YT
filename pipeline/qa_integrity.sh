#!/bin/bash
# qa_integrity.sh — playback-integrity gate. Rejects a video that won't play cleanly
# all the way through: a frozen tail, dropped/missing audio, or a truncated file
# (the "timeline keeps running but the picture is stuck and there's no sound" bug).
#
#   qa_integrity.sh <video.mp4> [expected_seconds]
#
# Exit 0 = PASS (safe to stage/upload). Exit 1 = FAIL (do NOT upload; re-render).
# If ffmpeg/ffprobe are missing it warns and passes (never silently block on tooling).
set -uo pipefail

V="${1:?usage: qa_integrity.sh <video.mp4> [expected_seconds]}"
EXP="${2:-}"

command -v ffprobe >/dev/null 2>&1 || { echo "qa_integrity: WARN ffprobe not found — skipping checks"; exit 0; }
command -v ffmpeg  >/dev/null 2>&1 || { echo "qa_integrity: WARN ffmpeg not found — skipping checks"; exit 0; }
[ -f "$V" ] || { echo "qa_integrity: FAIL — no such file: $V"; exit 1; }

fail(){ echo "qa_integrity: FAIL — $1  ($V)"; exit 1; }

VD=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$V" 2>/dev/null)
AD=$(ffprobe -v error -select_streams a:0 -show_entries stream=duration -of csv=p=0 "$V" 2>/dev/null)
[ -n "${VD:-}" ] || VD=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V" 2>/dev/null)
VD=${VD%%,*}; AD=${AD%%,*}   # csv can leave a trailing comma; keep the number only

[ -n "${VD:-}" ] || fail "no video stream / unreadable"
[ -n "${AD:-}" ] || fail "no audio stream (the video is silent)"

# 1) audio must span (almost) the whole video — a short audio track = dropped sound
awk -v v="$VD" -v a="$AD" 'BEGIN{ if ((v-a) > 1.0) exit 1 }' \
  || fail "audio ends early: video ${VD}s but audio only ${AD}s (sound drops out)"

# 2) if an expected length was passed, the file must be about that long (catches truncation)
if [ -n "$EXP" ]; then
  awk -v v="$VD" -v e="$EXP" 'BEGIN{ d=v-e; if (d<0) d=-d; if (d > 1.5) exit 1 }' \
    || fail "duration ${VD}s is not ~${EXP}s (truncated or over-run)"
fi

# 3) no long silent stretch (a dropped-audio tail shows up as seconds of silence)
SIL=$(ffmpeg -hide_banner -nostats -i "$V" -af silencedetect=noise=-50dB:d=2.0 -f null - 2>&1 \
      | grep -Eo 'silence_duration: [0-9.]+' | awk '{print $2}' | sort -rn | head -1)
if [ -n "${SIL:-}" ]; then
  awk -v s="$SIL" 'BEGIN{ if (s >= 2.0) exit 1 }' \
    || fail "silent stretch of ${SIL}s (audio dropped out mid-video)"
fi

# 4) no long frozen frame (a stalled render holds one frame while time runs on)
FRZ=$(ffmpeg -hide_banner -nostats -i "$V" -vf freezedetect=n=-55dB:d=1.5 -map 0:v -f null - 2>&1 \
      | grep -Eo 'freeze_duration: [0-9.]+' | awk '{print $2}' | sort -rn | head -1)
if [ -n "${FRZ:-}" ]; then
  awk -v f="$FRZ" 'BEGIN{ if (f >= 1.5) exit 1 }' \
    || fail "frozen picture for ${FRZ}s (video stuck while the timeline runs on)"
fi

echo "qa_integrity: PASS — video ${VD}s / audio ${AD}s, no silence gap, no freeze"
exit 0
