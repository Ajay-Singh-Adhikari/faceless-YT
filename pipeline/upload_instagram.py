#!/usr/bin/env python3
"""Publish one Reel to Instagram via the Instagram Graph API.

    python3 upload_instagram.py <queue/slug-dir>

Flow (per Meta's docs):
  1. host video.mp4 at a public URL (host_file.py)
  2. POST /{IG_USER_ID}/media   (media_type=REELS, video_url, caption) -> container id
  3. poll /{container_id}?fields=status_code until FINISHED  (Reels need processing)
  4. POST /{IG_USER_ID}/media_publish  (creation_id) -> published media id

NOTE: Instagram has no "private"/draft publish via API. A published Reel is
PUBLIC immediately. There is no undo except deleting it afterwards.

Needs in .env:  IG_USER_ID, IG_ACCESS_TOKEN   (long-lived token with
                instagram_basic + instagram_content_publish; the IG account
                must be Business/Creator and linked to a Facebook Page.)
"""
import sys
import time
import common as c
import host_file

GRAPH = "https://graph.facebook.com/v21.0"


def publish(env, pkg):
    ig_user, token = c.require(env, "IG_USER_ID", "IG_ACCESS_TOKEN")

    caption = pkg.get("caption")
    if not caption:
        tags = pkg.get("hashtags") or []
        caption = " ".join(tags)
    caption = (caption or "").strip()[:2200]

    # If the caller already hosted the file (e.g. the scheduled-posting queue), reuse that
    # public URL instead of uploading it again; otherwise host the local file now.
    video_url = pkg.get("video_url") or host_file.host(pkg["_video_path"])

    # 2. create the media container
    # Cover/thumbnail: use cover_url (a hosted image) if present, else thumb_offset (ms into
    # the clip). Without either, Instagram defaults to frame 0 — our black fade-in frame,
    # which is why Reels covers were showing a black screen. (Meta: cover_url wins over thumb_offset.)
    c.log("Instagram: creating Reels container...")
    params = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "access_token": token,
    }
    cover_url = pkg.get("cover_url")
    if cover_url:
        params["cover_url"] = cover_url
    thumb_offset = pkg.get("thumb_offset")
    if thumb_offset is not None:
        params["thumb_offset"] = int(thumb_offset)
    status, data = c.post_form(f"{GRAPH}/{ig_user}/media", params)
    if status != 200 or "id" not in data:
        c.die(f"IG container creation failed ({status}): {data}")
    container = data["id"]

    # 3. poll until the upload is processed
    c.log(f"Instagram: processing container {container} (this takes ~30-90s)...")
    for attempt in range(40):  # up to ~6.5 min
        time.sleep(10)
        st, info = c.get_json(f"{GRAPH}/{container}?fields=status_code,status&access_token={token}")
        code = info.get("status_code")
        c.log(f"  status: {code}")
        if code == "FINISHED":
            break
        if code == "ERROR":
            c.die(f"IG processing error: {info}")
    else:
        c.die("IG container never reached FINISHED (timed out)")

    # 4. publish
    c.log("Instagram: publishing...")
    status, data = c.post_form(f"{GRAPH}/{ig_user}/media_publish", {
        "creation_id": container,
        "access_token": token,
    })
    if status != 200 or "id" not in data:
        c.die(f"IG publish failed ({status}): {data}")

    media_id = data["id"]
    # fetch permalink (best effort)
    _, link = c.get_json(f"{GRAPH}/{media_id}?fields=permalink&access_token={token}")
    url = link.get("permalink", f"https://www.instagram.com/ (media id {media_id})")
    c.log(f"Instagram: DONE -> {url}")
    return url


def main():
    if len(sys.argv) != 2:
        c.die("usage: upload_instagram.py <queue/slug-dir>")
    slug_dir = sys.argv[1]
    env = c.load_env()
    pkg = c.load_package(slug_dir, "instagram.json")
    url = publish(env, pkg)
    c.write_result(slug_dir, "instagram_url", url)
    print(url)


if __name__ == "__main__":
    main()
