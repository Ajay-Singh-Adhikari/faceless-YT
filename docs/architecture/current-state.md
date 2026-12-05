# Current-State Architecture — addy_creates (audited 2026-12-05)

This describes what **actually exists and runs today**, not the target. Target = `brain/18-autonomous-orchestrator.md`. Model/intelligence analysis = `brain/19`. This doc is the honest baseline Step 2 of the P0 mission asks for.

## 1. What the system is today
A **manually-triggered** content factory. A human opens a Claude Code session and types `/post`, `/long-post`, or `/anim-post`; the build runs **locally on the M4**, is QA-gated, staged, and (on an explicit "post it now") published to the platforms. **No autonomous loop is running** — every `com.ajay.yt-*` launchd agent is **unloaded** (verified `launchctl list`, 2026-12-05). The GitHub Action poster (`.github/workflows/post.yml`) exists but the whole auto-posting layer has been **paused since the 2026-11-17 flood** (Mistake #15).

## 2. Production engines (all present, all working)
| Engine | Trigger | Output | Voice | Compute |
|---|---|---|---|---|
| `/post` (Hyperframes-illustrated) | manual | faceless science Short, 4K | Kokoro hf_beta/hm_omega | M4 GPU |
| `/anim-post` (HyperFrames 2D) | manual | animated explainer Short, 4K | Kokoro hm_omega | M4 GPU |
| `/long-post` (story) | manual | **8–10 min, 9:16, 4K, YouTube-only** story | cloned voice (Chatterbox) | M4 GPU |
| `faceless-shorts` (Deep Dive 3D, 6 styles) | manual | fallback only | Kokoro | M4 GPU |

Shared backend: `pipeline/hyperframes-style/{gen_plates,build_video,mix}.py`, `pick_voice.py`, `pick_music.py`, `make_cover.py`/`compose_cover.py`, `qa_integrity.sh`.

## 3. Intelligence / strategy (present, mostly manual)
- `yt-viral`, `viral-forensics`, `yt-growth-engine` skills → competitor mining + idea ranking.
- Knowledge base: `brain/00–19` (human-readable) + `brain/ruvector.db` (vectors) + `pipeline/channel-mind.md` (hard rules + 18-entry mistake DB) + `pipeline/viral-playbook.md`.
- **Gap:** no analytics feedback — see §6.

## 4. Publishing (present)
- Uploaders: `upload_youtube.py`, `upload_facebook.py`, `upload_instagram.py`, `host_file.py` (Cloudinary).
- Scheduling: `enqueue.py`/`dequeue.py`, `slotplan.py` (2/day slots), `schedule_drip.py` + `.drip-state.json` (1/day cap), `.github/workflows/post.yml` (cloud poster, Mac-off capable).
- Immediate public post: `~/yt-auto/publish_now.py` (per-platform isolation, YT retry×3, result written before cleanup).

## 5. Orchestration (NEW — Phase 0, this commit)
- `pipeline/skills.registry.json` — machine-readable registry of all 10 skills + contracts.
- `pipeline/orchestrator.py` — **dry-run** brain: discovers skills from the registry, validates contracts, resolves execution order (stage→order, with dependency checks), writes `state/runs/<date>.json`. **Executes nothing, publishes nothing** (`PUBLISH_ENABLED=False`; `--execute` refused). Tested 2026-12-05: 5 planned / 1 blocked / 4 skipped, valid run-record, execute-refusal confirmed.

## 6. Gaps & blockers (honest)
| Gap | Impact | Owner-gated? |
|---|---|---|
| **No YouTube Analytics scope** | no real views/retention/CTR → strategy + learning loop can't run on data | **Yes** — authorize `yt-analytics.readonly` |
| **OAuth app in "Testing"** | YT refresh token dies ~weekly (`invalid_grant`) → no true unattended run | **Yes** — publish OAuth app to Production |
| No analytics/optimizer/weekly-reporter code | Stages 1(partial)/4 not buildable on data yet | blocked on the two above |
| Publishing autonomy off | nothing posts without a human | by design until Stage-3 safeguards verified |
| Builds are local-only | M4 must be on to replenish the queue | partial (cloud build = open research, `research/raw/`) |

## 7. State & storage locations
- `queue/` (git) — scheduled posts; `posted/` — archive.
- `state/runs/` (NEW) — orchestrator run-records.
- `~/yt-auto/{hold,queue,logs}` — staging + logs (local, not git).
- `brain/`, `pipeline/channel-mind.md`, `used-topics.log` (gitignored) — knowledge + dedupe.

## 8. Reusable vs missing (Step 3)
- **Reuse as-is:** all production engines, uploaders, QA gate, scheduler, cover tools, competitor skills, knowledge base. *Do not rewrite.*
- **Missing (build):** analytics pull, strategy-as-code, learning/optimizer, weekly reporter, publishing safeguards (idempotency/circuit-breaker as code not prose), cloud execution split.
- **Built this milestone:** skill registry + orchestrator dry-run skeleton.
