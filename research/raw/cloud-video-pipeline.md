# Cloud AI-Video Pipeline — faceless Hinglish Shorts + long-form, NO local GPU (research stream 3 of 5)
*100% cloud, API-driven, no manual editing. VERIFIED (vendor page read today) vs ESTIMATE (secondary/arithmetic). No test renders run — quality claims are specs+reputation, not observed. Compiled 2026-12-05.*

## 1. Headline
Neither a pure generator nor a pure assembler does the whole job. **Generators make footage but can't do word-synced Hinglish captions, branding, music ducking, or cheaply stitch 10 min. Assemblers do all that deterministically + cheaply but generate no footage.** → **Combination pipeline**, with **ElevenLabs** as the Hinglish voice (generators' native audio is English/ambient → mute).
- **Shorts (30–45s):** MiniMax Hailuo 2.3 (cheap motion) or Veo 3.1 Fast/Lite (hero shots) → ElevenLabs VO → **json2video** or **Shotstack** (captions+music+assembly, built-in TTS, webhooks). ≈ **$2–6.50/short** full-AI-video, or **~$0.50–0.75** with AI stills + Ken Burns.
- **Long-form (8–10 min):** full-AI-video is cost-prohibitive ($27–81 footage alone). **Hybrid mandatory** — AI stills (Imagen/Flux) + Ken Burns for bulk + selective AI motion (Hailuo/Veo Fast) on key beats + ElevenLabs narration, assembled in **Remotion Lambda** (FREE license ≤3-person; ~$0.15/10-min render). ≈ **$8–20/video**.

## 2. Comparison
| Provider | Type | Unit price (VERIFIED unless noted) | Max dur/res | 9:16 | Commercial | Notes |
|---|---|---|---|---|---|---|
| **Veo 3 Fast** | Gen | **$0.15/s** (w/audio) | ~8s/1080p | ✅ | paid OK; **SynthID always** | best fidelity |
| Veo 3 | Gen | **$0.40/s** | ~8s/1080p | ✅ | same | |
| Veo 3.1 Lite | Gen | ~$0.05/s (EST) | ~8s/720p | ✅ | same | "most cost-effective" |
| **MiniMax Hailuo 2.3** | Gen | **$0.047/s (768p); $0.082/s (1080p)** | 6–10s/1080p | ✅ | paid (verify) | **best price/quality volume b-roll**; failed gens not charged |
| Runway Gen-4 Turbo | Gen | **$0.05/s** | 5–15s | ✅ | ✅ own output | mature API |
| Runway Gen-4.5/Aleph | Gen | $0.12 / $0.28 /s | 5–15s | ✅ | ✅ | |
| Kling | Gen | ~$0.07–0.14/s (UNVERIFIED) | 5–10s/1080p | ✅ | verify | strong consistency rep |
| Luma Ray 3.2 | Gen | ~$0.26/s 1080p (credits VERIFIED, $-rate EST) | 20s/1080p | ✅ | ✅ paid | no 4K |
| Pika | Gen | ~$0.04/s (UNVERIFIED) | 5–10s | ✅ | verify | opaque pricing |
| Haiper | — | **defunct — exclude** | — | — | — | app shut Feb 2025 |
| HeyGen | Avatar | $0.60–7.20/min avatar | 4K | ✅ | paid | **not for faceless** |
| **json2video** | Assemble | **$0.17–0.33/rendered min** (1cr/s) | 30 min/4K | ✅ | verify ToS | built-in TTS + SDK |
| **Shotstack** | Assemble | **$0.05–0.20/rendered min** | 4K (Pro+) | ✅ | verify ToS | **gen+assemble in one API**, webhooks, n8n/MCP |
| Creatomate | Assemble | **$0.038–0.155/30s short** | 1080p | ✅ | verify ToS | bulk templated |
| Plainly | Assemble | ~$1+/min (AE templates) | 4K | ✅ | verify ToS | only if AE motion-gfx needed |
| **Remotion Lambda** | Assemble | **~$0.013–0.02/min render**; license FREE ≤3 ppl | 4K | ✅ | ✅ own output | React-code, full control, cheapest render |

## 3. Recommended pipelines
**Shorts:** script→ElevenLabs Hinglish VO → Hailuo 2.3 ($0.047/s) for most b-roll + Veo 3.1 Fast for 1–2 hero shots (9:16 native) → **json2video** (simplest) or **Shotstack** (gen+assemble+webhooks) for word-synced captions + ducked music + branded cover.
**Long-form:** ElevenLabs full narration → 50–70 AI stills (Imagen/Flux) + Ken Burns for bulk + ~60–120s AI motion (Hailuo/Veo Fast) on hooks/climaxes → **Remotion Lambda** (free, ~$0.15/10-min 4K, full control). Shotstack is the no-code alt (~$1/10-min).

## 4. Cost per video (ESTIMATE, from VERIFIED unit prices)
- **Short 40s full-AI:** Veo 3 Fast ≈ **$6.25**; Veo 3.1 Lite ≈ **$2.25**; Hailuo 768p ≈ **$2.22**; Runway Turbo ≈ **$2.25**.
- **Short 40s stills+Ken Burns:** ≈ **$0.60**.
- **Long-form 9 min:** full-AI Veo Fast = **$81** ❌ / Lite $27 / Hailuo $25; **recommended hybrid ≈ $9–11** (≈$20 with Veo Fast motion).

## 5. Flags / NOT verified
- Kling & Pika official API price lists unreachable → per-second numbers third-party, confirm before budget.
- Commercial-use licenses for Kling/MiniMax/Pika + all assemblers NOT on pricing pages → check each ToS before monetizing.
- Veo commercial terms vary by product (Gemini API vs Vertex vs Flow); "full commercial rights" is a forum claim — verify your tier. **SynthID invisible watermark always embedded in Veo.**
- No AI-generated video has guaranteed copyright protection (human-authorship law unsettled).
- **No test renders run** → the one deterministic test = render one 40s Short via Hailuo+json2video and one via Veo 3.1 Fast on our actual topic, compare cost+quality.

### Sources (VERIFIED live): runway.com/pricing + docs.dev.runwayml.com · developers.googleblog.com (Veo 3/3 Fast $0.40/$0.15) · lumalabs.ai/api/pricing · platform.minimax.io/docs (Hailuo) · help.heygen.com · creatomate.com/pricing · shotstack.io/pricing · json2video.com/pricing · plainlyvideos.com/pricing · remotion.dev/docs/license/pricing + /lambda/cost-example. ESTIMATE/secondary: Veo 3.1 Lite (the-decoder/blog.google), Kling (atlascloud/wavespeed), Pika reseller, Luma $-rate (magichour).
