-- schema.sql — the data contract for the addy_creates autonomous growth engine.
--
-- Target: Neon Postgres (brain/18 §infra, research/00-PHASE1-RESEARCH.md §3) once the
-- cloud split (Phase 3+) lands. UNTIL THEN this file is still the single source of
-- truth for the SHAPE of the data the Stage-1 skills write locally as JSON:
--   analytics        -> state/metrics/<date>.json   mirrors  metrics_daily (+ retention/traffic)
--   performance-log  -> state/runs/<date>.json      mirrors  runs
--   content-strategy -> state/strategy/<date>.md     rows ->  recommendations
--   learning-optimiz -> state/experiments/*          rows ->  experiments
--   publisher        -> state/post-ledger.json       mirrors  publish_ledger (safeguards.py)
--
-- IMPORTANT TRUTH ABOUT YOUTUBE DATA (research/raw/youtube-apis-and-policy.md §0/§1):
--   impressions and impressions-CTR are NOT available from ANY YouTube API — Studio only.
--   So there is deliberately NO impressions/ctr column fed from the API. CTR stays a
--   human spot-check signal. Everything below IS pullable via the Analytics/Data APIs.
--
-- Apply (once Neon exists):  psql "$NEON_DATABASE_URL" -f pipeline/schema.sql
-- Design validation now:     the JSON writers must only emit the columns defined here.
-- Table order matters: a table is defined BEFORE anything that references it
-- (validated by tests/test_schema.py — no forward foreign-key references).

-- =====================================================================
-- experiments — the controlled-experiment framework (brain/19).
-- Single-variable tests with an honest sample-size + significance gate.
-- NEVER mark verdict a 'win' below min_samples — the optimizer enforces this.
-- Defined first because `videos` can tag an upload to an experiment arm.
-- =====================================================================
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id   TEXT PRIMARY KEY,                      -- e.g. 2026-12-hook-question-vs-statement
    hypothesis      TEXT NOT NULL,                         -- "question hooks beat statement hooks on 3s retention"
    variable        TEXT NOT NULL,                         -- hook | packaging | topic | format | length | post_time | post_day
    variant         TEXT NOT NULL,                         -- the thing being tested
    control         TEXT NOT NULL,                         -- what it's tested against (the current baseline)
    metric          TEXT NOT NULL,                         -- primary metric: retention_3s | avg_view_pct | subs_per_video | views
    started_on      DATE NOT NULL,
    ended_on        DATE,
    min_samples     INTEGER NOT NULL DEFAULT 10,           -- don't call it before this many videos per arm
    samples_variant INTEGER DEFAULT 0,
    samples_control INTEGER DEFAULT 0,
    effect_size     NUMERIC(8,4),                          -- measured lift (variant vs control)
    status          TEXT NOT NULL DEFAULT 'gathering',     -- gathering | concluded | abandoned
    verdict         TEXT,                                  -- lean-variant | lean-control | no-difference | underpowered
    confidence      TEXT,                                  -- high | medium | low | insufficient-data (honest label)
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- =====================================================================
-- videos — one row per published upload (the spine every metric joins to)
-- =====================================================================
CREATE TABLE IF NOT EXISTS videos (
    video_id        TEXT PRIMARY KEY,                 -- YouTube video id (platform-native)
    platform        TEXT NOT NULL DEFAULT 'youtube',  -- youtube | instagram | facebook
    title           TEXT NOT NULL,
    content_type    TEXT NOT NULL,                    -- SHORTS | VIDEO_ON_DEMAND  (Analytics creatorContentType)
    lane            TEXT,                             -- science | mythology | desi-relatable | comedy | ...
    archetype       TEXT,                             -- mystery | what-if | story | explainer | ...
    duration_s      INTEGER,                          -- real runtime (ffprobe); long-form must be ~480-600
    topic           TEXT,                             -- the picked topic (joins to used-topics.log)
    hook_text       TEXT,                             -- first-frame/opening-line hook (packaging analysis)
    published_at    TIMESTAMPTZ NOT NULL,
    cover_nonblack  BOOLEAN,                          -- QA: a real cover was attached (never the black t=0 frame)
    experiment_id   TEXT REFERENCES experiments(experiment_id),  -- if this upload was a deliberate test arm
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_videos_published ON videos (published_at DESC);
CREATE INDEX IF NOT EXISTS idx_videos_lane_fmt ON videos (lane, content_type);

-- =====================================================================
-- metrics_daily — one row per (video, day). Snapshot of cumulative + daily deltas.
-- Every column here maps to a REAL Analytics API metric (research matrix §1).
-- =====================================================================
CREATE TABLE IF NOT EXISTS metrics_daily (
    video_id                TEXT NOT NULL REFERENCES videos(video_id),
    metric_date             DATE NOT NULL,                 -- the day these numbers are for
    views                   BIGINT DEFAULT 0,              -- Analytics `views` (counts starts+replays)
    engaged_views           BIGINT DEFAULT 0,              -- Analytics `engagedViews` (Shorts "real" views)
    estimated_minutes       BIGINT DEFAULT 0,              -- `estimatedMinutesWatched`
    avg_view_duration_s     NUMERIC(10,2),                 -- `averageViewDuration` (seconds)
    avg_view_percentage     NUMERIC(6,3),                  -- `averageViewPercentage` (0-100)
    subscribers_gained      INTEGER DEFAULT 0,             -- `subscribersGained`
    subscribers_lost        INTEGER DEFAULT 0,             -- `subscribersLost`
    likes                   INTEGER DEFAULT 0,
    comments                INTEGER DEFAULT 0,
    shares                  INTEGER DEFAULT 0,
    -- NOTE: NO impressions / ctr columns on purpose — not available via any API (Studio only).
    pulled_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (video_id, metric_date)
);
CREATE INDEX IF NOT EXISTS idx_metrics_date ON metrics_daily (metric_date DESC);

-- =====================================================================
-- retention_curve — the absolute+relative retention shape per video (one pull per video).
-- From `audienceWatchRatio` over dim `elapsedVideoTimeRatio`, plus `relativeRetentionPerformance`.
-- This is where hook/first-15s and mid-video-cliff analysis comes from.
-- =====================================================================
CREATE TABLE IF NOT EXISTS retention_curve (
    video_id                TEXT NOT NULL REFERENCES videos(video_id),
    elapsed_ratio           NUMERIC(5,4) NOT NULL,         -- 0.0000-1.0000 of video length
    audience_watch_ratio    NUMERIC(8,5),                  -- fraction still watching at that point
    relative_retention      NUMERIC(8,5),                  -- vs similar YouTube videos (if available)
    pulled_at               TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (video_id, elapsed_ratio)
);

-- =====================================================================
-- traffic_sources — where views came from (per video, per day).
-- From dim `insightTrafficSourceType` (browse, suggested, search, shorts-feed, external...).
-- =====================================================================
CREATE TABLE IF NOT EXISTS traffic_sources (
    video_id        TEXT NOT NULL REFERENCES videos(video_id),
    metric_date     DATE NOT NULL,
    source_type     TEXT NOT NULL,                         -- e.g. SHORTS, YT_SEARCH, SUGGESTED_VIDEO, NO_LINK_OTHER
    views           BIGINT DEFAULT 0,
    estimated_minutes BIGINT DEFAULT 0,
    PRIMARY KEY (video_id, metric_date, source_type)
);

-- =====================================================================
-- runs — one row per orchestrator daily run (mirrors state/runs/<date>.json).
-- The accountability/audit trail: what the brain decided and did each day.
-- =====================================================================
CREATE TABLE IF NOT EXISTS runs (
    run_date            DATE PRIMARY KEY,
    generated_at        TIMESTAMPTZ NOT NULL,
    orchestrator_phase  INTEGER NOT NULL,
    mode                TEXT NOT NULL,                     -- dry-run | run-safe | execute
    publish_enabled     BOOLEAN NOT NULL,
    registry_version    TEXT,
    planned             INTEGER DEFAULT 0,
    ran                 INTEGER DEFAULT 0,
    blocked             INTEGER DEFAULT 0,
    skipped             INTEGER DEFAULT 0,
    failed              INTEGER DEFAULT 0,
    record              JSONB                              -- full run-record for forensic detail
);

-- =====================================================================
-- recommendations — strategy outputs + prediction-accuracy scoring (agent accountability).
-- Each day the strategy skill predicts; later we join actuals to score how good the brain is.
-- =====================================================================
CREATE TABLE IF NOT EXISTS recommendations (
    rec_id          BIGSERIAL PRIMARY KEY,
    rec_date        DATE NOT NULL,
    video_id        TEXT REFERENCES videos(video_id),      -- filled once the recommended video is published
    lane            TEXT,
    archetype       TEXT,
    topic           TEXT,
    hook            TEXT,
    rationale       TEXT,                                  -- WHY (evidence-tagged) — the owner's interaction model
    evidence        TEXT,                                  -- the data/source the recommendation rests on
    predicted_metric TEXT,                                 -- what we predicted (e.g. avg_view_pct)
    predicted_value NUMERIC(12,3),
    actual_value    NUMERIC(12,3),                         -- backfilled from metrics_daily
    accuracy_pct    NUMERIC(6,2),                          -- |predicted-actual| scored -> brain accountability
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_rec_date ON recommendations (rec_date DESC);

-- =====================================================================
-- publish_ledger — the durable publish wall (mirrors safeguards.py state/post-ledger.json).
-- Idempotency + rate-cap state, promoted to SQL for the cloud publisher (Phase 3).
-- =====================================================================
CREATE TABLE IF NOT EXISTS publish_ledger (
    content_key     TEXT NOT NULL,                         -- sha256(video bytes + salt) — idempotency
    platform        TEXT NOT NULL,                         -- youtube | facebook | instagram
    live_url        TEXT,
    published_on    DATE NOT NULL,
    published_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    verified_live   BOOLEAN DEFAULT FALSE,                 -- HEAD 2xx/3xx confirmed (safeguards.verify_live)
    PRIMARY KEY (content_key, platform)
);
CREATE INDEX IF NOT EXISTS idx_ledger_day ON publish_ledger (published_on);

-- Convenience view: per-video latest snapshot joined to its identity (what the weekly report reads).
CREATE OR REPLACE VIEW v_video_latest AS
SELECT v.video_id, v.title, v.lane, v.archetype, v.content_type, v.duration_s, v.published_at,
       m.metric_date, m.views, m.engaged_views, m.avg_view_percentage,
       m.subscribers_gained, m.subscribers_lost, m.likes, m.comments, m.shares
FROM videos v
LEFT JOIN LATERAL (
    SELECT * FROM metrics_daily md
    WHERE md.video_id = v.video_id
    ORDER BY md.metric_date DESC
    LIMIT 1
) m ON TRUE;
