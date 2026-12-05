# Phase-1 Research → Decisions: Autonomous YouTube Growth Engine
*Compiled 2026-12-05 from 5 parallel research streams (full evidence in `research/raw/`). This is the decision record. Where a choice was mine to make, I made it and state why. Costs/claims labeled VERIFIED vs ESTIMATE; nothing invented.*

Serves PROJECT_MISSION.md Phase-1 deliverables (research doc, tool comparison, doc refs, recommended architecture, monthly cost, API requirements, cloud-vs-local, risks, roadmap).

---

## 1. The three findings that drive every decision

1. **Reach is per-video, not per-upload-count** — YouTube's own position: upload frequency isn't an algorithm lever; each video lives or dies on its own retention + CTR. *(stream: APIs/policy + brain/19)*
2. **⚠️ Compliance is the #1 existential risk.** YouTube's "Inauthentic Content" policy (renamed 2025-07-15) names *"channels uploading nearly identical narrated stories/slideshows"* as its example of what gets **demonetized channel-wide**. Our templated narrated-story format is squarely in that zone. → The engine's hardest guardrail is **enforced per-video originality**, not volume. *(stream 2)*
3. **The only hard-local step is nothing we can't replace.** With cloud media-gen APIs, the entire pipeline — including rendering — runs in the cloud with the Mac OFF. Only ffmpeg mux/QA needs a CPU container (no GPU). *(streams 3,4,5)*

---

## 2. Recommended architecture (DECIDED)

**Shape: orchestrator-workers workflow** — a deterministic code spine with agentic workers, exactly as Anthropic recommends ("simplest solution; workflows for predictable tasks; agents only where open-ended"). The daily run is a workflow; Claude is agentic *inside* each stage. *(stream 1)*

```
 Cloud Scheduler ──cron──▶ Inngest (durable orchestrator: checkpoints, retries, sleep/poll)
                                  │ invokes step-by-step
                          Google Cloud Run (scale-to-zero compute, no GPU)
        ┌─────────┬──────────┬───────────┬──────────┬──────────┐
     topic→    script→   produce→      QA→       package→   publish
   researcher  writer   (cloud APIs)  integrity           (guardrail-gated)
        └──────────────── state/assets ───────────────┘
            R2 (media, free egress) · Neon (metrics/experiments) · Secret Mgr
                                  │
                        analyst → lessons → channel-mind.md / brain/ → next day
```

- **Workers = subagents** (Claude Code `.claude/agents/*.md` / SDK `AgentDefinition`): isolated context, least-privilege tools, per-stage model (haiku QA / sonnet produce / opus script). Our existing `/post`, `/long-post`, `qa_integrity.sh`, `make_cover.py`, `title.py` become the skills/scripts they call.
- **Brain = files + git** (channel-mind.md, brain/, MEMORY.md) + per-run `progress.json` + commit-per-stage for crash recovery. Resume-from-failure, not restart.
- **Factory.ai pattern we copy:** one shared lifecycle context feeding every stage; model routing per task; an **"autonomy ratio"** (% of videos passing QA with zero human edits) that we raise cadence against — never start fully hands-off (our Nov-17 lesson). *(stream 1)*

---

## 3. The stack (DECIDED, with why)

| Layer | Choice | Why | Cost |
|---|---|---|---|
| **Orchestration/durability** | **Inngest** (free tier) | durable `step.run/sleep/waitForEvent`, auto-retry, cron+events; survives multi-minute renders via submit-then-poll; ~2,700 exec/mo ≪ 50k free | $0 |
| **Compute** | **Google Cloud Run** | scale-to-zero, real container (ffmpeg), job timeout 7 days | $0–5 |
| **Media storage** | **Cloudflare R2** | **free egress** — kills the 4K-master upload-cost pain that 413'd on Cloudinary | $0–1 |
| **DB (metrics/experiments)** | **Neon Postgres** | scale-to-zero, real SQL for analytics | $0 |
| **Secrets** | **Google Secret Manager** | pennies; token-refresh in a reconcile cron | ~$0 |
| **Voice** | **ElevenLabs** (clone owner's voice) | best Hinglish + voice cloning → fixes "Kokoro sounds AI"; **captions free** from word-timestamps | $22–99/mo |
| **Video (motion)** | **MiniMax Hailuo 2.3** ($0.047/s) + **Veo 3.1 Fast** for hero shots | cheapest good motion for volume; Veo only where fidelity earns its cost | per-video (§4) |
| **Video (long-form visuals)** | **AI stills (Imagen/Flux) + Ken-Burns** + selective motion | full-AI long-form costs $27–81/video; stills-first hybrid cuts ~80% | per-video (§4) |
| **Assembly** | **json2video / Shotstack** (shorts) · **Remotion Lambda** (long-form) | deterministic captions/music/branding generators can't do; Remotion free (≤3-person) + ~$0.15/10-min 4K | $0–20/mo |
| **Music/SFX** | **YouTube Audio Library** (free) + ElevenLabs SFX; Epidemic optional | monetization-safe, already integrated | $0–20 |
| **Analytics** | **YouTube Analytics + Reporting API** | retention, watch-time, traffic, demographics, Shorts/long split | $0 |
| **Agent reasoning** | **Claude (Agent SDK)** for scripts/analysis/QA judgment | where reasoning adds real value; cap with `maxBudgetUsd` | per-video (§4) |

**Not chosen & why:** Temporal (no free tier, always-on worker breaks scale-to-zero); Supabase (free tier pauses after 1wk idle); S3/GCS (egress costs vs R2 free); Mubert music (no Content ID registration); HeyGen (avatars — irrelevant to faceless); Haiper (defunct). Full comparisons in `research/raw/`.

---

## 4. Monthly cost (ESTIMATE — math shown; verified unit prices in raw/)

At the target cadence **1 long-form/day + ~3 Shorts/week (~30 long + ~13 short per month)**:

| Bucket | Basis | Est $/mo |
|---|---|---|
| Infra (Inngest+CloudRun+R2+Neon+Secrets) | all near free tier | **$0–10** |
| ElevenLabs voice (+free captions) | ~180k chars/mo long + shorts | **$22–99** |
| Music/SFX | YT Audio Library free (+Epidemic optional) | **$0–20** |
| **Video generation** (dominant) | 30 long hybrid ×~$10 + 13 short ×~$2 | **~$300–350** |
| Claude agent tokens | scripts/analysis/QA, budget-capped | **~$50–130** |
| **TOTAL (full cadence)** | | **≈ $400–600/mo** |

**The big lever:** video generation is ~75% of cost. A **stills-heavy long-form** (fewer AI-motion clips) drops long-form to ~$3–5 each → **total ≈ $150–250/mo**. 
**My recommendation:** start **lean (~$150–200/mo)** — stills-heavy long-form + ElevenLabs Creator + free infra tiers — prove the quality/retention, then scale spend as the autonomy-ratio and views justify it. Starting cheap also de-risks the compliance question before pouring money in.

---

## 5. Cloud vs local (DECIDED: cloud-first)
- **Cloud (Mac OFF):** orchestration, analytics, strategy, scriptwriting, voice, video gen, assembly, publishing, logging, reporting. Everything.
- **Local (optional only):** nothing required. The M4/Hyperframes/DreamShaper/Kokoro pipeline becomes a **$0 fallback** if a cloud provider fails or to A/B quality — not the primary path.

---

## 6. API / integration requirements
- **YouTube:** Data API v3 (upload/schedule/metadata) + **Analytics API** (`yt-analytics.readonly`) + optionally monetary scope. ⚠️ **Impressions & CTR are NOT in any API — Studio only**; the engine measures retention/AVD/traffic/subs instead and treats CTR as a human-spot-check signal. Quota: 10k units/day, but the real cap is **100 uploads/day + 100 search.list/day**.
- **OAuth app must be in Production** (not "Testing") or tokens die every ~7 days — blocks autonomy.
- **Meta (IG/FB):** existing tokens; refresh via a monitored reconcile cron (fixes the recurring OAuth-190 break).
- **Paid APIs:** ElevenLabs, MiniMax (+ Google Cloud for Veo/Vertex if used), an assembler (json2video/Shotstack), Cloudflare R2, Neon, Inngest. Commercial-use ToS to confirm per vendor before monetizing (flagged in raw/).

---

## 7. Risks & mitigations (top)
1. **Channel-wide demonetization (inauthentic content)** → enforced per-video originality check as a hard QA gate; distinct storyline/structure each video; real narrative + motion; no AI-persona-as-expert on YMYL. *(highest priority)*
2. **AI video has no guaranteed copyright + Veo carries SynthID watermark** → accept for our use; don't rely on exclusivity.
3. **Runaway cost (multi-agent ~15× tokens)** → `maxBudgetUsd` cap, model routing, fan out only high-value steps, stills-first long-form.
4. **Silent failure in an unobservable cloud env** → structured JSON results + cost/usage logging + exit-code alarms + daily reconcile; never assert "it worked" without evidence (per global rule).
5. **Over-posting throttle (lived)** → ≤3/day ceiling + autonomy-ratio gating.
6. **Token/secret expiry** → monitored refresh recipe with alerting.

---

## 8. Implementation roadmap (priority order)
- **Phase 0 — scaffolding (NOW, $0, no credentials):** repo structure (`research/` ✓, `state/`, `agents/`), skill registry, orchestrator skeleton in dry-run, DB schema, the two mandatory skills' specs. Builds nothing live.
- **Phase 1 — Skill 1: Daily Channel Intelligence** *(needs: YouTube Analytics auth)* → writes `research/channel-overview.md`, `historical-performance.md`, shorts/long split, audience insights; never overwrites history.
- **Phase 2 — Skill 2: Historical Performance Analysis + experiment framework** → evidence-backed recommendations, experiment + failure history, prediction-accuracy scoring.
- **Phase 3 — Cloud build migration** *(needs: ElevenLabs + video + assembler + infra accounts)* → ElevenLabs voice-clone, MiniMax/Veo + assembler, Remotion long-form, on Inngest+Cloud Run+R2+Neon.
- **Phase 4 — Autonomous production + publishing** with hard guardrails (rate cap, QA gate, originality/policy check, dedup, budget cap) replacing per-video approval (per Mission Phase 7).
- **Phase 5 — Learning loop + weekly report** (repo file + email) + accountability dashboard (per-worker cost/quality, autonomy ratio).

---

## 9. What only the owner can provide (the one consolidated list)
**Blocks the immediate next real step (Phase 1 — Daily Channel Intelligence):**
1. Publish the Google OAuth app to **Production** + authorize **`yt-analytics.readonly`** scope. *(I'll give exact clicks.)*

**Needed at Phase 3 (set up anytime; not blocking now):**
2. ElevenLabs account (Creator ~$22/mo) + API key.
3. One video-gen API key — **MiniMax** (recommended start) and/or Google Cloud (Veo/Vertex).
4. An assembler account — **Shotstack** or **json2video** (free tier to start).
5. **Cloudflare R2**, **Neon**, **Inngest** accounts (all free tier).
6. A **monthly budget ceiling** (recommended lean start ~$150–200/mo) — your call; I operate under it via a hard spend cap.

**I need nothing to start Phase 0 — building that now.**
