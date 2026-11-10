# Voice & Hinglish Configuration — LOCKED

> Canonical: `../brain/04-voice-hinglish.md`. These settings are FINAL (set by the user
> 2026-11-09). Never change them without an explicit instruction + a version-history entry.

## The two selected voices (Kokoro, local, free)
| Voice | Who | Use |
|---|---|---|
| **hf_beta** | Hindi female | One of the two voices. |
| **hm_omega** | Hindi male | One of the two voices. |

- **Selection — RANDOM per build (updated by the user 2026-11-10):** each video randomly uses
  `hf_beta` (female) or `hm_omega` (male), 50/50, so the narrator alternates between male and
  female across videos instead of always being female. Pick it with
  `python3 /Users/ajay/Downloads/YT/pipeline/pick_voice.py` and use the result as the script's `voice`.
  (Only ever these two Hindi voices — never an English voice.)
- Model: Kokoro via `kokoro-onnx`, `lang="hi"` (voice.py auto-detects `hi` for `h`-prefixed voices).
- Speed: `1.0`. Never use an English voice (am_*, af_*, bm_*, bf_*) or an English accent.
- Reference sample: `~/faceless-shorts/standard-voice-hf_beta.wav`.

## Hinglish mechanism (how the voice stays Indian + captions stay readable)
Every script line has three fields:
- `say` — **Devanagari** (what the voice speaks; transliterate English loanwords: क्रैक, बबल, प्रेशर, गैस).
- `text` — **Roman Hinglish** (drives word-timing; the caption engine strips non-Latin, so Devanagari must NOT go here).
- `caps` — **Roman Hinglish** caption chunks, exactly one `*yellow` word each.

## Pronunciation — the voice speaks `say` LITERALLY (see Mistake #2)
A wrong Devanagari spelling = a wrong spoken word. Always check `say` against the
**Pronunciation Lexicon in `channel-mind.md` §2b** before voicing. Known correct spellings:
- sneeze = **छींक** (chheenk) — NEVER चींक (that says "cheenk"/cheek).
- mouth = **मुँह** (muh) · ear = कान · eye = आँख/आँखों · throat = गला · germs = कीटाणु · nose = नाक.
- Nasalised words (मुँह, आँख) are error-prone — verify them in the Whisper **pronunciation check** (channel-mind §2) before rendering.

## Captions must be natural Hinglish, matching the spoken word (see Mistake #2)
`text`/`caps` are Roman but the WORD must be the everyday Hindi one the voice actually says:
write **muh** (not "mouth"), **kaan** (not "ears"), **aankh** (not "eyes"), **gala** (not "throat"),
**keetaanu** (not "germs"). Keep English only for words Indians genuinely say in English
(pressure, signal, nerve, blood vessels, brain freeze). Caption word ≈ spoken word.

## Non-negotiable
- Narration language = Hinglish, Indian accent (Hindi voice). Captions = Roman Hinglish.
- Never English-only captions. Never English-accent narration. (See Mistake #1 in `channel-mind.md`.)
- Correct `say` spelling + natural-Hinglish captions + Whisper pronunciation check. (See Mistake #2.)
