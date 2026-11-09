#!/usr/bin/env python3
"""Queue a built video for scheduled posting by GitHub Actions (run on your Mac).

    python3 enqueue.py <queue/slug-dir>

Hosts video.mp4 on a permanent public URL (Cloudinary — set HOST_PROVIDER=cloudinary
in .env), then writes a small queue entry (JSON: video URL + per-platform metadata)
into the repo's `queue/` folder and commits + pushes it to main. The scheduled
workflow (.github/workflows/post.yml) later posts the OLDEST queued entry to
YouTube + Instagram + Facebook at 9am / 5pm IST — your Mac can be off by then.

Only the small JSON goes in git; the video lives on the public host, so the repo
stays light. Requires: a built slug dir with video.mp4 and at least one of
youtube.json / instagram.json / facebook.json.
"""
import json
import os
import subprocess
import sys
import time
import common as c
import host_file

REPO = os.path.abspath(os.path.join(c.PIPELINE_DIR, os.pardir))
QUEUE = os.path.join(REPO, "queue")


def _load(slug, name):
    p = os.path.join(slug, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def main():
    if len(sys.argv) != 2:
        c.die("usage: enqueue.py <slug-dir>")
    slug = sys.argv[1]
    video = os.path.join(slug, "video.mp4")
    if not os.path.exists(video):
        c.die(f"no video.mp4 in {slug}")
    yt, ig, fb = _load(slug, "youtube.json"), _load(slug, "instagram.json"), _load(slug, "facebook.json")
    if not (yt or ig or fb):
        c.die("no youtube.json / instagram.json / facebook.json to post in " + slug)

    os.environ.setdefault("HOST_PROVIDER", "cloudinary")  # permanent public URL for the queue
    c.log("Hosting the video for the queue (permanent public URL)...")
    url = host_file.host(video)
    if ig is not None:
        ig["video_url"] = url  # Instagram posts straight from this URL (no re-upload in CI)

    os.makedirs(QUEUE, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    entry = {"created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "video_url": url,
             "youtube": yt, "instagram": ig, "facebook": fb}
    qf = os.path.join(QUEUE, f"{stamp}.json")
    with open(qf, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2, ensure_ascii=False)
    c.log(f"Queued -> {qf}")

    rel = os.path.relpath(qf, REPO)
    subprocess.run(["git", "-C", REPO, "add", rel], check=True)
    subprocess.run(["git", "-C", REPO, "commit", "-m", f"Queue video for scheduled posting ({stamp})"], check=True)
    subprocess.run(["git", "-C", REPO, "push", "origin", "main"], check=True)
    c.log("Pushed. GitHub Actions will post this at the next 9am/5pm IST slot.")
    print(qf)


if __name__ == "__main__":
    main()
