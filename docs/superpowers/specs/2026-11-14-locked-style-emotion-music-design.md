# Design — Lock the "coffee" style + emotion-matched YouTube-Library music

**Date:** 2026-11-14 · **Status:** awaiting approval (nothing built yet)

## Intent / why
The coffee-origin short (illustrated-cinematic, Hyperframes-composited, native 4K) is the quality bar the user wants for the whole channel. Make that build the **default output of both `/post` and `/long-post`**, and replace the "lacking" numpy music bed with **real background music that matches each video's emotion**, so viewers feel happy / sad / tense etc. without being told. Music comes from the **YouTube Audio Library** (user's choice).

## Goals
- `/post` and `/long-post` both output at coffee-build quality: DreamShaper plates (no-face sidestep) → Kokoro Hinglish voice → **Hyperframes** compositor (Ken-Burns + Apple-clean glass-pill captions + labels/counter/map motion-graphics) → `mix.py` soundtrack → native 4K (2160×3840) → existing QA gates.
- Each build auto-selects a background track whose **mood matches the script's emotion**.
- Stay $0; keep all existing HARD RULES (Hinglish, locked voices, no "AI"/"faceless", honest, cover rules, qa_integrity, no auto-publish without "post it now").

## Non-goals / anti-goals
- Not fetching music via an API (YT Audio Library has none — tracks are downloaded once, locally).
- Not using music that gets muted/claimed: filter to YT-Library tracks marked **no attribution required**; auto-append attribution text when a chosen track requires it.
- Not changing the posting/scheduling model, platforms, or voice policy.
- A build must never break because a mood folder is empty (graceful fallback).

## Constraints
- **No YouTube Audio Library API** → local, mood-tagged folders the user fills once from YouTube Studio.
- Cross-platform: the channel posts to YT + IG + FB; YT-Library tracks can be claimed off-YouTube, so prefer "no attribution" picks and record attribution per track.
- Plate generation (DreamShaper on MPS) is the time cost (~60–80s/plate); the 4K Hyperframes render is ~6.5 min (vs Deep Dive 3D's 30–45 min).

## Approaches considered
- **Style:** (a) generalize the coffee builder into a reusable, any-topic generator and rewire both skills to it *(chosen — only sensible path; reuses proven code)*; (b) keep Deep Dive 3D and bolt Hyperframes on *(rejected — two engines, the user wants one locked look)*.
- **Music:** (a) local mood folders + emotion field + picker + `mix.py` wiring + fallback *(chosen)*; (b) per-build manual track pick *(rejected — breaks "fully autonomous")*; (c) generate music *(rejected — not "YT library", quality)*.

## The how — decided
1. **Reusable builder** (generalize `builds/coffee-origin/video/build_video.py` + `gen_plates.py`): inputs = `script.json` (+ per-shot `plan`: image prompt, Ken-Burns preset, caption chunk, optional overlay) that **Claude authors each run** (same creative step `/post` already does). Outputs plates → `index.html` → check → snapshot → 4K render → cover. Lives in `pipeline/hyperframes-style/` (shared by both skills).
2. **Music subsystem:**
   - Moods (6): `happy`, `sad`, `mysterious`, `epic`, `calm`, `tense`. Folders: `pipeline/music/<mood>/*.mp3` + `pipeline/music/tracks.json` (per track: mood, file, `attribution_required`, `attribution`).
   - `script.json` gains an **`emotion`** field (one of the 6) — Claude sets it when writing the script (my call; auto-classified from the story).
   - **Picker** (`pipeline/pick_music.py`): given `emotion`, choose a track from that folder (rotate via a small state file to avoid repeats), trim/loop to video length with a fade; set `script.json "music"` to the track path. If the folder is empty → **fall back to the current procedural `mix.py` bed** for that mood (`bed`/`sad`/`tension`) so the build still works.
   - `mix.py`: already loads an arbitrary file + ducks under voice; add trim-to-length + loop-if-short + tail fade. Attribution (if required) auto-appended to description/caption at staging.
3. **Rewire skills:** rewrite the build steps of `post/SKILL.md` and `long-post/SKILL.md` to call the new builder + picker; change `/post` "Style" from Deep Dive 3D to "Hyperframes-illustrated (locked 2026-11-14)". Deep Dive 3D code kept as fallback, not default.
4. **Sequencing:** style-lock ships first and works immediately (procedural fallback for music); music goes live per-mood as the user drops tracks in.

## What the user does (one-time, YouTube Studio → Audio Library)
Download a few tracks per mood (filter by **Mood** + **Attribution: not required**), drop into `pipeline/music/<mood>/`:
- ~3–5 tracks each for: happy, sad, mysterious, epic, calm, tense (≈ 18–30 files total).
I'll provide a copy-paste checklist (which YT "Mood" filter maps to each folder). Until a folder has tracks, that mood uses the procedural bed.

## Left to the builder (me, next)
- Exact per-shot plan authoring per topic (creative, per run).
- Picker rotation-state format; `mix.py` loop/trim implementation; attribution plumbing into the 3 platform JSONs.
- Retire-vs-keep wording in each SKILL.md; update `channel-mind.md` style note.

## Open for you to confirm
- The **6-mood taxonomy** above (add/remove/rename any?).
- That retiring Deep Dive 3D as the default (code kept) is fine.
