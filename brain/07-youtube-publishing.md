# 7 · YouTube Publishing Configuration

## What the build stages (per video) — `queue/<slug>/youtube.json`
```json
{ "topic": "...", "style": "deep-dive",
  "title": "<=100 chars, honest, Hinglish-friendly, no 'AI'/'faceless'",
  "description": "2-4 Hinglish lines, ends with #shorts",
  "tags": ["..."], "category_id": "24", "privacy": "private",
  "video": "video.mp4", "cover": "cover.jpg" }
```
- **Privacy = `private` for week one** (review on the channel before going public). Controlled by `YT_PRIVACY` in `.env`.
- Category 24 = Entertainment (27 = Education, 23 = Comedy). Title/description/tags in Hinglish, no banned wording.

## How it posts (deterministic Python, not the AI)
- `upload_youtube.py <slug>` reads `youtube.json`, uploads via YouTube Data API v3.
- Auth: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` in `.env` (get the token once via `auth_youtube.py`).
- A vertical video ≤ 60 s becomes a Short automatically.

## Status
Credentials: see `.env` (not committed). Posting only runs when `PIPELINE_ARMED=yes`. Setup steps: `../pipeline/SETUP.md` §2.
