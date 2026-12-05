# Autonomous Content Factory — Claude/Anthropic Architecture + Factory.ai model (research stream 1 of 5)
*VERIFIED (official Anthropic/Factory docs) vs INFERENCE (design judgment). Compiled 2026-12-05.*

## Conclusions
1. **Build it as a WORKFLOW with agentic workers, not one big autonomous agent.** Anthropic: "find the simplest solution possible," use workflows for predictable well-defined tasks; reserve open-ended agents for where flexibility is truly needed. Our pipeline (research→produce→publish→measure→improve) is a known repeatable path → deterministic code spine, Claude agentic *inside* each stage. [VERIFIED — building-effective-agents]
2. **Shape = orchestrator-workers.** Central coordinator decomposes the day's job, delegates each stage to a context-isolated worker that returns only a summary. Same pattern as Claude Code subagents + Anthropic's multi-agent research system (90.2% > single-agent on their eval). [VERIFIED]
3. **Nothing in the Claude stack self-schedules.** Agent SDK / `claude -p` run when something starts them → 24/7 cadence needs an EXTERNAL scheduler (launchd/cron/GitHub Actions/cloud scheduled-task); events from webhooks. [VERIFIED — headless docs]
4. **Autonomy should stop short of the live publish.** Both project rules and Anthropic ("pause for human feedback at checkpoints") + Factory ("automated validation, humans on judgment") → research/produce/QA/stage autonomously, consider gating the live publish. [VERIFIED] *(Note: owner's PROJECT_MISSION Phase 7 explicitly authorizes zero-approval publish within guardrails — so we substitute HARD CODED guardrails [rate cap, QA gate, policy/originality check, dedup] for the human gate rather than a per-video yes.)*
5. **Persistence = files + git, not long context.** Long agents survive context resets by writing progress to durable storage + resuming from failure. [VERIFIED — effective-harnesses-for-long-running-agents; memory-tool]
6. **Multi-agent is expensive (~15× tokens vs ~4× single).** Only fan out on high-value parallelizable steps. ~1 video/day is low-parallelism → use subagents for context isolation + specialization, not mass parallelism. [VERIFIED]

## Five workflow patterns to use [VERIFIED]
Prompt-chaining (script→voice→render), routing (pick lane/style), parallelization (N topic/thumbnail candidates → vote), orchestrator-workers (daily run), evaluator-optimizer (script QA ↔ rewrite loop).

## Worker roster (maps to existing pipeline/)
| Worker | Job | Tools (least-privilege) | Model |
|---|---|---|---|
| topic-researcher | fresh topic vs used-topics.log, mine viral playbook | WebSearch, Read, Grep, MCP | sonnet/high |
| scriptwriter | Hinglish script to script-checks gates | Read, Write, Skill | opus/high |
| producer | voice+captions+visuals (API calls) | Bash(scoped), Read, Write | sonnet/med |
| qa-integrity | qa_integrity.sh, 4K width, non-black cover, audio | Bash(scoped), Read | haiku/sonnet |
| packager | title/thumbnail lint | Bash, Read, Write | sonnet |
| publisher | upload (guardrail-gated) | Bash(upload only), MCP | sonnet |
| analyst | pull performance, write lessons to channel-mind.md | WebSearch/MCP, Read, Write | sonnet/high |

Isolated subagents fix "agentic laziness" (e.g. "35 of 50 items"), self-preferential bias, goal drift after compaction. [VERIFIED — a-harness-for-every-task]

## Concrete Anthropic primitives (with LIMITS)
- **Agent SDK (Python/TS)** = run the factory as a program you own (budget/turn caps, session resume). Not claude.ai login — API keys.
- **Subagents** (.claude/agents/*.md or SDK AgentDefinition) = isolated-context stage workers, tool allowlist, per-agent model, summary-only return. ≤3 nesting; spend counts to budget.
- **Skills** = reusable procedures (progressive disclosure; our /post, /long-post). SKILL.md <500 lines, scripts in scripts/.
- **MCP** = access YT/IG/FB/Sheets/Drive/Apify. Token expiry risk (our Meta OAuth 190).
- **Memory tool** (API, client-side — you secure files) or Claude Code `memory` scope = cross-session lessons.
- **Compaction + context editing** (`clear_tool_uses`) = keep long runs in-window. Compaction summarizes → put durable rules in CLAUDE.md (re-injected every request), not opening prompt.
- **agent loop caps**: `maxTurns`, `maxBudgetUsd` (covers subagents), `permission_mode`. `--permission-prompts none` for scheduled jobs; `bypassPermissions` only in isolated envs.
- **`claude -p` headless + external scheduler**; **no self-scheduling**. `scheduled-tasks`/`/schedule` cloud tasks + **Managed Agents** (hosted harness+sandbox) exist — verify pricing/availability before relying.

## Persistence layers
| Layer | Holds | Mechanism | Lifetime |
|---|---|---|---|
| Durable brain | rules, mistakes, brand, lessons | repo files (channel-mind.md, brain/, CLAUDE.md, MEMORY.md) | permanent, git |
| Cross-session memory | accumulated "what worked" | Memory tool / CC memory scope | across sessions |
| Run state/recovery | today's plan, stage done | progress.json + commit-per-stage | one build, recoverable |
| In-run hygiene | focus | compaction + context editing | within run |

## Failure recovery (the long-running-agents playbook) [VERIFIED]
Initializer + smoke test at start (catch broken state); one stage at a time; **git as checkpoint/undo** (clean-state commit per stage); **resume from failure not restart** (SDK resume/continue by session ID; recover from caps by resuming w/ higher limit); deterministic safeguards (retry logic + checkpoints) around model adaptability; **verify before done** (Claude "often marked features done without testing" → force end-state verification = our ffprobe/cover/audio checks). Two dominant failure modes: one-shotting (context overflow mid-stage) + premature "done".

## Agent evaluation / accountability
~20 cases enough early; **score outcomes not process** (end-state checks at checkpoints: "valid QA-passing 4K file in queue/ w/ non-black cover?"); **LLM-as-judge** 0.0–1.0 + pass/fail on a rubric (hook, DNA adherence, caption accuracy, cover, freshness, retention proxy); keep a human spot-check (catches cringe/AI-tells/pronunciation/tone); log `total_cost_usd`/`usage`/`num_turns` per worker → cost+quality scorecard = the "autonomy ratio" dashboard.

## Factory.ai — what transfers
TRANSFERS: lifecycle-wide shared context ("every stage draws on the same context" = our channel-mind/brain as single brain — the core idea); steerable orchestration (pausable, Mission Control); "humans write rules, automated validation" (risk tiers, allow/deny lists, audit, least-privilege — secrets never in context); custom droids = subagents in Markdown (validates roster; Factory imports Claude Code agents); model routing per task (haiku QA / sonnet produce / opus script); **autonomy as a measured maturation curve** ("autonomy ratio" = % end-to-end agent completions — raise cadence only as it climbs; matches our over-posting lesson).
DOESN'T TRANSFER: code has tests as objective ground truth — **content quality is subjective** (substitute LLM-judge + human spot-check, accept it's noisier); Factory auto-merges to prod, our terminal step is a public post (higher stakes → keep hard guardrails); multi-day parallel Missions (our ~1/day is low-parallelism, fan out only within a stage); their speedup metrics are unattributed vendor claims.

## Key risks + mitigations
Compounding errors → short verified stages + git checkpoints + smoke test. Context overflow/drift → durable rules in CLAUDE.md + write progress before clears. Premature done → forced end-state verification + adversarial verifier subagent. Runaway cost (15×) → maxBudgetUsd + model routing + fan out only high-value. Duplicated subagent work → crisp task boundaries + dedup vs used-topics.log. Unsafe unattended actions → least-privilege allowlists + PreToolUse hooks + hard guardrails at publish. Silent failures → structured JSON + cost/usage logging + api_retry events + exit codes for scheduler alarms. Token expiry (Meta 190) → monitored token-refresh recipe. Prompt injection from scraped web → quarantine pattern (unprivileged reader subagents emit summary only). Platform throttling → rate-limit publish + autonomy-ratio gating.

### Sources (VERIFIED): anthropic.com/research/building-effective-agents · /engineering/built-multi-agent-research-system · /engineering/effective-harnesses-for-long-running-agents · claude.com/blog/a-harness-for-every-task · code.claude.com/docs (agent-sdk/overview, agent-loop, sessions, headless, sub-agents, skills, cost-tracking) · platform.claude.com/docs (memory-tool, context-editing) · modelcontextprotocol.io · factory.com/product/software-factory + docs.factory.com (missions, subagents). Factory quantitative metrics = vendor-reported, no methodology. scheduled-tasks/Managed Agents exist but dedicated docs not fetched — confirm before relying.
