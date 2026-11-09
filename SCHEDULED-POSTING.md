# Scheduled posting (laptop can be off)

The video **build** needs this Mac (local models + Chrome + Claude), but **publishing**
does not. So we split them: build + queue on the Mac whenever it's on; a GitHub Action
publishes at 9am / 5pm IST on its own.

## Flow
1. **Build on the Mac** (any time it's on): make the short and stage a slug dir with
   `video.mp4`, `youtube.json`, `instagram.json`, `facebook.json`
   (e.g. `/post`, or `pipeline/run.sh --build-only`, or the manual faceless-shorts steps).
2. **Queue it:** `python3 pipeline/enqueue.py <slug-dir>`
   - hosts the video on a permanent public URL (Cloudinary),
   - writes `queue/<timestamp>.json` (URL + per-platform metadata),
   - commits + pushes it to `main`.
3. **GitHub Actions publishes** (`.github/workflows/post.yml`): at **03:30 & 11:30 UTC
   (09:00 & 17:00 IST)** it takes the OLDEST `queue/*.json`, posts it to YouTube +
   Instagram + Facebook (public), and moves it to `posted/`. Queue empty → it does nothing.

Queue several videos in advance and they go out one per slot (oldest first), two per day.

## Secrets (in repo Settings → Secrets and variables → Actions)
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_USER_ID`, `IG_ACCESS_TOKEN`,
`FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`. (Cloudinary creds stay local — only the Mac hosts.)

## Test it now
`gh workflow run post-scheduled-video` (or Actions tab → Run workflow). With an empty
queue it just prints "nothing to post"; with one queued it publishes immediately.

## Notes
- GitHub cron is **best-effort** — runs can be delayed several minutes at peak load.
- Tokens expire: Instagram/Facebook long-lived tokens last ~60 days — refresh the secrets
  when posts start failing with an auth error.
- Each run uses ~2–5 min of Actions minutes (well within the free tier).
