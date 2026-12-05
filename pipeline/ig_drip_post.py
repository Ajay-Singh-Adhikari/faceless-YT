#!/usr/bin/env python3
"""Post the oldest DUE Instagram drip entry — one per run (run daily by launchd).

Entries live in ~/yt-auto/ig-drip/*.json (written by schedule_drip.py). Each carries a
permanent Cloudinary video_url + the instagram package + a scheduled_for (UTC ISO).
Posts the single oldest entry whose scheduled_for <= now, then moves it to posted/.
"""
import glob
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c
import upload_instagram

DRIP = os.path.expanduser("~/yt-auto/ig-drip")
POSTED = os.path.join(DRIP, "posted")


def main():
    os.makedirs(POSTED, exist_ok=True)
    now = datetime.now(timezone.utc)
    for fp in sorted(glob.glob(os.path.join(DRIP, "*.json"))):
        try:
            e = json.load(open(fp, encoding="utf-8"))
            if datetime.fromisoformat(e["scheduled_for"]) > now:
                continue  # not due yet
        except Exception as ex:
            print("skip bad entry", fp, ex)
            continue
        env = c.load_env()
        pkg = dict(e["instagram"])
        pkg["video_url"] = e["video_url"]
        try:
            url = upload_instagram.publish(env, pkg)
            print("POSTED", os.path.basename(fp), "->", url)
            os.rename(fp, os.path.join(POSTED, os.path.basename(fp)))
        except SystemExit as ex:
            print("FAILED", os.path.basename(fp), ex)
        return  # exactly ONE per run => 1 per day
    print("nothing due")


if __name__ == "__main__":
    main()
