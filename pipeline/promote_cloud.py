#!/usr/bin/env python3
"""promote_cloud.py — publish a REVIEWED pending short to YT/IG/FB (cloud, armed only).

The DISARMED publish leg of the cloud bridge. Takes pending/<id>.json (written by
stage_cloud.py), downloads the hosted media, and runs the proven uploaders:
  - YouTube   <- 4K master  (resumable; native-scheduled with --schedule, else public now)
  - Facebook  <- 1080p copy (native-scheduled with --schedule, else published now)
  - Instagram <- 1080p hosted URL (published now; IG has no scheduling API)

This ACTUALLY PUBLISHES to live accounts. It must only ever run from the arm-publish
workflow, which refuses to run unless the owner types the confirmation. Never wire it to
a schedule/cron.

  python3 -u pipeline/promote_cloud.py pending/<id>.json [--schedule]
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c          # noqa: E402
import slotplan             # noqa: E402
import upload_youtube       # noqa: E402
import upload_facebook      # noqa: E402
import upload_instagram     # noqa: E402

WORK = Path(".postjob")


def fetch(url, dst):
    urllib.request.urlretrieve(url, dst)
    return dst


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    schedule = "--schedule" in sys.argv[1:]
    if len(args) != 1:
        c.die("usage: promote_cloud.py pending/<id>.json [--schedule]")
    entry = json.loads(Path(args[0]).read_text())
    env = c.load_env()

    WORK.mkdir(exist_ok=True)
    v4 = fetch(entry["video_url"], WORK / "video.mp4")
    vsd = fetch(entry.get("video_url_sd") or entry["video_url"], WORK / "video-1080.mp4")
    cover = None
    if entry.get("cover_url"):
        try:
            cover = fetch(entry["cover_url"], WORK / "cover.jpg")
        except Exception as e:
            c.log(f"cover fetch failed ({e}); continuing without a hosted cover")

    slot_dt = None
    if schedule:
        slot_iso = slotplan.next_free_slot(now=datetime.now(timezone.utc) + timedelta(minutes=15))
        slot_dt = datetime.fromisoformat(slot_iso)
        c.log(f"scheduling for slot {slotplan._fmt(slot_iso)}")

    results = {}

    if entry.get("youtube"):
        try:
            pkg = dict(entry["youtube"])
            pkg["_video_path"] = str(v4)
            if cover:
                pkg["_cover_path"] = str(cover)
            if slot_dt:
                pkg["publish_at"] = slot_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            results["youtube"] = upload_youtube.upload(env, pkg)
            c.log(f"YouTube: {results['youtube']}")
        except SystemExit as e:
            results["youtube"] = f"FAILED ({e})"
            c.log(f"YouTube FAILED: {e}")

    if entry.get("facebook"):
        try:
            pkg = dict(entry["facebook"])
            pkg["_video_path"] = str(vsd)
            if cover:
                pkg["_cover_path"] = str(cover)
            if slot_dt:
                pkg["scheduled_publish_time"] = int(slot_dt.timestamp())
            results["facebook"] = upload_facebook.publish(env, pkg)
            c.log(f"Facebook: {results['facebook']}")
        except SystemExit as e:
            results["facebook"] = f"FAILED ({e})"
            c.log(f"Facebook FAILED: {e}")

    if entry.get("instagram"):
        try:
            pkg = dict(entry["instagram"])
            pkg["video_url"] = entry.get("video_url_sd") or entry["video_url"]
            if entry.get("cover_url"):
                pkg["cover_url"] = entry["cover_url"]
            results["instagram"] = upload_instagram.publish(env, pkg)
            c.log(f"Instagram: {results['instagram']}")
        except SystemExit as e:
            results["instagram"] = f"FAILED ({e})"
            c.log(f"Instagram FAILED: {e}")

    print(json.dumps({"results": results}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
