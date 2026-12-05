# 19 — YouTube Algorithm Research + Experiment Engine (the growth brain)

**Researched 2026-12-05.** Goal this doc serves: stop growing *volume* and start growing *views / subscribers / retention / revenue* with **low quantity, high quality, ≥1 interesting long-form/day**.

> Confidence labels below are deliberate. YouTube publishes very little hard detail, so most of the internet is creator-blog folklore. I mark each claim:
> **[YT]** = YouTube's own stated position (Help pages / YouTube staff like Todd Beaupré, senior director of growth & discovery). **[Consensus]** = agreed across many independent analysts. **[Weak]** = single/unverified blog — do NOT build hard rules on these.

---

## Part A — What the research actually says

### A1. Reach is **per-video**, not a channel "daily quota"
- **[YT]** Upload *frequency* is **not** a factor the recommendation system optimizes. YouTube staff (Beaupré) have said it isn't something the algorithm focuses on, and YouTube's own analyses found **no link between the gap between uploads and view growth**.
- **[YT]** Each video is evaluated on **its own performance with the viewers it's shown to** — not on how many other videos you posted that day.
- **[Consensus]** Implication: posting 7 videos in a day does **not** hand the *channel* 7× reach. Each of those 7 sinks or swims on its own CTR + retention. Flooding mostly dilutes quality and splits your own attention.
- **[Weak→mixed]** A vidIQ study of ~10.2M channels found higher median growth at higher upload tiers — but the authors themselves say it does **not prove** uploading more *causes* growth (bigger/healthier channels simply post more).

### A2. What the algorithm optimizes (long-form)
- **[Consensus]** Core signals: **average view duration / audience retention**, **CTR** (impressions → clicks), **engagement** (likes, comments, shares, playlist adds), **session contribution** (does your video keep people on YouTube), and **satisfaction** (surveys, returning viewers, "not interested").
- **[Consensus]** CTR and retention are a **pair** — high CTR + low retention (clickbait) gets suppressed; the title/thumbnail promise must match the payoff.
- **[Weak]** Specific cutoffs floating around ("retention <40% = deprioritized", "only 4–5 star survey = valued watchtime") are **single-blog, unverified**. Don't hard-code them.

### A3. What the algorithm optimizes (Shorts) — **different system**
- **[Consensus]** Shorts run on a **seed-and-expand** loop: show to a small predicted-interested group → measure → expand stage by stage if they respond.
- **[Consensus]** The primary metric is **viewed vs swiped-away** (YouTube Studio literally reports "how many chose to view"), plus **how long they stay** and **% finished** — **CTR does not drive Shorts**.
- **[Consensus]** The **first ~3 seconds** gate distribution (swipe-away happens there).
- **[Weak]** "<30% swipe-away = 4× distribution", "70–90% viewed band from 3.3B Shorts" — directional at best, unverified.

### A4. Timing & the "boost window"
- **[YT]** **Publish time is "not known to impact a video's long-term performance."** So "best hour/day to post" has **limited long-term algorithmic effect**. Its real value is the **initial burst** (notifying subscribers when they're online).
- **[Consensus]** First **24–48h** is a *testing window*; impressions appear within a few hours. **No hard shelf-life** — videos can re-surface later via search / re-test. Don't judge CTR in the first hours.

### A5. Shorts vs long-form for the money goal
- **[Consensus]** **Long-form is the revenue + watch-hours engine.** Shorts earn roughly **3–14% per view** of long-form RPM. Long-form builds watch hours and converts subscribers at a higher rate; Shorts win **discovery/reach** and raw sub counts but low $.
- **[Consensus]** Healthy mix for most niches ≈ **25–40% Shorts by count** (a few Shorts/week around 3–5 long-form/week). Weak Shorts no longer drag the main channel down, so Shorts are safe to use as **topic probes**.
- **→ This validates the owner's instinct:** 1 strong **long-form/day** as the backbone + Shorts as feeders is the monetization-correct shape.

---

## Part B — Honest verdict on the two specific ideas

### B1. "Randomly post 1–10 videos/day and measure which number is best" — **flawed as stated; keep the spirit, fix the method**
Why the literal version won't work:
1. **Wrong lever.** Per A1, the algorithm doesn't reward a daily count; reach is per-video. "Best number/day" isn't a thing the algorithm pays out on — it's a production + audience-appetite question, and it's **confounded** by the fact that the videos themselves differ wildly in quality.
2. **No statistical power.** This channel is ~19–28 subs / ~270 avg views. To tell "3/day Tuesday" from "5/day Thursday" apart from pure noise, you'd need **many weeks–months of samples per combination** — and there are dozens of (count × day × time) combinations. The experiment would end inconclusive while burning the channel on volume — the exact Nov-17 failure.
3. **Signal hierarchy.** Topic, hook, packaging and retention swamp cadence by an order of magnitude. Randomizing *count* mostly injects noise that hides the variables that actually matter.

**Keep the spirit** (discover by measuring, don't guess) — but experiment on the **high-leverage** variables, one at a time, with a steady cadence. See Part C.

### B2. "Train a model to predict / crack the algorithm" — **No, not a supervised ML model. Here's the truth.**
- **[YT patent]** Google's own patent states a model "may not accurately recommend… until **sufficient training data is collected**," and that "**weeks, months**" may pass for a *single* new item. Public attempts scale to **~1,000,000 thumbnails** to train view-count predictors.
- **You have ~70 videos.** That is **orders of magnitude too little** to train a trustworthy predictive model on your own history — it would overfit noise and lie to you confidently.
- **What actually works at your scale:**
  1. **Follow the proven levers** (retention + packaging + hook) — the research above.
  2. **Sequential single-variable experiments** with simple statistics (see C) — not a neural net.
  3. **A multi-armed bandit for *packaging*** (title/thumbnail variants) **later**, once per-video impressions are high enough to separate arms — until then a bandit also lacks the samples.
  4. **Borrow priors from outside data** — competitor/niche winners (the repo already has `viral-forensics` + `brain/15,16`). That's how you "crack the pattern" without your own big dataset: mine channels that already won in your lane and copy the *structure* (hook, pacing, packaging), then confirm on your own channel.
- **Bottom line:** we don't train a model — we run a disciplined **measure → learn → adjust** loop and stand on established best practice + competitor evidence. That's the honest, deterministic path.

---

## Part C — The redesigned Experiment Engine

**Principle:** steady cadence, change **one high-leverage variable at a time**, measure each video against the channel's **own rolling baseline**, accumulate enough samples before concluding, write every conclusion into `brain/`.

### C1. Fixed baseline (not experimented — the stable backbone)
- **1 long-form/day**, interesting, monetization-grade (strong hook + retention + packaging).
- **Shorts as feeders**, ~2–4/week, each probing a topic for the long-form lane.
- A **hard safety ceiling** (even during experiments): **max 3 posts/day total** (so no experiment can ever repeat the Nov-17 flood). This is a guardrail, not a cap the optimizer tunes.

### C2. Experiment backlog — ranked by leverage (highest first)
| Priority | Variable | How we test | Primary metric |
|---|---|---|---|
| 1 | **Hook (first 3–10s)** | A/B hook styles on alternating long-form | Retention @30s, avg view duration |
| 2 | **Packaging (title + thumbnail)** | variants per video; later a bandit | CTR (long), viewed-% (Shorts) |
| 3 | **Topic / lane** | rotate lanes, tag each video | views ÷ channel baseline (the "multiplier") |
| 4 | **Format** (long vs Short for a topic) | post the same topic both ways | subs gained, watch-hours, $ |
| 5 | **Length / pacing** | vary long-form length bands | avg view duration, % viewed |
| 6 (low) | **Day-of-week / time** | rotate publish slots | first-24h views, sub burst — *with the [YT] caveat that long-term impact is limited* |

Cadence/count sits at the **bottom**, not the top, and only within the ≤3/day ceiling.

### C3. Measurement method
- Pull per-video metrics from the **YouTube Analytics API** (needs the `yt-analytics.readonly` scope — see `brain/18` §7).
- Score each video as a **multiplier vs the channel's trailing-median** for its format (e.g. "2.3× baseline") — this normalizes away channel size so small numbers still teach us something.
- Track the **time-to-traction** curve (first 48h, day 7, day 30) so we learn *after how long* each format tends to move — this directly answers the owner's "after how much time they boost."
- Only call a variable "learned" after a **pre-set minimum sample count** per arm; otherwise mark it "still gathering."

### C4. The loop (per the orchestrator in `brain/18`)
1. **Plan:** pick the active experiment + the day's long-form (+ any feeder Short), within the ≤3/day ceiling.
2. **Produce/publish:** build local, publish autonomously (rate-capped, QA-gated).
3. **Measure:** Analytics API → per-video multiplier + traction curve → `state/metrics/`.
4. **Learn (weekly):** did the active variable beat baseline with enough samples? Write the verdict + new default into `brain/` (so every future video inherits it).
5. **Adjust:** promote the winning variant to the baseline; start the next experiment.

### C5. What this delivers that the owner asked for
- "How many long/day, how they perform, after how much time they boost" → the **traction curve + multiplier** answer this directly, per format.
- "Which day/time suits us" → tested, but honestly flagged as a **low-leverage** variable ([YT]).
- "Crack the algorithm" → not via a trained model, but via **best-practice + competitor evidence + disciplined single-variable experiments** — the only method with real statistical footing at this channel size.
- "Earn from the channel" → the backbone is monetization-correct: **daily interesting long-form** (watch hours + RPM) with Shorts as discovery.

---

## Sources (quality varies — see confidence labels; strongest claims trace to YouTube staff/Help)
- YouTube algorithm overview (creator guides): solveigmm, dataslayer, creatorsignal, scriptstorm
- Upload frequency is not an algo factor (quotes Todd Beaupré / YouTube analyses): thumbnailcreator, overseeros, gleam.fit; counter-data: vlix (vidIQ 10.2M), glockmedia
- Shorts distribution (seed-and-expand, viewed-vs-swiped): revid.ai, outlierkit, blckalpaca, frameos.studio
- Shorts vs long-form revenue/subs/watch-hours: air.io (×2), youtop.ai, goodsponsor, reachism
- Boost window / first 24–48h: socialmediaexaminer, uppbeat, searchenginejournal, support.google.com/youtube/answer/9314486
- Model-training feasibility: Google Patent US11907817B2, arxiv 2211.11528, towardsdatascience thumbnail study, overseeros views-predictor
