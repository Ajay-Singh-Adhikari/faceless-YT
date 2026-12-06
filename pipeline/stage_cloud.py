#!/usr/bin/env python3
"""stage_cloud.py — host a finished short + stage it for review ($0 cloud, no Mac).

The cloud BRIDGE between creation and publishing. Takes a built project (4K final.mp4,
cover.jpg, and the three platform JSONs from package_cloud.py), hosts the media on a free
keyless public host (catbox — permanent, no account), and writes pending/<stamp>.json: a
ready-to-publish entry for the owner to review. It PUBLISHES NOTHING — nothing is sent to
YouTube/Instagram/Facebook here. Promotion to the live uploaders is a separate,
explicitly-armed step (promote_cloud.py via the arm-publish workflow).

  python3 -u pipeline/stage_cloud.py <project_dir>

FB/IG can't take the native-4K master (see the 4k-breaks-fb-ig-hosting lesson), so we host
BOTH a 4K master (for YouTube) and a 1080p copy (for FB/IG) — the same split enqueue.py does.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import host_file  # noqa: E402


def ensure_1080(src, dst):
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-vf", "scale=1080:1920",
         "-c:v", "libx264", "-crf", "20", "-preset", "fast",
         "-c:a", "aac", "-b:a", "128k", str(dst)],
        capture_output=True, text=True)
    if r.returncode != 0 or not Path(dst).exists():
        print(r.stderr[-600:], file=sys.stderr)
        raise SystemExit("stage: 1080p downscale failed")
    return dst


def main():
    if len(sys.argv) != 2:
        print("usage: stage_cloud.py <project_dir>", file=sys.stderr)
        return 2
    P = Path(sys.argv[1])
    final = P / "video" / "renders" / "final.mp4"
    cover = P / "video" / "renders" / "cover.jpg"
    if not final.exists():
        raise SystemExit(f"stage: no final render at {final}")
    yt = json.loads((P / "youtube.json").read_text())
    ig = json.loads((P / "instagram.json").read_text())
    fb = json.loads((P / "facebook.json").read_text())

    # catbox: keyless, permanent, free. (Override with HOST_PROVIDER if ever needed.)
    os.environ.setdefault("HOST_PROVIDER", "catbox")

    sd = ensure_1080(final, P / "video-1080.mp4")
    print("hosting 4K master (YouTube)...", flush=True)
    url_4k = host_file.host(str(final))
    print("hosting 1080p copy (FB/IG)...", flush=True)
    url_sd = host_file.host(str(sd))
    cover_url = None
    if cover.exists():
        print("hosting cover image...", flush=True)
        try:
            cover_url = host_file.host(str(cover), "image")
        except SystemExit as e:
            print(f"cover host failed ({e}); IG/FB will fall back to thumb_offset", flush=True)

    stamp = time.strftime("%Y%m%d-%H%M%S")
    pend = Path(os.environ.get("PENDING_DIR", "pending"))
    pend.mkdir(parents=True, exist_ok=True)
    entry = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "status": "pending_review",      # NOTHING publishes until an armed promote
        "title": yt.get("title"),
        "video_url": url_4k,             # 4K master -> YouTube
        "video_url_sd": url_sd,          # 1080p -> Facebook + Instagram
        "cover_url": cover_url,
        "youtube": yt,
        "instagram": ig,
        "facebook": fb,
    }
    out = pend / f"{stamp}.json"
    out.write_text(json.dumps(entry, ensure_ascii=False, indent=2))

    # burn the topic so the next autonomous build can't repeat it (hard channel rule).
    # Only a STAGED (kept) short records its topic — a discarded test build does not.
    try:
        script = json.loads((P / "script.json").read_text())
        topic = (script.get("topic") or yt.get("title") or "").strip()
        if topic:
            log = Path(__file__).resolve().parent / "used-topics.log"
            with log.open("a", encoding="utf-8") as f:
                f.write(f"\n{time.strftime('%Y-%m-%d')}  {topic}  "
                        f"(cloud hyperframes, {script.get('emotion', '?')}, native-4K, staged pending)")
            print(f"recorded topic in used-topics.log: {topic[:70]}", flush=True)
    except Exception as e:
        print(f"WARN could not record topic ({e})", flush=True)

    print(f"STAGE_OK pending -> {out}\n  4K:    {url_4k}\n  SD:    {url_sd}\n  cover: {cover_url}",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
