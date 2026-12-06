#!/usr/bin/env python3
"""Put a local file on a public host and print its direct URL.

    HOST_PROVIDER=cloudinary python3 host_file.py renders/x.mp4   # default here; needs an unsigned preset
    python3 host_file.py renders/x.mp4                            # litterbox, 1h expiry (free temp host)
    HOST_PROVIDER=catbox python3 host_file.py x.mp4               # permanent (public forever)

Instagram's Graph API pulls the video from a public URL (it can't receive a
local file), so we host it just long enough for Instagram to fetch it.
Uses curl (already on macOS). Verifies the URL returns 200 before printing.

Cloudinary: set CLOUDINARY_CLOUD_NAME + CLOUDINARY_UPLOAD_PRESET (an *unsigned*
preset) in .env — no API key/secret needed for unsigned uploads.
"""
import json
import os
import subprocess
import sys
import common as c

LITTERBOX = "https://litterbox.catbox.moe/resources/internals/api.php"
CATBOX = "https://catbox.moe/user/api.php"

_ENV = None


def _cfg(key, default=""):
    """Read a setting from the process env first, then fall back to .env."""
    global _ENV
    v = os.environ.get(key)
    if v:
        return v
    if _ENV is None:
        _ENV = c.load_env()
    return _ENV.get(key, default)


def _cloudinary(path, resource_type="video"):
    """Unsigned upload to Cloudinary; returns the public secure_url.
    resource_type: 'video' for the clip, 'image' for a cover/thumbnail."""
    cloud = _cfg("CLOUDINARY_CLOUD_NAME").strip()
    preset = _cfg("CLOUDINARY_UPLOAD_PRESET").strip()
    if not cloud or not preset:
        c.die("cloudinary host needs CLOUDINARY_CLOUD_NAME and CLOUDINARY_UPLOAD_PRESET in .env")
    endpoint = f"https://api.cloudinary.com/v1_1/{cloud}/{resource_type}/upload"
    c.log(f"Hosting {os.path.basename(path)} via cloudinary ({cloud})...")
    out = subprocess.run(
        ["curl", "-sS", "--max-time", "900", "-X", "POST", endpoint,
         "-F", f"file=@{path}", "-F", f"upload_preset={preset}"],
        capture_output=True, text=True)
    try:
        data = json.loads(out.stdout or "{}")
    except Exception:
        data = {}
    url = data.get("secure_url") or data.get("url")
    if not url:
        err = (data.get("error") or {}).get("message") if isinstance(data, dict) else None
        c.die(f"Cloudinary upload failed: {err or (out.stdout or '')[:400]} {out.stderr[:200]}")
    return url


def host(path, resource_type="video"):
    if not os.path.exists(path):
        c.die(f"File not found: {path}")
    provider = _cfg("HOST_PROVIDER", "cloudinary").lower()

    if provider == "cloudinary":
        url = _cloudinary(path, resource_type)
        head = subprocess.run(["curl", "-sSI", url], capture_output=True, text=True)
        first = head.stdout.splitlines()[0] if head.stdout else ""
        if "200" not in first and "206" not in first:
            c.die(f"Hosted URL did not return 200: {first or head.stderr}\n{url}")
        c.log(f"Hosted at: {url}")
        return url

    if provider == "0x0":
        # keyless, CI-friendly; retention scales with size (our ~60MB short keeps for months).
        # 0x0.st refuses a blank/again User-Agent, so always send one.
        cmd = ["curl", "-sS", "-A", "addy-uploader/1.0 (+shorts)",
               "-F", f"file=@{path}", "https://0x0.st"]
        out = subprocess.run(cmd, capture_output=True, text=True)
        url = out.stdout.strip()
        if not url.startswith("http"):
            c.die(f"0x0 upload failed: {out.stdout[:300]} {out.stderr[:300]}")
        head = subprocess.run(["curl", "-sSI", "-A", "addy-uploader/1.0", url],
                              capture_output=True, text=True)
        first = head.stdout.splitlines()[0] if head.stdout else ""
        if "200" not in first and "206" not in first:
            c.die(f"Hosted URL did not return 200: {first or head.stderr}\n{url}")
        c.log(f"Hosted at: {url}")
        return url

    if provider == "catbox":
        cmd = ["curl", "-sS", "-F", "reqtype=fileupload",
               "-F", f"fileToUpload=@{path}", CATBOX]
    else:
        expiry = _cfg("HOST_EXPIRY", "1h")  # 1h,12h,24h,72h
        cmd = ["curl", "-sS", "-F", "reqtype=fileupload", "-F", f"time={expiry}",
               "-F", f"fileToUpload=@{path}", LITTERBOX]

    c.log(f"Hosting {os.path.basename(path)} via {provider}...")
    out = subprocess.run(cmd, capture_output=True, text=True)
    url = out.stdout.strip()
    if not url.startswith("http"):
        c.die(f"Upload to {provider} failed: {out.stdout} {out.stderr}")

    # Verify the URL is actually fetchable (hosts sometimes return a page, not the file).
    head = subprocess.run(["curl", "-sSI", url], capture_output=True, text=True)
    first = head.stdout.splitlines()[0] if head.stdout else ""
    if "200" not in first and "206" not in first:
        c.die(f"Hosted URL did not return 200: {first or head.stderr}\n{url}")
    c.log(f"Hosted at: {url}")
    return url


def main():
    if len(sys.argv) != 2:
        c.die("usage: host_file.py <file>")
    print(host(sys.argv[1]))


if __name__ == "__main__":
    main()
