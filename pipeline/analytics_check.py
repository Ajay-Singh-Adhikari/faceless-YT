#!/usr/bin/env python3
"""analytics_check.py — prove the YouTube Analytics token actually works.

This is the evidence step from docs/architecture/intelligence-skills-spec.md:
the moment YT_ANALYTICS_REFRESH_TOKEN is in .env (after `python3 pipeline/auth_analytics.py`),
run this to pull REAL channel numbers for the last 28 days. If it prints real views/
watch-time, the data loop is unblocked and `analytics_pull.py` (Phase 1) can be built
on the same auth path. If the token is missing or dead, it says so plainly — it never
fabricates a number (global no-guessing rule).

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/analytics_check.py

Read-only: yt-analytics.readonly + youtube.readonly. Cannot upload or change anything.
Exit codes: 0 = real data pulled · 2 = token not set yet · 1 = token present but call failed.
"""
import datetime as dt
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # find sibling common.py under any invocation
import common as c  # noqa: E402

TOKEN_URL = "https://oauth2.googleapis.com/token"
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
ANALYTICS_URL = "https://youtubeanalytics.googleapis.com/v2/reports"


def refresh_access_token(cid, secret, refresh_token):
    status, data = c.post_form(TOKEN_URL, {
        "client_id": cid,
        "client_secret": secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    })
    if status != 200 or "access_token" not in data:
        err = data.get("error", data)
        if err == "invalid_grant":
            c.die("Refresh token is dead (invalid_grant). If the OAuth app is still in "
                  "'Testing' the token expires ~weekly — publish the app to Production "
                  "(Action 2) and re-run pipeline/auth_analytics.py.", code=1)
        c.die(f"Token refresh failed ({status}): {data}", code=1)
    return data["access_token"]


def get_channel(access):
    url = CHANNELS_URL + "?" + urllib.parse.urlencode({
        "part": "snippet,statistics", "mine": "true"})
    status, data = c.get_json(url, headers={"Authorization": f"Bearer {access}"})
    if status != 200 or not data.get("items"):
        c.die(f"channels.list failed ({status}): {data}\n"
              "Is the YouTube Data API v3 enabled on the project, and did you consent "
              "with the addy_creates channel's Google account?", code=1)
    ch = data["items"][0]
    return ch["snippet"]["title"], ch.get("statistics", {})


def pull_28d(access):
    end = dt.date.today()
    start = end - dt.timedelta(days=28)
    metrics = ["views", "estimatedMinutesWatched", "averageViewDuration",
               "subscribersGained", "subscribersLost", "likes", "comments"]
    url = ANALYTICS_URL + "?" + urllib.parse.urlencode({
        "ids": "channel==MINE",
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "metrics": ",".join(metrics),
    })
    status, data = c.get_json(url, headers={"Authorization": f"Bearer {access}"})
    if status != 200:
        c.die(f"Analytics reports.query failed ({status}): {data}\n"
              "Is the YouTube Analytics API enabled, and does the token carry the "
              "yt-analytics.readonly scope?", code=1)
    headers = [h["name"] for h in data.get("columnHeaders", [])]
    rows = data.get("rows", [[0] * len(headers)])
    return start, end, dict(zip(headers, rows[0]))


def main():
    env = c.load_env()
    if not env.get("YT_ANALYTICS_REFRESH_TOKEN"):
        print("YT_ANALYTICS_REFRESH_TOKEN is not in .env yet.\n"
              "Do the one-time OAuth first:\n"
              "    cd /Users/ajay/Downloads/YT && python3 pipeline/auth_analytics.py\n"
              "then re-run this check.", file=sys.stderr)
        return 2

    cid, secret, rtok = c.require(env, "YT_CLIENT_ID", "YT_CLIENT_SECRET",
                                  "YT_ANALYTICS_REFRESH_TOKEN")
    c.log("refreshing analytics access token...")
    access = refresh_access_token(cid, secret, rtok)
    c.log("token OK — reading channel identity...")
    title, stats = get_channel(access)
    c.log(f"channel: {title}  (subs={stats.get('subscriberCount','?')}, "
          f"videos={stats.get('videoCount','?')}, lifetime views={stats.get('viewCount','?')})")
    c.log("pulling last-28-day analytics...")
    start, end, row = pull_28d(access)

    print("\n=== LIVE YouTube Analytics — proof the token works ===")
    print(f"channel : {title}")
    print(f"window  : {start} -> {end} (28 days)")
    for k, v in row.items():
        print(f"  {k:<26} {v}")
    print("\n✅ Real data pulled. The analytics loop is unblocked — "
          "ready to build analytics_pull.py (Phase 1).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
