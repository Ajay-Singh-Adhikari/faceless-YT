# CLAUDE.md — faceless-YT channel (addy_creates)

Permanent rules for this project. Follow them on every task. The channel's full brain and
mistake log live in `pipeline/channel-mind.md`; these are the hard rules that must never be broken.

## Posting to real accounts
- **Confirm before you publish or schedule anything live.** Build, QA and stage autonomously, but get
  an explicit "post it now" from the user before pushing to YouTube, Instagram or Facebook — **especially**
  when posting was just found broken or the session has turned into fixing/debugging. The user's live
  instruction always overrides `/post`'s "schedule autonomously" default. (See channel-mind.md Mistake #6.)
- **Never post a duplicate video.** Always check `pipeline/used-topics.log` and pick a fresh topic that is
  not already in it. Changing the cover/thumbnail of an EXISTING post is not a new post — never conflate the two.
- **Every platform must get a proper, non-black cover on every upload** — YouTube, Instagram AND Facebook.
  Attach the picked cover; never let it fall back to frame 0 (the black fade-in). IG uses `cover_url`/`thumb_offset`,
  FB uses `thumb`, YT uses `thumbnails.set` (needs a verified channel). (See channel-mind.md Mistake #5 + the
  `cover-photo-upload` memory.)

## Video quality
- **Everything we build is 4K (2160×3840) — no exceptions, from 2026-11-11 onward.** Render 3D shorts natively in
  4K on the M4 GPU: `QS='&res=2&aa=1&shadow=2048&out=2' FPS=24 node tools/capture.mjs video renders/final.mp4`
  (no `SOFTWARE_GL`). Check `ffprobe` width = 2160 before delivering or uploading anything; a 1080p final is a
  defect. Only where native 4K isn't possible (2D styles, or a video already rendered and its project deleted),
  upscale with `finish_hq.sh … 2160`. Covers: scaled to 1080×1920 so they stay under the 2 MB thumbnail limit.
  (See channel-mind.md entry #12 + the `render-quality-full-res` memory.)

## Long-form lane (`/long-post`) — LOCKED SPEC (owner, 2026-12-05)
- **Length: 8–10 minutes.** `/long-post` builds a true long-form story (~480–600s), NOT a short. Folklore,
  mythology, desi relatable, comedy, or any narrated story with an arc that sustains the runtime.
- **Frame: 9:16 vertical, native 4K (2160×3840).** `plan.json` uses `w: 2160, h: 3840`; verify `ffprobe`
  width = 2160 AND height = 3840 (and duration ≈ 480–600s) before staging. Wrong ratio or 1080p = defect, reject it.
- **Target: YOUTUBE ONLY.** Do NOT stage, host, or publish `/long-post` videos to Instagram or Facebook. Stage
  only `video.mp4` (4K) + `cover.jpg` + `youtube.json`; on "post it now" upload to YouTube only. (IG/FB stay the
  cross-post targets for the SHORT lanes `/post` + `/anim-post` only.)
- Full spec: `~/.claude/skills/long-post/SKILL.md` + `pipeline/long-post-pipeline.md`.

## Reporting & learning
- **Log every issue the user reports into the mistakes database** — `pipeline/channel-mind.md` §3 (and
  `brain/11-feedback-mistakes.md`): what happened, root cause, and a permanent prevention rule. Then fix the
  process, not just the one video. (Protocol: channel-mind.md §4.)
