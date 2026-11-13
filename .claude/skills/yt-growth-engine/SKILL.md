---
name: yt-growth-engine
description: Use when the user types /yt-growth-engine — run the addy_creates idea-scoring growth engine end to end in one command. Scrapes competitor Shorts, ranks them by multiple-over-own-median to find what's actually winning, folds the winners into fresh ranked+scored video ideas, refreshes the strategy playbook + dashboard, then commits and pushes the changes to a feature branch and opens a PR for the user to merge manually. Analyze-plan-and-push only — it NEVER posts to live accounts and never builds a video (use /post or /long-post for that).
---

# /yt-growth-engine

One command: **research what's winning → re-rank ideas → refresh the brain → push for review.**
Lives in `pipeline/growth-engine/`. Analyze + plan + push ONLY. Never posts; never builds a video.
Honest-title + family-safe rules (`pipeline/channel-mind.md` §1) govern every idea it proposes.

## Steps

1. **Run the deterministic half.**
   `bash pipeline/growth-engine/run.sh` (optionally `--min 2.0`).
   This scrapes the channels in `channels.json` (public listings, no login), ranks every Short by
   its multiple over its OWN channel median (`ranked.json`), and scores the current idea bank
   (`ranked-ideas.json`). Read the printed per-lane winners and the top outliers.

2. **Fold the winners into the idea bank.** From the winners, keep the archetypes that overperform
   and write fresh, **non-duplicate** candidate ideas (check `pipeline/used-topics.log`). Edit
   `pipeline/growth-engine/ideas.json` — each idea gets 1-10 scores on search / velocity /
   opportunity (= 10 − saturation) / feasibility (our 4K 3D + cloned-voice pipeline) / monet. Then
   re-run `python3 pipeline/growth-engine/score.py` and keep the ranked result.

3. **Refresh the brain.** Update `pipeline/viral-playbook.md` (archetypes, hook templates, the
   ranked bank, the honest verdict) and `pipeline/5-day-calendar.md` if a sprint is active. Keep
   `pipeline/niche.md`'s lane priority pointing at the playbook so the daily build follows it.
   Regenerate `pipeline/growth-engine/board.html` (the scored-idea dashboard) with the new data; if
   the user wants it visual, also publish/update it as an artifact.

4. **Commit + push for review (never to live posting).**
   - `git checkout -b feat/growth-YYYY-MM-DD` (don't commit growth work straight to main — the
     posting automation pushes to main constantly; isolate to avoid races).
   - `git add` ONLY the growth-engine + strategy files you changed (growth-engine/, viral-playbook.md,
     5-day-calendar.md, niche.md, ideas/board). Never `git add -A` — the tree holds the automation's
     in-flight files.
   - Commit authored as the user, **no AI / Claude / Anthropic mention anywhere** (per the global
     rules): `git commit --author="Ajay Singh Adhikari <ajaysinghadhikari697@gmail.com>" -m "..."`.
   - `git push -u origin feat/growth-YYYY-MM-DD`.
   - Open a PR with `gh pr create` (the user merges manually). PR title/body: plain, no AI mention.
   - Report the branch + PR link. Do NOT merge, and do NOT push to main.

## Hard rules
- Research is read-only (public listings; no credentials).
- NEVER post to YouTube/Instagram/Facebook and NEVER build/render a video here.
- No "AI"/"faceless" wording in any idea, title, commit, branch, or PR text.
- Branch names use standard prefixes (feat/) and never contain "claude" or "ruflo".
