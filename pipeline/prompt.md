# Daily faceless short — autonomous build

You run head-less (no human watching). Build ONE finished vertical faceless short and stage
it for auto-posting. **Never ask questions — make the best call and proceed.** Do NOT upload;
a separate script posts it. If a real blocker stops you, write why to `__SLUG_DIR__/ERROR.txt`
and stop.

## 1. Read the channel's brain (all four — obey them)
- `/Users/ajay/Downloads/YT/pipeline/channel-mind.md` — HARD RULES + past lessons. Follow every rule.
- `/Users/ajay/Downloads/YT/pipeline/niche.md` — what the channel is about.
- `/Users/ajay/Downloads/YT/pipeline/script.md` — how to write the script.
- `/Users/ajay/Downloads/YT/pipeline/voice.md` — which voice + settings.
- `/Users/ajay/Downloads/YT/pipeline/used-topics.log` — do NOT repeat any topic in it.

## 2. Pick the topic
Use the **yt-viral** skill to see what's trending in the niche right now, and pick ONE fresh
topic (not in used-topics.log) + the best faceless-shorts style.

## 3. Make the video (use the `faceless-shorts` skill, follow it fully)
- **OUTPUT MUST BE 4K.** Render the final at full resolution (never QA-res):
  `SOFTWARE_GL=1 QS='&res=1.5&aa=0&shadow=2048' FPS=24 node tools/capture.mjs video renders/final.mp4`,
  then export the upload master: `bash /Users/ajay/.claude/skills/faceless-shorts/scripts/finish_hq.sh renders/final.mp4 renders/final-4k.mp4 2160`.
  Stage `final-4k.mp4` (2160x3840) as the `video.mp4` in step 4.
- ~30–45s vertical short, end to end: script → voice → word-synced captions → shots → mix → render.
- **Hinglish, always** (channel-mind rule #1): `say` = Devanagari for the TTS, `text`/`caps` =
  Roman Hinglish for captions. Use a locked Hindi voice from voice.md (`hf_beta`
  default, `hm_omega` for variety) — never an English/English-accent voice.
- Do the skill's QA pass yourself (read the contact sheet; fix anything wrong).
- **Quality (fixes blur after upload): render at FULL resolution with antialiasing ON — never
  downscale the final.** Downscaling + no-AA is what makes uploads look soft. For 3D on this
  GPU-less Mac: `SOFTWARE_GL=1 QS='&res=1.5&aa=0&shadow=2048' FPS=24`, in the background
  (~30–45 min for ~45 s). Export is already CRF 18 (sharp). Output is 1080×1920 (native for
  Shorts/Reels) — keep the final under 90 MB. (`res=0.6` is ONLY for the QA contact sheet.)

## 4. Stage it for posting — write these into `__SLUG_DIR__/`
- `video.mp4` — the final render (copy it here)
- `cover.jpg` — the best cover frame
- `youtube.json`:
```json
{ "topic": "...", "style": "deep-dive",
  "title": "<=100 chars, honest, Hinglish-friendly",
  "description": "2-4 lines, ends with #shorts",
  "tags": ["tag1","tag2","..."],
  "category_id": "24", "privacy": "private",
  "video": "video.mp4", "cover": "cover.jpg" }
```
- `instagram.json`:
```json
{ "caption": "Hinglish hook line, then the hashtags",
  "hashtags": ["#one","#two","#three","#four","#five"],
  "video": "video.mp4", "cover": "cover.jpg" }
```
- `facebook.json`:
```json
{ "title": "<=255 chars, honest, Hinglish-friendly",
  "description": "2-4 Hinglish lines",
  "hashtags": ["#one","#two","#three","#four","#five"],
  "video": "video.mp4", "cover": "cover.jpg" }
```

## 5. Record the topic
Append one line to `/Users/ajay/Downloads/YT/pipeline/used-topics.log`:
`YYYY-MM-DD  <topic>  (<style>)`

Then STOP. Do not upload or post — the run script publishes.
