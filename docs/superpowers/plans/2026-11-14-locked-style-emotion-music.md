# Locked Style + Emotion Music — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Make the coffee-build (DreamShaper plates → Kokoro → Hyperframes compositor → 4K) the reusable default for `/post` and `/long-post`, with background music auto-picked to match each script's emotion from the user's YouTube Audio Library.

**Architecture:** Extract the coffee one-off into a parametrized toolkit under `pipeline/hyperframes-style/` (gen_plates + build_video driven by a per-build `plan.json`), plus a music subsystem under `pipeline/music/` (mood folders + `pick_music.py` + `mix.py` track support with procedural fallback). Rewire the two skill docs to call the toolkit.

**Tech Stack:** Python 3.11 (venv `~/.faceless-shorts/venv`: torch/diffusers/scipy/PIL), Node 22 + `npx hyperframes@0.9.43`, ffmpeg, Kokoro `voice.py`.

**Spec:** `docs/superpowers/specs/2026-11-14-locked-style-emotion-music-design.md`

## Global Constraints
- $0 only; no paid APIs. Native 4K final (2160×3840), verify width=2160.
- Hinglish; voices `hf_beta`/`hm_omega` only; captions Roman Hinglish, one `*yellow` word.
- Never "AI"/"faceless" visible; honest; family-safe; non-black cover; `qa_integrity.sh` must pass.
- Never auto-publish/schedule without explicit "post it now" (long-post) / schedule-only (post).
- Music: prefer "no attribution required"; if a used track needs attribution, append it to each platform's description/caption. Empty mood folder → procedural-bed fallback (`bed`/`sad`/`tension`).
- Moods (6): happy, sad, mysterious, epic, calm, tense.

## Review Focus
- **Empty / missing mood folder** → `pick_music.py` must return the procedural fallback, not crash. (Task 3 test.)
- **Track shorter than the video** → `mix.py` must loop to cover full duration; **longer** → trim + tail fade. (Task 3 test.)
- **Plate prompt > 77 CLIP tokens** → generator must not crash; truncation is acceptable (warn). (Task 1 test.)
- **`plan.json` shot refs a plate name that wasn't generated** → `build_video.py` fails loudly before render, not a silent missing-visual. (Task 2 test.)
- **Attribution-required track chosen** → attribution string reaches the staged platform JSONs. (Task 3 + Task 4 note.)

---

### Task 1: Parametrized plate generator
**Files:** Create `pipeline/hyperframes-style/gen_plates.py`; Test `pipeline/hyperframes-style/_test/test_plates.py`
**Interfaces:** Produces CLI `python gen_plates.py <plan.json> <out_dir>` reading `plan.json["plates"] = {name: {prompt, seed}}`; writes `<out_dir>/<name>.png` at 2160×3840. Shared `STYLE`/`NEG` constants exported.

- [ ] Step 1: Write failing test — given a plan with 1 plate, running main writes a 2160×3840 PNG. (Use a tiny stub: monkeypatch the pipeline call to write a blank image, so the test is fast and offline.)
- [ ] Step 2: Run, verify fail.
- [ ] Step 3: Implement — generalize `builds/coffee-origin/gen_plates.py`: read plates from `plan.json`, keep DreamShaper-8/MPS path, `STYLE`/`NEG`/upscale as-is; long prompt (>77 tok) just warns.
- [ ] Step 4: Run, verify pass.
- [ ] Step 5: Commit.

### Task 2: Parametrized composition generator
**Files:** Create `pipeline/hyperframes-style/build_video.py`; Test `.../_test/test_build.py`
**Interfaces:** Consumes Task 1 plate names. CLI `python build_video.py <project_dir>` reading `<project_dir>/script.json` (lines[], emotion) + `<project_dir>/plan.json` (`shots`, `captions`, `overlays` lists — the coffee SHOTS/CAPS/overlay data, now data not code) + `<project_dir>/data/lines.json`; emits `<project_dir>/video/index.html` + `<project_dir>/data/cues.json`. KB presets + CSS identical to coffee.
- [ ] Step 1: Failing test — build on the saved coffee `plan.json` produces `index.html`; assert it contains all shot ids and the audio tag.
- [ ] Step 2: Run, verify fail.
- [ ] Step 3: Implement — lift coffee `build_video.py`, move SHOTS/CAPS/overlays/cues into a `plan.json` it reads; raise if a shot's plate name is missing from the plates set.
- [ ] Step 4: Run test + `cd video && npx hyperframes check` → 0 errors.
- [ ] Step 5: Commit.

### Task 3: Music subsystem
**Files:** Create `pipeline/music/{happy,sad,mysterious,epic,calm,tense}/.gitkeep`, `pipeline/music/tracks.json` (`{}`), `pipeline/pick_music.py`; Modify `pipeline/hyperframes-style/mix.py` (copy of mix.py + loop/trim/fade); Test `.../_test/test_music.py`
**Interfaces:** Produces `pick_music.py`: `pick(emotion:str, project_dir:str, duration:float) -> dict{ "music": <abs path or 'bed'|'sad'|'tension'>, "attribution": str|"" }`; writes choice into `script.json["music"]` and rotation state `pipeline/music/.rotation.json`. `mix.py` loops/trims any file track to `duration` with a 1.5s tail fade.
- [ ] Step 1: Failing tests — (a) empty `happy/` → returns a procedural fallback token; (b) one dummy file in `sad/` → returns that path + its attribution from tracks.json; (c) `mix.py` on a 3s track for a 6s video yields 6s audio.
- [ ] Step 2: Run, verify fail.
- [ ] Step 3: Implement picker (mood→folder, rotate, fallback map happy/calm→bed, sad→sad, tense/mysterious→tension, epic→bed) + `mix.py` loop/trim/fade.
- [ ] Step 4: Run tests, verify pass.
- [ ] Step 5: Commit.

### Task 4: Rewire `/post` skill
**Files:** Modify `~/.claude/skills/post/SKILL.md`
- [ ] Step 1: Change "Style" to "Hyperframes-illustrated (locked 2026-11-14)"; replace build step 3 with: write script.json (+`emotion`) → voice.py → author `plan.json` → `gen_plates.py` → `build_video.py` → `pick_music.py` → `mix.py` → `npx hyperframes render` 4K → cover. Keep topic/voice/schedule/cleanup/QA/cover/attribution rules. Note Deep Dive 3D kept as fallback.
- [ ] Step 2: Verify — re-read the file top-to-bottom; every referenced path/script exists (`ls` each). Commit.

### Task 5: Rewire `/long-post` skill
**Files:** Modify `~/.claude/skills/long-post/SKILL.md`
- [ ] Step 1: Replace the compositor/animate steps with the Hyperframes route (reuse Task 1/2 toolkit; DepthFlow optional enhancement, not required) + `pick_music.py` for emotion music (cloned voice unchanged). Keep build+stage-only rule.
- [ ] Step 2: Verify re-read + paths exist. Commit.

### Task 6: Docs — channel-mind, music README, script contract
**Files:** Modify `pipeline/channel-mind.md` (style note + emotion field); Create `pipeline/music/README.md` (YT Audio Library download checklist: which YT "Mood" filter → which folder, "Attribution: not required", ~3–5 each); Modify `pipeline/script.md` (add `emotion` to the JSON contract)
- [ ] Step 1: Write the three edits. Commit.

### Task 7: End-to-end smoke test
**Files:** temp `builds/_smoke/`
- [ ] Step 1: Make a 2-line script.json + 2-plate plan.json; run voice.py → gen_plates.py (2 real plates) → build_video.py → check → pick_music (empty→fallback) → mix.py → `npx hyperframes render` a short clip; assert 2160-wide mp4 + qa_integrity PASS. Remove temp. (No commit — scratch.)
