# Cloud Audio Stack — Faceless Hinglish Narrated YouTube (research stream 4 of 5)
*All-cloud audio: voice, music, SFX, captions, mastering. Labeled VERIFIED (official page read) vs ESTIMATE. ~900 chars/min narration assumption. Compiled 2026-12-05.*

**Honest caveat:** No independent published Hindi/Hinglish naturalness benchmark exists; every "best Hindi" claim is vendor marketing. The only way to settle voice quality = a **blind A/B listening test on our own Hinglish scripts + cloned voice** across the top 3.

---

## 1. Voice / TTS

| Vendor / model | List price (VERIFIED) | ≈ $/min (ESTIMATE) | Cloning | Hinglish notes | Commercial rights |
|---|---|---|---|---|---|
| **ElevenLabs** (v3 / Multilingual v2) | Starter $6, Creator $22, Pro $99, Scale $299/mo. API v3=1 credit/char; Flash=0.5 | ~$0.09 (v3), ~$0.045 (Flash) | Instant (Starter+); Professional Voice Clone 1 slot Creator/Pro | Strong multilingual; Hindi tier-dependent | Paid = commercial incl. monetized YT |
| **Cartesia** (Sonic 3) | Pro $5, Startup $49, Scale $299/mo. 1 credit/char (~750–800/min) | ~$0.035–0.05 | Instant (<1 min) + Professional | **Best-documented Hinglish** (mid-sentence Hindi↔English, Romanized Hindi) | Paid = commercial |
| **Sarvam** (Bulbul v3) | ₹30/10k chars (~$0.034/1k) | ~$0.031 (cheapest) | Yes, consent required | **Purpose-built Indic** | Production rights; must hold rights to clone |
| **Google Cloud TTS** | Chirp3 HD $30/M (1M free/mo); Gemini 2.5 Flash TTS ~$0.016/min | ~$0.016–0.03 | Instant Custom Voice | Broadest Indian locales; SSML `<mark>` timepoints | GCP ToS commercial |
| Azure / OpenAI TTS / MiniMax / PlayHT | ~$14–16/M (Azure/OpenAI); MiniMax $60–100/M | ~$0.014–0.09 | Azure CNV (gated); OpenAI none; MiniMax zero-shot | varies; OpenAI weak Hindi | cloud ToS / per API |

Cheapest→premium/min: Gemini Flash (~$0.016) < Google Chirp3 (~$0.027) < Sarvam (~$0.031) < Cartesia (~$0.04) < MiniMax (~$0.054) < ElevenLabs v3 (~$0.09). **All trivially cheap at ~1 video/day → pick on Hinglish quality + cloning, not price.**

---

## 2. Music
- **YouTube Audio Library** — no API, **free**, monetization-safe, no Content ID claims. *(Already integrated.)* → keep as $0 baseline.
- **Epidemic Sound** — **Partner API** exists (automation); pre-cleared, **no manual Content ID claims** (strongest for monetized YT). ~$10–20/mo (ESTIMATE). → add for premium beds.
- Uppbeat (API "in development"), Soundstripe (API, allowlist clearance).
- ⚠️ **Avoid Mubert for YouTube** — tracks can't register in Content ID + variable AI quality.

## 3. SFX
- **ElevenLabs text-to-SFX** (same account/API; royalty-free commercial on paid) + free YT Audio Library SFX.
- Avoid Freesound for automated commercial pulls (per-clip, non-commercial by default via API).

## 4. Captions — key insight
**No paid captioning API needed.** Premium TTS returns word/char timing → captions are a byproduct of synthesis (and avoids STT mis-transcribing Hinglish):
- **ElevenLabs** `with-timestamps` = char-level start/end (perfect karaoke highlighting) + `/forced-alignment` endpoint.
- **Cartesia** word-level timestamps (`add_timestamps`), phoneme optional.
- Google/Azure SSML `<mark>` word boundaries.
- For cloned-voice/local paths with no timing: **WhisperX or aeneas forced-alignment against the known script** ($0, accurate for Hinglish) beats re-transcription. Paid STT only if needed (AssemblyAI $0.15/hr, OpenAI whisper-1 $0.36/hr).

## 5. Audio–video sync / mastering — $0 local ffmpeg (keep current)
- Ducking: ffmpeg `sidechaincompress` (music keyed by VO) — already in `mix.py` (−20 dB, duck 0.45).
- Loudness: `loudnorm` to **−14 LUFS** (YouTube target).
- Captions: feed TTS timestamps straight into SRT/ASS — fully programmatic, $0.

---

## 6. RECOMMENDED AUDIO STACK
1. **Voice primary: ElevenLabs Creator $22/mo** (1 Professional Voice Clone slot → clone the owner's own voice, solving the "Kokoro feels like AI" blocker), v3/Multilingual v2. Commercial rights + char-level timestamps (free captions) in one API. → Pro $99/mo if long-form-heavy.
2. **A/B before locking:** blind test ElevenLabs vs Cartesia Sonic vs Sarvam Bulbul v3 on our actual Hinglish + cloned voice. (The one thing that needs audio evidence, not a desk decision.)
3. **Music:** YT Audio Library (free) → add Epidemic Sound for premium.
4. **SFX:** ElevenLabs text-to-SFX + YT Audio Library.
5. **Captions:** free from TTS timestamps; WhisperX/aeneas for any path without timing.
6. **Mastering:** ffmpeg sidechaincompress + loudnorm −14 LUFS.

## 7. Cost per video (ESTIMATE)
- **Short (~1k chars):** voice $0.03 (Sarvam) – $0.18 (EL v3); music $0 (YT lib) or ~$0.33–0.66 amortized. **Total ~$0.03–0.85.**
- **Long-form (~6k chars):** voice $0.20 (Sarvam) – $1.08 (EL); +SFX ~$0.12–0.60; captions/music $0–0.66. **Total ~$0.30–2.00.**
- **Monthly (~30 videos):** ElevenLabs Creator $22 (shorts) / Pro $99 (long-heavy) + Epidemic ~$10–20 optional. **All-in ~$22–120/mo.**

## 8. Flags
- VERIFIED at source: ElevenLabs/Cartesia/Google/Sarvam/AssemblyAI pricing + timestamp endpoints; Epidemic Partner API exists.
- ESTIMATE (re-verify before budget): all $/min conversions; Azure/OpenAI/PlayHT/MiniMax/Deepgram prices; music-sub prices; ElevenLabs tier credit allotments (page showed promo-looking credits — re-check at purchase).
- UNVERIFIABLE: any Hindi/Hinglish naturalness ranking → **blind native-speaker A/B test required.**

### Sources
elevenlabs.io/pricing · elevenlabs.io/docs (timestamps, forced-alignment) · cartesia.ai/pricing · cartesia.ai/india · sarvam.ai/api-pricing · docs.sarvam.ai · cloud.google.com/text-to-speech/pricing · assemblyai.com/pricing · developers.epidemicsound.com · ffmpeg-cookbook.pages.dev (audio-ducking)
