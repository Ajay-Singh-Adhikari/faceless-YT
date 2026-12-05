# Skill Registry — addy_creates

The authoritative registry is the machine-readable **`pipeline/skills.registry.json`**. The orchestrator (`pipeline/orchestrator.py`) reads it to *discover* skills, know each contract, and resolve execution order. **To add/change a skill, edit the JSON — never hard-code skills in the orchestrator.**

## Contract (every skill entry carries)
`id`, `responsibility`, `inputs`, `outputs`, `dependencies`, `env` (`cloud` | `local-gpu`), `trigger`, `frequency`, `timeout_s`, `retries`, `success_criteria`, `failure_handling`, `entry` (how it's invoked), `stage` (1–4), `order`, `implemented`, `enabled`, optional `blocked_by`.

## Registered skills (v0.1.0)
| Stage | id | env | implemented | enabled | note |
|---|---|---|---|---|---|
| 1 | post-planning | cloud | ✅ | ✅ | wraps slotplan + schedule_drip |
| 1 | analytics | cloud | ❌ | ❌ | **owner: `yt-analytics.readonly`** |
| 1 | content-strategy | cloud | ✅ | ✅ | yt-viral / viral-forensics / growth-engine |
| 1 | performance-logging | cloud | ✅ | ✅ | orchestrator writes the run-record |
| 2 | short-form | local-gpu | ✅ | ✅ | `/post` |
| 2 | anim-form | local-gpu | ✅ | ✅ | `/anim-post` |
| 2 | long-form | local-gpu | ✅ | ✅ | `/long-post` (8–10min, 9:16, YT-only) |
| 3 | publisher | cloud | ✅ | ⛔ | **disabled until Stage-3 safeguards + owner arm** |
| 4 | learning-optimizer | cloud | ❌ | ❌ | depends on analytics |
| 4 | weekly-reporter | cloud | ❌ | ❌ | needs SMTP for email |

## Execution-order rule
Sorted by `stage` then `order`. A skill is **planned** only if enabled + implemented + every dependency is enabled; otherwise **blocked** (deps/impl) or **skipped** (disabled / `blocked_by`). Phase 0 marks status only — it runs nothing.

## Safety
`meta.safety.publish_enabled=false` + `hard_daily_post_ceiling=3`. The orchestrator mirrors this as a code constant and refuses `--execute`. Nothing in this subsystem can post until a later, reviewed phase intentionally flips it.
