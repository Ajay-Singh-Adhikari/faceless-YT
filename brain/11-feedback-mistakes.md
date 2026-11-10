# 11 · Feedback & Mistake Database

Permanent. Every mistake and every piece of feedback is recorded here and turned into a preventive rule. The
*enforced* rules live in `../pipeline/channel-mind.md` §1–§2; this file is the full record and the audit trail.

## Mistakes
### Mistake #1 — English captions + English accent (2026-11-09)
| Field | Value |
|---|---|
| Original feedback | "You generated a video with English captions and an English accent. I had to manually correct it and select two voices." |
| Related video | Knuckle cracking short (first English build), now #1 in `09-published-videos.md` (rebuilt in Hinglish) |
| Problem | Narration + captions came out in English with an English-accent voice |
| Root cause | Incorrect language and voice configuration (English default voice, English captions) |
| Correction | Rebuilt in Hinglish with `hf_beta`; locked `hf_beta` + `hm_omega` as the only voices |
| Preventive rule | Validate narration language, captions, and selected voice before finalizing; reject any video that violates the Hinglish/voice rules (`channel-mind.md` §2) |
| Document updated | `channel-mind.md`, `voice.md`, voice.py default; memory `hinglish-scripts` |
| Implementation status | Done |
| Verification status | Verified (video #1 re-rendered in Hinglish with hf_beta, QA passed) |

### Mistake #2 — Wrong pronunciation + un-Hinglish captions (2026-11-10)
| Field | Value |
|---|---|
| Original feedback | "the pronunciation of cheenk and mouth in video is too poor it is not proper hinglish" — audio 0/10 |
| Related video | Sneeze short "Chheenk Rok Li..." — YT `E6DzTeSu-DA`, IG `DfjEKw-Rj-q`, FB `1851557382701929` |
| Problem | Voice said "cheenk" not "chheenk"; captions used English "mouth" (+ germs/ears/eyes/throat) in a Hinglish video |
| Root cause | `say` spelled sneeze as **चींक** (च) instead of **छींक** (छ) in every line → TTS says the wrong word. Captions Englishised while `say` stayed Hindi (caption word ≠ spoken word). No spelling/audio QA. |
| Correction | §2b Pronunciation Lexicon; rule #9 (correct `say` spelling) + #10 (captions = natural Hinglish matching spoken word); fix say+captions, re-voice, re-render |
| Preventive rule | Whisper **pronunciation check** on `narration.wav` before render (channel-mind §2); consult lexicon before writing `say` |
| Document updated | `channel-mind.md` (§1, §2, §2b, Mistake #2), `voice.md`, `brain/04`, `script.md`, `brain/03`, `prompt.md`, memory |
| Implementation status | Rules/lexicon/QA added |
| Verification status | Shipped public video still wrong; re-render pending user's decision |

### Mistake #3 — Static, non-cinematic visuals (2026-11-10)
| Field | Value |
|---|---|
| Original feedback | "person whose face covered with icecream, nothing happening, it looks like a photo ... totally look like garbage" — visuals 0/10 |
| Related video | Brain-freeze short "Ice Cream Khate Hi..." — YT `1Nzq7NLgCLA`, IG `DfjDO-WBrD0`, FB `1984246905586038` |
| Problem | Opening/closing shots near-static (looked like a photo), ice-cream scoop parked over the face, abstract blobby x-ray section, some frames over-exposed |
| Root cause | "Quality" defined only as resolution+AA; shot design had tiny camera/pose deltas, a face-covering prop, weak exposure control → sharp but static |
| Correction | Rule #11 (cinematic = motion); Motion + Exposure checks in §2; `brain/05` shot-motion requirements |
| Preventive rule | Every shot needs visible camera move + subject action; contact-sheet motion check rejects "photo" shots; no prop over the face |
| Document updated | `channel-mind.md` (§1, §2, Mistake #3), `brain/05-production-quality.md`, `prompt.md`, memory |
| Implementation status | Rules/QA added; engine motion upgrade is a follow-up |
| Verification status | Shipped public video still static; engine upgrade + re-render pending |

### Mistake #4 — Broken file posted: frozen tail + dropped audio (2026-11-10)
| Field | Value |
|---|---|
| Original feedback | "lost the audio from half video ... timeline keeps on increasing and no audio coming or screens changing" |
| Related video | Brain-freeze short — YT `1Nzq7NLgCLA` |
| Problem | Audio drops + picture freezes from the half-way point while the timeline runs on |
| Root cause | Renders in two halves (pA 0–25 s + pB 25–49.5 s) then concats; the uploaded file (09:57) was built BEFORE pB existed (pB rendered 10:06), so its back half is frozen + silent. The pA/pB seam = the "half-way" cutoff. No integrity check before posting. |
| Correction | `pipeline/qa_integrity.sh` (silence + freeze + audio-span + duration checks); wired as a hard gate in `run.sh` (post_dir) and `dequeue.py` (CI publish). Clean re-render exists at `~/yt-auto/manual/brainfreeze/video.mp4` |
| Preventive rule | Playback-integrity gate must PASS on the exact file before staging/posting; re-run after pA+pB concat; never stage a half-rendered file (channel-mind §2) |
| Document updated | `channel-mind.md` (§2, Mistake #4), `qa_integrity.sh`, `run.sh`, `dequeue.py`, `brain/11`, memory |
| Implementation status | Gate built, tested (good PASS / synthetic bad FAIL), wired |
| Verification status | Shipped public video still broken; re-upload clean master / re-render pending |

## Feedback log
| Date | Feedback | Problem | Root cause | Correction | Preventive rule | Doc updated | Impl | Verified |
|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | Make scripts Hinglish in this voice, make it standard | Scripts were English | No locked language/voice standard | Locked Hinglish + hf_beta/hm_omega | Hinglish + two-voice hard rules | channel-mind, voice, niche, script, memory | Done | Yes |
| 2026-11-10 | "cheenk" + "mouth" pronunciation poor, not proper Hinglish (audio 0/10) | Wrong `say` spelling चींक; English caption words | No spelling/audio QA; caption≠spoken | Lexicon + spelling/caption rules + Whisper QA | §2b lexicon, rules #9/#10, pronunciation check | channel-mind, voice, brain/04, script, brain/03, prompt, memory | Rules added | Pending re-render |
| 2026-11-10 | Ice-cream visuals look like a static photo / garbage (visuals 0/10) | Near-static shots, face-covering prop | Quality = resolution only, no motion | Motion rule + motion/exposure QA | Rule #11, §2 motion/exposure checks | channel-mind, brain/05, prompt, memory | Rules added; engine WIP | Pending re-render |
| 2026-11-10 | Audio drops + video frozen from half-way, timeline runs on | Back half frozen + silent | Uploaded before 2nd render half (pB) existed; no integrity check | Integrity gate (silence/freeze/duration), wired into poster + CI | qa_integrity.sh gate must PASS before posting | channel-mind, qa_integrity.sh, run.sh, dequeue.py, brain/11, memory | Built+tested+wired | Pending re-upload |
