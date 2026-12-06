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
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import host_file  # noqa: E402

# One rolling GitHub Release holds all staged media. Public, permanent, $0, uses the repo's
# own token (no third-party host to be IP-blocked). Assets are named per-short so they never
# collide. These are MEDIA assets, not code releases.
MEDIA_TAG = "staged-media"


def _repo():
    r = os.environ.get("GITHUB_REPOSITORY")
    if r:
        return r
    return subprocess.run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
                          capture_output=True, text=True).stdout.strip()


def _ensure_release(tag):
    if subprocess.run(["gh", "release", "view", tag],
                      capture_output=True, text=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "--title", "Staged media",
                        "--notes", "Hosted media for pending shorts (not a code release)."],
                       check=True)


def gh_release_host(src, asset_name, repo, tag=MEDIA_TAG):
    """Upload src to the rolling media release under asset_name; return its public URL."""
    staged = Path(src).parent / asset_name
    if Path(src) != staged:
        shutil.copy(src, staged)
    subprocess.run(["gh", "release", "upload", tag, str(staged), "--clobber"], check=True)
    return f"https://github.com/{repo}/releases/download/{tag}/{asset_name}"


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
    def _opt(name):
        p = P / name
        return json.loads(p.read_text()) if p.exists() else None
    yt = _opt("youtube.json")
    ig = _opt("instagram.json")   # None for long-form (YouTube-only)
    fb = _opt("facebook.json")

    stamp = time.strftime("%Y%m%d-%H%M%S")
    sd = ensure_1080(final, P / "video-1080.mp4")

    # Default: host on GitHub Releases (cloud, keyless, unblockable). Set HOST_PROVIDER to
    # catbox/cloudinary/etc to use the third-party host_file path instead (e.g. on the Mac).
    provider = os.environ.get("HOST_PROVIDER", "gh_release")
    assets = None
    if provider == "gh_release":
        repo = _repo()
        _ensure_release(MEDIA_TAG)
        print(f"hosting on GitHub Release '{MEDIA_TAG}' of {repo}...", flush=True)
        a4, asd = f"{stamp}-4k.mp4", f"{stamp}-1080.mp4"
        acov = f"{stamp}-cover.jpg" if cover.exists() else None
        url_4k = gh_release_host(final, a4, repo)
        url_sd = gh_release_host(sd, asd, repo)
        cover_url = gh_release_host(cover, acov, repo) if acov else None
        # the repo may be private -> these URLs 404 anonymously; the publish leg downloads
        # the assets WITH the repo token (gh release download). Record how.
        assets = {"host": "gh_release", "repo": repo, "tag": MEDIA_TAG,
                  "a4k": a4, "a1080": asd, "acover": acov}
    else:
        print("hosting 4K master (YouTube)...", flush=True)
        url_4k = host_file.host(str(final))
        print("hosting 1080p copy (FB/IG)...", flush=True)
        url_sd = host_file.host(str(sd))
        cover_url = None
        if cover.exists():
            try:
                cover_url = host_file.host(str(cover), "image")
            except SystemExit as e:
                print(f"cover host failed ({e}); IG/FB will fall back to thumb_offset", flush=True)
    pend = Path(os.environ.get("PENDING_DIR", "pending"))
    pend.mkdir(parents=True, exist_ok=True)
    entry = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "status": "pending_review",      # NOTHING publishes until an armed promote
        "title": yt.get("title"),
        "video_url": url_4k,             # 4K master -> YouTube
        "video_url_sd": url_sd,          # 1080p -> Facebook + Instagram
        "cover_url": cover_url,
        "assets": assets,               # how the publish leg fetches media (gh_release: authenticated)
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
