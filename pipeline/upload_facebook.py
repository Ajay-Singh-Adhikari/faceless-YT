#!/usr/bin/env python3
"""Publish one video to a Facebook Page via the Graph API — DIRECT file upload (no external host).

    python3 upload_facebook.py <queue/slug-dir>

Uploads the local video.mp4 straight to the Graph video endpoint (multipart `source=@file`), so it does
NOT depend on litterbox / catbox / Cloudinary. Fine for files up to ~1 GB. (Instagram can't do this —
Reels require a public video_url — so IG still needs a reachable host.)

SAFETY: FB_PUBLISHED=false uploads an UNPUBLISHED draft (review in Meta Business Suite); default true = public.
Needs in .env: FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN (a Page token with pages_manage_posts + pages_read_engagement).
"""
import json
import subprocess
import sys
import common as c

GRAPH_VIDEO = "https://graph-video.facebook.com/v21.0"


def publish(env, pkg):
    page_id, token = c.require(env, "FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN")

    desc = (pkg.get("description") or pkg.get("caption") or "").strip()
    tags = pkg.get("hashtags") or []
    if tags and "#" not in desc:
        desc = (desc + "\n\n" + " ".join(tags)).strip()
    desc = desc[:5000]
    title = (pkg.get("title") or "").strip()[:255]
    # Native scheduling: upload unpublished now with a future scheduled_publish_time (Unix,
    # 10 min–6 months ahead) — the Page publishes it at that time on its own.
    sched = pkg.get("scheduled_publish_time")
    published = str(env.get("FB_PUBLISHED", "true")).strip().lower() != "false"
    if sched:
        published = False  # a scheduled post must be uploaded unpublished
    video = pkg["_video_path"]
    # Optional: let FB pull the file server-side from a public URL (avoids the single-shot
    # multipart "Video Upload Time Out", err 390/1363030, on the local upload). If file_url is
    # set we use the graph host; otherwise we direct-upload the local file to graph-video.
    file_url = (pkg.get("file_url") or "").strip()
    endpoint = ("https://graph.facebook.com/v21.0" if file_url else GRAPH_VIDEO)

    c.log(f"Facebook: {'pull-from-url' if file_url else 'direct-uploading'} to page {page_id} "
          + (f"(scheduled for {int(sched)})" if sched else f"(published={published})") + "...")
    cmd = [
        "curl", "-sS", "--max-time", "900", "-X", "POST",
        f"{endpoint}/{page_id}/videos",
        "-F", f"access_token={token}",
        "-F", f"description={desc}",
        "-F", f"published={'true' if published else 'false'}",
        "-F", (f"file_url={file_url}" if file_url else f"source=@{video}"),
    ]
    if sched:
        cmd += ["-F", f"scheduled_publish_time={int(sched)}"]
    if title:
        cmd += ["-F", f"title={title}"]
    cover = pkg.get("_cover_path")  # custom video thumbnail (avoids FB's default black first frame)
    if cover:
        cmd += ["-F", f"thumb=@{cover}"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    try:
        data = json.loads(out.stdout or "{}")
    except Exception:
        data = {"_raw": (out.stdout or "")[:400]}
    if not isinstance(data, dict) or "id" not in data:
        c.die(f"Facebook upload failed: {data}  curl_err={out.stderr[:300]}")

    vid = data["id"]
    url = f"https://www.facebook.com/{vid}"
    c.log(f"Facebook: DONE -> {url}" + ("  (scheduled)" if sched else ("" if published else "  (UNPUBLISHED draft — approve in Meta Business Suite)")))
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
