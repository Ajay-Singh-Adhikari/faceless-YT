# 5 · Video Production & Quality Settings

## Engine
The `faceless-shorts` skill (`~/.claude/skills/faceless-shorts`) renders everything in code: canvas + headless
Chrome + three.js, local Kokoro voice, local Whisper word-timing, numpy sound → MP4. No AI image/video, no credits.

## Styles (pick per topic)
- **Deep Dive 3D** (primary) — sculpted 3D people, glowing x-ray body, macro journeys inside. Body/science "kya hota hai".
- **Inside Out** — flat 2D x-ray explainer, lighter/faster topics.
- (Night File, Stick Story, Paper Atlas, Tall Tale available but off-niche for now.)

## Specs
- Vertical 9:16, 1080×1920, 24 fps, **35–45 s**. Final file **< 90 MB**.
- **Quality first (fixes blur after upload): render at FULL internal resolution with antialiasing ON.**
  Downscaling (`res<1`) and `aa=0` soften the picture before the platforms re-compress it again.
  This Mac has no dedicated GPU, so render 3D with `SOFTWARE_GL=1 QS='&res=1&aa=1&shadow=2048' FPS=24`,
  in the background (~30–45 min for ~45 s). Export is CRF 18 (sharp). QA the contact sheet at `res=0.6`
  first — that low res is ONLY the QA thumbnail, never the final.
- Output is 1080×1920 (native for Shorts/Reels); don't downscale. True 4K/2160p isn't practical on a
  GPU-less Mac (software 3D render would take hours); 1080p at full quality is the right target. A
  higher-res 2D output (e.g. 1440×2560 for Inside Out) is a possible later tweak via capture.mjs window-size.

## Cinematic = MOTION (mandatory — see Mistake #3). Resolution ≠ cinematic.
Full-res + AA only fix *sharpness*. A sharp but still video looks like a photo ("garbage", user 0/10). Every shot must MOVE:
- **Camera moves in every shot** — a real push-in, orbit, tilt or dolly, big enough to see across the shot (not a 2–3 cm micro-move). Parallax sells depth.
- **The subject acts** — the character does something each beat (bites, winces, grabs forehead, reacts, looks around), not a fixed pose with ±4° head nods. Structures animate clearly (constrict/dilate, signal travels, glow pulses).
- **Cut every 1.5–3.5 s** — never hold one framing for 4–5 s. The picture should change constantly.
- **Never park a prop over the character's face** (the ice-cream scoop covering the mouth read as a smeared photo). Keep the face visible and expressive; show the prop beside/below.
- **Expose for the structure** — x-ray/abstract shapes must read as *shapes*, never blown to white or crushed to black. QA the exposure on the contact sheet.

## QA (mandatory, before staging) — see validation in `../pipeline/channel-mind.md` §2
- Read the contact sheet (`node tools/capture.mjs sheet review/all.jpg 1 10`); every frame must make sense and
  match the narration at that moment; captions 1–3 words, one yellow, correct spelling, on the right word.
- **Motion check** — consecutive frames of the SAME shot must visibly differ (camera and/or subject moved). Any "photo" shot → add motion and re-render.
- **Exposure check** — no blown-white or crushed-black frames.
- **Pronunciation check** — transcribe `data/narration.wav` with Whisper; key terms must be the intended words (no चींक→"cheenk"); fix `say` spelling + re-voice if wrong.
- Language = Hinglish, voice = hf_beta/hm_omega, captions = natural Hinglish (muh not "mouth"), no "AI"/"faceless" wording. Reject if any check fails.

## High-res upload master (fixes post-upload blur)
Two separate things keep a short sharp after YouTube/Instagram re-compress it:
1. **Render native, never QA-res** — `SOFTWARE_GL=1 QS='&res=1.5&aa=0&shadow=2048' FPS=24` (res ≥ 1 supersamples
   the 3D; `res<1`/`aa=0` was the real cause of early blur). ~30–40 min on this GPU-less Mac.
2. **Export a 4K master** — platforms give 2160p uploads a higher bitrate + better codec, so the re-compressed
   result is crisper even on a phone. After rendering, run the export engine:
   `bash ../pipeline/finish_hq.sh renders/<name>.mp4 renders/<name>-4k.mp4 2160`  (→ 2160×3840, lanczos + light
   unsharp, CRF 17; use `1440` for smaller files).
**Upload the 4K file** (stage it as the upload video). True *native* 4K isn't practical on a GPU-less Mac;
native-1080 render + 4K export is the sharpest realistic result and should be the default for every video.
