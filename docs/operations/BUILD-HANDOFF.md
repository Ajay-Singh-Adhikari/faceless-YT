# BUILD-HANDOFF — Autonomous YouTube Growth Engine (Phase 1 → end)

A self-contained brief for a **new development session** to build the rest of the
addy_creates autonomous growth engine. Read this in full before writing any code.

> **Two-session model (the owner's setup):**
> - **THIS dev session** does all the building (code, tests, local runs).
> - A **separate in-app-browser session** does every web/browser action (it is already
>   signed into the addy_creates Google account in its browser pane).
> - You (the dev session) **never drive the in-app browser.** When you need a browser
>   action, you STOP and emit one ready-to-paste prompt (see §3). The owner relays it to
>   the browser session, gets it done, and tells you the result. Then you verify and continue.

---

## 0. Read first (in this order)
1. `PROJECT_MISSION.md` — the owner's mission, verbatim (goals, autonomy, reporting).
2. `research/00-PHASE1-RESEARCH.md` — the decisions: architecture, stack, cost, roadmap.
3. `brain/18-autonomous-orchestrator.md` — target architecture. `brain/19-...` — algorithm findings + the experiment engine + the honest-statistics rules.
4. `docs/architecture/current-state.md` — what already exists. `skill-registry.md` — how the registry works. `intelligence-skills-spec.md` — the exact spec for the first two skills.
5. `pipeline/skills.registry.json` — machine-readable skill contracts (adding a skill = editing this, not the orchestrator). `pipeline/schema.sql` — the data contract every skill writes to.
6. `pipeline/channel-mind.md` — hard rules + the 18-entry mistake log. `CLAUDE.md` (project) + `~/.claude/CLAUDE.md` (global) — the permanent rules.

## 1. Where we are — DONE, do not rebuild
- **Phase 0 complete & verified green:**
  - `pipeline/skills.registry.json` — 10 skills with full contracts, stages, deps, blocked_by.
  - `pipeline/orchestrator.py` — dry-run brain: discovers/validates/sequences/logs → `state/runs/<date>.json`. `PUBLISH_ENABLED=False`; `--execute` is refused by design; `--run-safe` runs only dependency-free Stage-1 cloud skills.
  - `pipeline/safeguards.py` — the enforceable publishing wall: hard daily ceiling (3/day), per-platform caps, content-key idempotency, circuit breaker, near-duplicate topic check, upload verification. **Tests: `python3 -I tests/test_safeguards.py` → 15/15.**
  - `pipeline/stage1.py` — `run_post_planning` (safe, read-only, writes `state/plan/<date>.json`).
  - `pipeline/schema.sql` — Neon-Postgres data contract (videos, metrics_daily, retention_curve, traffic_sources, runs, experiments, recommendations, publish_ledger). **Tests: `python3 -I tests/test_schema.py` → 22/22** (no forward FKs).
  - Docs: `docs/architecture/{current-state,skill-registry,intelligence-skills-spec}.md`, `docs/operations/owner-oauth-actions.md`. Research in `research/`.
- **OAuth / data loop DONE:**
  - `YT_ANALYTICS_REFRESH_TOKEN` is live in `pipeline/.env` (read-only `yt-analytics.readonly` + `youtube.readonly`). YouTube Analytics API is ENABLED on Google Cloud project **yt-faceless-514208** (1007689029467).
  - Verify/pull anytime: `python3 pipeline/analytics_check.py` → real 28-day channel pull. Confirmed working: channel **Addy_Creates** (26 subs, 94 videos, 20,361 lifetime views; last 28d = 19,786 views / 3,358 watch-min / +13 net subs / 1 comment).
  - `YT_REFRESH_TOKEN` (upload) and `YT_MANAGE_REFRESH_TOKEN` (reschedule/playlists) already present.
- **First thing to do:** run the three checks above and confirm they're green before building on them. Evidence first.

## 2. Hard rules (never break — details in channel-mind.md + CLAUDE.md)
- **No "AI" / "faceless"** anywhere a viewer can see (title/desc/caption/tags/on-screen).
- **Never publish or schedule to live accounts** without an explicit "post it now" from the owner. Build/QA/stage autonomously; the live post is owner-gated until the Stage-3 safeguards are armed by the owner.
- **No guessing.** State only what evidence you produced (a run, a log, a query result). For an environment you can't observe, say "I cannot verify X without Y" and give the exact command + what each outcome proves. No "probably/most likely" as a conclusion.
- **4K rule:** everything 2160×3840; verify `ffprobe`. **Cover rule:** every upload gets a real non-black cover (never frame t=0).
- **Git:** commits authored `Ajay Singh Adhikari <ajaysinghadhikari697@gmail.com>`, never an AI identity; no "claude"/"ruflo" in branches/messages; branch prefixes feat/ fix/ chore/ docs/ refactor/. **Note:** a ruflo autopilot auto-commits AND auto-pushes this repo to `main` within ~1 min of each edit (the owner chose to keep it on) — so do not manually commit/push unless the owner asks; just write the code and let it sync, and verify with `git ls-remote origin main` when it matters.
- The global "local DB = gravity_one_core" rule is for a DIFFERENT project (GravityOne). It does NOT apply here. This project's DB is the Neon Postgres from `schema.sql` (Phase 3+).
- Log every owner-reported issue into `pipeline/channel-mind.md` (mistake DB) + fix the process.

## 3. IN-APP-BROWSER HANDOFF PROTOCOL (critical — follow exactly)
You cannot and must not drive the in-app browser. A browser action = anything on the web:
OAuth consent, enabling a Google Cloud API, creating or signing into any account
(ElevenLabs, MiniMax/Google Cloud, Shotstack/json2video, Cloudflare R2, Neon, Inngest),
clicking in any web console, copying an API key or secret from a dashboard.

When you hit one:
1. **STOP** before the step.
2. Emit **ONE** self-contained prompt via **AskUserQuestion** (or clearly labeled "PROMPT FOR BROWSER SESSION:" block if AskUserQuestion isn't suitable). It must contain, in order:
   - the exact **URL** to open,
   - **who to be signed in as** (addy_creates Google account, or the new service account),
   - the **exact clicks/steps** in order,
   - the **result to return** — prefer "write the key straight into `pipeline/.env` as `<VAR_NAME>=...`" so **secrets never get pasted into chat**; for non-secret outcomes, "reply 'done'" or the specific value.
3. **Wait** for the owner to confirm it's done.
4. **Verify with a real check** (e.g. re-run `analytics_check.py`, or a tiny API probe) — never assume the browser step worked.
5. Continue.

Write browser prompts so they stand alone (the browser session has no dev context). Batch
related browser steps into one prompt when you can (e.g. "enable API X **and** copy key Y").

## 4. Remaining roadmap — build in order, one stage = one verified commit

### Phase 1 — Skill 1: Daily Channel Intelligence  (NO new credentials)
Spec: `docs/architecture/intelligence-skills-spec.md` §Skill 1. Build `pipeline/analytics_pull.py`:
- Reuse the auth path in `analytics_check.py` (refresh token → access token).
- Pull **per-video** rows for the uploads in a rolling 28-day window: views, engagedViews, estimatedMinutesWatched, averageViewDuration, averageViewPercentage, subscribersGained/Lost, likes, comments → write `state/metrics/<date>.json` (shape = `schema.sql` metrics_daily). Add retention curve (`audienceWatchRatio` over `elapsedVideoTimeRatio`) + traffic sources for videos < ~14 days old.
- Use `playlistItems.list` (uploads playlist) to enumerate videos — NOT `search.list` (saves the 100/day bucket). Join ids→titles via `videos.list`.
- Write a human digest `state/intelligence/<date>.md` (top movers, net-subs source, Shorts-vs-long split via `creatorContentType`, retention cliffs, the day's most interesting fact).
- Flip `analytics` to `implemented:true, enabled:true` in the registry. **Verify with a real run** + show a real per-video row. `content-strategy` then un-blocks automatically (seen in the dry-run).
- Remember: impressions + CTR are NOT in any API (Studio only). Don't try.

### Phase 2 — Skill 2: Historical Performance Analysis  (NO new credentials)
Spec: §Skill 2. Build `pipeline/performance_analysis.py` (run weekly + on-demand): read accumulated `state/metrics/*` + videos + runs; rank performance by lane / format / length / day-of-week / post-time / hook, each with **sample count + confidence label**; enforce the brain/19 honest-statistics gate (never call a winner below `min_samples`; frame as "lean toward X (n=…, low confidence)"). Score prediction accuracy (recommendations predicted vs actual). Wire `content-strategy` to run on real metrics; seed the `experiments` framework.

### Phase 3 — Cloud build migration  (NEEDS owner accounts → browser handoffs)
Per `research/00-PHASE1-RESEARCH.md` §3. Replace local-GPU steps with cloud APIs so the Mac can be off:
- **Voice:** ElevenLabs (clone the owner's voice; Hinglish; free captions from word timestamps).
- **Video:** MiniMax Hailuo (volume) + optionally Veo 3.1 Fast (hero shots); long-form = AI stills + Ken-Burns + selective motion.
- **Assembly:** Shotstack / json2video (shorts) or Remotion Lambda (long-form) for deterministic captions/music/branding.
- **Infra:** Inngest (durable orchestration) + Google Cloud Run (CPU container for ffmpeg) + Cloudflare R2 (free egress — fixes the 4K-master 413s) + Neon Postgres (apply `schema.sql`) + Google Secret Manager.
- Each account + API key = a §3 browser handoff. **Before any paid spend, get a monthly budget ceiling from the owner** (recommended lean start ~$150–200/mo) and enforce a hard spend cap.

### Phase 4 — Autonomous production + publishing  (owner arms it)
Wire the orchestrator to actually run the produce→QA→package→publish stages, with `safeguards.py` as the machine wall REPLACING the human publish gate (rate cap + QA gate + per-video originality/policy check + dedup + budget cap), per PROJECT_MISSION Phase 7. Flip `publish_enabled` ON only after the safeguards are built, tested, and the **owner explicitly arms it**. Honor the "Inauthentic Content" compliance rule (vary storyline/structure per video — the #1 existential risk).

### Phase 5 — Learning loop + reporting + accountability
`pipeline/optimizer.py` (weekly: did recommendations beat baseline? write tuning deltas to brain/ — never fabricate a win). `pipeline/weekly_report.py` (totals, deltas, best/worst, next-week plan → `reports/<YYYY-Www>.md` + email the owner; commit the file even if email fails). Accountability dashboard: per-worker cost/quality + the "autonomy ratio" (% of videos passing QA with zero human edits) — raise cadence only as it climbs.

## 5. What ONLY the owner can provide (request each via §3, once)
- **Action 2:** publish the OAuth app to **Production** (else the YT tokens die ~weekly — `invalid_grant`). Needed for true unattended running. (`docs/operations/owner-oauth-actions.md`.)
- **Phase 3 accounts + API keys:** ElevenLabs · MiniMax (and/or Google Cloud for Veo/Vertex) · an assembler (Shotstack or json2video) · Cloudflare R2 · Neon · Inngest.
- **A monthly budget ceiling** before any paid spend.

## 6. Working style (the owner's mandate)
Research → decide → execute → report, every time, in this shape: **what you did · why · the evidence you produced · what's now implemented · how it's measured.** Bring decisions, not open questions. Verify every stage with a real run. Be honest about what you can't observe. Keep the task list current and wrap up each turn.
