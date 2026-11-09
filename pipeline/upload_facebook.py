#!/usr/bin/env python3
"""Publish one video to a Facebook Page via the Graph API.

    python3 upload_facebook.py <queue/slug-dir>

Flow:
  1. host video.mp4 at a public URL (host_file.py)
  2. POST /{FB_PAGE_ID}/videos  (file_url, title, description, published) -> video id
  The Page processes the video async; a vertical short is shown as short-form video / Reel.

SAFETY: set FB_PUBLISHED=false in .env to upload as an UNPUBLISHED draft you approve in
Meta Business Suite first (recommended for week one; parallels YouTube's `private`).
Default (true) publishes immediately and is PUBLIC.

Needs in .env:  FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN
                (a Page access token with pages_manage_posts + pages_read_engagement;
                 same Meta app as Instagram — get it from GET /me/accounts, see SETUP.md 3).
"""
import sys
import common as c
import host_file

GRAPH = "https://graph.facebook.com/v21.0"


def publish(env, pkg):
    page_id, token = c.require(env, "FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN")

    desc = (pkg.get("description") or pkg.get("caption") or "").strip()
    tags = pkg.get("hashtags") or []
    if tags and "#" not in desc:
        desc = (desc + "\n\n" + " ".join(tags)).strip()
    desc = desc[:5000]
    title = (pkg.get("title") or "").strip()[:255]

    published = str(env.get("FB_PUBLISHED", "true")).strip().lower() != "false"
    video_url = host_file.host(pkg["_video_path"])

    c.log(f"Facebook: posting to page {page_id} (published={published})...")
    form = {
        "file_url": video_url,
        "description": desc,
        "published": "true" if published else "false",
        "access_token": token,
    }
    if title:
        form["title"] = title
    status, data = c.post_form(f"{GRAPH}/{page_id}/videos", form)
    if status != 200 or "id" not in data:
        c.die(f"Facebook upload failed ({status}): {data}")

    vid = data["id"]
    url = f"https://www.facebook.com/{vid}"
    c.log(f"Facebook: DONE -> {url}" + ("" if published else "  (UNPUBLISHED draft — approve it in Meta Business Suite)"))
    return url


def main():
    if len(sys.argv) != 2:
        c.die("usage: upload_facebook.py <queue/slug-dir>")
    slug_dir = sys.argv[1]
    env = c.load_env()
    pkg = c.load_package(slug_dir, "facebook.json")
    url = publish(env, pkg)
    c.write_result(slug_dir, "facebook_url", url)
    print(url)


if __name__ == "__main__":
    main()
