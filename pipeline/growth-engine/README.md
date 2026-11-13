# Growth Engine — addy_creates

A repeatable loop that finds what's actually winning in the niche and turns it into a **ranked,
scored batch of video ideas** + a strategy playbook. Analyze-and-plan only — it never posts and
never builds a video.

## The idea
Raw view counts rank channel size, not ideas. This ranks every competitor Short by its **multiple
over its own channel's median**, which isolates the *idea* from the channel's reach. The winners
become archetypes; fresh candidate ideas are scored 1-10 on five dimensions and ranked for a
views → retention → subscribers → revenue sprint.

## Files
| file | what it is |
|---|---|
| `channels.json` | competitor channels per lane (edit freely). `clean:true` = on-niche proxy used for conclusions |
| `collect.py` | pulls recent Shorts (title + views) via `yt-dlp` public listings → `collected.json` |
| `rank.py` | ranks by multiple-over-own-median → prints outliers + per-lane winners → `ranked.json` |
| `ideas.json` | the candidate idea bank with per-idea 1-10 scores (Claude fills these from the winners) |
| `score.py` | weighted scoring of `ideas.json` → ranked table → `ranked-ideas.json` |
| `board.html` | the latest scored-idea dashboard snapshot (regenerated each run) |
| `run.sh` | one command for the deterministic half: collect → rank → score |

## The five dimensions (all 1-10, higher = better)
- **search** — existing audience / topical demand in India
- **velocity** — is interest growing right now
- **opportunity** — `10 − saturation`: can a quality 4K Hinglish version stand out
- **feasibility** — makeable well in the Deep Dive 3D + cloned-voice 4K pipeline
- **monet** — long-term value: evergreen, series, sub-conversion, RPM
Weights (in `score.py`): search .25 · velocity .20 · opportunity .15 · feasibility .20 · monet .20

## Run it
```bash
bash pipeline/growth-engine/run.sh            # collect + rank + score
bash pipeline/growth-engine/run.sh --min 2.0  # stricter outlier threshold
```
Or in one command with the analysis + commit/push: **`/yt-growth-engine`** (see the skill).

## Outputs the loop updates
- `ideas.json` (fresh candidates folded in), `viral-playbook.md`, `board.html`, `5-day-calendar.md`.

## Guardrails
- Read-only research (public listings; no login/credentials).
- Honest-title + family-safe rules (`../channel-mind.md` §1) govern every idea it proposes.
- Never posts, never builds a video — that's `/post` and `/long-post`.
