# 13 · Storage, Cost & 60-Day Archiving Policy

**Primary requirement: minimum recurring cost.** Preserve intelligence (brain, records, analytics) permanently;
keep expensive media (videos, intermediate assets) temporary and selective. Never store every video forever.

## Storage allocation — where each thing lives
| Tier | Stores | Status (2026-11-09) |
|---|---|---|
| **GitHub** (private `Ajay-Singh-Adhikari/faceless-YT`) | Channel Brain, operating instructions, scriptwriting rules, production docs, version history, workflow source | ✅ Connected. `pipeline/` pushed; `brain/` to be committed next push. |
| **Supabase** | video metadata, script refs, feedback/mistakes, publishing IDs/URLs, historical analytics, research summaries, learning records, archive indexes | ❌ **Not connected.** Interim: these live as files (`brain/09,10,11` + queue JSON); can mirror to **Google Sheets** (connector present) until Supabase is wired. |
| **Google Drive** | compressed 60-day archives, DB exports, deep analysis reports, important original masters, a Channel-Brain backup | Connector present; **no archives exist yet** (channel new). Wires in at the first 60-day cycle. |
| **Cloudinary** | temporary media hosting, public video URLs for IG, thumbnails | ❌ **Not connected** (needs `/mcp` auth). Interim: `host_file.py` uses **litterbox/catbox** (free temp hosts) — already works for IG. |

## Daily file lifecycle (per video)
1. Build video + temp assets in `~/yt-auto/queue/<slug>/` (frames, work WAVs, contact sheets, MP4).
2. Post to YouTube, Instagram + Facebook (`upload_youtube.py` / `upload_instagram.py` / `upload_facebook.py`).
3. **Verify** the publish succeeded on both; capture the returned video IDs / URLs.
4. Save IDs, URLs, script, captions, settings, metadata → records (`brain/09-published-videos.md`, and Supabase when connected).
5. Keep the final MP4 temporarily in `~/yt-auto/published/<slug>/` for recovery.
6. Delete intermediate files (frame dumps, work WAVs, sheets) **after** successful processing.
7. Delete temp hosted media once IG has fetched it (litterbox auto-expires; delete catbox copies if used).
8. Retain masters of important / high-performing videos (promote to Drive masters).

> **Hard rule:** never delete a file before its essential info is safely stored and verified. Cleanup is **gated**
> on the records being written — until Supabase (or the Sheets/brain records) confirm the metadata is saved,
> nothing is deleted. No auto-delete script is armed until that gate exists.

## 60-day archive procedure (every 60 days)
Retrieve full production history → analyze all videos + available performance → compare winning vs losing scripts,
hooks, topics, duration, storytelling → analyze per-platform performance, feedback, recurring mistakes → produce a
**Channel Intelligence Report** → update the relevant brain docs + `script.md`/production guidelines → compress the
historical records → export the DB and **verify the archive** → store it in Google Drive → delete redundant temp
production assets → keep searchable records in Supabase. Log the cycle in `12-evolution-version-history.md`.

## Never-delete / safety rules
- Never delete scripts, feedback, mistakes, or important performance records just because an archive cycle ran.
- Never rely only on YouTube/Instagram to preserve analytics — mirror to Supabase + Drive.
- Maintain 24 h / 7 day / 30 day performance snapshots.
- Never delete the only copy of an original master without an explicit retention decision.
- Keep ≥ 1 verified backup of the Channel Brain (GitHub + a Drive backup).
- Monitor storage + API quotas; avoid paid upgrades and unexpected billing; **notify the user before a free-tier
  limit is hit**; never silently delete important data.

## Cost posture now
Everything running today is **$0**: local render (no credits), GitHub free private repo, launchd scheduler (free;
substitutes for n8n), litterbox/catbox (free temp host), local Kokoro + Whisper models. No paid service is in use.
Add Supabase/Cloudinary/n8n only within a free tier, and notify before anything that could bill.

## To fully wire this policy (blockers)
- Connect **Supabase** (or approve Google Sheets as the interim DB) — needs auth/keys.
- (Optional) Connect **Cloudinary** — needs `/mcp` auth; litterbox already covers IG hosting for free.
- Confirm **Google Drive** auth for the archive job (first cycle ~60 days out).
- **n8n** is not available here; launchd is the working substitute (keep it, or install n8n separately if required).
