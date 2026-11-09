# yt-auto — setup & go-live guide

A **twice-daily (9am + 5pm)** pipeline that **makes a faceless AI short, then
auto-posts it to YouTube and Instagram** — two videos a day. Each day it first
*learns* from how past uploads performed and improves its own docs, then builds.
The AI only *builds* the video; plain Python scripts do the *posting*, so a bad
render can't trigger a weird post.

```
pipeline/
  run.sh                 ← launchd fires this at 9am & 5pm (also run by hand to test)
  prompt.md              ← daily brief: build the short
  prompt-analyze.md      ← daily "learn" brief: analyze past uploads, improve the docs
  channel-mind.md        ← the channel's memory: hard rules + lessons from your feedback
  niche.md               ← EDIT: what your channel is about
  script.md              ← EDIT: how scripts are written (the Hinglish pattern)
  voice.md               ← EDIT: which voices (hf_beta / hm_omega), Hinglish
  auth_youtube.py        ← run once: gets your YouTube refresh token
  upload_youtube.py      ← posts to YouTube (reads youtube.json)
  upload_instagram.py    ← posts a Reel to Instagram (reads instagram.json)
  host_file.py           ← temp public host for the IG video URL
  common.py              ← shared helpers (no pip installs needed)
  .env.example           ← copy to .env and fill in your keys
  com.ajay.yt-auto.plist ← the 9am + 5pm schedule
Runtime workspace:  ~/yt-auto/{queue,published,logs,analysis}
Per video, staged in queue/<date>_<time>/: video.mp4, cover.jpg, youtube.json, instagram.json
```

## ⚠️ Read before you arm this
- **Daily auto-posted AI videos are a real risk to a channel.** YouTube and
  Instagram both have policies on mass-produced / repetitive automated content;
  low-quality faceless uploads can hurt reach or monetization. Watch the first
  week closely.
- **Instagram posts are PUBLIC the instant they publish** — the API has no
  private/draft mode. There's no undo except deleting the Reel.
- **YouTube** uploads default to `private` (`YT_PRIVACY` in `.env`) so you can
  review on the channel before flipping to public. Recommended for week one.
- Nothing posts until you set **`PIPELINE_ARMED=yes`** in `.env`. Until then,
  the job still *builds* the video and stages it in `~/yt-auto/queue/` for you.
- A heads-up on your other channel: your `voice.md` is an **on-camera hostel/trek**
  channel (@Hostel_Life_3). These faceless shorts are a *different* kind of
  content — decide whether they go to that channel or a separate faceless one.

---

## Step 0 — one-time: confirm the video maker works
The faceless-shorts skill needs Node 22+, ffmpeg, Chrome, and its models.
```bash
bash /Users/ajay/.claude/skills/faceless-shorts/scripts/setup.sh    # until it prints "All set"
bash /Users/ajay/.claude/skills/faceless-shorts/scripts/selftest.sh # until "SELFTEST PASSED"
```
(Node: v22.23.1 is already installed and `run.sh` points at it. `selftest.sh`
also renders a tiny clip, so passing it confirms the render engine works.)

**Auth for the build:** the headless build needs a logged-in Claude. Either keep
the `claude` CLI logged into your subscription (free; run `claude` once and sign
in — note it expires periodically), or put `ANTHROPIC_API_KEY` in `.env` (bills
per run). `run.sh` uses the key if present, else the CLI login.

## Step 1 — make your .env
```bash
cd /Users/ajay/Downloads/YT/pipeline
cp .env.example .env
chmod 600 .env
```
Edit `niche.md` too — say what your channel is actually about.

## Step 2 — YouTube keys
1. [console.cloud.google.com](https://console.cloud.google.com) → your project →
   **Enable** "YouTube Data API v3".
2. **Credentials → Create credentials → OAuth client ID → type: Desktop app.**
3. Copy the **Client ID** and **Client secret** into `.env`
   (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`).
4. Get your refresh token (opens a browser, log in, approve):
   ```bash
   python3 auth_youtube.py
   ```
   It writes `YT_REFRESH_TOKEN` into `.env` for you. Done.

## Step 3 — Instagram keys (the fiddly one)
You need: an IG **Business or Creator** account, linked to a **Facebook Page**,
plus a Meta app and a long-lived token.
1. Convert your IG account to Business/Creator (IG app → Settings → Account type)
   and link it to a Facebook Page.
2. [developers.facebook.com](https://developers.facebook.com) → **Create App** →
   use case "Other" → type **Business**. Add the **Instagram Graph API** product.
3. In the **Graph API Explorer**: select your app, add permissions
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`,
   `pages_read_engagement`, `business_management`; generate a **User token**.
4. Exchange it for a **long-lived token** (lasts ~60 days):
   ```bash
   curl "https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=APP_ID&client_secret=APP_SECRET&fb_exchange_token=SHORT_TOKEN"
   ```
5. Find your IG user id:
   ```bash
   curl "https://graph.facebook.com/v21.0/me/accounts?access_token=LONG_TOKEN"
   # -> take the Page id, then:
   curl "https://graph.facebook.com/v21.0/PAGE_ID?fields=instagram_business_account&access_token=LONG_TOKEN"
   ```
6. Put `IG_USER_ID` and `IG_ACCESS_TOKEN` (the long-lived one) into `.env`.
   > Tokens expire (~60 days). When IG uploads start failing with an auth error,
   > redo steps 3-4 for a fresh token. (We can automate refresh later.)

## Step 4 — test WITHOUT posting
```bash
cd /Users/ajay/Downloads/YT/pipeline
./run.sh --build-only
```
This builds one short into `~/yt-auto/queue/<date>_<time>/` and stops. Open the
`video.mp4` and check `youtube.json` / `instagram.json`. If it looks good:

## Step 5 — test the uploaders (your call — this posts for real)
With `.env` keys filled and `PIPELINE_ARMED=yes`:
```bash
./run.sh --post ~/yt-auto/queue/<date>        # posts that built video
```
Check the YouTube (private) video and the IG Reel. Fix anything, then:

## Step 6 — arm the schedule (9am & 5pm)
```bash
cp /Users/ajay/Downloads/YT/pipeline/com.ajay.yt-auto.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.ajay.yt-auto.plist
# verify:
launchctl list | grep yt-auto
```
To stop it:
```bash
launchctl unload ~/Library/LaunchAgents/com.ajay.yt-auto.plist
```
Logs for every run: `~/yt-auto/logs/`.

---
### What runs where
| Piece | Where | Why |
|---|---|---|
| Learn phase (analyze past uploads, update docs) | Claude session on your Mac, once/day | needs the skills + channel data |
| Video render + topic pick + script | Claude session on your Mac (`claude -p`) | needs the skills + local models (can't run in GitHub Actions) |
| YouTube / Instagram posting | plain Python here | deterministic, auditable |
| Keys | local `.env` (chmod 600) | the job runs on your Mac, not in the cloud — GitHub secrets wouldn't help |
| Schedule | macOS `launchd` at 09:00 & 17:00 | two videos a day |
