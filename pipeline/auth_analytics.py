#!/usr/bin/env python3
"""One-time YouTube ANALYTICS OAuth. Run once to get a refresh token that can
read channel + video analytics (the measurement loop in brain/18/19 needs this).

    python3 pipeline/auth_analytics.py

Prereqs in pipeline/.env:  YT_CLIENT_ID, YT_CLIENT_SECRET  (the same Desktop-app
OAuth client already used for uploads; the YouTube Analytics API + YouTube Data
API v3 must be ENABLED on that Google Cloud project).

It opens a browser, you approve read-only analytics access, and it writes
YT_ANALYTICS_REFRESH_TOKEN back into .env. This is separate from the upload
token so a read-only analytics credential never carries write power.

Scopes requested:
  - yt-analytics.readonly  (views, watch-time, retention, traffic, etc.)
  - youtube.readonly       (list the channel's videos to join analytics to titles)
"""
import http.server
import os
import socket
import threading
import time
import urllib.parse
import webbrowser

import common as c

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
SCOPE = ("https://www.googleapis.com/auth/yt-analytics.readonly "
         "https://www.googleapis.com/auth/youtube.readonly")

_code = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        _code["code"] = params.get("code", [None])[0]
        _code["error"] = params.get("error", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        msg = ("Authorized. Close this tab and return to the terminal."
               if not _code.get("error") else f"Authorization failed: {_code['error']}")
        self.wfile.write(f"<html><body><h2>{msg}</h2></body></html>".encode())

    def log_message(self, *args):
        pass


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def update_env(key, value):
    lines = open(c.ENV_PATH).read().splitlines() if os.path.exists(c.ENV_PATH) else []
    for i, line in enumerate(lines):
        if line.strip().startswith(key + "="):
            lines[i] = f"{key}={value}"
            break
    else:
        lines.append(f"{key}={value}")
    with open(c.ENV_PATH, "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    env = c.load_env()
    cid, secret = c.require(env, "YT_CLIENT_ID", "YT_CLIENT_SECRET")

    port = free_port()
    redirect = f"http://localhost:{port}"
    auth = AUTH_URL + "?" + urllib.parse.urlencode({
        "client_id": cid,
        "redirect_uri": redirect,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",
        "prompt": "consent",
    })

    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()

    print("\nOpening your browser to authorize READ-ONLY YouTube Analytics access.")
    print("Expect an 'unverified app' screen -> Advanced -> Go to <app> (it's your own app).")
    print("If the browser doesn't open, paste this URL manually:\n")
    print(auth + "\n")
    webbrowser.open(auth)

    print("Waiting for you to approve in the browser...")
    for _ in range(300):
        if _code.get("code") or _code.get("error"):
            break
        time.sleep(1)

    if _code.get("error") or not _code.get("code"):
        c.die(f"Did not receive an auth code ({_code.get('error')}).")

    status, data = c.post_form(TOKEN_URL, {
        "code": _code["code"],
        "client_id": cid,
        "client_secret": secret,
        "redirect_uri": redirect,
        "grant_type": "authorization_code",
    })
    if status != 200 or "refresh_token" not in data:
        c.die(f"Token exchange failed ({status}): {data}\n"
              "If there's no refresh_token, revoke the app at "
              "https://myaccount.google.com/permissions and run this again.")

    update_env("YT_ANALYTICS_REFRESH_TOKEN", data["refresh_token"])
    print("\n✅ Saved YT_ANALYTICS_REFRESH_TOKEN to .env. The analytics loop can now read real numbers.")


if __name__ == "__main__":
    main()
