---
name: post
description: Use when the user types /post — build ONE faceless short end to end for the addy_creates channel and SCHEDULE it. Picks a fresh topic, writes the Hinglish script, generates the Kokoro voice (random hf_beta/hm_omega) + word-synced captions + 3D shots, renders, QAs, then queues it for the next free 9am/5pm IST slot (the GitHub Action posts it to YouTube, Instagram and Facebook at that time — nothing goes public immediately). Cleans up all local files after queueing. Fully autonomous: never ask the user to confirm — make the best call and proceed. Runs the whole thing in THIS Claude session (you are already signed in), not the headless launchd path.
---

# /post — make and schedule one faceless short

Run the whole daily pipeline once, right now, in this session, and **schedule** it for the next free 9am/5pm IST slot (it does NOT go public immediately). This replaces typing out "build a video and schedule it". **Do not ask the user to confirm anything** — the channel-mind rules are permanent; make sensible calls and proceed. If a real blocker stops you, stop and report it (never publish a broken video).

## Config (locked by the user — do not change without being told)
- **Style:** Deep Dive 3D (`deep-dive`). On this GPU-less Mac a full render is slow (~30–45 min) — tell the user up front and render in the background with `SOFTWARE_GL`.
- **Topic:** always AUTO-PICK a fresh one (never reuse anything in `used-topics.log`).
- **Platforms:** YouTube + Instagram + Facebook.
- **Publish mode (updated 2026-11-10):** **SCHEDULE, never public-now.** The video is queued for the next free 9am/5pm IST slot and the GitHub Action (`.github/workflows/post.yml`) posts it when that slot arrives. So building 10 shorts fills the next 5 days (2/day), not 10 public posts right now. No confirmation step.
- **Voice (updated 2026-11-10):** Hinglish only, and **randomly `hf_beta` (female) or `hm_omega` (male) each run** — pick it with `python3 /Users/ajay/Downloads/YT/pipeline/pick_voice.py`. Never an English voice or English captions.
- **Local storage (updated 2026-11-10):** after queueing, **delete all local build files** (the `~/faceless-shorts/<slug>` project and the `~/yt-auto/queue/<slug>` staging) — the video lives on the public host + git queue, so nothing needs to stay on the Mac. `enqueue.py --cleanup` does this (see steps 4 & 6).

## Paths
- Brain + pipeline: `/Users/ajay/Downloads/YT/pipeline/` → `channel-mind.md` (HARD RULES), `niche.md`, `script.md`, `voice.md`, `used-topics.log`, `.env`, uploaders (`upload_youtube.py`, `upload_instagram.py`, `upload_facebook.py`, `host_file.py`, `common.py`), `run.sh`, `prompt.md` (the build + JSON contract).
- Video engine: the **`faceless-shorts`** skill (invoke it and follow it fully). Node 22: `~/.nvm/versions/node/v22.23.1/bin` must be on PATH for `node`/`capture.mjs`.
- Workspace: `~/yt-auto/{queue,published,logs}`.

## Steps
1. **Read the brain** — `channel-mind.md`, `niche.md`, `script.md`, `voice.md`, `used-topics.log`. Obey every HARD RULE.
2. **Pick ONE fresh topic** in the niche (Hinglish "kya hota hai" body/science explainer) that is NOT in `used-topics.log`. (You may use the `yt-viral` skill to check what's trending first.)
3. **Build the short** — invoke the `faceless-shorts` skill, style `deep-dive`:
   - `bash ~/.claude/skills/faceless-shorts/scripts/new_video.sh deep-dive <slug>` (creates `~/faceless-shorts/<slug>/`). Read that style's `STYLE.md` fully before planning.
   - **Pick the voice at random:** `python3 /Users/ajay/Downloads/YT/pipeline/pick_voice.py` → `hf_beta` or `hm_omega`. Use whatever it returns as the script's `voice` (do NOT always use the female voice).
   - Write `script.json`: Hinglish per line — `say` = Devanagari (what the voice speaks), `text` + `caps` = Roman Hinglish (captions + word timing, exactly one `*yellow` word per chunk). `"voice": "<the one pick_voice.py returned>"`, ~11 cut-lines, ~35–45 s, `sources` listed and accurate.
   - Timing: `~/.claude/skills/faceless-shorts/scripts/py ~/.claude/skills/faceless-shorts/scripts/voice.py .` then `… words.py .`
   - Rewrite `src/shots.js` (one shot per line). `node tools/capture.mjs check` (must print CHECK OK) → `node tools/capture.mjs cues` → `~/.claude/skills/faceless-shorts/scripts/py tools/mix.py .`
   - **QA:** low-res sheet first — `SOFTWARE_GL=1 QS='&res=0.6&aa=0&shadow=1024' node tools/capture.mjs sheet review/all.jpg 1 10` — READ the whole sheet, fix anything wrong, re-render the sheet. Never ship a frame you haven't looked at.
   - **Final render (background, full res, sharp):** `SOFTWARE_GL=1 QS='&res=1&aa=1&shadow=2048' FPS=24 node tools/capture.mjs video renders/final.mp4` → 1080×1920. (res<1 / aa=0 is QA-only; it causes the upload blur.) Wait for it to finish.
4. **Stage** into `~/yt-auto/queue/<date>_<HHMM>/`: `video.mp4` (the final render), `cover.jpg` (a strong frame, e.g. `ffmpeg -ss <t> -i final.mp4 -frames:v 1 -q:v 2 cover.jpg`), and `youtube.json`, `instagram.json`, `facebook.json` (schemas in `pipeline/prompt.md`). Titles/captions: Hinglish, honest, **never "AI" or "faceless"**, YouTube `"privacy": "public"` (it becomes public when the slot posts it), IG caption ends with hashtags.
   - Also write a `.project` marker so cleanup removes the build project too: `echo ~/faceless-shorts/<slug> > ~/yt-auto/queue/<date>_<HHMM>/.project` (absolute path).
5. **Pre-flight `.env`** (`/Users/ajay/Downloads/YT/pipeline/.env`): `PIPELINE_ARMED=yes`, `HOST_PROVIDER=cloudinary` (hosts the video for the queue), `CLOUDINARY_CLOUD_NAME` + `CLOUDINARY_UPLOAD_PRESET` (unsigned). Required keys already present: `YT_CLIENT_ID/SECRET/REFRESH_TOKEN`, `IG_USER_ID/ACCESS_TOKEN`, `FB_PAGE_ID/FB_PAGE_ACCESS_TOKEN`.
6. **Schedule (do NOT post public now):** `cd /Users/ajay/Downloads/YT/pipeline && bash run.sh --post ~/yt-auto/queue/<date>_<HHMM>` — this runs `enqueue.py --cleanup`, which hosts the video, assigns it the **next free 9am/5pm IST slot**, pushes a small queue entry to git, and **deletes the local build** (the staged dir + the `~/faceless-shorts/<slug>` project named in `.project`). The `post.yml` GitHub Action publishes it to YouTube + Instagram + Facebook when that slot arrives. Run it in the background (hosting takes a minute). Report the **scheduled time** (from enqueue's `scheduled_for=` line), and show the full schedule with `python3 /Users/ajay/Downloads/YT/pipeline/slotplan.py`.
7. **Log the topic:** append one line to `used-topics.log` → `YYYY-MM-DD  <topic>  (deep-dive)` so it's never repeated.
8. **Confirm local is clean:** `~/faceless-shorts/<slug>` and `~/yt-auto/queue/<date>_<HHMM>` should be gone. If enqueue didn't remove them (e.g. it failed), remove them yourself — never leave build files on the Mac.

## HARD RULES (from channel-mind.md — never break)
- Hinglish narration AND captions; `hf_beta`/`hm_omega` only; never an English voice or English-only captions.
- **Never** say "AI" or "faceless" anywhere a viewer can see (title, description, caption, tags, on screen).
- Honest titles (no "you won't believe"); every fact accurate and sourced; family-safe, no gore.
- No topic repeats (check `used-topics.log`).
- **Never publish a defective video.** QA the contact sheet; if the build fails, diagnose/retry or stop and report — do not post garbage to meet a deadline.

## Notes
- This is the interactive path — the build runs in your current session, so no `claude` CLI login is needed (that's only for the headless 9am/5pm launchd runs).
- Deep Dive 3D is GPU-less here: warn "~30–45 min render" and background it; QA the low-res sheet while it renders.
- **Scheduling model:** nothing is posted at `/post` time. `enqueue.py` hosts the video on Cloudinary and pushes a tiny queue entry to git with a `scheduled_for` slot; the `post.yml` GitHub Action (cron 03:30 & 11:30 UTC = 9am/5pm IST) publishes the due entry to all three platforms — so the Mac can be off at post time. Instagram has no native API scheduling, which is why the publish is deferred to the slot-time Action rather than scheduled on Instagram itself.
- **Next free slot:** `slotplan.py` assigns each video the earliest 9am/5pm IST slot not already taken, so a batch fills consecutive slots across the coming days. `python3 .../slotplan.py` lists what's scheduled.
- **No local clutter:** after queueing, nothing stays on the Mac — `enqueue.py --cleanup` deletes the staged dir and the `~/faceless-shorts/<slug>` project (via the `.project` marker). The video is safe on the host + git until it posts.
- To change any locked choice (style, platforms, scheduling vs public, voice policy), the user must say so — then update this file.
