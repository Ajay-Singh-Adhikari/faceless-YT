#!/usr/bin/env python3
"""One-time YouTube OAuth. Run this once to get a refresh token for uploads.

    python3 auth_youtube.py

Prereqs in .env:  YT_CLIENT_ID, YT_CLIENT_SECRET
(from a Google Cloud OAuth client of type "Desktop app", with the
 YouTube Data API v3 enabled on the project.)

It opens a browser, you log in and approve, and it writes
YT_REFRESH_TOKEN back into .env. Loopback redirect = no redirect URI to
register for a Desktop-type client.
"""
import http.server
import socket
import threading
import urllib.parse
import webbrowser
import os
import common as c

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"

_code = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(q)
        _code["code"] = params.get("code", [None])[0]
        _code["error"] = params.get("error", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        msg = "Authorized. You can close this tab and return to the terminal."
        if _code.get("error"):
            msg = f"Authorization failed: {_code['error']}"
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
    lines = []
    found = False
    if os.path.exists(c.ENV_PATH):
        lines = open(c.ENV_PATH).read().splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(key + "="):
            lines[i] = f"{key}={value}"
            found = True
            break
    if not found:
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

    print("\nOpening your browser to authorize YouTube upload access.")
    print("If it doesn't open, paste this URL manually:\n")
    print(auth + "\n")
    webbrowser.open(auth)

    print("Waiting for you to approve in the browser...")
    for _ in range(300):
        if _code.get("code") or _code.get("error"):
            break
        import time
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

    update_env("YT_REFRESH_TOKEN", data["refresh_token"])
    print("\n✅ Saved YT_REFRESH_TOKEN to .env. YouTube upload is ready.")


if __name__ == "__main__":
    main()
