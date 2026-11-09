---
name: post
description: Use when the user types /post — build ONE faceless short end to end for the addy_creates channel and AUTO-PUBLISH it public. Picks a fresh topic, writes the Hinglish script, generates the Kokoro voice + word-synced captions + 3D shots, renders, QAs, then uploads PUBLIC to YouTube, Instagram and Facebook. Fully autonomous: never ask the user to confirm — make the best call and proceed. Runs the whole thing in THIS Claude session (you are already signed in), not the headless launchd path.
---

# /post — make and publish one faceless short

Run the whole daily pipeline once, right now, in this session, and publish it public to all three platforms. This replaces typing out "build a video and post it public". **Do not ask the user to confirm anything** — the channel-mind rules are permanent; make sensible calls and proceed. If a real blocker stops you, stop and report it (never publish a broken video).

## Config (locked by the user 2026-11-09 — do not change without being told)
- **Style:** Deep Dive 3D (`deep-dive`). On this GPU-less Mac a full render is slow (~30–45 min) — tell the user up front and render in the background with `SOFTWARE_GL`.
- **Topic:** always AUTO-PICK a fresh one (never reuse anything in `used-topics.log`).
- **Platforms:** YouTube + Instagram + Facebook, all **public**.
- **Publish mode:** automatic — build, QA, then post immediately. No confirmation step.
- **Voice/language:** Hinglish only, `hf_beta` (default) or `hm_omega`. Never an English voice or English captions.

## Paths
- Brain + pipeline: `/Users/ajay/Downloads/YT/pipeline/` → `channel-mind.md` (HARD RULES), `niche.md`, `script.md`, `voice.md`, `used-topics.log`, `.env`, uploaders (`upload_youtube.py`, `upload_instagram.py`, `upload_facebook.py`, `host_file.py`, `common.py`), `run.sh`, `prompt.md` (the build + JSON contract).
- Video engine: the **`faceless-shorts`** skill (invoke it and follow it fully). Node 22: `~/.nvm/versions/node/v22.23.1/bin` must be on PATH for `node`/`capture.mjs`.
- Workspace: `~/yt-auto/{queue,published,logs}`.

## Steps
1. **Read the brain** — `channel-mind.md`, `niche.md`, `script.md`, `voice.md`, `used-topics.log`. Obey every HARD RULE.
2. **Pick ONE fresh topic** in the niche (Hinglish "kya hota hai" body/science explainer) that is NOT in `used-topics.log`. (You may use the `yt-viral` skill to check what's trending first.)
3. **Build the short** — invoke the `faceless-shorts` skill, style `deep-dive`:
   - `bash ~/.claude/skills/faceless-shorts/scripts/new_video.sh deep-dive <slug>` (creates `~/faceless-shorts/<slug>/`). Read that style's `STYLE.md` fully before planning.
   - Write `script.json`: Hinglish per line — `say` = Devanagari (what the voice speaks), `text` + `caps` = Roman Hinglish (captions + word timing, exactly one `*yellow` word per chunk). `voice: "hf_beta"`, ~11 cut-lines, ~35–45 s, `sources` listed and accurate.
   - Timing: `~/.claude/skills/faceless-shorts/scripts/py ~/.claude/skills/faceless-shorts/scripts/voice.py .` then `… words.py .`
   - Rewrite `src/shots.js` (one shot per line). `node tools/capture.mjs check` (must print CHECK OK) → `node tools/capture.mjs cues` → `~/.claude/skills/faceless-shorts/scripts/py tools/mix.py .`
   - **QA:** low-res sheet first — `SOFTWARE_GL=1 QS='&res=0.6&aa=0&shadow=1024' node tools/capture.mjs sheet review/all.jpg 1 10` — READ the whole sheet, fix anything wrong, re-render the sheet. Never ship a frame you haven't looked at.
   - **Final render (background, full res, sharp):** `SOFTWARE_GL=1 QS='&res=1&aa=1&shadow=2048' FPS=24 node tools/capture.mjs video renders/final.mp4` → 1080×1920. (res<1 / aa=0 is QA-only; it causes the upload blur.) Wait for it to finish.
4. **Stage** into `~/yt-auto/queue/<date>_<HHMM>/`: `video.mp4` (the final render), `cover.jpg` (a strong frame, e.g. `ffmpeg -ss <t> -i final.mp4 -frames:v 1 -q:v 2 cover.jpg`), and `youtube.json`, `instagram.json`, `facebook.json` (schemas in `pipeline/prompt.md`). Titles/captions: Hinglish, honest, **never "AI" or "faceless"**, YouTube `"privacy": "public"`, IG caption ends with hashtags.
5. **Pre-flight `.env`** (`/Users/ajay/Downloads/YT/pipeline/.env`): `PIPELINE_ARMED=yes`, `YT_PRIVACY=public`, `HOST_PROVIDER=cloudinary` (Instagram's host). Required keys already present: `YT_CLIENT_ID/SECRET/REFRESH_TOKEN`, `IG_USER_ID/ACCESS_TOKEN`, `FB_PAGE_ID/FB_PAGE_ACCESS_TOKEN`.
6. **Publish (public):** `cd /Users/ajay/Downloads/YT/pipeline && bash run.sh --post ~/yt-auto/queue/<date>_<HHMM>` — because all three JSONs exist it posts YouTube + Instagram + Facebook, then archives to `~/yt-auto/published/`. Run it in the background (uploads take a few minutes). Read the three live URLs from the dir's `result.json` and report them.
7. **Log the topic:** append one line to `used-topics.log` → `YYYY-MM-DD  <topic>  (deep-dive)` so it's never repeated.

## HARD RULES (from channel-mind.md — never break)
- Hinglish narration AND captions; `hf_beta`/`hm_omega` only; never an English voice or English-only captions.
- **Never** say "AI" or "faceless" anywhere a viewer can see (title, description, caption, tags, on screen).
- Honest titles (no "you won't believe"); every fact accurate and sourced; family-safe, no gore.
- No topic repeats (check `used-topics.log`).
- **Never publish a defective video.** QA the contact sheet; if the build fails, diagnose/retry or stop and report — do not post garbage to meet a deadline.

## Notes
- This is the interactive path — the build runs in your current session, so no `claude` CLI login is needed (that's only for the headless 9am/5pm launchd runs).
- Deep Dive 3D is GPU-less here: warn "~30–45 min render" and background it; QA the low-res sheet while it renders.
- Instagram needs a public host (cloudinary, configured); Facebook and YouTube upload the local file directly.
- To change any locked choice (style, platforms, auto-publish), the user must say so — then update this file.
