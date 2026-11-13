---
name: viral-forensics
description: Use when the user types /viral-forensics, pastes a viral video URL/ID from the niche, or asks to "reverse-engineer", "break down", or "why did this blow up" for a video — the addy_creates growth engine. Pulls the transcript + top comments, forensically breaks down WHY it worked (hook, pacing, retention, storytelling, monetization), extracts the repeatable viral DNA, applies it copy-safe to addy_creates, and updates the brain playbook (brain/15). Give it one or more YouTube links/IDs; with none, it finds the niche's top outliers first.
---

# Viral Forensics — reverse-engineer a viral video into a reusable growth playbook

One command that turns a viral video (or a few) from the addy_creates niche into **copy-safe, usable growth
guidance** — and writes it into the channel brain so daily generation gets smarter.

## Input
- One or more **YouTube URLs / IDs** to analyze (best).
- **None given?** First run the `yt-viral` skill to find the niche's top outliers (ranked by multiple over each
  channel's own median), then analyze the winner(s). Don't invent an analysis of a video you can't read.

## Steps
1. **Pull the evidence (per video).** Open `youtube.com/watch?v=<id>` in the in-app browser → expand the
   description → click **Show transcript** → extract the full transcript from the `transcript-segment-view-model`
   DOM nodes (shadow-DOM walk). Grab metadata (channel, subs, views, length) and the **top-voted comments** — the
   timestamps people quote in comments reveal exactly which moments landed (gold for the retention read).
2. **Forensic breakdown (per video):**
   - **Hook** — the first ~30s: what it is (thesis vs question), the promise it makes, why it earns the next click.
   - **Pacing & info density** — how it balances revelation, tension and payoff; beat cadence (new beat every N s).
   - **Retention mechanics** — open loops, pattern interrupts, stakes/absurdity escalation, re-hooks, callbacks.
   - **Storytelling** — POV/voice, archetypes, observational-truth→exaggeration, the emotional undertow.
   - **Monetization/engagement** — series/part-2 loop, CTA, comment-bait, integrated brand reads.
3. **Extract the SHARED viral DNA** across the videos — the repeatable laws (see brain/15's "10 laws").
4. **Apply to addy_creates** — map the DNA to the channel's lanes/pipeline (niche.md, viral-playbook.md); give
   concrete, **copy-safe** application (principles + ORIGINAL templates — never reuse/lightly-reword their lines);
   name the real blockers (narration voice, production ceiling) honestly.
5. **Update the brain** — write/append findings to `brain/15-viral-storytelling-playbook.md`; add/refresh the
   `brain/00-INDEX.md` row; save a memory; record which videos were analyzed so they aren't re-done.
6. **Output** — a tight executive breakdown in chat (scannable tables), full depth in brain/15.

## Rules
- **Honest.** No fabricated analysis of a video you couldn't read. If a transcript is missing, say so and stop.
- **Copy-safe.** Extract PRINCIPLES + ORIGINAL examples; never reproduce or reword their script/shots (also
  channel-mind: original writing only). At most one short quote (<15 words) per response, attributed.
- **Channel context.** Tie every recommendation to addy_creates' Hinglish lanes and the data-ranked
  `pipeline/viral-playbook.md`; respect the honest-title + family-safe rules.

## Related
`brain/15-viral-storytelling-playbook.md` (the playbook this maintains) · `pipeline/viral-playbook.md`
(data-ranked lanes) · `brain/17-packaging-ctr.md` (titles/covers) · the `yt-viral` + `yt-retention` skills.
