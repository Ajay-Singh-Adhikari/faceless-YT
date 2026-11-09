# 14 · Facebook Publishing Configuration

Third upload platform (alongside YouTube #7 and Instagram #8). Same video, its own metadata file.

## What the build stages (per video) — `queue/<slug>/facebook.json`
```json
{ "title": "<=255 chars, honest, Hinglish-friendly, no 'AI'/'faceless'",
  "description": "2-4 Hinglish lines",
  "hashtags": ["#one","#two","#three","#four","#five"],
  "video": "video.mp4", "cover": "cover.jpg" }
```

## How it posts (deterministic Python)
- `upload_facebook.py <slug>` posts the video to a Facebook Page via the Graph API
  (`POST /{FB_PAGE_ID}/videos` with `file_url` + `title` + `description`); `host_file.py` supplies the public
  URL (same mechanism as Instagram).
- **Auth:** `FB_PAGE_ID` + `FB_PAGE_ACCESS_TOKEN` in `.env` — a Page access token with `pages_manage_posts` +
  `pages_read_engagement`. This is the **same Meta app as Instagram**; get the Page token from
  `GET /me/accounts` (the IG setup in `../pipeline/SETUP.md` §3 already surfaces the Page).

## ⚠️ Safety
- **`FB_PUBLISHED=false`** uploads an **unpublished draft** you approve in Meta Business Suite first
  (recommended for week one — parallels YouTube's `private`). Default (`true`) publishes immediately and is PUBLIC.
- Posting only runs when `PIPELINE_ARMED=yes` and `FB_PAGE_ACCESS_TOKEN` is set.

## Status
Uploader + config built. Needs `FB_PAGE_ID` + `FB_PAGE_ACCESS_TOKEN` in `.env` (not committed) to go live.
