🚨 URGENT PRIORITY: Build a Fully Autonomous YouTube Growth Engine — 100K Views Target

Priority: CRITICAL / IMMEDIATE ACTION REQUIRED

This is now the highest-priority objective of this project. Please save this entire prompt EXACTLY as provided in the project's permanent documentation (for example, `PROJECT_MISSION.md` or an equivalent root-level document). Do not shorten, summarize, or silently modify the requirements. This document must become the central source of truth for all future development decisions.

I want you to treat this as an urgent business objective, not another experimental automation project.

We have already lost almost two months, and during that time, the channel became inactive because I stopped monitoring it. Videos stopped being uploaded consistently, and the entire process became silent.

I do not want this to happen again.

Your ONE primary responsibility is to build and operate a system whose sole objective is to grow our YouTube channel, achieve consistent views, increase subscribers, and ultimately generate revenue.

I don't want another system that simply executes a few scheduled scripts and produces reports. I want an intelligent, continuously operating, self-improving YouTube growth engine that takes responsibility for the entire content lifecycle.

I am willing to give the system access to the required accounts, APIs, credentials, and paid cloud services. I do not want our growth to depend on my local PC being switched on, my manually triggering agents, or my continuously supplying ideas.

I want the system to take initiative.

PHASE 1: DEEP RESEARCH BEFORE IMPLEMENTATION — NON-NEGOTIABLE

Before writing code, designing agents, selecting tools, or making architectural decisions, conduct comprehensive research.

Do not spend two minutes searching the internet and return with a superficial architecture. I expect serious, evidence-backed research. Allocate approximately 1–2 hours to this research phase if the available execution environment permits it.

I specifically want you to study the following:

1. Official Anthropic documentation and agent research

Start with:
https://www.anthropic.com/research/building-effective-agents
Read the entire article carefully.

Also research relevant official documentation covering:

* Building effective agents and multi-agent systems.
* Agent orchestration and task delegation.
* Skills architecture and reusable skills.
* Claude Code skills and subagents.
* Scheduled and background execution.
* Agent memory and persistent context.
* Tool integrations and MCP.
* Long-running autonomous workflows.
* Error handling, retries, checkpoints, and recovery.
* Context management and token optimization.
* Agent evaluation and performance measurement.

Do not rely exclusively on blog posts or third-party summaries. Read the actual official documentation and understand the capabilities and limitations.

2. YouTube official documentation

Read the relevant official documentation for:

* YouTube Data API v3.
* YouTube Analytics API.
* YouTube Reporting API.
* Video uploads and scheduling.
* Channel and video statistics.
* Audience retention and engagement metrics.
* Traffic sources.
* Audience demographics and viewing behaviour.
* Quotas and API limitations.
* OAuth authentication and account permissions.
* YouTube monetization policies.
* YouTube Community Guidelines.
* YouTube spam, repetitive content, and reused content policies.

Official starting points:

* https://developers.google.com/youtube/v3
* https://developers.google.com/youtube/analytics
* https://developers.google.com/youtube/reporting
* https://support.google.com/youtube/

Understand what data we can actually access through APIs versus what requires YouTube Studio or another supported integration.

3. Research cloud-based AI video and audio generation

This is a particularly important research area.

I do not want our content generation capabilities to depend on:

* My local GPU.
* My local PC.
* My Claude/Anthropic token consumption.
* A locally running browser.
* Manual editing.

Find the best cloud-based services capable of generating high-quality videos and audio.

Investigate:

Video generation

* Text-to-video.
* Image-to-video.
* AI-assisted video editing.
* Long-form video production.
* Short-form video production.
* Automated captions and subtitles.
* B-roll generation.
* Video composition and rendering.
* Programmatic video generation through APIs.

Audio generation

* High-quality AI voiceovers.
* Natural-sounding narration.
* Multiple voice styles.
* Background music.
* Sound effects.
* Audio enhancement.
* Automated synchronization between audio and video.

Research actual providers, their official API documentation, pricing, quality, limitations, generation speed, commercial-use rights, and automation capabilities.

Look beyond the obvious tools. Find services that can independently generate production-ready content in the cloud.

Evaluate providers such as:

* Runway.
* Google Veo.
* Kling AI.
* Luma.
* Pika.
* ElevenLabs.
* OpenAI audio/video capabilities.
* Cloud rendering platforms.
* Other emerging API-first video and audio providers.

These are starting points, not a mandatory shortlist. Find better alternatives if they exist.

I want a comparison based on actual capabilities, not marketing claims.

4. Research autonomous infrastructure

Find the most reliable infrastructure for running this system 24/7.

Investigate:

* Cloud-hosted agents.
* Cron-based scheduling.
* Event-driven workflows.
* Long-running workers.
* Workflow orchestration.
* Queue systems.
* Persistent databases.
* Object storage.
* Cloud-based media rendering.
* Monitoring and alerting.
* Automatic recovery.
* Secrets management.
* Cost optimization.

Compare suitable platforms such as AWS, Google Cloud, Azure, Cloud Run, serverless platforms, and dedicated workflow orchestrators.

Determine which architecture provides the best balance of reliability, scalability, cost, and autonomy.

Research deliverables

Before implementation, produce:

1. A comprehensive research document.
2. A comparison of the best available tools and services.
3. Official documentation references and links.
4. Recommended architecture.
5. Estimated monthly operating costs.
6. API and integration requirements.
7. Cloud versus local execution analysis.
8. Technical limitations and risks.
9. An implementation roadmap with priorities.

Important: Do not invent capabilities, metrics, prices, or claims. Clearly distinguish verified facts, assumptions, estimates, and recommendations.

PHASE 2: THE CENTRAL AGENT — YOUTUBE GROWTH ORCHESTRATOR

Build one central agent responsible for coordinating every specialized skill.

This agent should be the brain of the entire platform.

It must:

* Discover all available skills.
* Understand the responsibility of each skill.
* Maintain the execution sequence.
* Pass outputs between skills.
* Monitor task completion.
* Detect failures.
* Retry recoverable failures.
* Maintain persistent memory and historical records.
* Make decisions using actual channel data.
* Schedule future actions.
* Continuously evaluate whether the system is achieving its objective.

It should not depend on me to tell it what to do every morning.

The central agent must operate on a defined schedule and also react to important events throughout the day.

The entire platform must have a clear mission:

Grow the channel towards 100,000 views per video, for both Shorts and long-form videos, while building sustainable subscriber growth and monetization.

This is our initial target, not a guaranteed outcome.

PHASE 3: SPECIALIZED SKILLS — START WITH THESE TWO

The first two skills are mandatory and must be implemented before expanding into more complicated workflows.

SKILL 1: Daily Channel Intelligence & Research

Execution: Fully cloud-based. Daily scheduled execution.

This skill is responsible for understanding the current state of our YouTube channel.

Every day, it must:

1. Fetch the latest available channel information.
2. Analyse all accessible historical videos.
3. Identify our top-performing videos.
4. Identify underperforming videos.
5. Analyse Shorts and long-form content separately.
6. Study views, watch time, impressions, CTR, retention, engagement, subscribers gained, and other available metrics.
7. Identify trends in video performance.
8. Identify which topics, formats, titles, thumbnails, hooks, and durations perform well.
9. Analyse audience behaviour and traffic sources.
10. Identify opportunities that we are currently missing.
11. Compare current performance against previous days and weeks.
12. Identify whether our channel is growing, stagnating, or declining.

Persistent research and documentation

This skill must maintain and update a permanent knowledge base.

Suggested structure:

* `research/channel-overview.md`
* `research/historical-performance.md`
* `research/shorts-performance.md`
* `research/long-form-performance.md`
* `research/audience-insights.md`
* `research/content-opportunities.md`
* `research/daily-analysis/`

Do not overwrite historical analysis without preserving the previous findings.

Each daily run should add new findings and update the current understanding of the channel.

The output should be factual and backed by actual channel data.

The system should know our channel better than a human who checks YouTube Studio occasionally.

SKILL 2: Historical Performance Analysis & Growth Optimization

Execution: Fully cloud-based. Daily execution after Skill 1.

This is one of the most important skills in the entire system.

Its responsibility is not merely to describe what happened. Its responsibility is to determine what we should change to improve future performance.

It must study our historical videos and identify:

* Why certain videos performed well.
* Why certain videos failed.
* Which content formats deserve more investment.
* Which topics have growth potential.
* Which hooks generate stronger audience retention.
* Which video lengths perform better.
* Which publishing frequencies work.
* Which publishing times work.
* Which titles and thumbnails attract viewers.
* Which patterns are repeatable.
* Which previous recommendations did not work.

Evidence-backed optimization

Every proposed change must contain:

1. The existing approach.
2. The proposed change.
3. The historical evidence supporting it.
4. The expected outcome.
5. The metric that will measure success.
6. The confidence level of the prediction.
7. The experiment duration.
8. The actual result after implementation.

For example:

* Existing approach: Uploading one Short per day.
* Proposed experiment: Test two Shorts per day.
* Evidence: Historical performance and comparable publishing periods.
* Expected outcome: Increased qualified reach without reducing average performance.
* Evaluation: Views, retention, subscribers gained, and total channel watch time.

Do not make changes simply because they sound intelligent.

Critical requirement: Maintain a record of failed experiments

I want this system to learn from its mistakes.

Maintain an experiment history:

* What was changed?
* Why was it changed?
* What was expected?
* What actually happened?
* Did the change improve performance?
* What did we learn?
* Should the strategy be repeated, modified, or abandoned?

If an experiment fails, the agent must:

1. Record the failure.
2. Identify whether its hypothesis was incorrect or the experiment was inconclusive.
3. Analyse possible reasons.
4. Update its prediction methodology.
5. Avoid blindly repeating the same failed experiment.
6. Adjust its confidence in similar future recommendations.

Accountability and punishment mechanism

I want a strict accountability system for agents.

If an agent repeatedly makes poor recommendations, ignores historical evidence, or fails to execute its responsibilities, its performance score should decrease.

Introduce:

* Prediction accuracy scores.
* Experiment success rates.
* Execution reliability scores.
* Evidence quality scores.
* Repeated failure tracking.
* Strategy revision requirements.

A poorly performing agent should have its strategy reviewed, its evaluation criteria improved, and its responsibilities reassessed.

Do not implement meaningless punishment mechanisms that damage infrastructure or delete useful data. The objective is to make the system more intelligent and reliable, not to create artificial penalties.

The agent must be accountable for the quality of its decisions, not just the completion of its tasks.

PHASE 4: PUBLISHING FREQUENCY & OPTIMAL UPLOAD TIME EXPERIMENTS

I do not want us to permanently assume that one video per day is the correct strategy.

I want the system to discover the optimal publishing strategy through controlled experimentation.

It should experiment with:

* Number of Shorts per day.
* Number of long-form videos per week.
* Publishing times.
* Time gaps between uploads.
* Different content categories.
* Different video lengths.
* Different content formats.

Experimentation framework

The system should:

1. Establish a baseline using historical performance.
2. Define a hypothesis.
3. Change one or a limited number of variables at a time.
4. Publish according to the experimental schedule.
5. Collect performance data.
6. Compare results with the baseline.
7. Account for differences in topic, format, and audience.
8. Evaluate whether the improvement is statistically meaningful.
9. Update the recommended publishing strategy.

Do not conclude that a particular time is best simply because one video performed well at that time.

The system must have enough comparable observations before declaring a winner.

Final objective

I want the system to eventually report something like:

"Based on our historical performance and controlled experiments, this is the recommended publishing frequency and these are the strongest publishing windows for Shorts and long-form videos."

It should continuously revisit this conclusion as audience behaviour changes.

PHASE 5: 24/7 AUTONOMOUS CONTENT PRODUCTION & PUBLISHING

This is where I want the system to become genuinely autonomous.

The system must not sit idle after the midnight analysis.

It should operate throughout the day.

Its responsibilities include:

1. Discovering content opportunities.
2. Researching topics and trends.
3. Generating content ideas.
4. Evaluating whether an idea fits our channel.
5. Creating scripts.
6. Generating voiceovers.
7. Generating or sourcing visuals.
8. Creating videos.
9. Adding captions, music, and sound effects where appropriate.
10. Creating titles, descriptions, tags, and thumbnails.
11. Performing quality checks.
12. Publishing or scheduling videos.
13. Recording publishing details.
14. Monitoring post-publication performance.
15. Feeding the results back into the optimization system.

Short-form production skill

This skill should independently manage the entire Shorts lifecycle:

* Topic discovery.
* Trend research.
* Idea generation.
* Scriptwriting.
* Hook optimization.
* Voice generation.
* Video generation.
* Editing.
* Captions.
* Thumbnail or cover preparation where supported.
* Metadata generation.
* Publishing and scheduling.
* Performance monitoring.

Long-form production skill

This skill should independently manage:

* Topic research.
* Competitor and audience research.
* Detailed content planning.
* Scriptwriting.
* Storytelling.
* Voiceover generation.
* Visual generation.
* Video assembly.
* Editing.
* Audio quality.
* Thumbnail creation.
* Titles and descriptions.
* Publishing and scheduling.
* Performance analysis.

The two production skills should have independent strategies because Shorts and long-form videos have different audience behaviours, metrics, and distribution patterns.

PHASE 6: COMPLETE CLOUD-BASED VIDEO AND AUDIO GENERATION

I want to eliminate local hardware dependencies wherever technically possible.

Find the best services that can perform content production entirely through cloud APIs.

I am willing to pay for services if they provide meaningful quality and productivity improvements.

Do not assume Claude must generate every asset or perform every task.

Use the best available specialized services for each responsibility.

The system should be capable of using different providers depending on the task.

For example:

* One provider for script generation.
* Another for video generation.
* Another for voiceovers.
* Another for editing and rendering.
* Another for thumbnail generation.

Build a modular architecture so that we can replace providers without rewriting the entire platform.

Important: The system should not consume Anthropic tokens for work that can be performed more economically and reliably by another service.

Claude should primarily be used where its reasoning and agent capabilities provide real value.

PHASE 7: ZERO-APPROVAL AUTONOMY

This is a critical requirement.

I do not want the system to ask me for approval for routine tasks.

I am explicitly authorizing the system to independently:

* Research topics.
* Generate ideas.
* Select content.
* Write scripts.
* Generate videos.
* Generate audio.
* Create thumbnails.
* Decide publishing frequency.
* Decide publishing times.
* Publish videos.
* Schedule videos.
* Optimise metadata.
* Run experiments.
* Update its research documents.
* Modify its strategies.
* Allocate resources within defined budgets.
* Monitor performance.
* Recover from routine failures.

I do not want to provide daily ideas.
I do not want to manually initiate skills.
I do not want to approve every video.
I do not want to be asked whether the system should continue with the next step.

The objective is zero routine approvals and zero daily manual intervention.

However, autonomous operation must still respect:

* YouTube policies.
* Copyright and commercial-use rights.
* Privacy requirements.
* Platform API restrictions.
* Account security.
* Configured spending limits.
* Infrastructure safety.

Implement automated checks and guardrails rather than turning every normal action into a human approval request.

The system should never use fake engagement, bots, misleading metadata, artificial views, or policy-violating growth tactics.

PHASE 8: DAILY REPORTING, LOGGING & ACCOUNTABILITY

Maintain a detailed record of everything the system does.

Daily logs should include:

* Skills executed.
* Execution timestamps.
* Content researched.
* Ideas generated.
* Videos produced.
* Videos published.
* Publishing times.
* API usage.
* Cloud expenditure.
* Performance observations.
* Experiments started.
* Experiments completed.
* Successful recommendations.
* Failed recommendations.
* Errors and recovery actions.
* Changes made to the strategy.

The system must be auditable.

I should be able to understand what happened without manually inspecting every agent.

Weekly report

Automatically generate a weekly report containing:

* Total Shorts

---

## Owner follow-up references (captured 2026-12-05 — not part of the verbatim mission prompt above)

- **Model to emulate:** Factory.ai "Software Factory" — https://factory.com/product/software-factory — an autonomous agent ("droid") platform that owns the end-to-end delivery lifecycle. The owner wants "something like this" applied to the YouTube content lifecycle: an agent *content factory* that researches, produces, publishes, measures, and self-improves without manual triggering.
- **Capture note:** the mission prompt above was saved verbatim as instructed. The owner's source message was truncated mid–Phase 8 (the Weekly report list ends at "Total Shorts"); the remainder will be appended here when provided.

---

## ⛔ Owner budget decision (2026-12-05 — final, overrides the generation/infra mandates above)

**$0. Free tools only. No paid accounts, no paid APIs, no signups that require payment — ever.**

Owner's words: *"i am not gonna pay anything we have to use free tools please."*

This reverses "Owner will PAY" and the paid cloud-generation mandate (Runway/Veo/Kling/
ElevenLabs/etc.). What stands:

- **Generation stays LOCAL + free** on the M4 Mac: Kokoro voice, DreamShaper / HyperFrames
  visuals, local render. (The locked `/post`, `/anim-post`, `/long-post` pipelines already are $0.)
- **The cloud layer is free**: the brain (analytics, performance analysis, learning loop,
  reporting, dashboard) + scheduling + publishing run 24/7 on **GitHub Actions**, with
  **git-as-database** (the `state/` tree) — no Neon, Inngest, Cloudflare R2, or any paid host.
- **Honest limit (no guessing):** truly Mac-free 24/7 *generation* is **not** achievable at $0 —
  there is no free unlimited cloud GPU. The realistic $0 autonomous model is **"cloud brain +
  cloud publishing from a video backlog the Mac tops up."** The Mac is not needed 24/7, only
  periodically to replenish the backlog; everything downstream of a built video is free + cloud.

Any future "move generation to the cloud" idea must find a genuinely free ($0, no-card) path or be
declined — do not re-propose paid services.
