# Packaging (titles · covers · hook-frames) — run on EVERY build

> Canonical: `../brain/17-packaging-ctr.md`. Per-series ready packaging: `ramayan-packaging.md`.
> A Short is sold by 4 surfaces, not just a thumbnail: (1) first 1 s of video, (2) title, (3) cover
> (profile grid → binge/subscribe), (4) description + pinned comment. Package all four. Honest always.

## 1. Title — write 10, lint, keep a 90+ winner
- Romanized Hinglish, house style (e.g. "… Kya Hota Hai?"). Front-load the dramatic moment.
- A concrete **number/name** beats adjectives — but **honest only** (14 saal, 2 vardaan, 1 haath;
  NEVER an invented count). ≤ ~45 chars ideal, ≤ 60 hard. ≤ 2 ALL-CAPS Latin words. No hype words.
- No "AI"/"faceless". No bait (video MUST pay it off). **Title text ≠ cover text.**
```bash
printf '%s\n' "title one" "title two" ... > /tmp/t.txt
python3 ~/.claude/skills/yt-package/title.py /tmp/t.txt     # keep score >= 90
```

## 2. Hook-frame (the real "thumbnail" in the feed)
- **Frame 0 must be visible, NOT black** (no cold fade-from-black open — feed sees black, scrolls).
- **Burn the hook as 2–4 bold words on screen in the first ~1 s** — same promise as the title, different words.
- Motion from frame 1 (no still open). Open a loop that only closes at the end.

## 3. Cover — text-forward, composed (never a raw frame, never t=0)
```bash
# mythology / Ramayan  (gold accent = genre colour):
python3 pipeline/make_cover.py --video renders/final.mp4 --t <clean_moment_sec> \
    --kicker "रामायण" --badge "भाग N" --headline "दो *शब्द* तीन" --accent gold --out cover.jpg
# science "kya hota hai"  (rose = brand Rose Neon):
python3 pipeline/make_cover.py --video renders/final.mp4 --t <sec> \
    --headline "ANDAR *YE* HOTA HAI" --accent rose --out cover.jpg
```
- Headline ≤ 3 words (auto-fits; it warns if >3). One word in `*stars*` = accent colour.
- Pick `--t` at a **dramatic, caption-light** moment (scene change / wide beat), never t=0.
- All key text stays in the centre safe-square (survives IG grid centre-crop). Badge = series + part.
- Stage this `cover.jpg` in the platform JSONs exactly as today (Mistake #5 plumbing unchanged).

**Wired flow (automatic):** you don't have to run `make_cover.py` by hand for a real build — write a
**`cover.json`** brief in the staged dir and the scheduler (`run.sh` → `compose_cover.py`) composes
`cover.jpg` before enqueue, every time:
```json
{ "headline": "धनुष *टूट* गया", "accent": "gold", "badge": "भाग 8", "kicker": "रामायण", "t": 9.5 }
```
If `cover.json` is missing it still composes one (headline from the title, accent auto-picked by topic),
so a cover is never a raw black frame. Run `make_cover.py` by hand only to preview.

**Clean plate (pristine covers, no burned captions):** the final render has captions burned in; the
scrim hides small ones but a big centre caption can bleed through. To get a caption-free plate, render
one and point `cover.json` `"plate"` at it (e.g. `"renders/cover-plate.png"`); `compose_cover.py` also
auto-uses `<project>/renders/cover-plate.png` if it exists. To enable the renderer to emit one, gate the
caption draw in the style engine (`src/main.js`: `if (!OP.noCaps) drawCaption(t);`) and add a
`capture.mjs cover <out> <t>` path that sets `OP.noCaps=true` before `OP.frame(t)`. Until then, pick a
caption-light `--t`.

## 4. Description + hashtags + pinned comment
- Description: 2 honest Hinglish lines (restate the curiosity, different words) + soft CTA, end `#shorts`.
- 5 hashtags, mixed reach — mythology: `#shorts #ramayan #shriram #jaishreeram #animation`;
  science: `#shorts #facts #kyahotahai #science #gyan`.
- Plan a **pinned first comment** = the one question the video opens ("Tumhe pata tha ye? 👇").

## 5. Series chaining (subs)
- Last line / end card points to the **next part** ("Agla bhaag kal"). Keep cover badge + wordmark
  + accent identical across the series. Playlist every part.

## 6. Checklist
title(90+ ✱≠cover) · hookframe(non-black + burned hook + motion) · cover(make_cover, clean plate,
badge) · desc+5 tags+pinned-Q · forward end-line · log title/cover used.
