#!/usr/bin/env python3
"""Upload one video to YouTube using the Data API v3 (resumable upload).

Usage:  python3 upload_youtube.py <queue/slug-dir>

Reads <slug-dir>/package.json for title / description / tags, uploads
<slug-dir>/video.mp4 directly (no public hosting needed for YouTube), and
writes the watch URL into <slug-dir>/result.json.

Needs in .env:  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Optional:       YT_PRIVACY (private|unlisted|public, default private),
                YT_CATEGORY_ID (default 24 = Entertainment)
"""
import os
import sys
import common as c

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = ("https://www.googleapis.com/upload/youtube/v3/videos"
              "?uploadType=resumable&part=snippet,status")


def get_access_token(env):
    cid, secret, refresh = c.require(env, "YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    status, data = c.post_form(TOKEN_URL, {
        "client_id": cid,
        "client_secret": secret,
        "refresh_token": refresh,
        "grant_type": "refresh_token",
    })
    if status != 200 or "access_token" not in data:
        c.die(f"Token refresh failed ({status}): {data}")
    return data["access_token"]


def upload(env, pkg):
    token = get_access_token(env)
    privacy = (pkg.get("privacy") or env.get("YT_PRIVACY", "private")).strip().lower()
    if privacy not in ("private", "unlisted", "public"):
        privacy = "private"
    category = pkg.get("category_id") or env.get("YT_CATEGORY_ID", "24")

    title = (pkg.get("title") or "Untitled").strip()[:100]
    description = pkg.get("description") or ""
    if "#shorts" not in description.lower():
        description = (description + "\n\n#shorts").strip()
    tags = pkg.get("tags") or []

    # Native scheduling: upload as private now with status.publishAt — YouTube flips it
    # public at that time on its own (publish_at must be RFC3339 UTC, e.g. 2026-11-11T03:30:00Z).
    publish_at = (pkg.get("publish_at") or "").strip()
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True}
    if publish_at:
        status["privacyStatus"] = "private"   # YouTube requires 'private' to schedule
        status["publishAt"] = publish_at
    metadata = {
        "snippet": {
            "title": title,
            "description": description[:5000],
            "tags": tags[:40],
            "categoryId": str(category),
            "defaultLanguage": pkg.get("language", "en"),
        },
        "status": status,
    }

    video_path = pkg["_video_path"]
    size = os.path.getsize(video_path)
    c.log(f"YouTube: starting resumable upload '{title}' ({size/1e6:.1f} MB, {privacy})")

    # Step 1: initiate the resumable session.
    status, headers, _ = c._request(
        UPLOAD_URL,
        data=__import__("json").dumps(metadata).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/*",
            "X-Upload-Content-Length": str(size),
        },
        method="POST",
    )
    if status not in (200, 201):
        c.die(f"YouTube init failed ({status}): {headers.get('_raw','')}")
    session_url = headers.get("Location")
    if not session_url:
        c.die("YouTube init returned no upload Location header")

    # Step 2: PUT the bytes.
    with open(video_path, "rb") as f:
        body = f.read()
    put_status, _, raw = c._request(
        session_url,
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "video/*"},
        method="PUT",
        timeout=2400,  # a congested/shared uplink (~60 KB/s) can need 20-30 min even for ~50 MB masters
    )
    data = c._safe_json(raw)
    if put_status not in (200, 201) or "id" not in data:
        c.die(f"YouTube upload failed ({put_status}): {data}")

    vid = data["id"]
    url = f"https://www.youtube.com/watch?v={vid}"
    c.log(f"YouTube: DONE -> {url} " + (f"(scheduled to publish {publish_at})" if publish_at else f"(visibility: {privacy})"))

    # Custom thumbnail (the cover frame). Needs a thumbnail-eligible (verified) channel;
    # never fail the whole upload if it's rejected — just warn.
    cover = pkg.get("_cover_path")
    if cover and os.path.exists(cover):
        try:
            with open(cover, "rb") as f:
                img = f.read()
            ct = "image/png" if cover.lower().endswith(".png") else "image/jpeg"
            tstatus, _, traw = c._request(
                f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                data=img,
                headers={"Authorization": f"Bearer {token}", "Content-Type": ct},
                method="POST", timeout=180)
            if tstatus in (200, 201):
                c.log("YouTube: custom thumbnail set")
            else:
                c.log(f"YouTube: thumbnail NOT set ({tstatus}): {c._safe_json(traw)} "
                      "— channel may need verification to use custom thumbnails")
        except Exception as e:
            c.log(f"YouTube: thumbnail upload error (ignored): {e}")
    return url


def main():
    if len(sys.argv) != 2:
        c.die("usage: upload_youtube.py <queue/slug-dir>")
    slug_dir = sys.argv[1]
    env = c.load_env()
    pkg = c.load_package(slug_dir, "youtube.json")
    url = upload(env, pkg)
    c.write_result(slug_dir, "youtube_url", url)
    print(url)


if __name__ == "__main__":
    main()
