# 8 · Instagram Publishing Configuration

## What the build stages (per video) — `queue/<slug>/instagram.json`
```json
{ "caption": "Hinglish hook line, then the hashtags (no 'AI'/'faceless')",
  "hashtags": ["#one","#two","#three","#four","#five"],
  "video": "video.mp4", "cover": "cover.jpg" }
```

## How it posts (deterministic Python)
- `upload_instagram.py <slug>` publishes a Reel via the Instagram Graph API; `host_file.py` puts the MP4 on a
  temporary public host first (IG fetches the video from a URL).
- Auth: `IG_USER_ID`, `IG_ACCESS_TOKEN` (long-lived, ~60-day) in `.env`. Requires an IG Business/Creator account
  linked to a Facebook Page + a Meta app. Setup: `../pipeline/SETUP.md` §3.

## ⚠️ Important
- **Instagram posts are PUBLIC the instant they publish** — no private/draft via API. Only arm once the first
  videos have been reviewed. Token expires ~60 days; refresh when uploads start failing with an auth error.

## Status
Posting only runs when `PIPELINE_ARMED=yes` and `IG_ACCESS_TOKEN` is set.
