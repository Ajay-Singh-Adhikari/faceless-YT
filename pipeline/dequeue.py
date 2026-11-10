#!/usr/bin/env python3
"""GitHub Actions side: materialize the OLDEST queued video for the uploaders.

Reads the oldest `queue/*.json`, downloads its video to `.postjob/video.mp4`,
and writes `youtube.json` / `instagram.json` / `facebook.json` next to it so the
existing uploaders can post it. Emits GitHub Actions outputs:
  HASJOB=yes|no, WORKDIR=<dir>, QUEUEFILE=<repo-relative queue json>
"""
import glob
import json
import os
import shutil
import subprocess
import urllib.request
import slotplan

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
QUEUE = os.path.join(REPO, "queue")
WORK = os.path.join(REPO, ".postjob")
GATE = os.path.join(os.path.dirname(__file__), "qa_integrity.sh")


def integrity_ok(video):
    """Reject a frozen-tail / dropped-audio / truncated file before it is published.
    Fail-safe: if the gate script or ffmpeg is unavailable, don't block."""
    if not (os.path.exists(GATE) and shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("qa_integrity: WARN gate or ffmpeg unavailable — skipping")
        return True
    return subprocess.run(["bash", GATE, video]).returncode == 0


def out(key, val):
    print(f"{key}={val}")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a", encoding="utf-8") as f:
            f.write(f"{key}={val}\n")


def main():
    # Oldest entry whose scheduled slot has arrived. Entries scheduled for a future
    # 9am/5pm slot are left alone, so each run posts at most one due video.
    files = sorted(glob.glob(os.path.join(QUEUE, "*.json")))
    qf, entry = None, None
    for f in files:
        try:
            e = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if slotplan.is_due(e.get("scheduled_for")):
            qf, entry = f, e
            break
    if entry is None:
        out("HASJOB", "no")
        return
    url = entry["video_url"]
    os.makedirs(WORK, exist_ok=True)
    vpath = os.path.join(WORK, "video.mp4")
    urllib.request.urlretrieve(url, vpath)
    if not integrity_ok(vpath):
        raise SystemExit("dequeue: video failed the integrity gate (frozen/silent/truncated) — not publishing")
    for name, key in (("youtube.json", "youtube"), ("instagram.json", "instagram"), ("facebook.json", "facebook")):
        data = entry.get(key)
        if not data:
            continue
        if key == "instagram":
            data.setdefault("video_url", url)
        with open(os.path.join(WORK, name), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    out("HASJOB", "yes")
    out("WORKDIR", WORK)
    out("QUEUEFILE", os.path.relpath(qf, REPO))


if __name__ == "__main__":
    main()
