---
name: yt-growth-engine
description: Use when the user types /yt-growth-engine — run the addy_creates growth engine end to end in ONE command AND push the result. Scrapes competitor Shorts, ranks them by multiple-over-own-median to find what's actually winning, folds the winners into fresh ranked+scored video ideas, refreshes the strategy playbook + dashboard + competitive-intel brain, then commits and pushes to a feature branch and opens a PR for the user to merge manually. Analyze-plan-and-push only — it NEVER posts to live accounts and never builds a video (use /post or /long-post for that).
---

# /yt-growth-engine — growth loop + auto-PR, one command

Runs the whole "what's winning → fold in → fresh ranked ideas → refresh the brain → open a PR" loop for
**addy_creates**, autonomously, end to end. **It plans and opens a PR; it NEVER publishes to YouTube/IG/FB and
never builds a video.** $0. Do not ask the user to confirm — make sensible calls and proceed.

## 1. Run the deterministic half
```bash
bash pipeline/growth-engine/run.sh            # add --min 2.0 for a stricter outlier threshold
```
This runs `collect.py` (scrape competitor Shorts listed in `channels.json`) → `rank.py` (rank by
**multiple-over-own-median**, writes `ranked.json`) → `score.py` (score the idea bank, writes `ranked-ideas.json`).
If `collect.py` can't fetch (no network / `yt-dlp` missing), say so and continue from the existing `ranked.json` /
`ideas.json` — **never invent numbers.**

## 2. The creative half — read the winners, fold them in
- Read `pipeline/growth-engine/ranked.json`: the true outliers are the highest **multiple over each channel's own
  median** (real signal, not raw view count).
- For each strong outlier, name the repeatable pattern (hook, angle, length, title shape). Add 3–8 **fresh** candidate
  ideas to `pipeline/growth-engine/ideas.json` — each honest, one lane (A science "kya hota hai" · B mythology/story),
  NOT already in `pipeline/used-topics.log`, scored on search/velocity/opportunity/feasibility/monet. Re-run
  `python3 pipeline/growth-engine/score.py` so `ranked-ideas.json` reflects them.
- Append a **dated** findings block to `brain/16-competitive-intel.md` (who's winning now + the pattern + the numbers,
  with the source), and refresh `pipeline/viral-playbook.md` if the lane call changed. Regenerate the dashboard
  `pipeline/growth-engine/board.html`.
- Keep targets honest (baseline ~19 subs / ~270 avg views → an EOD view target is low hundreds, not thousands).

## 3. Push + open a PR (the "pushing changes" half)
Branch, commit and PR. **Never commit to `main`; never post to any platform.**
```bash
cd /Users/ajay/Downloads/YT
BR="chore/growth-engine-$(date +%Y%m%d-%H%M)"
git checkout -b "$BR"
git add pipeline/growth-engine brain/16-competitive-intel.md pipeline/viral-playbook.md
git -c user.name="Ajay Singh Adhikari" -c user.email="ajaysinghadhikari697@gmail.com" \
    commit -m "Growth engine: refresh winners, ranked ideas and playbook ($(date +%Y-%m-%d))"
git push -u origin "$BR"
gh pr create --base main --head "$BR" \
  --title "Growth engine refresh ($(date +%Y-%m-%d))" \
  --body "Automated growth-engine run: fresh competitor outliers, re-scored idea bank, refreshed playbook + competitive intel. Review and merge."
```
- **Authorship (project hard rule):** every commit is authored as **Ajay Singh Adhikari
  `<ajaysinghadhikari697@gmail.com>`**. **Never** credit or name any tool or assistant used to make the change — not in
  the commit message, PR title/body, branch name, or code comment. No "Generated with …" footer. Branch prefix `chore/` or `feat/` only.
- Report the PR URL. **The user merges manually.**

## Rules (permanent — see `pipeline/channel-mind.md`)
- **Autonomous** (§5): no confirmations.
- **$0**: local scrape + ranking only; no paid API.
- **Never posts, schedules, or uploads** to any live account; never builds a video (that's `/post` · `/long-post`).
- **Never invent analytics** (`brain/10`): real scraped numbers only, dated, with the source named.
- Honest, family-safe; never "AI"/"faceless" in anything a viewer sees.
