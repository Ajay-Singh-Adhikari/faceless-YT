<!-- Live invocable copy: ~/.claude/skills/package/SKILL.md (skills live in ~/.claude/skills; this repo mirror is for version control). -->

---
name: package
description: Use when the user types /package — build the COMPLETE CTR packaging for ONE addy_creates short in one command: a lint-scored title, a text-forward cover (make_cover/compose_cover), the first-second on-screen hook, description, 5 hashtags, and a pinned-comment question. Takes a staged dir (e.g. ~/yt-auto/queue/<slug>), a topic, or a Ramayan part number. Writes/updates youtube.json + instagram.json + facebook.json + cover.json and composes cover.jpg. Packaging ONLY — it never posts, schedules, or builds the video.
---

# /package — one-command CTR packaging (addy_creates)

Turns a built/queued short (or a topic/part) into click→watch→follow packaging, applying the engine.
**Never posts or schedules.** Build with `/post`; publish only on an explicit "post it now".

## Read first (the engine — obey it)
- `brain/17-packaging-ctr.md` (canonical) + `pipeline/packaging.md` (daily mirror) — the full system.
- For a **Ramayan part**: copy the ready, scored packaging from `pipeline/ramayan-packaging.md`.
- Honesty is a hard rule (channel-mind #5): no bait, the video must pay the title off; no "AI"/"faceless".

## Input
- A **staged dir** (`<dir>` with video.mp4 + the platform JSONs) → package in place, OR
- A **topic / Ramayan part N** → produce the packaging block to drop into a build.
Pick the lane: **mythology/Ramayan → gold accent**, **science "kya hota hai" → rose**.

## Steps (do all, fast)
1. **Title** — write 10 romanized-Hinglish options, front-loaded on the dramatic moment, each with an
   honest number/name (14 saal, 2 vardaan, 1 haath — never an invented stat). Lint them:
   `python3 ~/.claude/skills/yt-package/title.py /tmp/titles.txt` → keep one **scoring ≥90**, that uses
   **different words than the cover**. Add **1 honest emoji** (🚩🙏 devotional · 😢 tragic · 😱 a genuinely
   lesser-known detail). Write it into `youtube.json` + `facebook.json` `title`.
2. **Cover** — write `<dir>/cover.json`:
   `{ "headline": "<=3 words, wrap one in *stars*>", "accent": "gold|rose", "badge": "भाग N",
      "kicker": "रामायण", "t": <clean, caption-light second, never 0> }`
   then compose it: `python3 pipeline/compose_cover.py <dir>` (or preview with
   `python3 pipeline/make_cover.py --video <dir>/video.mp4 --t <sec> --headline "..." --accent gold --out <dir>/cover.jpg`).
   Headline must differ from the title. All key text stays in the centre safe-square.
3. **Hook-frame** — state the first-second on-screen hook (2–4 bold words, same promise as the title,
   different words; non-black frame 0; motion + open loop). This guides the build/edit.
4. **Description** — 2 honest Hinglish lines (restate the curiosity, soft CTA), ends `#shorts` →
   `youtube.json` + `facebook.json`.
5. **Hashtags (5, mixed reach)** — mythology `#shorts #ramayan #shriram #jaishreeram #animation`;
   science `#shorts #facts #kyahotahai #science #gyan` → `instagram.json`/`facebook.json`.
6. **Pinned comment** — one question the video opens ("Tumhe pata tha ye? 👇"). Output it for the user
   to pin when the short goes live (can't be set while scheduled-private).

## Output
If given a dir: the updated `youtube.json` / `instagram.json` / `facebook.json` / `cover.json` + the
composed `cover.jpg`, plus the hook-frame line and the pinned comment. If given a topic/part: the same
block as copy-ready text. End by confirming nothing was posted.
