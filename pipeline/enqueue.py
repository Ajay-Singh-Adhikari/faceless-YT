#!/usr/bin/env python3
"""Schedule a built video for the next free 9am/5pm IST slot.

    python3 enqueue.py <slug-dir> [--cleanup]

YouTube and Facebook are scheduled NATIVELY ON THE PLATFORM — the video is uploaded
now with a future publish time, so the platform publishes it at the slot and nothing
else is needed (no queue, no GitHub Action). Instagram has NO scheduling API, so it is
the one platform queued for the tiny GitHub Action to post at the slot.

The Mac must be on now (to upload YT + FB); after that the platforms publish on their
own and GitHub posts Instagram at the slot — your Mac can be off then.

Needs a built slug dir with video.mp4 and any of youtube.json / instagram.json /
facebook.json. Only Instagram's small JSON goes in git; its video lives on Cloudinary.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import common as c
import host_file
import slotplan
import upload_youtube
import upload_facebook

REPO = os.path.abspath(os.path.join(c.PIPELINE_DIR, os.pardir))
QUEUE = os.path.join(REPO, "queue")


def _load(slug, name):
    p = os.path.join(slug, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def _cleanup(slug):
    """Remove the local build so nothing piles up on the Mac. Also removes the
    faceless-shorts project dir if the build recorded its path in <slug>/.project."""
    proj_marker = os.path.join(slug, ".project")
    targets = []
    if os.path.exists(proj_marker):
        p = open(proj_marker, encoding="utf-8").read().strip()
        if p and os.path.isdir(p):
            targets.append(p)
    targets.append(slug)
    for t in targets:
        try:
            shutil.rmtree(t)
            c.log(f"Cleaned up local files: {t}")
        except Exception as e:
            c.log(f"Could not remove {t}: {e}")


def _vid_width(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width", "-of", "csv=p=0", path],
            capture_output=True, text=True).stdout.strip()
        return int((out or "0").split(",")[0] or 0)
    except Exception:
        return 0


def _ensure_sd(slug, src):
    """Return a <=1080-wide copy of src for Facebook + Instagram hosting.
    Native-4K masters (2160 wide) 413 on Cloudinary and break FB's single-shot
    upload (see the 4k-breaks-fb-ig-hosting lesson) — only YouTube's resumable
    upload handles them, so YT keeps the 4K master and FB/IG get this 1080p copy.
    Reuses an existing valid video-1080.mp4; falls back to src if downscaling fails."""
    if _vid_width(src) <= 1080:
        return src
    sd = os.path.join(slug, "video-1080.mp4")
    if os.path.exists(sd) and 0 < _vid_width(sd) <= 1080:
        return sd
    c.log(f"Downscaling to 1080p for FB/IG (4K master stays on YouTube): {sd}")
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", src, "-vf", "scale=1080:1920",
         "-c:v", "libx264", "-crf", "20", "-preset", "fast",
         "-c:a", "aac", "-b:a", "128k", sd],
        capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(sd):
        c.log(f"1080p downscale failed (rc={r.returncode}); using original for FB/IG")
        return src
    return sd


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    do_cleanup = "--cleanup" in sys.argv[1:]
    if len(args) != 1:
        c.die("usage: enqueue.py <slug-dir> [--cleanup]")
    slug = args[0]
    video = os.path.join(slug, "video.mp4")
    if not os.path.exists(video):
        c.die(f"no video.mp4 in {slug}")
    yt, ig, fb = _load(slug, "youtube.json"), _load(slug, "instagram.json"), _load(slug, "facebook.json")
    if not (yt or ig or fb):
        c.die("no youtube.json / instagram.json / facebook.json to post in " + slug)

    env = c.load_env()
    # Pick a slot at least ~15 min out (Facebook needs >=10 min; gives YouTube margin too).
    slot_iso = slotplan.next_free_slot(now=datetime.now(timezone.utc) + timedelta(minutes=15))
    slot_dt = datetime.fromisoformat(slot_iso)
    when = slotplan._fmt(slot_iso)
    results = {}

    # YouTube — native scheduled: upload private now, publishAt the slot (UTC RFC3339).
    if yt:
        try:
            pkg = c.load_package(slug, "youtube.json")
            pkg["publish_at"] = slot_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            results["youtube"] = upload_youtube.upload(env, pkg)
            c.log(f"YouTube scheduled for {when}: {results['youtube']}")
        except SystemExit as e:
            results["youtube"] = f"FAILED ({e})"
            c.log(f"YouTube scheduling FAILED: {e}")

    # Facebook + Instagram can't take the 4K master — host/upload a 1080p copy (YT kept the 4K).
    sd_media = _ensure_sd(slug, video) if (fb or ig) else None

    # Facebook — native scheduled: upload unpublished now, scheduled_publish_time the slot.
    if fb:
        try:
            pkg = c.load_package(slug, "facebook.json")
            if sd_media:
                pkg["_video_path"] = sd_media
            pkg["scheduled_publish_time"] = int(slot_dt.timestamp())
            results["facebook"] = upload_facebook.publish(env, pkg)
            c.log(f"Facebook scheduled for {when}: {results['facebook']}")
        except SystemExit as e:
            results["facebook"] = f"FAILED ({e})"
            c.log(f"Facebook scheduling FAILED: {e}")

    # Instagram — no scheduling API: host the file + queue it for the 9/5 GitHub Action.
    if ig:
        os.environ.setdefault("HOST_PROVIDER", "cloudinary")  # permanent public URL
        c.log("Hosting video for the Instagram queue (permanent public URL)...")
        ig["video_url"] = host_file.host(sd_media or video)
        # Cover: host the picked frame so the Reel shows it, not Instagram's default
        # frame-0 (our black fade-in frame). thumb_offset is a fallback if hosting fails.
        cover_path = os.path.join(slug, ig.get("cover", "cover.jpg"))
        if os.path.exists(cover_path):
            try:
                c.log("Hosting Instagram cover image...")
                ig["cover_url"] = host_file.host(cover_path, "image")
            except SystemExit as e:
                c.log(f"Instagram cover hosting failed ({e}); falling back to thumb_offset")
        ig.setdefault("thumb_offset", 2000)  # ms into the clip; never frame 0 (black)
        os.makedirs(QUEUE, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        entry = {"created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "scheduled_for": slot_iso,
                 "video_url": ig["video_url"], "instagram": ig}
        qf = os.path.join(QUEUE, f"{stamp}.json")
        with open(qf, "w", encoding="utf-8") as f:
            json.dump(entry, f, indent=2, ensure_ascii=False)
        rel = os.path.relpath(qf, REPO)
        subprocess.run(["git", "-C", REPO, "add", rel], check=True)
        subprocess.run(["git", "-C", REPO, "commit", "-m", f"Queue Instagram for {when} ({stamp})"], check=True)
        for i in range(3):
            if subprocess.run(["git", "-C", REPO, "push", "origin", "main"]).returncode == 0:
                break
            subprocess.run(["git", "-C", REPO, "pull", "--rebase", "--autostash", "origin", "main"])
        results["instagram"] = f"queued for {when} (GitHub Action posts it)"
        c.log(f"Instagram queued for {when}.")

    if do_cleanup:
        _cleanup(slug)
    print(json.dumps({"scheduled_for": slot_iso, "when": when, "results": results}, ensure_ascii=False))


if __name__ == "__main__":
    main()
