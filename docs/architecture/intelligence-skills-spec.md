# The Two Mandatory Intelligence Skills — build spec (Phase 1)

*PROJECT_MISSION names these as the first two skills to build. This is the exact contract each one implements — written now (Phase 0, no credentials) so Phase 1 is pure execution the moment the analytics token lands. Grounded in `research/raw/youtube-apis-and-policy.md` (the real API capability matrix) and `brain/19` (the honest-statistics verdict).*

**Hard dependency for BOTH:** `YT_ANALYTICS_REFRESH_TOKEN` in `pipeline/.env` — owner Action 1 in `docs/operations/owner-oauth-actions.md`. Until it exists, both stay `implemented:false, enabled:false` in `pipeline/skills.registry.json`, and the orchestrator correctly `[skipped]`s them (proven in today's dry-run).

---

## The one truth that shapes both skills

**Impressions and impressions-CTR do not exist in ANY YouTube API — Studio only.** (Data API, Analytics API, Reporting API all lack them.) So neither skill pulls CTR. CTR stays a **human spot-check** signal the owner reads in Studio. Everything below *is* pullable programmatically and is what the brain optimizes on: **retention, average-view-%, watch-time, subs-per-video, traffic source, Shorts-vs-long split**. Chasing a number we can't measure would be guessing — we optimize what we can actually see.

---

## Skill 1 — Daily Channel Intelligence

**Registry id:** `analytics` (extends it from a raw pull into pull + daily digest).
**Entry (to build):** `pipeline/analytics_pull.py`
**Trigger:** daily · **env:** cloud · **dependencies:** none (just the token) · **timeout:** 180s · **retries:** 2

### What it does
Pull yesterday's (and a rolling 28-day) performance for every video, store it to the data contract, and write a short human digest of what changed.

### Exact API calls (least-quota)
| Need | API | Call | Cost |
|---|---|---|---|
| List the channel's videos (join ids→titles, content type) | Data API v3 | `search.list`→`videos.list` OR `playlistItems.list` on uploads playlist | 1 unit (prefer playlistItems over search to save the 100/day search bucket) |
| Channel-level daily totals | Analytics API | `reports.query` dims=`day`, metrics=`views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,comments,shares` | rate-limited, no unit table |
| Shorts vs long split | Analytics API | same query + dim `creatorContentType` | — |
| Per-video rows | Analytics API | `reports.query` filters=`video==ID`, metrics as above | one call per video (batch the recent window only) |
| Retention curve (hook + cliffs) | Analytics API | `reports.query` filters=`video==ID`, dims=`elapsedVideoTimeRatio`, metrics=`audienceWatchRatio,relativeRetentionPerformance` | one call per video — only for videos < ~14 days old (where it's actionable) |
| Traffic sources | Analytics API | `reports.query` filters=`video==ID`, dims=`insightTrafficSourceType`, metrics=`views,estimatedMinutesWatched` | per video |

Quota reality (verified): the scarce bucket is **100 `search.list`/day + 100 uploads/day**, NOT the 10k units. Using `playlistItems.list` instead of `search.list` keeps us far clear. Analytics API uses Cloud rate limits, so batch per-video retention/traffic to only the recent, decision-relevant window.

### Outputs (shape = `pipeline/schema.sql`)
- `state/metrics/<date>.json` — per-video rows → `metrics_daily` (+ `retention_curve`, `traffic_sources`).
- `state/intelligence/<date>.md` — the human digest: top movers (↑/↓ views & avg-view-%), net subs + which videos drove them, Shorts-vs-long split, any retention cliff in the first 3s or a mid-video drop, and the single most interesting fact of the day. Short, skimmable, evidence-tagged.
- Upserts identity rows into `videos` for anything new.

### Success criteria
Metrics file written with a row for every video published in the lookback window; digest written; **never fabricates a number** — a missing metric is written as `null` with a reason, not invented (global no-guessing rule). On API failure: log the gap, keep yesterday's last-known, exit non-zero so the scheduler alarms (never silent).

---

## Skill 2 — Historical Performance Analysis

**Registry mapping:** read-only analysis layer feeding `content-strategy` (daily recommendation) and `learning-optimizer` (weekly verdict). **Entry (to build):** `pipeline/performance_analysis.py`
**Trigger:** weekly + on-demand · **env:** cloud · **dependencies:** `analytics`, `performance-logging` · **timeout:** 600s

### What it does
Read the accumulated `metrics_daily` + `videos` + `runs` and answer the questions the owner actually asked: **which lane / archetype / format / length / day-of-week / post-time actually performs, and by how much** — then score how accurate the brain's past predictions were.

### The cuts it ranks (each with sample count + effect size, never a bare average)
- **Lane** (science vs mythology vs desi-relatable vs comedy) — median avg-view-% and subs-per-video.
- **Format** (Shorts vs long-form) via `creatorContentType`.
- **Length band** (for long-form: 8-10min bands) vs completion.
- **Day-of-week & time-of-day** of publish vs first-72h views (answers "Monday vs Sunday", "after how long do they boost").
- **Hook/title patterns** (join `videos.hook_text` → retention_3s) — what opening keeps the first 3 seconds.
- **"Beat its own baseline"** — each video vs the channel's trailing median (the only fair bar at this size).

### The honest-statistics gate (brain/19 — this is non-negotiable)
At ~70 videos / ~19 subs, almost every cut is **underpowered**. So Skill 2:
- Reports **effect size + sample count**, never a lone average dressed as a verdict.
- Labels confidence `high | medium | low | insufficient-data` and **refuses to call a "winner" below `experiments.min_samples`** per arm.
- Frames conclusions as **"lean toward X (n=…, lift=…, low confidence)"**, a multi-armed-bandit allocation — not "X is proven." A model trained on ~70 rows would overfit; this is the correct tool for the data we have, and we say so.
- **Prediction accuracy scoring:** for each past `recommendations` row, join the actual outcome and write `accuracy_pct` — the brain is held accountable to its own forecasts (the Factory.ai "autonomy ratio" idea, adapted).

### Outputs
- `state/analysis/<YYYY-Www>.md` — the ranked cuts with sample counts + confidence labels.
- Rows into `experiments` (new tests proposed) and backfilled `recommendations.accuracy_pct`.
- Tuning deltas handed to `learning-optimizer` to write into `brain/` — never fabricating a win; an inconclusive week is written as "still gathering (n=…)".

### Success criteria
Analysis written with every claim carrying a sample count; zero claims above the confidence the data supports; prediction-accuracy backfilled for any concluded recommendation.

---

## How these flip on (the Phase-1 sequence, with evidence)
1. Owner completes Action 1 (analytics token) → I verify with a live pull (real row, not a claim).
2. Build `analytics_pull.py` → run it → confirm `state/metrics/<date>.json` has real rows → flip registry `analytics` to `implemented:true, enabled:true`.
3. `content-strategy` un-blocks automatically (its only unmet dep was `analytics` — seen in today's dry-run).
4. Build `performance_analysis.py` once ≥1-2 weeks of metrics have accumulated (before that, there's nothing to analyze — running it sooner would be guessing).
5. Each step reported as: what / why / evidence produced / implemented / how measured.
