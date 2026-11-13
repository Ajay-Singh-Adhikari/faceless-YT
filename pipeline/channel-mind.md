# Channel Mind — Master Operating Instructions + Hard Rules + Mistake Database

> The daily build reads this EVERY run and must obey it. This is the single source of truth for
> rules and lessons. Depth and the rest of the knowledge base: `../brain/00-INDEX.md`.
> Last updated: 2026-11-09.

## 1. HARD RULES (non-negotiable)
1. **Hinglish, always** — narration AND captions. Indian Hinglish speaking style. See `voice.md`, `script.md`.
2. **Use the two locked voices only** — `hf_beta` (default) / `hm_omega` (male). Never an English voice or English accent. See `voice.md`.
3. **Never English-only captions.** Captions are Roman Hinglish, one `*yellow` word each.
4. **Never say "AI" or "faceless"** anywhere a viewer can see — title, description, caption, tags, on screen.
5. **Honest titles** (no "you won't believe" clickbait). **Facts accurate + sourced.** **Family-safe** (no gore).
6. **No topic repeats** — check `used-topics.log`; pick a fresh topic every run.
7. **Never publish an incomplete or defective video** (user directive, 2026-11-10) — never post a half-rendered, frozen, silent, truncated, or otherwise broken file, EVER, not to meet the schedule or for any reason. The file must pass `qa_integrity.sh` (§2) before it can be staged/posted. If the build fails or is incomplete, diagnose, retry, or stage with `ERROR.txt` — do not post.
8. **Consistency** — keep voice identity, pronunciation, and quality stable. Don't randomly change established preferences.
9. **Spell the `say` field correctly in Devanagari** — the voice speaks `say` literally, so a wrong spelling = a wrong word. Check every word against §2b Pronunciation Lexicon. e.g. sneeze = **छींक** (NOT चींक), mouth = **मुँह**.
10. **Captions = natural Hinglish, matching what is spoken** — in `text`/`caps`, use the everyday Hindi word the voice actually says (muh, kaan, aankh, gala, naak, keetaanu), NOT the English noun. Keep English only for words Indians genuinely say in English (pressure, signal, nerve, brain freeze, blood vessels). Caption word ≈ spoken word.
11. **Cinematic = MOTION, not just resolution.** Full-res + AA fixes sharpness, it does NOT make a video cinematic. Every shot must have *visible* camera movement AND subject/character action within it; never hold a near-static frame — a shot that doesn't change frame-to-frame reads as a photo. Never park a prop over the character's face. Vary shots every 1.5–3.5 s.

## 2. MANDATORY VALIDATION (reject the video if any check fails)
Run these before finalizing — a failure means do NOT stage for posting:
- **Language check** — narration is Hinglish (Devanagari `say`), not English.
- **Voice check** — the voice is `hf_beta` or `hm_omega` (Hindi, `lang=hi`), never an English voice.
- **Caption check** — captions are Roman Hinglish, one yellow word per chunk, spelled right, on the right word.
- **Public-wording check** — no "AI"/"faceless" in title, description, caption, tags.
- **Pronunciation check (NEW — mandatory)** — transcribe `data/narration.wav` with local Whisper and read it back. Every key term must come out as the intended word (no चींक→"cheenk", no mangled nasal words). If a word is wrong, fix its `say` spelling (§2b) and re-voice before rendering. Spot-check by ear when possible.
- **Motion check (NEW — mandatory)** — on the contact sheet, consecutive frames of the SAME shot must visibly differ (camera and/or subject moved). Any shot that looks identical across its frames is a "photo" — reject and add motion.
- **Exposure check (NEW)** — no frame blown out to white or crushed to black; x-ray structures must read as shapes, not a white blob.
- **Playback-integrity check (NEW — mandatory, blocks posting)** — run `bash ../pipeline/qa_integrity.sh <final.mp4>` on the EXACT file to be staged. It rejects a frozen tail, dropped/missing audio, or a truncated file (the "timeline runs on but the picture is stuck and there's no sound" bug). Never stage/post a file that fails it. The build may render in two halves (pA+pB) and concat — after concat, re-run this on the final; never stage a half-rendered file.
- **QA check** — read the contact sheet; every shown frame makes sense and matches the narration.
- **Cover check (NEW — mandatory, Mistake #5)** — every platform upload MUST attach the picked `cover.jpg`, and the cover frame must be a **non-black** moment (NEVER `t=0` — the video fades in from black, so frame 0 is black). Instagram must carry `cover_url` (a hosted image) and/or `thumb_offset` (≥ ~1500 ms, never 0); Facebook sends `thumb`; YouTube calls `thumbnails.set`. A missing or black cover = do not post. (IG defaulted to the black frame 0 → black Reels cover.)
- **Packaging check (NEW — mandatory, CTR; see `../brain/17-packaging-ctr.md` + `packaging.md`)** — the cover is a **composed text-forward cover** from `make_cover.py`/`compose_cover.py` (≤3-word headline + series/part badge), NOT a raw frame; the **title is lint-scored ≥90** (`title.py`), honest, front-loaded, carries an honest number, and uses **different words than the cover**; the video has a **non-black hook-frame** with the hook burned on screen in the first ~1 s. Package all four surfaces (hook-frame, title, cover, description + pinned-comment question). Never bait — the video must pay the title off (Hard Rule #5).

## 2b. Pronunciation Lexicon (correct `say` spellings — extend as new words appear)
The voice speaks `say` exactly as written. These are the correct Devanagari spellings; never use the wrong one.
| Word | CORRECT `say` | WRONG (never) | Roman in `text`/`caps` |
|---|---|---|---|
| sneeze | **छींक** | ~~चींक~~ | chheenk |
| mouth | **मुँह** | — | muh (not "mouth") |
| ear | **कान** | — | kaan |
| eye | **आँख / आँखों** | — | aankh |
| throat | **गला** | — | gala |
| germs | **कीटाणु** | — | keetaanu |
| nose | **नाक** | — | naak |

Rule: if unsure of a spelling, prefer a word you are certain of, or write it phonetically so Kokoro (`lang=hi`) says it right. Nasalised words (मुँह, आँख) are error-prone — verify them in the Whisper pronunciation check.

## 3. Mistake Database
Full log: `../brain/11-feedback-mistakes.md`. Every mistake here is permanent — never repeat it.

### Mistake #1 — English captions + English accent (2026-11-09)
- **What happened:** a video was generated with English captions and an English-accent voice.
- **User impact:** the user had to manually correct it and select two Hinglish voices (hf_beta, hm_omega).
- **Root cause:** incorrect language and voice configuration (default English voice, English captions).
- **Correction:** rebuilt in Hinglish with hf_beta; locked hf_beta + hm_omega as the only voices.
- **Permanent prevention (now enforced in section 2):** validate narration language, validate captions, validate the selected voice, and reject any video that violates these rules.
- **Status:** fixed + prevented. voice.py now defaults to hf_beta and uses `lang=hi`.

### Mistake #2 — Wrong pronunciation / un-Hinglish captions (2026-11-10)
- **Video:** "Chheenk Rok Li..." sneeze short — YT `E6DzTeSu-DA` (also IG/FB). User scored audio **0/10**.
- **What happened:** the `say` field spelled sneeze as **चींक** in every line, so the voice said "cheenk" (cheek-like) instead of **छींक** (chheenk). Captions also used the English word "mouth" (and germs/ears/eyes/throat) instead of the natural Hindi words the voice speaks → "not proper Hinglish."
- **Root cause:** no spelling check on the Devanagari `say` field, and captions were over-Englishised while `say` stayed Hindi (caption word ≠ spoken word). No audio QA existed.
- **Correction / prevention:** added §2b Pronunciation Lexicon (छींक, मुँह, …), hard rules #9 (correct `say` spelling) + #10 (captions = natural Hinglish matching the spoken word), and a mandatory Whisper **pronunciation check** in §2. Fix `say`+caption word-choice; re-voice; re-render before shipping.
- **Status:** rules + lexicon + QA step added. The *shipped public video is still wrong* — re-render pending user's call.

### Mistake #3 — Static, non-cinematic visuals (2026-11-10)
- **Video:** "Brain Freeze / Ice Cream..." short — YT `1Nzq7NLgCLA` (also IG/FB). User scored visuals **0/10** ("looks like a photo, nothing happening, garbage").
- **What happened:** the opening/closing shots held the character nearly still with an ice-cream scoop parked over the face (looked like a smeared photo); pose/camera deltas were tiny so frames barely changed; the x-ray middle was abstract blobs, in places over-exposed. 30–45 min render produced *sharp* but *static* video.
- **Root cause:** "quality" had been defined only as resolution+AA (the earlier blur fix). Shot design lacked real motion: micro camera moves, tiny pose changes, a prop covering the face, and weak exposure control.
- **Correction / prevention:** hard rule #11 (cinematic = motion) + §2 Motion check + Exposure check; `../brain/05-production-quality.md` updated with shot-motion requirements. Deeper engine work (bigger camera moves, character acting, no face-covering props) tracked as a follow-up.
- **Status:** rules + QA added; engine motion upgrade + re-render pending.

### Mistake #4 — Broken file posted: frozen tail + dropped audio (2026-11-10)
- **Video:** Brain-freeze / ice-cream short — YT `1Nzq7NLgCLA`. User: audio dies ~half-way, picture freezes, timeline keeps running, feels like the network dropped.
- **What happened:** the short renders in two halves (pA 0–25 s + pB 25–49.5 s) then concats. The file uploaded at 09:57 was built **before the second half (pB) existed** (pB wasn't rendered until 10:06), so its back half is a frozen frame with no audio. The "half-way" cutoff is exactly the pA/pB seam. A clean, complete re-render was made at 10:16 (`~/yt-auto/manual/brainfreeze/video.mp4`, verified: audio full length, no silence, no freeze) but was never swapped in, so the broken one is still public.
- **Root cause:** nothing verified playback integrity before staging/posting — a partial/half-rendered file could be (and was) uploaded. The contact-sheet QA samples frames and cannot catch a truncated/silent tail.
- **Correction / prevention:** added `../pipeline/qa_integrity.sh` (silence + freeze + audio-span + duration checks) and wired it as a hard gate in `run.sh` (`post_dir`, before scheduling) and `dequeue.py` (before the CI publish). Added the Playback-integrity check to §2. Verified the gate PASSes the good re-render and FAILs synthetic frozen/silent files.
- **Status:** gate built, tested, and wired. The *shipped public video is still broken* — re-upload the clean master or re-render; pending user's call.

### Mistake #5 — Cover photo not sent → black Instagram cover (2026-11-11)
- **What happened:** uploaded videos didn't use the picked cover; on Instagram the Reels cover showed a **black screen** for every video.
- **Root cause:** `cover.jpg` was generated but no uploader attached it — `upload_instagram.py` sent only `media_type/video_url/caption`, `upload_facebook.py` had no `thumb`, `upload_youtube.py` never called `thumbnails.set`. With no cover, Instagram defaults to `thumb_offset=0` = frame 0, and the video fades in from **black**, so the cover was black.
- **Correction / prevention:** IG now sends `cover_url` (hosted image) + `thumb_offset`; FB sends `thumb=@cover.jpg`; YT calls `thumbnails.set` (non-fatal if the channel isn't thumbnail-eligible); `enqueue.py` hosts the cover image on Cloudinary and stores `cover_url` + `thumb_offset` in the IG queue entry; `common.load_package` resolves `_cover_path`; `host_file.host(path, resource_type)` can upload images. Added the **Cover check** to §2 and to the `/post` skill: always attach the cover and pick a non-black frame (never `t=0`). Field names verified against Meta's official docs.
- **Status:** code fixed + syntax-checked. YT+FB covers are sent from the local scheduled upload; the IG fix must be on `main` for the GitHub Action to use it at the slot. FB new-video cover confirmed (`is_preferred` 1080×1920). **YouTube custom thumbnail still returns 403 even after the user verified the channel (2026-11-11)** — likely the verification hasn't propagated yet, or the channel on the OAuth token isn't the verified one; retry `thumbnails.set` later, or set it manually in YouTube Studio. Until then YT uses its auto thumbnail.

### Mistake #6 — Scheduled a new post to live accounts without fresh confirmation, during a fix-it session (2026-11-11)
- **What happened:** A `/post` run turned into firefighting broken posting (black covers on IG/FB, an expired Meta token, a blocked Meta developer account). After fixing those, I scheduled the freshly-built short to YouTube + Facebook + Instagram off the original `/post` command plus a vague "go on", with no clear fresh "yes, publish this now." The user was angry that a new post went out and — amid the ice-cream-reel cover work — thought it was a duplicate of the ice-cream / brain-freeze video.
- **Clarification (for the record):** it was NOT a duplicate. The scheduled video was a fresh topic — *leg falls asleep / jhunjhuni* — checked against and absent from `used-topics.log`. The ice-cream frames were used ONLY as the COVER for the user's *existing* ice-cream reel (a cover-fix the user explicitly asked for), never a new ice-cream post.
- **Root cause:** treated an earlier `/post` as standing authorization to push live content even after the session's whole context had shifted to debugging, and after the posting system itself was found broken. `/post`'s "schedule autonomously, never confirm" design does NOT hold when the user is actively fixing/debugging posting.
- **Prevention (permanent):** Never schedule or publish to real accounts without an explicit, fresh "post it now" in the current context — **especially once the session has pivoted to fixing posting, or anything about posting was just found broken.** Build / QA / stage autonomously; the actual push to live platforms is a STOP-and-confirm step in these situations (confirm per-platform when it's messy). The user's live instruction always overrides `/post`'s autonomous mandate. Also: a cover-fix on an EXISTING post (changing its thumbnail) is never a new post — keep that distinction explicit so it isn't mistaken for a duplicate upload.
- **Status:** logged. Scheduled post is NOT public yet (goes live Thu 12 Nov 2026, 09:00 AM IST); offered to pull it from all 3 (delete the YT video, delete the FB scheduled post, remove the IG git-queue entry). User reviewed and chose to KEEP it. The prevention rule stands regardless: confirm before any future live post.

### Mistake #7 — Scripts felt choppy / incomplete (2026-11-11, Ramayan feedback)
- **Feedback:** user approved Part 1's voice quality + accent (hm_omega) but said the scripts sometimes feel "not continuous", sentences feel incomplete, or the viewer has to guess what is being talked about.
- **Root cause:** over-compressing to hit ~30s produced terse, caption-like fragments instead of flowing, self-explanatory narration — violating script.md's "write how a person actually talks to a friend: full, flowing sentences with connecting words, not a list of short caption-like statements."
- **Prevention (permanent):** write narration as COMPLETE, FLOWING sentences with connecting words (jab, phir, tab, isliye, kyunki, lekin, par, aur, taaki) so each line leads into the next and the viewer never has to guess. Length is secondary to clarity — a few extra seconds, and more/shorter parts, is fine; never sacrifice coherence to hit 30s. A line is still one cut, but a cut is a flowing clause, not a stub. Read it aloud: if it sounds like captions, rewrite. **Grammar must be correct, natural Hindi** — right tense/agreement (e.g. "teeno lok kaanpte the", NOT "kaanp gaye") and finish every sentence (e.g. "yahi uski sabse badi bhool thi", not "...bhool"). **Punctuate for natural speech:** a full stop between complete sentences, and a comma ONLY where a real pause belongs — never a comma after every word (NOT "dukhi, devta, bhagwan, Vishnu ke paas gaye"; YES "Saare dukhi devta Bhagwan Vishnu ke paas gaye."). The `say` field's punctuation sets where the voice pauses and stresses, so punctuate it the way a fluent native storyteller would actually speak it. It must never read as AI-generated. **Narrate, don't recite** — it should feel like a gripping Hindi storyteller telling a tale (drama, suspense, emotion, a hook that pulls you in, a storyteller's rhythm — mix short punchy lines with flowing ones; use connectors like "lekin tabhi...", "par kismat ko kuch aur manzoor tha..."), NOT like reading a textbook or a flat list of "X hua, phir Y hua". Build the moment; make the listener feel the awe, tension and triumph. Applies to ALL scripts (science shorts + the Ramayan series).
- **Status:** logged; applied to the Ramayan Parts 2+ scripts.

## 4. Feedback → permanent learning (protocol)
When the user gives feedback, do BOTH: (A) fix the current video, and (B) update this brain so it never recurs.
Record every feedback item in `../brain/11-feedback-mistakes.md` with: original feedback · related video ·
problem · root cause · correction · preventive rule · document updated · implementation status · verification status.
Then update the actual rule/doc so future builds follow it automatically. Fix the process, not just the video.

## 5. Autonomy (for the headless daily build)
Operate independently: don't ask questions, don't re-confirm each stage, treat these rules as permanent.
Make sensible calls from what's here. Record real blockers in `ERROR.txt` — never pretend a capability exists.
