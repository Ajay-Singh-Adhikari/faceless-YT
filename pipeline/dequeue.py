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
import urllib.request

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
QUEUE = os.path.join(REPO, "queue")
WORK = os.path.join(REPO, ".postjob")


def out(key, val):
    print(f"{key}={val}")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a", encoding="utf-8") as f:
            f.write(f"{key}={val}\n")


def main():
    files = sorted(glob.glob(os.path.join(QUEUE, "*.json")))
    if not files:
        out("HASJOB", "no")
        return
    qf = files[0]
    entry = json.load(open(qf, encoding="utf-8"))
    url = entry["video_url"]
    os.makedirs(WORK, exist_ok=True)
    urllib.request.urlretrieve(url, os.path.join(WORK, "video.mp4"))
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
