# Engine Quality Loop — addy_creates

Autonomous "produce → test → compare → improve" loop to raise the faceless-shorts
engine's output quality to the level of 3 reference Shorts the user shared.
**Free / $0 only. Enhance the current code engine. Leave the real Mahabharat video alone.**
Started 2026-11-12.

This log is the durable record. Render junk from failed experiments gets deleted;
the *learnings* stay here so that at the end we can state exactly what it takes to reach the quality bar.

---

## Goal & rules
- Raise engine output until a fresh test short is **comparable/identical** to the references. Then ping the user.
- If pure-code hits a ceiling, explore **free local** options (XTTS voice clone, local image models) and log them.
- Do NOT touch `~/faceless-shorts/mahabharat-part1` (the user's real video). Iterate on copies.
- No paid tools, no uploads, no publishing. Bypass routine confirmations; keep looping until satisfied.

## Reference videos (the quality bar)
1. `youtube.com/shorts/3tZnz1fRGWU` — "Parshuram's most difficult decision" (@Ravindocx) — mythology, AI+auto-dubbed, 1.1k likes.
2. `youtube.com/shorts/c3EM1fAxk5k` — "Lord Ram's toughest decision" (@Ravindocx) — mythology, AI+auto-dubbed, 20k likes (their best).
3. `youtube.com/shorts/TqsnVdBzZ0A` — "When Being Too Honest…" (Cartoonwala/@LakhanGhotkarcomedy) — comic cartoon, 20k likes.

## What the user cares about (stated)
Quality of scenes/objects/voice; **SFX used properly; audio mixed correctly; narration smooth with no extra
pause/stretch; no lag; a twist/theme that makes you stop scrolling.** Writing & captions are already fine.

---

## TARGET SPEC (derived from references)

### Visual
- [ ] Characters have **faces + identity** (skin tone, hair, costume, attribute: crown / axe / bow); expressive, not blank.
- [ ] **Specific environments** per scene (temple, river, throne room, forest, sky) with real depth (fore/mid/background) + props.
- [ ] **Scene-type variety**: establishing shot → character tableau → portrait/medallion close-up → kinetic-typography card →
      source-citation insert → object hero shot → transition beats. (Refs rotate ~5-7 scene types.)
- [ ] **Cinematic lighting**: key + rim light, bloom/glow, god-rays, fog/haze, vignette.
- [ ] **Color grade shifts per beat** (golden=divine, blue=sorrow, red=danger, grey=flashback).
- [ ] **Motion on every shot**: camera dolly/push/parallax; particle atmosphere (embers, petals, dust, motes); eased transitions.
- [ ] **Captions**: top spoken-line pill + big bold keyword hook; 1-3 word highlight; optional "end tak dekho" retention banner.
- [ ] **Pace**: picture changes every 1.5-3.5s; a clear twist that earns the stop.

### Audio
- [ ] Narration: natural prosody, **no robotic stretch, no dead gaps, tight to picture (no lag)**; warm/clear; light cinematic reverb.
- [ ] Loudness normalized (~-14 LUFS integrated, true peak < -1 dBTP).
- [ ] **SFX cues**: whoosh on transitions, impact on reveals, shimmer/chime on divine moments, riser before twist,
      ambient bed per environment (water, forest, court murmur, fire). Soft, never harsh.
- [ ] **Music bed** matched to beat; **ducked under narration** (sidechain); rises in gaps + outro.
- [ ] **Mix**: narration always intelligible on phone; no clipping; SFX < narration; music < SFX during speech.

---

## BASELINE (current engine, mahabharat-part1)
- Characters = faceless glowing **white mannequins**, no face/identity (`core/human.js`).
- Environments = near-empty dark hall w/ a few arches, reused all video (`core/sets.js`).
- ~One camera setup repeated 30+ cuts; minimal motion; no grading variety.
- Final was **1080×1920** (defect vs 4K rule), 24fps, 43s, aac 48k stereo.
- Captions good. Script good.
- Audio: Kokoro hf_beta; mix via `tools/mix.py` (music bed "tension"). Perceived "AI / pauses / lag".

## FREE LEVERS IDENTIFIED
**Visual (code):** faces+costume in `human.js`; real sets + props + depth in `sets.js`; three.js postprocessing
(bloom, god-rays, DOF, vignette, LUT grade) in `engine.js`; particle systems; camera animation; new scene-component
library; keyword/retention overlays in `look2d.js`/`captions.js`.
**Audio (code, ffmpeg/numpy):** Kokoro post-processing (per-line speed, silence trim, gap control, EQ, compression,
de-ess, plate reverb, loudnorm); numpy SFX library (whoosh/impact/shimmer/riser/sub) + ambient beds; music ducking
(sidechaincompress); proper multi-track master in `mix.py`.
**Explore if code plateaus (free, local, heavier):** Piper / Coqui XTTS v2 voice clone for natural narration;
Stable Diffusion / Flux local for illustrated art (likely the ceiling-breaker toward the painterly ref look).

---

## ITERATION LOG
_Each entry: # · hypothesis · change · render (res/time) · visual verdict vs refs · audio verdict · keep/discard · learning._

| # | change | result vs references | keep? | learning |
|---|--------|----------------------|-------|----------|
| — | baseline (engine-lab = copy of mahabharat-part1) | faceless clay mannequins in near-black sets; captions good | — | art direction is the gap, not writing. Engine itself is capable. |
| 1 | `face:true` on all 6 characters (shots.js) | blank → cartoon people w/ eyes, brows, nose, hair. **Huge lift.** Still: dark sets, no costume, crowns clip hair | KEEP | engine always supported faces; the build had disabled them. Cheapest, biggest single win. |
| 2 | river scene: brighter warm rig, env 0.6, dawn `skyBackdrop`, `diya` lamps, `godRay` shafts, lighter fog | black void → atmospheric dawn ghat w/ sky, sun, temple silhouettes, water glints. **Big lift.** | KEEP | darkness/empty bg was a huge "cheap" signal. Gradient backdrop + warm rig + env-intensity fix it cheaply. |

---

## PIVOT (2026-11-12): pure-code 3D → free-local AI art + code compositor
The 3D clay engine improved a lot (faces, dawn sets, costume) but **has a hard ceiling** — it can't reach the
painterly/photoreal reference look. User chose "free local AI art." New architecture (all $0, local on M4/16GB):
1. **Illustrated/photoreal plates** generated by a local image model (SD1.5 **DreamShaper-8** via diffusers+MPS; SDXL
   was too big to download on this connection). 512×896 → upscaled 1080×1920 (Lanczos+unsharp). ~50s/plate.
2. **New 2D compositor engine** (`sohni-mahiwal/src/main.js`): Ken Burns + crossfades + per-scene warm/cold/dawn
   grading (ctx.filter) + vignette + film grain + clean subtitles. Drives the existing `capture.mjs`.
3. **Voice**: Kokoro `hm_omega` 0.9×, sentence-grouped for flowing (non-choppy) delivery. 59.7s.
4. **Sound**: `mix.py` extended — wind/river/rain/thunder ambience + sad piano-strings bed + voice-ducked mix.
**Result: `sohni-mahiwal/renders/sohni-mahiwal.mp4`** — 1080×1920, 59.7s. Plates came out reference-tier photoreal.

## "WHAT QUALITY REQUIRES" — synthesis (read this)
- **Reference quality = generated art + motion/sound craft, NOT pure code.** The single biggest lever was moving from
  code-drawn 3D to AI-generated plates. Faces/sets/costume on the 3D engine helped but never closes the gap.
- **On 16 GB M4, the practical free stack is SD1.5 (DreamShaper/Realistic Vision) + 2.5D code motion**, not SDXL/video
  models (too big/slow to download & run). Plates at 512 then upscale is the sweet spot.
- **The real cost of "free" is the one-time model download.** HF throttles anonymous downloads hard (~0.5 MB/s); an
  **HF token** (now saved) + cached model removes this for every future video. First build paid the ~2 h download tax; next ones won't.
- **Open levers to push quality further (still free):** (a) crisper plates — generate at higher res / SDXL now that it
  can finish, or add a hires-fix/ESRGAN upscale; (b) more natural voice — XTTS clone of the user's own voice (Kokoro
  baritone is processed, still a touch synthetic); (c) subtle per-shot motion beyond Ken Burns (parallax layers, drifting
  fog/rain overlays in the compositor); (d) character consistency across shots (same Sohni/Mahiwal face) via seeds/LoRA.
- **Paid would only be needed for:** instant generation (no download/compute wait) and true AI *video* motion. Not required for this look.
