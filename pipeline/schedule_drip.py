#!/usr/bin/env python3
"""Drip-publish a built video the way the owner wants during a heavy-production run:

  - YouTube  : uploaded PRIVATE (no publishAt). The owner schedules it on YT himself.
  - Facebook : natively SCHEDULED for the next drip day, 09:00 IST.
  - Instagram: hosted + QUEUED for the GitHub Action on the next drip day (no IG schedule API).

One video per day: a tiny state file (pipeline/.drip-state.json) remembers the last day
assigned and advances by one each call, independent of the 2/day auto-poster slotplan.

  python3 schedule_drip.py <slug-dir> [--cleanup]

Slug dir needs video.mp4 and any of youtube.json / instagram.json / facebook.json
(each may set its own "video"/"cover"); a video-1080.mp4 next to it is reused for FB/IG.
"""
import json, os, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone

import common as c
import host_file
import upload_youtube
import upload_facebook

REPO = os.path.abspath(os.path.join(c.PIPELINE_DIR, os.pardir))
QUEUE = os.path.join(REPO, "queue")
STATE = os.path.join(c.PIPELINE_DIR, ".drip-state.json")
IST = timezone(timedelta(hours=5, minutes=30))


def next_day_slot():
    today = datetime.now(IST).date()
    last = None
    if os.path.exists(STATE):
        try:
            last = datetime.fromisoformat(json.load(open(STATE))["last"]).date()
        except Exception:
            last = None
    base = last if (last and last >= today) else today
    day = base + timedelta(days=1)
    return datetime(day.year, day.month, day.day, 9, 0, tzinfo=IST)


def _load(slug, name):
    p = os.path.join(slug, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def _sd(slug, video):
    sd = os.path.join(slug, "video-1080.mp4")
    return sd if os.path.exists(sd) else video


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    do_cleanup = "--cleanup" in sys.argv[1:]
    if len(args) != 1:
        c.die("usage: schedule_drip.py <slug-dir> [--cleanup]")
    slug = args[0]
    video = os.path.join(slug, "video.mp4")
    if not os.path.exists(video):
        c.die(f"no video.mp4 in {slug}")
    env = c.load_env()
    yt, ig, fb = _load(slug, "youtube.json"), _load(slug, "instagram.json"), _load(slug, "facebook.json")
    slot = next_day_slot()
    slot_iso = slot.astimezone(timezone.utc).isoformat()
    when = slot.strftime("%a %d %b %Y, 09:00 IST")
    results = {}

    # YouTube — PRIVATE, no scheduling (owner schedules on YT himself).
    if yt:
        try:
            pkg = c.load_package(slug, "youtube.json")
            pkg["privacy"] = "private"
            pkg.pop("publish_at", None)
            results["youtube"] = upload_youtube.upload(env, pkg)
            c.log(f"YouTube uploaded PRIVATE: {results['youtube']}")
        except (SystemExit, Exception) as e:
            results["youtube"] = f"FAILED ({e})"
            c.log(f"YouTube PRIVATE upload FAILED: {e}")

    sd = _sd(slug, video) if (fb or ig) else None

    # Host the (1080p) file ONCE: FB pulls it server-side via file_url (avoids the single-shot
    # multipart "Video Upload Time Out", FB err 390/1363030) and IG reuses the same URL.
    hosted_url = None
    if (fb or ig) and sd:
        try:
            os.environ.setdefault("HOST_PROVIDER", "cloudinary")
            hosted_url = host_file.host(sd)
            c.log(f"Hosted video once: {hosted_url}")
        except SystemExit as e:
            c.log(f"Video hosting failed ({e}); FB will fall back to direct upload")

    # Facebook — native scheduled for the drip day (pull-from-url when hosted).
    if fb:
        try:
            pkg = c.load_package(slug, "facebook.json")
            if sd:
                pkg["_video_path"] = sd
            if hosted_url:
                pkg["file_url"] = hosted_url
            pkg["scheduled_publish_time"] = int(slot.timestamp())
            results["facebook"] = upload_facebook.publish(env, pkg)
            c.log(f"Facebook scheduled {when}: {results['facebook']}")
        except (SystemExit, Exception) as e:
            results["facebook"] = f"FAILED ({e})"
            c.log(f"Facebook scheduling FAILED: {e}")

    # Instagram — host + queue for the drip day (GitHub Action posts when due).
    if ig:
        try:
            os.environ.setdefault("HOST_PROVIDER", "cloudinary")
            ig["video_url"] = hosted_url or host_file.host(sd or video)
            cover = os.path.join(slug, ig.get("cover", "cover.jpg"))
            if os.path.exists(cover):
                try:
                    ig["cover_url"] = host_file.host(cover, "image")
                except SystemExit as e:
                    c.log(f"IG cover hosting failed ({e}); using thumb_offset")
            ig.setdefault("thumb_offset", 2000)
            drip = os.path.expanduser("~/yt-auto/ig-drip")
            os.makedirs(drip, exist_ok=True)
            stamp = time.strftime("%Y%m%d-%H%M%S")
            entry = {"created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "scheduled_for": slot_iso,
                     "video_url": ig["video_url"], "instagram": ig}
            with open(os.path.join(drip, f"{stamp}.json"), "w", encoding="utf-8") as f:
                json.dump(entry, f, indent=2, ensure_ascii=False)
            results["instagram"] = f"drip-queued for {when}"
            c.log(f"Instagram drip-queued (local) for {when}.")
        except (SystemExit, Exception) as e:
            results["instagram"] = f"FAILED ({e})"
            c.log(f"Instagram queueing FAILED: {e}")

    # advance the drip day only if something got scheduled on FB/IG
    if fb or ig:
        json.dump({"last": slot.date().isoformat()}, open(STATE, "w"))

    if do_cleanup:
        pm = os.path.join(slug, ".project")
        if os.path.exists(pm):
            p = open(pm, encoding="utf-8").read().strip()
            if p and os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
        shutil.rmtree(slug, ignore_errors=True)

    print(json.dumps({"when": when, "results": results}, ensure_ascii=False))


if __name__ == "__main__":
    main()
