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

## 4. Feedback → permanent learning (protocol)
When the user gives feedback, do BOTH: (A) fix the current video, and (B) update this brain so it never recurs.
Record every feedback item in `../brain/11-feedback-mistakes.md` with: original feedback · related video ·
problem · root cause · correction · preventive rule · document updated · implementation status · verification status.
Then update the actual rule/doc so future builds follow it automatically. Fix the process, not just the video.

## 5. Autonomy (for the headless daily build)
Operate independently: don't ask questions, don't re-confirm each stage, treat these rules as permanent.
Make sensible calls from what's here. Record real blockers in `ERROR.txt` — never pretend a capability exists.
