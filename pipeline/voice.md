# Voice & Hinglish Configuration — LOCKED

> Canonical: `../brain/04-voice-hinglish.md`. These settings are FINAL (set by the user
> 2026-11-09). Never change them without an explicit instruction + a version-history entry.

## The two selected voices (Kokoro, local, free)
| Voice | Who | Use |
|---|---|---|
| **hf_beta** | Hindi female | **Default** for every video unless a video is explicitly assigned the male voice. The user's final pick. |
| **hm_omega** | Hindi male | The male option, for variety or male-narrator topics. |

- Model: Kokoro via `kokoro-onnx`, `lang="hi"` (voice.py auto-detects `hi` for `h`-prefixed voices).
- Speed: `1.0`. Never use an English voice (am_*, af_*, bm_*, bf_*) or an English accent.
- Reference sample of the locked voice: `~/faceless-shorts/standard-voice-hf_beta.wav`.

## Hinglish mechanism (how the voice stays Indian + captions stay readable)
Every script line has three fields:
- `say` — **Devanagari** (what the voice speaks; transliterate English loanwords: क्रैक, बबल, प्रेशर, गैस).
- `text` — **Roman Hinglish** (drives word-timing; the caption engine strips non-Latin, so Devanagari must NOT go here).
- `caps` — **Roman Hinglish** caption chunks, exactly one `*yellow` word each.

## Non-negotiable
- Narration language = Hinglish, Indian accent (Hindi voice). Captions = Roman Hinglish.
- Never English-only captions. Never English-accent narration. (See Mistake #1 in `channel-mind.md`.)
