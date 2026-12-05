# 18 — Autonomous YouTube Management & Growth System (Orchestrator Architecture)

**Design v1 — 2026-12-05**
Decisions locked by the owner this session:
- **Sequence:** Design → then build (phased).
- **Publishing autonomy:** *Fully autonomous* (no per-video human approval) **WITH a hard machine-enforced rate cap** — the Nov-17 throttle was caused by *volume*, not by automating, so the system may publish with zero approval but **physically cannot exceed the daily cap**. This re-arms the poster that was paused on 2026-11-17; the owner's explicit instruction this session lifts that pause.

This system is built **on top of** what already exists in this repo. It is not a rewrite.

---

## 0. One-paragraph summary

A new **Orchestrator** ("the brain") fires every day at **00:00** via a launchd agent. It discovers every skill from a registry manifest, runs them in a fixed sequence (each must finish before the next starts), aggregates their outputs into a daily run-record, and makes data-driven decisions. The heavy, GPU-bound **video building stays local** (M4); everything else — planning, analytics, strategy, publishing, logging, weekly reporting — **can run in the cloud** so the Mac can be off. Publishing is autonomous but hard-capped and QA-gated. The owner's only recurring job is to read the **weekly report**.

---

## 1. Current reality — what already exists (grounded inventory)

| Requested capability | Already in repo? | Where |
|---|---|---|
| Daily orchestration | **Partial** | `pipeline/run.sh` = `learn → build → schedule`; launchd `com.ajay.yt-auto` (09:00 & 17:00) |
| Short-form workflow | **Yes** | `/post` skill + `pipeline/hyperframes-style/` |
| Long-form workflow | **Yes** | `/long-post` skill + `pipeline/long-post-pipeline.md` |
| Post planning / scheduling | **Yes** | `pipeline/slotplan.py` (2/day), `schedule_drip.py` + `.drip-state.json` (1/day cap) |
| Publishing (cloud, Mac-off) | **Yes** | `.github/workflows/post.yml` (4 slots/day) + `dequeue.py` + uploaders |
| Analytics | **No (GAP)** | no Analytics API token/scope; `YT-Analysis` repo no longer on disk |
| Content strategy | **Partial** | `brain/15-viral-storytelling-playbook`, `16-competitive-intel`, `17-packaging-ctr`, `pipeline/viral-playbook.md` |
| Performance logging | **Partial** | `brain/09-published-videos`, `10-performance-analytics`, `11-feedback-mistakes` + `~/yt-auto/logs/` |
| Learning store | **Yes** | `brain/` (17 numbered files) + `brain/ruvector.db` |
| Weekly reporting | **No (NEW)** | — |
| Skill discovery | **No (NEW)** | 26 skills exist in `~/.claude/skills/` but there is no machine-readable registry |

**Important:** every `com.ajay.yt-*` launchd agent is currently **unloaded** (verified via `launchctl list`). The whole local automation layer is OFF right now. The GitHub Action's enabled/disabled state on GitHub still needs confirming (`gh workflow list` returned nothing locally).

---

## 2. Target architecture

```
                    launchd  com.ajay.yt-orchestrator   (NEW, 00:00 daily)
                                     │
                          pipeline/orchestrator.py  ← reads skills registry
                                     │  (runs skills in order, gates each)
   ┌──────────┬──────────┬──────────┼──────────┬──────────┬──────────┐
   ▼          ▼          ▼          ▼          ▼          ▼          ▼
Post-Plan  Analytics  Strategy   Short/Long  Publisher  Logging   Weekly
 skill      skill      skill      build       (capped)   skill    Reporter
   │          │          │          │          │          │          │
   └──────────┴──────────┴─────► brain/ + state/ (daily run-record, metrics) ◄┘
                                     │
                          Continuous-learning loop
                    (did past recommendations work? adjust cadence/times/strategy)
```

- **Orchestrator** = `pipeline/orchestrator.py` + a prompt file (same headless-Claude pattern `run.sh` already uses: `claude -p --permission-mode bypassPermissions`).
- **Skill registry** = `pipeline/skills.registry.json` — each entry declares `name`, `responsibility`, `entry` (command/skill), `inputs`, `outputs`, `order`, `env` (`local`|`cloud`), `enabled`. The orchestrator reads this to *discover and sequence* skills (satisfies "the main agent should be able to discover and list all skills").
- **Daily run-record** = `state/runs/<date>.json` — every skill's status, outputs, decisions, and the orchestrator's choices. This is the audit trail and the input to learning.

---

## 3. Skill registry & contracts

| # | Skill | Responsibility | Input | Output | Env | Status |
|---|---|---|---|---|---|---|
| 1 | **post-planning** | What to publish today, how many, when | `queue/`, `.drip-state.json`, calendar, rate-cap | `plan/<date>.json` | cloud | wrap existing (`slotplan`/`schedule_drip`) |
| 2 | **analytics** | Pull views, watch-time, retention, subs, engagement | YT Analytics API, YT Data API | `metrics/<date>.json` | cloud | **NEW — needs OAuth scope** |
| 3 | **content-strategy** | Recommend next content from history + analytics | `metrics/*`, `brain/15,16,17` | `strategy/<date>.md` | cloud | partial |
| 4 | **short-form** | Build a Short | topic + script contract | staged build dir | **local (GPU)** | exists (`/post`) |
| 5 | **long-form** | Build a long video | story brief | staged build dir | **local (GPU)** | exists (`/long-post`) |
| 6 | **publisher** | Upload/schedule, rate-capped, QA-gated | staged dir | post result + URLs | cloud | exists (uploaders + `post.yml` + drip) |
| 7 | **performance-logging** | Structured daily log of actions/decisions/results | all skill outputs | `state/runs/<date>.json`, `brain/10` | cloud | partial |
| 8 | **learning/optimizer** | Did past recs work? adjust cadence/time/strategy | run-records + metrics history | tuning deltas → `brain/` | cloud | **NEW** |
| 9 | **weekly-reporter** | Comprehensive weekly report | week of metrics + run-records | `reports/<week>.md` | cloud | **NEW** |

Each skill is a **single responsibility, explicit input → output**, invoked by the orchestrator in the `order` above.

---

## 4. Daily workflow (00:00) — your 8 steps, mapped

| Your step | Skill(s) | Env |
|---|---|---|
| 1. Identify available skills / which to run | orchestrator reads registry | cloud |
| 2. Analyse calendar, find today's videos | post-planning | cloud |
| 3. How many to publish & when | post-planning (+ rate cap) | cloud |
| 4. Analyse analytics & history | analytics → content-strategy | cloud |
| 5. Execute short/long workflows | short-form / long-form | **local** (only if Mac on & queue low) |
| 6. Prepare daily do/avoid recommendations | content-strategy + learning | cloud |
| 7. Log activities/decisions/results | performance-logging | cloud |
| 8. Monitor through day, feed back | learning/optimizer | cloud |

**Key consequence:** steps 1–4, 6–8 are cloud-only. Step 5 (building) is the sole local piece — and because there's already a **~2-week queue**, the cloud brain can run autonomously for weeks with the Mac off, only needing the Mac periodically to replenish the queue.

---

## 5. Continuous learning loop

- **Store:** `brain/` (human-readable knowledge) + `brain/ruvector.db` (vectors) + `state/metrics/*` (time-series numbers) + `state/runs/*` (decisions).
- **Evaluate:** each week the optimizer compares *predicted* vs *actual* — e.g. "we recommended posting mythology at 09:00; did those beat the channel median?" Outcomes are written back as tuning deltas.
- **Adjust:** posting times, cadence (within the hard cap), topic/lane weighting, packaging choices — all data-driven, written into `brain/` so every future build inherits them (this is the mechanism `brain/11` + `brain/15` already started manually).
- **Guardrail:** the optimizer can tune *within* the hard invariants (§9); it can never raise the daily cap on its own.

---

## 6. Weekly reporting

- **When:** Sundays (last orchestrator run of the week).
- **Contains (your list):** totals (videos + Shorts), views/watch-time/engagement/subs, best & worst performers, week-over-week deltas, audience-behaviour insights, what worked / what didn't, next-week recommendations, and strategy changes made.
- **Output & delivery (confirmed):** `reports/<YYYY-Www>.md` committed to the repo **+ emailed** to the owner. Email needs an SMTP credential / integration secret (one-time setup).

---

## 7. Credentials & integrations

| Integration | Have it? | Note |
|---|---|---|
| YT upload (`YT_CLIENT_ID/SECRET/REFRESH_TOKEN`) | ✅ | upload scope only |
| YT manage (`YT_MANAGE_REFRESH_TOKEN`) | ✅ | full `youtube` scope (reschedule/playlists) |
| **YT Analytics** | ❌ **GAP** | needs `yt-analytics.readonly` consent — blocks the Analytics skill |
| IG (`IG_USER_ID/ACCESS_TOKEN`) | ✅ | expires (Meta OAuth 190) → `/update-token` |
| FB page (`FB_PAGE_ID/FB_PAGE_ACCESS_TOKEN`) | ✅ | page token |
| Cloudinary | ✅ | host for IG/FB |
| Anthropic API key | ✅ | drives headless orchestrator |

**Two autonomy-blockers:**
1. **OAuth app is still in "Testing"** → YT refresh token dies ~every 7 days (`invalid_grant`). *True* unattended autonomy requires **publishing the OAuth app to Production**.
2. **No Analytics scope** → the Analytics/strategy/learning loop cannot run on real numbers until a `yt-analytics.readonly` token is authorized.

---

## 8. Cloud vs Local categorization (your point 7)

### A. Fully cloud-automatable (Mac can be OFF)
- **Publishing at slot** — `post.yml` GitHub Action (already cloud).
- **Post-planning** — reads `queue/` from git.
- **Analytics pull** — pure YouTube Analytics/Data API.
- **Content-strategy reasoning** — LLM over analytics + `brain/`.
- **Performance logging & weekly report** — API + git commit.
- **Token refresh** — if secrets live in GitHub.
- **The orchestrator brain itself** — can be a GitHub Actions cron (or any cloud cron) instead of local launchd.

### B. Local-PC dependent (needs the Mac)
- **Short-form build** — DreamShaper plates on the **M4 GPU**, Kokoro TTS, Hyperframes render, ffmpeg.
- **Long-form build** — same engine + (future) XTTS voice clone.
- **Any step that reads/writes the large local master files** before they're hosted.

**Design implication — split the brain:**
- **Cloud orchestrator** (daily): plan → analytics → strategy → publish → log → report. Runs with Mac off.
- **Local builder** (when Mac is on): replenish the queue with new 4K builds.
They share state through the git repo (`queue/`, `state/`, `brain/`, `reports/`).

---

## 9. Autonomy & safety model

Publishing is **fully autonomous (no human gate)**, bounded by **machine invariants that are not negotiable by the system**:

1. **Daily ceiling (not a fixed cap)** — cadence is now driven by the **Experiment Engine** (`brain/19`), **not** a fixed number. A hard **≤3 posts/day** safety ceiling applies so no experiment can ever repeat the Nov-17 flood; the backbone is **1 interesting long-form/day** + Shorts as feeders. The optimizer tunes *which* content runs, **never** the ceiling.
2. **No duplicates** — `used-topics.log` + queue archive (already enforced).
3. **QA gate** — `qa_integrity.sh` blocks a frozen/silent/truncated file from ever publishing (already wired).
4. **Non-black cover** — enforced on every platform (already a rule).
5. **One ARM switch** — nothing publishes until `PIPELINE_ARMED=yes` **and** the launchd/GH cron is enabled. 
6. **Kill switch** — unload the launchd agent / disable the workflow stops everything immediately.

---

## 10. Phased build plan

- **Phase 0 — scaffolding (safe, no posting):** `skills.registry.json` + `orchestrator.py` skeleton running in **dry-run** (discovers + sequences skills, writes a run-record, publishes nothing).
- **Phase 1 — wrap existing:** register post-planning, short-form, long-form, publisher; orchestrator runs the full sequence in dry-run end-to-end.
- **Phase 2 — Analytics skill:** *(needs owner: authorize `yt-analytics.readonly`)* pull real metrics → `state/metrics/`.
- **Phase 3 — Strategy + learning loop:** consume metrics, write recommendations + tuning deltas to `brain/`.
- **Phase 4 — Logging + weekly reporter:** structured daily run-record + `reports/<week>.md`.
- **Phase 5 — Cloud split + ARM:** move the brain to a cloud cron; wire secrets; enable rate-capped autonomous publish. *(needs owner: OAuth app → Production)*
- **Phase 6 — Continuous optimization:** turn on data-driven cadence/time/lane tuning.

Phases 0–1 are safe to build now (no live posting). Phases 2 & 5 are gated on owner actions.

---

## 11. Owner inputs — CONFIRMED 2026-12-05

| Input | Decision |
|---|---|
| Cadence | **Experiment Engine** (`brain/19`), not a fixed cap. Backbone **1 long-form/day** + Shorts feeders, hard **≤3/day** ceiling |
| Weekly report delivery | **Repo file + email** |
| Brain host | **Cloud-first** (Mac can be off; only builds run local) |
| OAuth app → Production | **Do now** (ends the weekly token death) |
| YouTube Analytics scope | **Authorize now** (`yt-analytics.readonly`) — unblocks the whole measurement loop |

Still owner-hands-on (doing now): the two **OAuth** actions. Everything else is mine to build.
