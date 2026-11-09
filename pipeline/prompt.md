# Daily faceless short — autonomous build

You are running head-less (no human watching). Your job: produce ONE finished,
vertical faceless short and stage it for auto-posting. Do NOT upload anything —
a separate script posts it. Work end to end without asking questions; if a real
blocker stops you, write the reason to `__SLUG_DIR__/ERROR.txt` and stop.

## 1. Pick the topic
- Read `/Users/ajay/Downloads/YT/pipeline/niche.md` (what this channel is about).
- Read `/Users/ajay/Downloads/YT/pipeline/used-topics.log` (already-used topics — do NOT repeat any of them).
- Optionally use the **yt-viral** skill to see what's working right now in this niche.
- Choose ONE fresh topic that fits a faceless short, and the best faceless-shorts
  style for it (deep-dive / night-file / inside-out / stick-story / paper-atlas / tall-tale).

## 2. Make the video (use the `faceless-shorts` skill, follow it fully)
- Build a ~30-45s vertical short end to end: script → voice → word-synced captions
  → shots → mix → render.
- **Language: Hinglish** narration + captions by default (Roman Hindi + everyday
  English; keep names/places/anchor words in English) — follow the skill's default.
- Do the skill's QA pass yourself (read the contact sheet; fix anything wrong) —
  nothing ships that you haven't looked at.
- This Mac may have no GPU: for 3D styles render with
  `SOFTWARE_GL=1 QS='&res=0.6&aa=0&shadow=1024' FPS=24` and run it in the background.
- Keep the final file UNDER 90 MB (make a share copy with ffmpeg if larger).

## 3. Stage it for posting
Into the folder `__SLUG_DIR__/` put exactly:
- `video.mp4`  — the final render (copy it here)
- `cover.jpg`  — the best cover frame
- `package.json` — with this exact shape:

```json
{
  "topic": "one-line topic",
  "style": "deep-dive",
  "title": "YouTube title, <=100 chars, no clickbait lies",
  "description": "2-4 lines for YouTube, ends with #shorts",
  "tags": ["tag1","tag2","..."],
  "hashtags": ["#one","#two","#three","#four","#five"],
  "ig_caption": "Instagram caption — a hook line, then the hashtags",
  "category_id": "24",
  "video": "video.mp4",
  "cover": "cover.jpg"
}
```

Title/description/tags rules: honest, specific, match the video; 5-8 hashtags;
no "you won't believe" clickbait. (The yt-package / yt-seo skills can help.)

## 4. Record the topic
Append one line to `/Users/ajay/Downloads/YT/pipeline/used-topics.log`:
`YYYY-MM-DD  <topic>  (<style>)`

Then stop. Do not upload. Do not post. The run script handles publishing.
