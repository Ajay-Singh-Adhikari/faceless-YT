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

## Feedback log
| Date | Feedback | Problem | Root cause | Correction | Preventive rule | Doc updated | Impl | Verified |
|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | Make scripts Hinglish in this voice, make it standard | Scripts were English | No locked language/voice standard | Locked Hinglish + hf_beta/hm_omega | Hinglish + two-voice hard rules | channel-mind, voice, niche, script, memory | Done | Yes |
