# addy_creates — Channel Brain (central index)

The permanent, self-improving knowledge base for the addy_creates content engine. **Every production run
and every learn run must consult this brain before deciding anything.** One fact lives in exactly one place —
never keep conflicting instructions across documents. When something changes, update the one canonical doc and
log it in `12-evolution-version-history.md`.

## The documents
| # | Document | What it holds | Canonical source |
|---|---|---|---|
| 1 | Channel Identity & Niche | who the channel is, the niche, lanes | `../pipeline/niche.md` (operational) + `01-channel-identity.md` |
| 2 | Master Operating Instructions | hard rules, validation, autonomy | `../pipeline/channel-mind.md` |
| 3 | Scriptwriting Guidelines | Hinglish script structure & rules | `../pipeline/script.md` |
| 4 | Voice & Hinglish Configuration | the two locked voices, Hinglish mechanism | `../pipeline/voice.md` |
| 5 | Video Production & Quality Settings | the two engines, native-4K render, QA, **engine-upgrade roadmap** | `05-production-quality.md` |
| 6 | Research & Trending Topics | how topics are researched & chosen | `06-research-trends.md` |
| 7 | YouTube Publishing Configuration | youtube.json, privacy, upload flow | `07-youtube-publishing.md` |
| 8 | Instagram Publishing Configuration | instagram.json, token, upload flow | `08-instagram-publishing.md` |
| 9 | Complete Published Video Database | every video produced/published | `09-published-videos.md` |
| 10 | Video Performance Analytics | metrics + experiment tracker | `10-performance-analytics.md` |
| 11 | Feedback & Mistake Database | every mistake + feedback, permanent | `11-feedback-mistakes.md` |
| 12 | Channel Evolution & Version History | what changed, when, why | `12-evolution-version-history.md` |
| 13 | Storage, Cost & 60-Day Archiving | where data lives, lifecycle, archiving, cost | `13-storage-archiving.md` |
| 14 | Facebook Publishing Configuration | facebook.json, Page upload, draft/public | `14-facebook-publishing.md` |
| 15 | Viral Storytelling Playbook | why videos get watched/shared; the 10 viral laws; the Desi-relatable-story format + 5-day plan | `15-viral-storytelling-playbook.md` |
| 16 | Competitive Intelligence | who wins the niche at scale (real numbers, both lanes); why we're in the 1k tail; where we win | `16-competitive-intel.md` |
| 17 | Packaging & CTR Engine | titles · covers · hook-frames; turn every upload into a click→watch→follow; `make_cover.py` + scored backlog | `17-packaging-ctr.md` |

## How they relate
- The **daily build** (`../pipeline/prompt.md`) reads #2, #1, #3, #4 and `used-topics.log`, then uses the
  `faceless-shorts` skill to produce one short and stage it with `youtube.json` + `instagram.json` (#7, #8).
- The **daily learn** (`../pipeline/prompt-analyze.md`) reads #9, #10, #12, pulls real analytics (if a source is
  connected), and updates #3/#2/#5/#6 with evidence, logging the change in #12.
- Feedback flows into #11, which updates the enforced rules in #2.

## Also part of the brain (outside this folder)
- **North-star goals:** `../GOALS.md` (the channel's goals, the 5-day milestone, the quality bar + constraints).
- Cross-session memory for the assistant: `~/.claude/projects/-Users-ajay-Downloads-YT/memory/` (hinglish-scripts,
  faceless-shorts-topics, addy-creates-brand, no-ai-faceless-public, yt-auto-pipeline).
- Human-facing niche + script tracker (Claude Doc): https://claude.ai/artifact/C2bYnVBtC8LNT7wcMVkXZm
- Brand assets: `../addy_creates-branding/FINAL-rose-neon/`.
