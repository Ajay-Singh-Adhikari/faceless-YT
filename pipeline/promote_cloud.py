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


def gh_download(tag, asset, dst):
    """Download a release asset WITH the repo token (works on private repos). Needs GH_TOKEN."""
    import subprocess
    subprocess.run(["gh", "release", "download", tag, "-p", asset, "-O", str(dst), "--clobber"],
                   check=True)
    return dst


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    schedule = "--schedule" in sys.argv[1:]
    if len(args) != 1:
        c.die("usage: promote_cloud.py pending/<id>.json [--schedule]")
    entry = json.loads(Path(args[0]).read_text())
    env = c.load_env()

    WORK.mkdir(exist_ok=True)
    assets = entry.get("assets") or {}
    if assets.get("host") == "gh_release":
        # private-repo assets: fetch WITH the repo token (anonymous URLs 404).
        tag = assets["tag"]
        v4 = gh_download(tag, assets["a4k"], WORK / "video.mp4")
        vsd = gh_download(tag, assets["a1080"], WORK / "video-1080.mp4")
        cover = None
        if assets.get("acover"):
            try:
                cover = gh_download(tag, assets["acover"], WORK / "cover.jpg")
            except Exception as e:
                c.log(f"cover download failed ({e}); continuing without a cover")
    else:
        v4 = fetch(entry["video_url"], WORK / "video.mp4")
        vsd = fetch(entry.get("video_url_sd") or entry["video_url"], WORK / "video-1080.mp4")
        cover = None
        if entry.get("cover_url"):
            try:
                cover = fetch(entry["cover_url"], WORK / "cover.jpg")
            except Exception as e:
                c.log(f"cover fetch failed ({e}); continuing without a hosted cover")

    # Instagram pulls its URL anonymously, so a private-repo asset won't work for IG.
    # Resolve a PUBLIC url for IG: use the staged public url if it already is one, else
    # host the 1080p copy publicly now (Cloudinary, $0) if creds are present.
    ig_url = entry.get("video_url_sd") if assets.get("host") != "gh_release" else None
    ig_cover = entry.get("cover_url") if assets.get("host") != "gh_release" else None
    if entry.get("instagram") and assets.get("host") == "gh_release":
        if env.get("CLOUDINARY_CLOUD_NAME") and env.get("CLOUDINARY_UPLOAD_PRESET"):
            import host_file
            os.environ["HOST_PROVIDER"] = "cloudinary"
            try:
                c.log("hosting 1080p publicly for Instagram (Cloudinary)...")
                ig_url = host_file.host(str(vsd))
                if cover:
                    ig_cover = host_file.host(str(cover), "image")
            except SystemExit as e:
                c.log(f"IG public host failed ({e})")
                ig_url = None

    slot_dt = None
    if schedule:
        slot_iso = slotplan.next_free_slot(now=datetime.now(timezone.utc) + timedelta(minutes=15))
        slot_dt = datetime.fromisoformat(slot_iso)
        c.log(f"scheduling for slot {slotplan._fmt(slot_iso)}")

    results = {}
    # double-post guard: a platform already in entry["posted"] is NEVER posted again
    # (safe retries + the autonomous loop can never duplicate a post).
    posted = entry.get("posted") if isinstance(entry.get("posted"), dict) else {}

    if entry.get("youtube"):
        if "youtube" in posted:
            results["youtube"] = f"ALREADY POSTED ({posted['youtube']})"
            c.log(results["youtube"])
        else:
            try:
                pkg = dict(entry["youtube"])
                pkg["_video_path"] = str(v4)
                if cover:
                    pkg["_cover_path"] = str(cover)
                if slot_dt:
                    pkg["publish_at"] = slot_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                results["youtube"] = upload_youtube.upload(env, pkg)
                posted["youtube"] = results["youtube"]
                c.log(f"YouTube: {results['youtube']}")
            except SystemExit as e:
                results["youtube"] = f"FAILED ({e})"
                c.log(f"YouTube FAILED: {e}")

    if entry.get("facebook"):
        if "facebook" in posted:
            results["facebook"] = f"ALREADY POSTED ({posted['facebook']})"
            c.log(results["facebook"])
        else:
            try:
                pkg = dict(entry["facebook"])
                pkg["_video_path"] = str(vsd)
                if cover:
                    pkg["_cover_path"] = str(cover)
                if slot_dt:
                    pkg["scheduled_publish_time"] = int(slot_dt.timestamp())
                results["facebook"] = upload_facebook.publish(env, pkg)
                posted["facebook"] = results["facebook"]
                c.log(f"Facebook: {results['facebook']}")
            except SystemExit as e:
                results["facebook"] = f"FAILED ({e})"
                c.log(f"Facebook FAILED: {e}")

    if entry.get("instagram"):
        if "instagram" in posted:
            results["instagram"] = f"ALREADY POSTED ({posted['instagram']})"
            c.log(results["instagram"])
        elif not ig_url:
            results["instagram"] = ("SKIPPED — no PUBLIC url for Instagram (repo is private). "
                                    "Add CLOUDINARY_CLOUD_NAME + CLOUDINARY_UPLOAD_PRESET secrets, "
                                    "or make the repo public.")
            c.log(results["instagram"])
        else:
            try:
                pkg = dict(entry["instagram"])
                pkg["video_url"] = ig_url
                if ig_cover:
                    pkg["cover_url"] = ig_cover
                results["instagram"] = upload_instagram.publish(env, pkg)
                posted["instagram"] = results["instagram"]
                c.log(f"Instagram: {results['instagram']}")
            except SystemExit as e:
                results["instagram"] = f"FAILED ({e})"
                c.log(f"Instagram FAILED: {e}")

    # persist the posted-state back to the entry so a later run can't double-post.
    entry["posted"] = posted
    try:
        Path(args[0]).write_text(json.dumps(entry, ensure_ascii=False, indent=2))
    except Exception as e:
        c.log(f"WARN could not persist posted-state: {e}")

    print(json.dumps({"results": results}, ensure_ascii=False))
    # YouTube is the priority channel. FB/IG are best-effort: if their tokens are dead the
    # post is skipped and IGNORED (never fails the run). Only a YouTube failure fails the run,
    # so it gets attention; FB/IG failures are logged and tolerated.
    yt = str(results.get("youtube", ""))
    if entry.get("youtube") and yt.startswith("FAILED"):
        c.log("YouTube (primary channel) failed — failing the run so it gets attention.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
