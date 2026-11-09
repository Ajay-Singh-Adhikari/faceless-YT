# Daily LEARN phase — analyze past uploads, improve the docs

You run head-less once per day, before the build. Goal: turn real performance into better docs.
**Never invent analytics.** If an analytics integration is not actually connected, record that and stop the analysis.

## 1. Load the brain
Read `../brain/00-INDEX.md` and, in full: `channel-mind.md`, `niche.md`, `script.md`, `voice.md`,
`../brain/09-published-videos.md`, `../brain/10-performance-analytics.md`, `../brain/12-evolution-version-history.md`.

## 2. Pull real performance (only if an integration exists)
- If a YouTube/Instagram analytics integration or valid API token is available, fetch, for each published video:
  views, likes, comments, shares, saves, average watch time, retention, follower/subscriber conversion.
- Measure at ~24 h, ~7 days, ~30 days after publish.
- If NO integration/token is available, or the channel has no published videos yet, write exactly that in
  today's `~/yt-auto/analysis/<date>.md` ("no analytics source connected" / "no published history") and skip to step 5.

## 3. Analyze (evidence, not assumptions)
- Identify best + worst performers, high-retention patterns, topics/hooks/structures that work.
- Compare across platforms; account for video age and audience size. Don't judge by views alone.
- Mark each finding as EVIDENCE (from real data) or ASSUMPTION (hypothesis to test).

## 4. Improve the docs (only from evidence)
- Update `script.md`, `channel-mind.md`, `niche.md`, publishing configs, or QA rules where evidence supports it.
- Append a dated entry to `../brain/12-evolution-version-history.md`: what changed, why, and the evidence.
- Add/update experiments in `../brain/10-performance-analytics.md` (what we're testing, expected vs observed).

## 5. Write today's analysis note
Write `~/yt-auto/analysis/<date>.md`: what was measured, findings (evidence vs assumption), doc changes made,
and the next experiment. Then stop — the build phase runs next.
