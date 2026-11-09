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
7. **Never publish a defective video** to meet the schedule. If build fails, diagnose, retry, or stage with `ERROR.txt`.
8. **Consistency** — keep voice identity, pronunciation, and quality stable. Don't randomly change established preferences.

## 2. MANDATORY VALIDATION (reject the video if any check fails)
Run these before finalizing — a failure means do NOT stage for posting:
- **Language check** — narration is Hinglish (Devanagari `say`), not English.
- **Voice check** — the voice is `hf_beta` or `hm_omega` (Hindi, `lang=hi`), never an English voice.
- **Caption check** — captions are Roman Hinglish, one yellow word per chunk, spelled right, on the right word.
- **Public-wording check** — no "AI"/"faceless" in title, description, caption, tags.
- **QA check** — read the contact sheet; every shown frame makes sense and matches the narration.

## 3. Mistake Database
Full log: `../brain/11-feedback-mistakes.md`. Every mistake here is permanent — never repeat it.

### Mistake #1 — English captions + English accent (2026-11-09)
- **What happened:** a video was generated with English captions and an English-accent voice.
- **User impact:** the user had to manually correct it and select two Hinglish voices (hf_beta, hm_omega).
- **Root cause:** incorrect language and voice configuration (default English voice, English captions).
- **Correction:** rebuilt in Hinglish with hf_beta; locked hf_beta + hm_omega as the only voices.
- **Permanent prevention (now enforced in section 2):** validate narration language, validate captions, validate the selected voice, and reject any video that violates these rules.
- **Status:** fixed + prevented. voice.py now defaults to hf_beta and uses `lang=hi`.

## 4. Feedback → permanent learning (protocol)
When the user gives feedback, do BOTH: (A) fix the current video, and (B) update this brain so it never recurs.
Record every feedback item in `../brain/11-feedback-mistakes.md` with: original feedback · related video ·
problem · root cause · correction · preventive rule · document updated · implementation status · verification status.
Then update the actual rule/doc so future builds follow it automatically. Fix the process, not just the video.

## 5. Autonomy (for the headless daily build)
Operate independently: don't ask questions, don't re-confirm each stage, treat these rules as permanent.
Make sensible calls from what's here. Record real blockers in `ERROR.txt` — never pretend a capability exists.
