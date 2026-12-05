#!/usr/bin/env python3
"""analytics_pull.py — Skill 1: Daily Channel Intelligence (Phase 1).

Pulls REAL per-video performance for the rolling 28-day window and writes:
  - state/metrics/<date>.json   (per-video rows, shape = schema.sql metrics_daily/videos,
                                 + retention_curve + traffic_sources for videos < 14d old)
  - state/intelligence/<date>.md (a short human digest: top movers, net subs, Shorts-vs-
                                 long split, retention cliffs, the day's most interesting fact)

Auth: reuses the read-only path proven in analytics_check.py (YT_ANALYTICS_REFRESH_TOKEN,
yt-analytics.readonly + youtube.readonly). Read-only — cannot upload or change anything.

Design rules honored (brain/19, intelligence-skills-spec.md, global no-guessing):
  - Enumerate uploads via playlistItems.list (NOT search.list — saves the 100/day bucket).
  - impressions + CTR are NOT in any YouTube API (Studio only) — we never pull them.
  - A missing metric is written as null with the API error, never fabricated.
  - A single video's failure is logged and skipped; the run still produces the rest.

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/analytics_pull.py
Exit: 0 = metrics written · 2 = token not set · 1 = auth/enumerate failed.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS_DIR = os.path.join(REPO, "state", "metrics")
INTEL_DIR = os.path.join(REPO, "state", "intelligence")

TOKEN_URL = "https://oauth2.googleapis.com/token"
CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
PLAYLISTITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
ANALYTICS_URL = "https://youtubeanalytics.googleapis.com/v2/reports"

LOOKBACK_DAYS = 28
RETENTION_MAX_AGE_DAYS = 14   # retention/traffic only actionable for fresh videos
PER_VIDEO_METRICS = ["views", "estimatedMinutesWatched", "averageViewDuration",
                     "averageViewPercentage", "subscribersGained", "subscribersLost",
                     "likes", "comments"]
CORE_FALLBACK = ["views", "estimatedMinutesWatched", "averageViewDuration",
                 "subscribersGained", "subscribersLost", "likes", "comments"]


# ---------- auth ----------
def access_token(env):
    cid, secret, rtok = c.require(env, "YT_CLIENT_ID", "YT_CLIENT_SECRET",
                                  "YT_ANALYTICS_REFRESH_TOKEN")
    status, data = c.post_form(TOKEN_URL, {
        "client_id": cid, "client_secret": secret,
        "refresh_token": rtok, "grant_type": "refresh_token"})
    if status != 200 or "access_token" not in data:
        if data.get("error") == "invalid_grant":
            c.die("Analytics refresh token is dead (invalid_grant). If the OAuth app is "
                  "still 'Testing' it expires ~weekly — publish to Production (Action 2) "
                  "and re-run pipeline/auth_analytics.py.", code=1)
        c.die(f"Token refresh failed ({status}): {data}", code=1)
    return data["access_token"]


def _auth(access):
    return {"Authorization": f"Bearer {access}"}


# ---------- Data API ----------
def channel_info(access):
    url = CHANNELS_URL + "?" + urllib.parse.urlencode(
        {"part": "snippet,statistics,contentDetails", "mine": "true"})
    status, data = c.get_json(url, headers=_auth(access))
    if status != 200 or not data.get("items"):
        c.die(f"channels.list failed ({status}): {data}", code=1)
    it = data["items"][0]
    uploads = it["contentDetails"]["relatedPlaylists"]["uploads"]
    return it["snippet"]["title"], it.get("statistics", {}), uploads


def iso_duration_to_s(iso):
    if not iso:
        return None
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    if not m:
        return None
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def enumerate_recent_uploads(access, uploads_playlist, cutoff_date):
    """Walk the uploads playlist newest-first; stop once older than cutoff."""
    vids, page, seen = [], None, set()
    while True:
        q = {"part": "contentDetails,snippet", "playlistId": uploads_playlist,
             "maxResults": 50}
        if page:
            q["pageToken"] = page
        status, data = c.get_json(PLAYLISTITEMS_URL + "?" + urllib.parse.urlencode(q),
                                  headers=_auth(access))
        if status != 200:
            c.die(f"playlistItems.list failed ({status}): {data}", code=1)
        stop = False
        for it in data.get("items", []):
            vid = it["contentDetails"]["videoId"]
            pub = it["contentDetails"].get("videoPublishedAt") or it["snippet"].get("publishedAt")
            pub_date = (pub or "")[:10]
            if pub_date and pub_date < cutoff_date:
                stop = True
                continue
            if vid in seen:          # dedupe: the playlist walk can repeat a video id
                continue
            seen.add(vid)
            vids.append({"video_id": vid, "published_at": pub,
                         "title": it["snippet"].get("title", "")})
        page = data.get("nextPageToken")
        if stop or not page:
            break
    return vids


def video_durations(access, ids):
    out = {}
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        q = {"part": "contentDetails", "id": ",".join(chunk)}
        status, data = c.get_json(VIDEOS_URL + "?" + urllib.parse.urlencode(q),
                                  headers=_auth(access))
        if status != 200:
            continue
        for it in data.get("items", []):
            out[it["id"]] = iso_duration_to_s(it["contentDetails"].get("duration"))
    return out


# ---------- Analytics API ----------
def _analytics(access, params):
    return c.get_json(ANALYTICS_URL + "?" + urllib.parse.urlencode(params), headers=_auth(access))


def video_metrics(access, vid, start, end):
    """Cumulative metrics for one video over [start,end]. Falls back if a metric 400s."""
    for metric_set in (PER_VIDEO_METRICS, CORE_FALLBACK):
        status, data = _analytics(access, {
            "ids": "channel==MINE", "startDate": start, "endDate": end,
            "filters": f"video=={vid}", "metrics": ",".join(metric_set)})
        if status == 200:
            heads = [h["name"] for h in data.get("columnHeaders", [])]
            rows = data.get("rows") or [[0] * len(heads)]
            return dict(zip(heads, rows[0])), None
    return None, f"analytics {status}: {data.get('error', data)}"


def video_retention(access, vid, start, end):
    for metrics in ("audienceWatchRatio,relativeRetentionPerformance", "audienceWatchRatio"):
        status, data = _analytics(access, {
            "ids": "channel==MINE", "startDate": start, "endDate": end,
            "filters": f"video=={vid}", "dimensions": "elapsedVideoTimeRatio",
            "metrics": metrics})
        if status == 200:
            heads = [h["name"] for h in data.get("columnHeaders", [])]
            out = []
            for r in data.get("rows", []):
                row = dict(zip(heads, r))
                out.append({"elapsed_ratio": row.get("elapsedVideoTimeRatio"),
                            "audience_watch_ratio": row.get("audienceWatchRatio"),
                            "relative_retention": row.get("relativeRetentionPerformance")})
            return out
    return []


def video_traffic(access, vid, start, end):
    status, data = _analytics(access, {
        "ids": "channel==MINE", "startDate": start, "endDate": end,
        "filters": f"video=={vid}", "dimensions": "insightTrafficSourceType",
        "metrics": "views,estimatedMinutesWatched", "sort": "-views"})
    if status != 200:
        return []
    heads = [h["name"] for h in data.get("columnHeaders", [])]
    return [dict(zip(["source_type", "views", "estimated_minutes"],
                     [dict(zip(heads, r)).get("insightTrafficSourceType"),
                      dict(zip(heads, r)).get("views"),
                      dict(zip(heads, r)).get("estimatedMinutesWatched")]))
            for r in data.get("rows", [])]


def channel_window(access, start, end):
    status, data = _analytics(access, {
        "ids": "channel==MINE", "startDate": start, "endDate": end,
        "metrics": ",".join(CORE_FALLBACK)})
    row = {}
    if status == 200 and data.get("rows"):
        row = dict(zip([h["name"] for h in data["columnHeaders"]], data["rows"][0]))
    # Shorts vs long split
    split = {}
    s2, d2 = _analytics(access, {
        "ids": "channel==MINE", "startDate": start, "endDate": end,
        "dimensions": "creatorContentType", "metrics": "views,estimatedMinutesWatched"})
    if s2 == 200:
        for r in d2.get("rows", []):
            row2 = dict(zip([h["name"] for h in d2["columnHeaders"]], r))
            split[row2.get("creatorContentType", "UNKNOWN")] = {
                "views": row2.get("views"), "estimated_minutes": row2.get("estimatedMinutesWatched")}
    return row, split


# ---------- digest ----------
def content_type_from_duration(dur):
    if dur is None:
        return None
    return "SHORTS" if dur <= 180 else "VIDEO_ON_DEMAND"  # duration heuristic (labeled)


def write_digest(path, snap):
    vids = [v for v in snap["videos"] if v.get("metrics")]
    movers = sorted(vids, key=lambda v: (v["metrics"].get("views") or 0), reverse=True)[:5]
    cw = snap["channel"]["window"]
    split = snap["channel"]["split"]
    net_subs = (cw.get("subscribersGained") or 0) - (cw.get("subscribersLost") or 0)
    lines = [f"# Daily Channel Intelligence — {snap['date']}", "",
             f"*Window: {snap['window']['start']} → {snap['window']['end']} ({LOOKBACK_DAYS}d). "
             f"Source: YouTube Analytics API (real pull). Impressions/CTR omitted (Studio-only).*", "",
             f"**Channel:** {snap['channel']['title']} — {snap['channel']['subs']} subs, "
             f"{snap['channel']['total_videos']} videos, {snap['channel']['lifetime_views']} lifetime views.", "",
             f"**Last {LOOKBACK_DAYS}d:** {cw.get('views',0)} views · {cw.get('estimatedMinutesWatched',0)} watch-min · "
             f"avg view {cw.get('averageViewDuration',0)}s · net subs {net_subs:+d} "
             f"(+{cw.get('subscribersGained',0)}/−{cw.get('subscribersLost',0)}) · "
             f"{cw.get('likes',0)} likes · {cw.get('comments',0)} comments.", ""]
    if split:
        parts = ", ".join(f"{k}: {v.get('views',0)} views" for k, v in split.items())
        lines += [f"**Shorts vs long-form:** {parts}.", ""]
    lines.append(f"**Top movers (by {LOOKBACK_DAYS}d views):**")
    for v in movers:
        m = v["metrics"]
        avp = m.get("averageViewPercentage")
        avp_s = f", {avp:.0f}% avg-view" if isinstance(avp, (int, float)) else ""
        lines.append(f"- {m.get('views',0)} views{avp_s} — {v['title'][:70]} "
                     f"({v.get('content_type') or '?'}, {v.get('published_at','')[:10]})")
    # retention cliff on the newest video that has a curve
    cliff = next((v for v in snap["videos"] if v.get("retention")), None)
    lines.append("")
    if cliff:
        cur = cliff["retention"]
        first3 = next((p for p in cur if (p["elapsed_ratio"] or 0) >= 0.05), cur[0] if cur else None)
        if first3 and first3.get("audience_watch_ratio") is not None:
            lines.append(f"**Hook (newest w/ data):** {cliff['title'][:60]} — "
                         f"{first3['audience_watch_ratio']*100:.0f}% still watching at "
                         f"~{(first3['elapsed_ratio'] or 0)*100:.0f}% elapsed.")
    lines.append("")
    if movers:
        best = movers[0]
        lines.append(f"**Most interesting fact:** \"{best['title'][:60]}\" leads the window with "
                     f"{best['metrics'].get('views',0)} views.")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ---------- main ----------
def run(date=None):
    env = c.load_env()
    if not env.get("YT_ANALYTICS_REFRESH_TOKEN"):
        return "no-token", "", "YT_ANALYTICS_REFRESH_TOKEN not set — run auth_analytics.py"
    date = date or dt.date.today().isoformat()
    end = dt.date.today()
    start = end - dt.timedelta(days=LOOKBACK_DAYS)
    cutoff = start.isoformat()

    access = access_token(env)
    title, stats, uploads = channel_info(access)
    recents = enumerate_recent_uploads(access, uploads, cutoff)
    durs = video_durations(access, [v["video_id"] for v in recents])

    cwin, split = channel_window(access, cutoff, end.isoformat())

    videos = []
    for v in recents:
        vid = v["video_id"]
        v_start = max(cutoff, (v["published_at"] or cutoff)[:10])
        metrics, err = video_metrics(access, vid, v_start, end.isoformat())
        dur = durs.get(vid)
        rec = {"video_id": vid, "title": v["title"], "published_at": v["published_at"],
               "duration_s": dur, "content_type": content_type_from_duration(dur),
               "metric_date": date, "metrics": metrics, "error": err}
        age_days = (end - dt.date.fromisoformat((v["published_at"] or cutoff)[:10])).days
        if age_days <= RETENTION_MAX_AGE_DAYS:
            rec["retention"] = video_retention(access, vid, v_start, end.isoformat())
            rec["traffic"] = video_traffic(access, vid, v_start, end.isoformat())
        videos.append(rec)

    snap = {
        "date": date,
        "pulled_at": dt.datetime.now().isoformat(timespec="seconds"),
        "window_days": LOOKBACK_DAYS,
        "window": {"start": cutoff, "end": end.isoformat()},
        "channel": {"title": title,
                    "subs": stats.get("subscriberCount"),
                    "total_videos": stats.get("videoCount"),
                    "lifetime_views": stats.get("viewCount"),
                    "window": cwin, "split": split},
        "videos": videos,
        "notes": "Per-video metrics are cumulative over the video's window (publish→today, "
                 "capped at 28d). impressions/CTR intentionally absent (not in any API). "
                 "content_type is a duration heuristic (<=180s => SHORTS).",
    }
    os.makedirs(METRICS_DIR, exist_ok=True)
    os.makedirs(INTEL_DIR, exist_ok=True)
    mpath = os.path.join(METRICS_DIR, f"{date}.json")
    with open(mpath, "w", encoding="utf-8") as f:
        json.dump(snap, f, indent=2)
    dpath = os.path.join(INTEL_DIR, f"{date}.md")
    write_digest(dpath, snap)

    ok = sum(1 for v in videos if v.get("metrics"))
    detail = f"{ok}/{len(videos)} recent videos with metrics (window {cutoff}→{end})"
    return "ok", os.path.relpath(mpath, REPO), detail


def main(argv=None):
    date = argv[0] if argv else None
    status, out, detail = run(date)
    if status == "no-token":
        print(detail, file=sys.stderr)
        return 2
    print(f"\n=== analytics_pull: {status} ===\n{detail}\n  metrics -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
