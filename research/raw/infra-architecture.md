# 24/7 Autonomous Infra — Reference Architecture (research stream 5 of 5)
*No GPU (media gen = 3rd-party APIs), PC-off, low volume 1–3/day, survive multi-minute renders with retries/checkpoints. VERIFIED (live pricing/docs) vs ESTIMATE. Compiled 2026-12-05.*

## TL;DR recommended stack
**Orchestration/durability:** Inngest (free) · **Compute:** Google Cloud Run (service + job, scale-to-zero) · **Media storage:** Cloudflare R2 (**free egress**) · **DB:** Neon Postgres (scale-to-zero) · **Secrets:** Google Secret Manager · **Monitoring:** Inngest traces + Cloud Monitoring → Discord/email.
**Infra cost at 1–3 videos/day: ~$0–10/mo** (mostly free-tier; only real line item = upload egress, ~$0 if routed via R2/Cloudflare Worker). **Excludes** the media-gen + LLM API bills, which dominate real spend.

**Key design decision:** never hold a compute process open while a 3rd-party render runs — **kick off job → persist job ID as a durable checkpoint → sleep/poll**. This submit-then-poll pattern is what makes it cheap AND reliable. Rules out "one long cron job that does everything" (GitHub Actions 6h cap / Lambda 15min cap lose everything on failure).

## Why durable-workflow design
- Low volume + PC-off → everything scale-to-zero (paying for idle is the enemy).
- Multi-minute renders + checkpoints → durable execution: every step persisted, crash resumes from last good step, auto-retry w/ backoff.
- No GPU → ordinary serverless containers; only CPU-heavy local step is ffmpeg mux/overlay (fine on 4 vCPU).

## Architecture
Cloud Scheduler → Inngest cron event → daily `build_and_stage` workflow (+ intraday `metrics_and_learn`). Inngest invokes Cloud Run step-by-step; each `step.run()` = durable checkpoint. Long gen steps use submit-then-poll (step A calls provider→job ID checkpoint; `step.sleep`; step B polls w/ backoff until done/cap). Assets → **R2**; assembly step (Cloud Run Job 4vCPU/8GiB + ephemeral disk) ffmpeg-muxes clips+voice+captions+cover → 4K master + 1080p copies back to R2 → QA gate. Publish steps idempotent (keyed by video ID); write results to **Neon**, append dedup log.

## Failure recovery
- Checkpoints (every step persisted) → resume at next incomplete step on crash/timeout/cold-start.
- Per-step auto-retry w/ exponential backoff; max attempts → park + alert (no silent death).
- Idempotency keyed by topic/video ID → structurally prevents duplicate/over-post.
- Poll-with-backoff + cap so a stuck render can't hang forever.
- Reconcile cron (daily): scan stuck runs + expiring Meta OAuth tokens → refresh/alert before live break.
- Monitoring: Inngest per-step traces + failure alerts (→ Discord/email) + Cloud Monitoring.

## Why this stack (key comparisons)
- **Compute — Cloud Run** [VERIFIED timeouts]: scale-to-zero, real container (ffmpeg works), service timeout 60 min, **Job task timeout 168h (7 days)**. vs Lambda (15 min / 10 GB cap, tight for 4K mux); vs Fargate/Container Apps (fine equivalents); vs Modal (strong all-in-one, $30/mo free, but weaker durable-workflow story); vs Railway/Fly (no clean scale-to-zero).
- **Orchestration — Inngest** [VERIFIED]: free 50k executions/mo, 30-day runs, durable `step.run/sleep/waitForEvent`, auto-retries. ~2,700 exec/mo → always free. vs Step Functions (equal pedigree, ~free at 3,600 transitions, but more config + AWS lock-in — Alt A); vs Temporal (gold standard but NO free tier + always-on worker breaks scale-to-zero); vs n8n (weaker durability, always-on VM); vs GitHub Actions cron (fine trigger, poor brain — 6h cap, best-effort, no checkpoints).
- **Storage — Cloudflare R2** [VERIFIED]: $0.015/GB-mo, **egress FREE** (10 GB + 1M Class A free). Solves the 240–337 MB 4K masters that 413'd on Cloudinary + zero upload egress. vs S3 ($0.09/GB egress after 100 GB free); vs GCS (~$0.12/GB egress).
- **DB — Neon** [VERIFIED]: free 1 GB, scale-to-zero after 5 min, real Postgres for analytics. vs Supabase (free but pauses after 1 wk idle — awkward for 24/7; Pro $25/mo); vs DynamoDB (free but poor ad-hoc analytics); vs Cloud SQL (no scale-to-zero).
- **Scheduling:** Cloud Scheduler (3 free jobs) or EventBridge ($1/M after 14M free); Inngest has native cron too.
- **Secrets:** Google Secret Manager (pennies); wire Meta-token refresh into reconcile cron.

## Monthly cost — recommended (~90 videos/mo upper bound), ESTIMATES on verified unit prices
| Component | Est $/mo |
|---|---|
| Inngest (~2,700 exec ≪ 50k free) | $0 |
| Cloud Run (under free tier) | $0–5 |
| Upload egress (→ ~$0 if via Cloudflare Worker from R2) | $5–8 → ~$0 |
| R2 (masters deleted post-publish) | $0–1 |
| Neon (within free tier) | $0 (or ~$5–15 Launch for no idle-pause) |
| Scheduler / Secrets / Monitoring | ~$0 |
| **Infra total** | **~$0–10/mo (realistically $5–8)** |

> Dominant real cost = **3rd-party media-gen + LLM API** per-video bills (sized separately in the video/audio research).

AWS-native Alt A (~$3–10/mo): Step Functions + Lambda/Fargate + S3 + DynamoDB + EventBridge + Secrets Manager. Trade-off: more config, lock-in, lose R2 free-egress headroom.

## Migration note
Local Kokoro/Hyperframes/DreamShaper steps → API equivalents (no M4 GPU). Only ffmpeg assembly/QA moves into the Cloud Run container (CPU-only, already how we mux). Dedup, cover-on-every-platform, QA gate, cadence rules map onto workflow steps.

### Sources (VERIFIED live): inngest.com/pricing · aws.amazon.com/step-functions/pricing · temporal.io/pricing · modal.com/pricing · developers.cloudflare.com/r2/pricing · supabase.com/pricing · neon.com/pricing · aws.amazon.com/eventbridge/pricing · cloud.google.com/run/quotas (timeouts). ESTIMATE (JS-blocked): Cloud Run pricing/free-tier (confirm 180k vs 240k vCPU-s on live page), Cloud Scheduler/Tasks/Secret Manager, GCP egress ~$0.12/GB.
