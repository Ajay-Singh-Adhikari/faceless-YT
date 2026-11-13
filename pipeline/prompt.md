# Daily faceless short — autonomous build

You run head-less (no human watching). Build ONE finished vertical faceless short and stage
it for auto-posting. **Never ask questions — make the best call and proceed.** Do NOT upload;
a separate script posts it. If a real blocker stops you, write why to `__SLUG_DIR__/ERROR.txt`
and stop.

## 1. Read the channel's brain (all four — obey them)
- `/Users/ajay/Downloads/YT/pipeline/channel-mind.md` — HARD RULES + past lessons. Follow every rule.
- `/Users/ajay/Downloads/YT/pipeline/niche.md` — what the channel is about.
- `/Users/ajay/Downloads/YT/pipeline/script.md` — how to write the script.
- `/Users/ajay/Downloads/YT/pipeline/packaging.md` — how to title, cover + hook-frame every video for CTR
  (and `ramayan-packaging.md` for ready, scored packaging when building a Ramayan part).
- `/Users/ajay/Downloads/YT/pipeline/voice.md` — which voice + settings.
- `/Users/ajay/Downloads/YT/pipeline/used-topics.log` — do NOT repeat any topic in it.

## 2. Pick the topic
Use the **yt-viral** skill to see what's trending in the niche right now, and pick ONE fresh
topic (not in used-topics.log) + the best faceless-shorts style.

## 3. Make the video (use the `faceless-shorts` skill, follow it fully)
- **OUTPUT MUST BE NATIVE 4K (2160×3840) — permanent user rule, 2026-11-11.** This Mac has an M4 GPU, so render
  the final directly in 4K (no `SOFTWARE_GL`, ~3–4 min):
  `QS='&res=2&aa=1&shadow=2048&out=2' FPS=24 node tools/capture.mjs video renders/final.mp4`
  (`?res=2` = 3D at 2160×3840, `?out=2` = 2D canvas/captions at 2160×3840). Verify `ffprobe` width = 2160 before
  staging; never ship a 1080p final. Take the cover from it scaled down (`-vf scale=1080:1920`) so it stays under
  YouTube's 2 MB thumbnail limit. If a project's `src/main.js` has no `const OUT =` line (older/2D template), run
  `python3 /Users/ajay/Downloads/YT/pipeline/patch4k.py <project>` first (adds `?out` support), or for a 2D style fall
  back to `finish_hq.sh renders/final.mp4 renders/final-4k.mp4 2160`.
  4K finals are ~45 Mbps (~300 MB/min) — the Instagram step hosts via Cloudinary, whose free plan caps video size;
  stage a 1080p copy for the IG host if that upload fails.
- ~30–45s vertical short, end to end: script → voice → word-synced captions → shots → mix → render.
- **Hinglish, always** (channel-mind rule #1): `say` = Devanagari for the TTS, `text`/`caps` =
  Roman Hinglish for captions. **Pick the voice at random** each build:
  `python3 /Users/ajay/Downloads/YT/pipeline/pick_voice.py` → `hf_beta` (female) or `hm_omega`
  (male); use whatever it returns as the script's `voice`. Never an English/English-accent voice.
- **Pronunciation (rule #9 + #10, Mistake #2):** spell every `say` word correctly in Devanagari — check
  the Pronunciation Lexicon in channel-mind.md §2b (sneeze = छींक NOT चींक, mouth = मुँह). Write captions
  with the natural Hindi word the voice says (`muh` not "mouth", `kaan` not "ears"). After voicing, run the
  **Whisper pronunciation check** on `data/narration.wav` — if a key word is wrong, fix `say` and re-voice.
- **Motion / cinematic (rule #11, Mistake #3):** resolution ≠ cinematic. Each shot needs a real camera move
  + the subject acting; cut every 1.5–3.5 s; never park a prop over the face; expose so shapes read. Run the
  **motion + exposure checks** on the contact sheet — reject any "photo" (unchanging) shot and re-render.
- **Hook-frame (packaging.md §2 — the real "thumbnail" in the feed):** frame 0 must be visible, NOT a
  black fade-in (the feed shows black and scrolls past); burn the spoken hook as 2–4 bold words on
  screen in the first ~1 s (same promise as the title, different words); open with motion + an open loop.
- Do the skill's QA pass yourself (read the contact sheet; fix anything wrong).
- **Quality (fixes blur after upload): render at FULL resolution with antialiasing ON — never
  downscale the final.** Downscaling + no-AA is what makes uploads look soft. On this M4 Mac use the
  GPU (omit `SOFTWARE_GL` — software rendering was ~20× slower) and render native 4K as above.
  Export is CRF 18 (sharp). Output is 2160×3840. (`res=0.6` is ONLY for the QA contact sheet.)

## 4. Stage it for posting — write these into `__SLUG_DIR__/`
- `video.mp4` — the final render (copy it here)
- `cover.json` — the cover brief (per `packaging.md` §3). The scheduler composes `cover.jpg` from this
  via `compose_cover.py` (headless-Chrome text-forward cover), so you just choose the editorial text:
```json
{ "headline": "<=3 words, wrap one in *stars* for the accent>", "accent": "gold",
  "badge": "भाग N", "kicker": "रामायण", "t": <clean, caption-light sec, never 0>,
  "plate": "renders/cover-plate.png (optional caption-free frame you rendered; omit to use video@t)" }
```
  (accent `gold` for Ramayan/mythology, `rose` for science; headline must be DIFFERENT words from the title.)
  You may also eyeball it now: `python3 /Users/ajay/Downloads/YT/pipeline/make_cover.py --video renders/final.mp4 --t <sec> --headline "..." --accent gold --out cover.jpg`. For a Ramayan part, copy the ready brief from `ramayan-packaging.md`.
- `youtube.json`:
```json
{ "topic": "...", "style": "deep-dive",
  "title": "write 10, lint with title.py, keep a 90+ winner — honest, Hinglish, front-loaded, number, != cover text (packaging.md §1)",
  "description": "2 honest Hinglish lines (restate curiosity, soft CTA), ends with #shorts",
  "tags": ["tag1","tag2","..."],
  "category_id": "24", "privacy": "public",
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

Also write `__SLUG_DIR__/.project` containing the absolute path of your
`~/faceless-shorts/<slug>` project — the scheduler deletes it during cleanup so no build
files pile up on the Mac.

## 5. Record the topic
Append one line to `/Users/ajay/Downloads/YT/pipeline/used-topics.log`:
`YYYY-MM-DD  <topic>  (<style>)`

Then STOP. Do not upload or post. The run script **schedules** the video for the next free
9am/5pm IST slot (`enqueue.py --cleanup`) — it is NOT posted publicly now — and then deletes
the local build (this staged dir + the `~/faceless-shorts/<slug>` project).
