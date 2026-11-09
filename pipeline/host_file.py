#!/usr/bin/env python3
"""Put a local file on a temporary public host and print its direct URL.

    python3 host_file.py renders/x.mp4           # default: litterbox, 1h expiry
    HOST_PROVIDER=catbox python3 host_file.py x.mp4   # permanent (public forever)

Instagram's Graph API pulls the video from a public URL (it can't receive a
local file), so we host it just long enough for Instagram to fetch it.
Uses curl (already on macOS). Verifies the URL returns 200 before printing.
"""
import os
import subprocess
import sys
import common as c

LITTERBOX = "https://litterbox.catbox.moe/resources/internals/api.php"
CATBOX = "https://catbox.moe/user/api.php"


def host(path):
    if not os.path.exists(path):
        c.die(f"File not found: {path}")
    provider = os.environ.get("HOST_PROVIDER", "litterbox").lower()

    if provider == "catbox":
        cmd = ["curl", "-sS", "-F", "reqtype=fileupload",
               "-F", f"fileToUpload=@{path}", CATBOX]
    else:
        expiry = os.environ.get("HOST_EXPIRY", "1h")  # 1h,12h,24h,72h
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
