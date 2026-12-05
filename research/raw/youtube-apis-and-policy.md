# YouTube Platform API + Policy Research Report
*For an autonomous faceless Hinglish Shorts/long-form channel. Compiled 2026-12-05 from official Google developer docs + YouTube Help. Every major fact carries a source URL and a VERIFIED / UNVERIFIED / NOT FOUND label. Captured raw from research stream 2 of 5.*

---

## 0. The single most important finding for your system

**Impressions and impressions click-through rate (CTR) are NOT available from ANY YouTube API — not Data API, not Analytics API, not Reporting API. They exist ONLY inside YouTube Studio.** If your autonomous system needs impressions/CTR, it must either scrape Studio (against ToS, fragile) or you accept that packaging performance (CTR) cannot be pulled programmatically. Everything else you asked for (retention, watch time, traffic sources, demographics, Shorts-vs-long split) IS available via the Analytics/Reporting APIs. [VERIFIED]
Source: https://developers.google.com/youtube/analytics/metrics

---

## 1. Metrics access matrix

Legend: **Analytics API** = `reports.query` on-demand; **Reporting API** = bulk pre-generated CSV; **Data API** = `videos.list` lifetime statistics only; **Studio only** = no API.

| Metric | Analytics API | Reporting API | Data API | Studio only | Notes |
|---|---|---|---|---|---|
| Views | ✅ `views` | ✅ | ✅ `statistics.viewCount` (lifetime total) | — | Data API = one cumulative number combining Shorts+long-form |
| Watch time | ✅ `estimatedMinutesWatched` | ✅ | ❌ | — | minutes, not hours |
| Average view duration | ✅ `averageViewDuration` | ✅ | ❌ | — | Also `averageViewPercentage` |
| Impressions | ❌ | ❌ | ❌ | ✅ | **No general impressions metric anywhere in API** |
| Impressions CTR | ❌ | ❌ | ❌ | ✅ | **No CTR metric anywhere in API** |
| Audience retention — absolute curve | ✅ `audienceWatchRatio` + dim `elapsedVideoTimeRatio` | ✅ | ❌ | — | Requires `video==ID`; one video per call |
| Audience retention — relative | ✅ `relativeRetentionPerformance` | ✅ | ❌ | — | vs similar YouTube videos |
| Likes/dislikes/comments/shares | ✅ | ✅ | Partial (`likeCount`,`commentCount`) | — | dislikes removed; no shares in Data API |
| Subscribers gained/lost | ✅ `subscribersGained`,`subscribersLost` | ✅ | ❌ (only total) | — | |
| Traffic sources | ✅ `insightTrafficSourceType` | ✅ | ❌ | — | |
| Audience demographics | ✅ `ageGroup`,`gender`→`viewerPercentage` | ✅ | ❌ | — | |
| Geography | ✅ `country`/`province`/`city`/`dma` | ✅ | ❌ | — | |
| Playback location/device/OS | ✅ | ✅ | ❌ | — | |
| Shorts "viewed vs swiped away" % | ❌ | ❌ | ❌ | ✅ | **Studio only** |
| Shorts vs long-form split | ✅ dim `creatorContentType` | ✅ | ❌ | — | values SHORTS/VIDEO_ON_DEMAND/LIVE_STREAM/STORY (from 2019-01-01) |
| `engagedViews` (Shorts "real" views) | ✅ `engagedViews` | ✅ | ❌ | — | `views` now counts every start+replay; `engagedViews` keeps old method (def. updated 2026-06-25) |
| Revenue/RPM/CPM | ✅ `estimatedRevenue`,`cpm`,`playbackBasedCpm`,`monetizedPlaybacks` | ✅ | ❌ | — | needs monetary scope |

**Shorts vs long-form:** no separate endpoint — split via `creatorContentType` dimension. Studio's "viewed vs swiped away" has **no API equivalent**.
Sources: https://developers.google.com/youtube/analytics/metrics · https://developers.google.com/youtube/analytics/dimensions · https://support.google.com/youtube/answer/12220281

---

## 2. OAuth scopes (exact strings) [VERIFIED]

| Capability | Exact scope string |
|---|---|
| Upload video | `https://www.googleapis.com/auth/youtube.upload` |
| Manage (publishAt, thumbnails, playlists, metadata) | `https://www.googleapis.com/auth/youtube` |
| Full manage (broad) | `https://www.googleapis.com/auth/youtube.force-ssl` |
| Partner/content-owner | `https://www.googleapis.com/auth/youtubepartner` |
| Read non-monetary analytics | `https://www.googleapis.com/auth/yt-analytics.readonly` |
| Read monetary analytics (revenue, CPM) | `https://www.googleapis.com/auth/yt-analytics-monetary.readonly` |
| Read-only channel data (Data API) | `https://www.googleapis.com/auth/youtube.readonly` |

Reporting API uses the same two analytics scopes.
Sources: https://developers.google.com/youtube/analytics/reference · https://developers.google.com/youtube/reporting/v1/reports

---

## 3. Quotas [VERIFIED — Data API]

- **Default Data API v3 quota: 10,000 units/day.** Every request ≥1 unit. Extension via quota form.
- **Separate buckets:** `search.list` and `videos.insert` each **100 calls/day** (uploads also 100/min/project).

| Operation | Units |
|---|---|
| `videos.insert` (upload) | 1 (own 100/day bucket) |
| `search.list` | 1 (own 100/day bucket) |
| `videos.list`/`channels.list`/`playlistItems.list`/`comments.list` | 1 each |
| `videos.update` / `thumbnails.set` / `playlists.insert` / `comments.insert` / `videos.rate` / `videos.delete` / `channels.update` | 50 |
| `captions.insert` / `captions.update` / `captions.download` | 400 / 450 / 200 |

**Implication:** 1 upload/day is trivial. Scarce resource = **100 uploads/day + 100 search.list/day**, not the 10k units. Heavy topic-discovery via `search.list` hits a wall first.

- Analytics API: Cloud-console rate limits, **no unit-cost table** (NOT FOUND).
- Reporting API quota: NOT FOUND. Report retention: standard 60 days / historical 30 days.
Sources: https://developers.google.com/youtube/v3/determine_quota_cost · https://developers.google.com/youtube/v3/getting-started

---

## 4. Upload + scheduling via API [VERIFIED]

- `POST .../upload/youtube/v3/videos`, `part=snippet,status`. **Media file required** (metadata-only → 400). Max **256 GiB**. `notifySubscribers` defaults true.
- **`status.publishAt`** (ISO 8601): settable **only if privacy is `private` and never published**. On `videos.update` must also set `privacyStatus=private`. **Past time → publishes immediately.** `privacyStatus`: public/unlisted/private (insert default public). **Scheduling horizon: NOT FOUND.**
- **thumbnails.set**: 50 units. Custom thumbnail requires account verification/advanced features [account rule, confirm at answer/72431].
Sources: https://developers.google.com/youtube/v3/docs/videos/insert · https://developers.google.com/youtube/v3/docs/videos

---

## 5. Policy / compliance risk — AI-assisted faceless content [VERIFIED] ⚠️ CRITICAL

Two policies, both can demonetize the **WHOLE channel**:

**A. Reused Content** — reposting others' content without meaningful original contribution. Must show "meaningful difference." If a reviewer can't tell the content is yours, monetization removed channel-wide.

**B. Inauthentic Content** (renamed from "Repetitious Content" **2025-07-15**) — ineligible: content **interchangeable across videos, template-following, mass-produced**, same storyline/outcome repeated, slideshows/scrolling text with little narrative. **YouTube's own cited example = channels uploading nearly identical narrated stories or slideshows.** Eligible: consistent intros/outros OK **if main content varies**; each video a distinct focus/storyline.

**C. AI content** — generative AI does NOT by itself demonetize. Ineligible: "generic/unoriginal templates" implying mass production. Eligible: AI reflecting your creative vision. AI personas presenting as human experts on YMYL (health/legal/finance/political) = ineligible.

**Risk for us: moderate-to-high by default, controllable.** Our lanes (mythology narrated stories, desi comedy, science explainers) are exactly the "narrated story/slideshow" format YouTube named. A templated pipeline producing low-variation episodes is the highest-probability path to channel-wide demonetization.

**Compliance practices to enforce in the engine:**
1. Vary the core per video (storyline/outcome/structure), not just the topic.
2. Add genuine human/creative layer (original voice + script insight).
3. Make transformation visible in metadata.
4. Avoid pure slideshow/scrolling-text; lean into real motion + narrative.
5. Consistent intros/outros OK, content distinct.
6. No AI narrator as human expert on YMYL.
7. No artificial inflation of views/subs.
8. Reviewers judge the whole channel → curate, don't mass-post.
Sources: https://support.google.com/youtube/answer/1311392 · https://support.google.com/youtube/answer/72851

---

## 6. YPP monetization thresholds (current) [VERIFIED 2026-12-05]

**Full ad-revenue tier:** 1,000 subscribers AND (4,000 valid public watch hours in 12 months [long-form; Shorts-feed hours don't count] OR 10,000,000 qualified Shorts views in 90 days).

**Entry/fan-funding tier (no ad-share yet):** 500 subs, 3 public uploads in 90 days, AND (3,000 watch hours OR 3,000,000 Shorts views).

**All tiers:** YPP-available region, no active CG strikes, 2-Step Verification, advanced features, linked AdSense. Manual review ~1 month.

**Change:** YPP terms update effective **2027-02-01**; accept updated terms in Studio by **2027-01-31**.
Source: https://support.google.com/youtube/answer/72851 · https://support.google.com/youtube/answer/13429240

---

## 7. NOT FOUND (not guessed)
- Data API scheduling horizon (max days ahead).
- Reporting API quota numbers (only retention: 60/30 days).
- Per-request unit cost table for Analytics API (uses Cloud rate limits).
- API "swiped away"/Shorts-swipe metric (Studio only).
- Custom-thumbnail verified-channel requirement in the videos API ref (it's an account rule).
