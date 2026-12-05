# Channel Mind — Master Operating Instructions + Hard Rules + Mistake Database

> The daily build reads this EVERY run and must obey it. This is the single source of truth for
> rules and lessons. Depth and the rest of the knowledge base: `../brain/00-INDEX.md`.
> Last updated: 2026-11-17.

## 0. LOCKED PRODUCTION STYLE (2026-11-14)
- **Both `/post` and `/long-post` output the Hyperframes-illustrated style** (the "coffee-origin" quality bar):
  DreamShaper-8 scene plates (no-clear-face sidestep) → voice → the **Hyperframes** compositor
  (Ken-Burns motion + Apple-clean glass-pill Hinglish captions + motion-graphic overlays) → native 4K.
  Toolkit: `pipeline/hyperframes-style/` (`gen_plates.py`, `build_video.py`, `mix.py`, `PLAN-GUIDE.md`).
  Reference build: `builds/coffee-origin/` (`plan.json`). Deep Dive 3D / DepthFlow kept only as fallbacks.
- **Every `script.json` carries an `emotion`** (happy/sad/mysterious/epic/calm/tense). `pipeline/pick_music.py`
  picks a matching track from the YouTube Audio Library (`pipeline/music/<mood>/`, see its README), ducked
  under the voice by `mix.py`; empty mood folder → procedural-bed fallback so builds never break.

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

12. **Post at most ONE video per day — never a batch, never an unattended auto-drip.** Real data (2026-11-17): at 3 posts/day every video got ~1,200 views; at 24–28/day the average collapsed to single digits and most uploads got **0 views** (channel-level throttle). Build as much as you want — finished builds go to the **backlog** (`~/yt-auto/hold/`), NOT live. The live queue (`~/yt-auto/queue/`) carries at most ONE curated video/day. No scheduled poster (local launchd OR GitHub Action) may run without explicit user sign-off. (See Mistake #15.)

13. **Per-video ORIGINALITY — the channel's #1 survival rule (research 2026-12-05, `research/00-PHASE1-RESEARCH.md`).** YouTube's **"Inauthentic Content" policy** (renamed 2025-07-15) names *"channels uploading nearly identical narrated stories/slideshows"* as an explicit example of what gets **demonetized channel-wide**. A templated, mass-produced look is an existential risk — bigger than any single video's performance. So: every video must have a **genuinely distinct storyline AND structure** (not the same template refilled), a real narrative with real motion, no AI-persona posing as an expert on YMYL topics, and must clear the originality gate in §2 before staging. Volume is NOT the goal; distinctiveness is. This outranks cadence.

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
- **Originality check (NEW — mandatory, compliance; Hard Rule #13)** — before staging, confirm this video is NOT a near-identical reskin of a prior one: a distinct storyline AND a distinct structure (not the same template refilled), a fresh topic (`used-topics.log`, enforced by `safeguards.is_duplicate_topic`), and a real narrative. A mass-produced/templated look risks channel-wide demonetization (YouTube Inauthentic-Content policy). When in doubt, change the structure — don't ship a clone.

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
| accident(s) | avoid **हादसे** — Kokoro hf_beta says it as "haath se" (Whisper-verified 2026-11-18); rephrase (e.g. "जहाज़ ग़ायब", "डूबे") | — | — |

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

### Mistake #8 — transient YouTube upload failure + YT-failed video deleted by cleanup (2026-11-11)
- **What happened:** during a batch of Ramayan uploads, Part 5's YouTube upload returned `FAILED (1)` while Facebook + Instagram scheduled fine. `enqueue.py --cleanup` then deleted the local build anyway. Part 5 was recovered from the Cloudinary (IG host) URL in the git queue entry, and **the YouTube upload succeeded on a simple manual retry** (same file, same credentials, same publish_at) → https://www.youtube.com/watch?v=7HMwMxy6dOg.
- **Root cause:** NOT a quota problem (the retry proved quota was available; YT Data API would 403 `quotaExceeded` instantly without consuming units). It was a **transient failure** on the resumable PUT — a one-off network blip / 5xx, more likely on the larger (~63 MB) files. The uploader does `c.die()` on the first non-2xx with no retry, so one hiccup kills the whole upload. Separately, `--cleanup` deletes the local build without checking whether YouTube actually succeeded.
- **Prevention (permanent):**
  1. **Retry a failed YT upload before giving up** — re-run `upload_youtube.py <dir>` once or twice; transient failures usually clear immediately. (TODO: bake a 2-3× retry with backoff into `upload_youtube.py`'s resumable PUT.)
  2. **Safety net — preserve any still-failing video in `~/Downloads/`.** Before staging/enqueue, `cp renders/final.mp4 ~/Downloads/ramayan-part<N>.mp4`. If YT still fails after retries, that Downloads copy is the backup to upload later. **User's rule:** the final video of any YT-failed part must remain locally in the Downloads folder (don't let cleanup delete it). Once YT succeeds, clean that Downloads copy.
  3. To recover an already-deleted part: its Cloudinary `video_url` is in the matching `queue/*.json` entry (`curl -fsSL "<video_url>" -o <dir>/video.mp4`); re-upload with `upload_youtube.py <dir>` using a `youtube.json` carrying the original `publish_at` so it stays in sync with FB/IG.
- **Status:** logged; Part 5 re-uploaded to YouTube (scheduled Sat 14 Nov 5PM) and local copy cleaned. YT is healthy — schedule Parts 6+ normally (not pre-parked); only park on a genuine repeated failure.

### Mistake #9 — silent render: rendered video with no audio (2026-11-11)
- **What happened:** Part 8 rendered fine visually but its whole 57.9s was silent (−91 dB); the `qa_integrity` gate caught it at enqueue and refused to schedule (good). Parts 9, 10 were about to render silent for the same reason.
- **Root cause:** the audio track `data/mix.wav` was never built. The build order is voice.py → words.py → shots.js → `capture.mjs check` → **`capture.mjs cues` → `mix.py .`** → `capture.mjs video`. For parts whose shots.js was written in a later session, the `cues`+`mix.py` step was skipped, so `capture.mjs video` muxed silence. (Parts 6,7 passed only because their mix.wav existed from the original build.)
- **Prevention (permanent):** NEVER run `capture.mjs video` without first ensuring `data/mix.wav` exists and is ≈ as long as `data/narration.wav`. The render script now (a) builds the mix if missing (`cues` + `mix.py`) before rendering, and (b) QAs each finished render for silence (`ffmpeg volumedetect` mean_volume must be > −60 dB) in addition to duration, retrying if it fails. Keep the `qa_integrity` gate in run.sh as the final backstop.
- **Status:** logged; mix built for 8,9,10; re-rendering with the fixed script (render_v2 = cues+mix+render+silence-QA).

### Mistake #10 — Shorts over 60 seconds (2026-11-11, user feedback)
- **Feedback:** user saw Parts 10–12 scheduled at 1:04–1:06 on YouTube and said keep Shorts UNDER 60s. "Already posted keep as is; now onwards keep length <60s."
- **Rule (permanent):** every NEW part must be **< 60 seconds** (target ~52–57s for margin). The agent-drafted scripts ran 64–90s. Before animating any part, trim its `script.json` to ≤ ~150 `text` words and/or set `"speed"` ~1.05–1.1, then **re-voice and VERIFY `data/narration.wav` duration < 60s** (voice.py prints it) — re-trim if not. When trimming, keep all 7 cut-lines and the key story beats, preserve the gripping storyteller quality (don't flatten the drama/connectors), and keep `say` (Devanagari) exactly matching the trimmed `text` and `caps` aligned. Parts 1–12 stay as-is (already scheduled).
- **Status:** logged; applying to Parts 13+ (13–16 re-voiced shorter; 17–47 trimmed as produced).

### Mistake #11 — redone video left the OLD version scheduled in the same slot (2026-11-11, near-miss)
- **What happened:** Ramayan Part 1 was redone (refined script) and the new version scheduled into the Thu 12 Nov 5PM slot. The ORIGINAL choppy upload was still scheduled for the same time on YouTube (`4gDYu8vRihs`) and Facebook — only its Instagram queue entry had been replaced. Caught during a status check; the FB copy turned out to be already deleted, the YT copy needed manual removal.
- **Root cause:** when replacing an already-scheduled video we only cleared the IG git-queue entry; YouTube and Facebook schedule natively at upload time, so their old uploads stay scheduled. Also, the pipeline's YouTube token has only `youtube.upload` scope — it cannot list or delete videos, so a stale YT upload can't be cleaned up automatically.
- **Prevention (permanent):** before scheduling a REPLACEMENT for any already-scheduled video, remove the old version on ALL THREE platforms first: YouTube (delete in Studio — needs a human, or re-auth the token with the `youtube` scope), Facebook (`DELETE /{video_id}` with the Page token), Instagram (remove its `queue/*.json` entry). Keep each upload's YT/FB IDs from the enqueue output so the old ones can be found. Never let two versions share a slot (CLAUDE.md: never post a duplicate).
- **Status:** RESOLVED 2026-11-11 — FB clean (only `2599724943873722` scheduled for that slot); user deleted YT `4gDYu8vRihs` in Studio. Part 1 now posts once (YT `jexWoUNzOh8`).

### #12 — Everything must be 4K (2160×3840) (2026-11-11, user rule)
- **Feedback:** "from now onwards whatever we build should be in 4K quality."
- **What went wrong:** `prompt.md` already required a 4K master (via `finish_hq.sh` upscale), but the session's
  ad-hoc render scripts (`render_gpu.sh`, the batch) rendered 1080×1920 and skipped that step — so Parts 11–27
  came out 1080p. A rule that lives only in one doc gets bypassed by side scripts.
- **Fix / prevention (permanent):** render NATIVE 4K, not upscaled: `QS='&res=2&aa=1&shadow=2048&out=2'` on the
  M4 GPU (~3–4 min per part). The deep-dive / night-file / tall-tale templates in the faceless-shorts skill now
  support `?out=N` (2D canvas + captions at N×); older projects get it via `pipeline/patch4k.py <project>`. Every
  render script must CHECK `ffprobe` width = 2160 and treat anything else as a failed render. Read the width
  with `ffprobe -v error -select_streams v:0 -show_entries stream=width -of default=nw=1:nk=1 F | head -1` —
  NOT `-of csv=p=0`, which prints `2160,` (trailing comma) for these files and makes a correct 4K render fail
  the check (caught 2026-11-11 before any part was lost). Upscale
  (`finish_hq.sh … 2160`) only when native is impossible (2D style, or the project is already deleted). Covers are
  scaled to 1080×1920 (2 MB thumbnail limit). Rule recorded in CLAUDE.md, prompt.md, /post and faceless-shorts skills.
- **Status:** applied — Ramayan 28–54 rendering native 4K; 20–27 upscaled to 4K; 1–19 already scheduled, left as-is.

### Mistake #13 — parts skipped voicing (template's example timing), music-only video passed QA, script auto-deleted (2026-11-11)
- **What happened:** a new parallel pipeline treated a part as "already voiced" when `data/words.json` existed. The
  faceless-shorts template ships the EXAMPLE video's `lines.json`/`words.json` (but no narration), so Parts 35–50 were
  never voiced: they got a music-only mix on the example's 37 s timing. Part 35 rendered at 37 s with no narration, PASSED
  the QA (silence check — music isn't silent), was saved, and its project (incl. `script.json`) was auto-deleted.
- **Recovery:** rebuilt all original scripts from the scripting agents' transcripts, re-ran the deterministic reflow,
  verified it reproduces all 20 surviving scripts word-for-word, and restored Part 35 exactly.
- **Prevention (permanent):** (1) a part counts as voiced ONLY if its own `data/narration.wav` exists — otherwise wipe the
  template's `lines.json/words.json/words.txt/cues.json/mix.wav` and voice; check the timed line count == script line count.
  (2) Render QA must check video length vs ITS narration (`narration ≤ video ≤ narration+4s`) — width/silence checks alone
  pass a wrong-audio video. (3) Never auto-delete a project without its `script.json` backed up first —
  `pipeline/ramayan-scripts-backup/` now holds every remaining part's script.
  (4) Compare durations with a 0.25 s tolerance: the mp4 container rounds duration to the millisecond, so a
  correct video can read 0.0005 s shorter than its narration (Part 36 was wrongly rejected this way in v2).
  (5) A restarted pipeline resumes: it keeps finished parts and reuses an existing render that passes QA.
- **Status:** fixed in pipeline4k v3; Parts 34–54 rendering with real voice.

### Mistake #14 — flat, robotic narration: no emotion, wrong pacing, "reads like a book" (2026-11-12, user feedback)
- **What happened:** the two-voice roleplay (and prior videos) sound flat — Kokoro TTS delivers one fixed, un-emotional
  tone with unexpected pauses and no sense of where to stretch, pause or punch a word. Fine-ish for a calm explainer,
  BAD for an emotional roleplay/story (the exact content the user wants). User: "felt like reading a book... no
  expressions... unexpected pauses... wtf is this." Flagged before (see the `narration-style` memory).
- **Root cause:** Kokoro is a basic TTS — a single fixed emotion, no SSML emphasis/prosody control. Pacing is only
  loosely controllable via punctuation + per-line speed/gap. It fundamentally cannot *act* a line.
- **Prevention (permanent):** emotional/story/roleplay content MUST NOT use raw Kokoro. Use either (a) a premium
  expressive TTS (e.g. ElevenLabs — breaks the $0 rule, needs a key) or (b) the user's own voice cloned (XTTS/Coqui —
  free, needs a clean ~1–2 min sample). Within Kokoro, at minimum: vary `speed` per line (slower for grief, quicker for
  anger), place pauses with "…" only where intended, avoid comma-pile pauses, and tune per-line `gap`. Decide the voice
  engine BEFORE building emotional content.
- **Status:** OPEN — awaiting the user's choice of voice engine (premium TTS vs own-voice clone vs tuned Kokoro).

### Mistake #15 — FLOODING: 24–28 posts/day throttled the whole channel (2026-11-17, user feedback + real data)
- **What happened:** user reported views + subs dropping daily despite good videos. Live YouTube data confirmed it: 3 posts/day (Nov 9) → ~1,200 views each; ramping to 24–28/day (Nov 11 & 13) → average collapsed to single digits, **31 videos got 0 views**, **31 were exact duplicate uploads** (107 uploads for 55 public videos). The channel read as a content farm → channel-level throttle; newest videos now open at <10 views.
- **Root cause:** TWO pipeline instructions drove it — §6 "keep high volume" cadence guidance + the serialized Ramayan "Part X" auto-drip — executed by THREE always-on unattended schedulers: local launchd `com.ajay.yt-auto` (2/day), `com.ajay.yt-retry-brainfreeze` (daily), and GitHub Action `post.yml` (4/day). Everything got dumped the moment it rendered. No analytics were connected, so nothing caught the collapse.
- **Correction (2026-11-17):** paused + disabled all three schedulers; corrected §6 cadence to **1 curated video/day**; corrected the series rule (standalone episodes, no serial drip); added Hard Rule #12. Build volume stays unlimited → backlog; POST volume capped at 1/day.
- **Permanent prevention:** Hard Rule #12 + corrected §6 + §5 (autonomy covers BUILD, not POST). No auto-poster runs without explicit user sign-off.
- **Status:** cadence FIXED + schedulers paused. OPEN: clean up the 31 zero-view + 31 duplicate uploads (boost lever); connect real analytics so the channel can actually learn.

### Mistake #16 — deleted the local 4K master before confirming the YouTube upload succeeded; `| tee` hid the failure (2026-11-18)
- **What happened:** in the Chiranjeevi batch, Vibhishan's YT upload ran as `upload_youtube.py <dir> | tee yt.log`. The upload failed mid-transfer (`urllib URLError: write operation timed out` — uplink saturated by parallel uploads), but the pipeline's exit code came from `tee` (0), so it looked successful. The project + stage (incl. the only 4K master) were then deleted, and the used-topics.log line was written with an empty YT id.
- **Root cause:** (1) trusted a piped command's exit code — `cmd | tee` reports tee's status, not cmd's; (2) cleaned up local files before verifying the real result (`result.json` youtube_url); (3) ran several big uploads at once, saturating the uplink.
- **Correction:** re-downloaded the hosted 1080p from Cloudinary, upscaled to a 2160 master with finish_hq.sh (the CLAUDE.md "project already rendered + deleted" fallback), re-uploaded private.
- **Permanent prevention:** (a) NEVER pipe an upload through `tee` — redirect `> log 2>&1` so the exit code is real, or check `${PIPESTATUS[0]}`; (b) confirm `<stage>/result.json` has `youtube_url` BEFORE deleting any local files; (c) serialize large network uploads (one 4K master at a time) to avoid write-timeouts.

## 4. Feedback → permanent learning (protocol)
When the user gives feedback, do BOTH: (A) fix the current video, and (B) update this brain so it never recurs.
Record every feedback item in `../brain/11-feedback-mistakes.md` with: original feedback · related video ·
problem · root cause · correction · preventive rule · document updated · implementation status · verification status.
Then update the actual rule/doc so future builds follow it automatically. Fix the process, not just the video.

## 5. Autonomy (for the headless daily build)
Operate independently: don't ask questions, don't re-confirm each stage, treat these rules as permanent.
Make sensible calls from what's here. Record real blockers in `ERROR.txt` — never pretend a capability exists.
**Autonomy covers BUILD, not POST (2026-11-17):** build and stage to the backlog freely, but publishing or
scheduling to live accounts needs explicit user sign-off (Hard Rule #12). The unattended schedulers are disabled;
re-enabling any auto-poster requires the user to say so.

## 6. VIRAL ENGINE — retention + growth rules (apply to EVERY video)
Researched 2026-11-13 from current Shorts-algorithm + creator sources (directional, not official YouTube docs,
except the YPP thresholds). The algorithm shows each short to a small seed audience (~200–500) first, then
expands ONLY if signals are strong. **The first 2–3 seconds decide everything.**

**What the algorithm rewards, in order — optimise for THESE, not raw view count:**
1. **Low swipe-away in first 3 s** — strongest *negative* signal. Land a visual + spoken payoff on frame 1.
2. **Completion %** — target >85% for a sub-30 s short, >50% for 30–60 s. A 90%-completion short at 1k views
   beats a 50%-completion short at 10k.
3. **Rewatches / loops** — very strong positive; build the short to loop (below).
4. **Shares** — the most powerful *reach* signal (pushes beyond recommendations). Put ONE genuinely
   share-worthy "did you know" fact in every short.
5. **Early engagement** (first hour) — reply to every early comment while the channel is small.

**Hook (first 2 s) — non-negotiable:** finish the spoken hook in ~2–2.5 s; open ON the visual payoff (the organ
already reacting), never a greeting/intro. First frame must read with sound OFF — big high-contrast on-screen
text (60%+ watch muted). Use a hook template from `script.md`.

**Loop discipline:** last frame ≈ first frame visually, and narration/music must loop clean (no dangling tail)
so the join is invisible — this manufactures rewatches.

**CTA → subscribers:** deliver full value (no "trailer" bait); CTA only near the ~80% mark — a genuine question
in caption + a **pinned comment** with the question and the next topic/part (Shorts have no clickable in-frame
link). Open loops help, BUT the serialized Ramayan "Part X" drip **FAILED** on real data (0–13 views/part, many
duplicated) — auto-posting 50 sentence-fragment parts read as a content farm and dragged the whole channel down.
**Do NOT serial-drip.** Make each myth video **standalone and self-contained** — the format that actually won
("8 Chiranjeevi" 1,643 views, "Kumbhkaran" 1,273). One self-contained episode/day, never a serialized flood.

**Length:** 30–45 s; if a topic is thin, cut to 25–30 s rather than pad — protect completion %.

**Cadence & timing (India) — CORRECTED 2026-11-17 by real data:** post exactly ONE curated video/day, evening
IST (~8 PM; prime 6–9 PM). Volume does NOT help — it HURT. The channel ran 24–28 posts/day and views/short
collapsed from ~1,200 to single digits (channel throttled; 31 uploads got 0 views). Build full volume into the
**backlog** (`hold/`), then release only the single strongest **standalone** video each day so it gets the whole
daily impression pool. Never batch. One video alone/day earns ~1,000; ten split it to ~0. Tune the exact slot
from the channel's OWN analytics after ~2 weeks of clean 1/day data.

**Honest growth model (so the job optimises the RIGHT metric):** this is a <1-month-old channel — monetisation
is months away, not days. YPP ad revenue needs **1,000 subs + 10M Shorts views / 90 days**; the lower
tip/membership tier needs **500 subs + 3M Shorts views / 90 days** (Shorts path). India Shorts RPM is low
(~₹5–8 per 1,000 views → ~₹6,000 per 1M). So the daily goal is **retention + a repeatable breakout format +
subscribers**, NOT short-term revenue. Chase completion %, rewatches and shares; the money follows the subs.

**Packaging layer (titles · covers · hook-frames):** §6 is retention; the click + binge side is in
`../brain/17-packaging-ctr.md` (canonical) and `packaging.md` (daily mirror), with scored, ready packaging in
`ramayan-packaging.md` and a composed-cover tool `make_cover.py`. The §2 **Packaging check** enforces it.

### Mistake #17 — ship_video.py in scratchpad got cleared on session restart; shipped nothing yet deleted the 4K master
**What happened:** The reusable ship driver lived in the session scratchpad (`/private/tmp/.../scratchpad/ship_video.py`). A session restart cleared the scratchpad, so Prithviraj's ship silently failed ("No such file") after only the Cloudinary host step ran — then the cleanup `rm -rf`'d the project + staged dir (incl. the only 4K master) because the result.json check was too loose (empty != success).
**Root cause:** (1) durable helper kept in an ephemeral location; (2) cleanup not gated on a verified success (checked `grep -c FAILED` which is empty/0 even when result.json is absent).
**Prevention:** ship_video.py now lives durably at `~/yt-auto/ship_video.py`. NEVER cleanup until `result.json` exists AND every platform value is a real URL (not FAILED/empty). If a ship fails, re-host/rebuild from the staged files BEFORE deleting anything. (Same family as Mistake #16.)

### Mistake #18 — counter overlay with a hyphenated id → invalid inline JS → dead timeline → fully frozen video (2026-12-05)
**What happened:** the "Dharti ruk jaaye toh" (/post, Earth-stops-spinning) build rendered with ZERO Ken-Burns motion — every shot held one still frame and only the hard cuts changed the picture. `qa_integrity.sh` caught it (3.4s frozen) and blocked posting. Within-shot frames were byte-identical (PSNR ~70 dB).
**Root cause:** `hyperframes-style/build_video.py` built the counter overlay's JS variable from the overlay id verbatim: `var {id}o={v:0}`. The documented/reference id is **`o-count`** (a hyphen), so it emitted `var o-counto={v:0}` — invalid JavaScript (a hyphen can't be in an identifier). The whole inline `<script>` failed to parse → the GSAP timeline never ran → no animation. **Snapshots still looked perfect** (the snapshot seeker sets element positions directly, so it doesn't need the timeline), so the contact-sheet QA PASSED a motionless video. Only `qa_integrity`'s freezedetect caught it.
**Correction/prevention:** (1) `build_video.py` now sanitizes the counter's JS var name (non-identifier chars → `_`), so any overlay id — including the reference `o-count` — is safe. (2) ALWAYS read `hyperframes check`'s **Lint** and **Runtime** sections, not just Motion/Craft — a Lint "invalid syntax" or Runtime `page_error` means the timeline is dead even when snapshots look right; treat "Check passed" (0 Runtime/Lint errors) as the gate. (3) `qa_integrity.sh` on the FINAL render is the motion backstop — a within-shot freeze = no Ken-Burns; re-render after fixing, never ship it.
**Status:** fixed in build_video.py + re-rendered → qa_integrity PASS, within-shot PSNR 18–22 dB (real motion).
