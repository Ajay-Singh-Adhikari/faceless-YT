# /long-post — $0 Animated Storytelling Pipeline (production companion to brain/15)

> Decided 2026-11-13 after reverse-engineering HardToonz/MJO (brain/15) + researching the free Mac toolchain.
> brain/15 = WHAT to write (viral DNA). THIS = HOW to produce it, fully animated, at ₹0 on the M4.
> Goal metric order: **quality → retention → views → subscribers → revenue.** Everything here serves retention + quality; money follows.

## 🔒 LOCKED SPEC (owner, 2026-12-05) — strictly follow on every /long-post build
- **Length: 8–10 minutes** of finished runtime (~480–600s). This is true long-form, NOT a short. (All iteration logs below predate this and were ~55–111s — treat them as technique references only, not the target length.)
- **Frame: 9:16 vertical, native 4K (2160×3840).** Set `w: 2160, h: 3840` in `plan.json`; verify `ffprobe` width=2160 & height=3840 before staging.
- **Target: YOUTUBE ONLY.** No Instagram, no Facebook for this lane. Stage only `video.mp4` (4K) + `cover.jpg` + `youtube.json`; no 1080p host copy; on "post it now" publish to YouTube only.
- **Content: a story** — folklore, mythology, desi relatable, comedy, or any narrated story with an arc that sustains 8–10 min.
- Rationale: long-form is the watch-hours + revenue backbone (`brain/19`); 8–10 min at 9:16 is a regular vertical long-form upload (over 3 min ⇒ not Shorts-shelf eligible, which is intended).

## Honest reality (set expectations)
- HardToonz & Make Joke Of are **NOT AI and NOT $0** — hand-rigged puppet cartoons by small teams on paid pro tools. No one reproduces that exact look solo-free.
- AI **video** generation (Wan/LTX/Hunyuan/CogVideoX) is **not viable on a 16GB M4** (even 64GB → ~82 min for 2s). Skip it.
- What IS achievable free here: a distinctive **stylized animated story** = AI still art + real **2.5D motion** + lip-sync + a **human voice**. Not HardToonz-identical, but a big, genuine jump over the current pan-over-stills look.

## Hardware budget (this Mac)
M4, 16GB unified, ~70GB free. venv `~/.faceless-shorts/venv`: torch 2.15 + diffusers 0.43, **MPS live**. SD1.5 fits; SDXL marginal; FLUX-dev needs 24GB. Keep models small.

## The pipeline (5 stages) — all $0, local, commercial-safe
1. **WRITE** — a full **8–10 min** story to brain/15 DNA: thesis hook (<5s, not a question), act structure (setup→escalation→midpoint turn→climax→resolution) with a re-hook every ~60–90s, archetypes, observation→absurd beats, open loop, ≥1 quotable line, series/comment CTA. Expect ~80–140 lines.
2. **ART** — consistent character + scene plates, local:
   - SD1.5 DreamShaper-8 (current `gen_plates.py`) now; upgrade to SDXL / FLUX-schnell via Draw Things or ComfyUI later.
   - **Character consistency** = character reference sheet + character **LoRA** (Draw Things built-in / FluxGym) or **IP-Adapter / fixed seed**. THE fix for "face morphs between shots."
3. **MOTION ("fully animated" upgrade)** — make each still move:
   - 2.5D **depth parallax**: **VALIDATED on this M4 (2026-11-13)** — DepthFlow in `~/.faceless-shorts/anim-venv` renders a 6s 1080×1920 parallax clip in ~10s via **headless OpenGL (Apple M4) + Depth-Anything-V2-Small**. Command: `depthflow input -i <plate> main --width 1080 --height 1920 --time <s> --fps 30 -o <out>` (default output is **landscape** — always set vertical; for 4K use `--width 2160 --height 3840`). Fallback: Depth-Anything-V2-**Small** (Apache-2.0, commercial-safe; **NOT** Base/Large = CC-BY-NC) → depth map → parallax displacement in the compositor.
   - Living motion: fog/dust/rain overlays (already in compositor) + idle sway/breath.
   - **Motion amplitude (learned 2026-11-13):** DepthFlow's default animation alone is too subtle — it trips the freeze gate and doesn't read as "animated." Fix: layer a bold directional **ffmpeg Ken-Burns pan** (crop with per-frame `t` expressions, ~1.28x headroom, varied per scene) on top of DepthFlow `--height 0.35`. See `make_parallax.py`. (This ffmpeg build has no libass/freetype/zoompan — captions are PIL PNGs via `overlay`, motion via `crop`.)
4. **LIP-SYNC / character talk**:
   - Primary (cheap, reliable, headless): **3–4 shape viseme mouth-swap** driven by voice word-timing/amplitude in the canvas compositor. Never fails, instant.
   - Hero close-ups only: **SadTalker / LivePortrait** (+Wav2Lip cleanup) on MPS — work but ~20× slower than a 4090; reserve for a few shots. Diffusion talking-heads (Hallo2/MuseTalk/LatentSync) = CUDA-only, skip.
5. **VOICE + ASSEMBLE**:
   - Voice **LOCKED**: the user's **cloned own voice** (Chatterbox Multilingual, MIT, in `~/.faceless-shorts/voiceclone`) for the story lane (comic timing Kokoro can't do — Mistake #14). Kokoro stays for calm science/Ramayan.
   - Assemble in a copy of the **sohni-mahiwal** engine (`src/main.js` + `tools/capture.mjs`) + word-synced captions + **CC0 music** (Pixabay/Mixkit; YT Audio Library is also fine now that this lane is YouTube-only) + Freesound CC0 SFX, voice-ducked (`mix.py`). Render **native 4K in the 9:16 vertical frame** (2160×3840, rule #12); verify `ffprobe` width=2160 & height=3840 and duration ≈ 480–600s. Stage **YouTube only** (`video.mp4` + `cover.jpg` + `youtube.json`) — no IG/FB, no 1080p host copy.

## Commercial-safety (revenue is a goal) — AVOID
ElevenLabs (non-commercial + attribution), CapCut asset library (non-commercial), YT Audio Library for IG/FB cross-posts, Nano Banana (20 img/day cap), paid image-to-video free tiers (watermark/720p), **Depth-Anything Base/Large (CC-BY-NC)**. Kokoro + cloned own-voice + CC0 assets = safe.

## The skill
`/long-post` orchestrates stages 1–5 autonomously to produce one **8–10 min, 9:16, native-4K, YouTube-only** story video, builds + QAs, and **STOPS before publishing** (confirm-step: CLAUDE.md + Mistakes #6/#11). See `~/.claude/skills/long-post/SKILL.md` for the authoritative locked spec.

## Iteration log — 2026-11-13: first /long-post build (longpost-meera, couple misunderstanding)
Shipped end-to-end at $0: story (Part-E spec) -> cloned voice (Chatterbox, 54.7s) -> 7 SD1.5 DreamShaper silhouette plates -> DepthFlow 4K parallax per plate + a slow zoompan camera push -> PIL caption PNG overlays -> sad music + night/heartbeat cues (ducked) -> native 4K (2160x3840), integrity gate PASS. Staged to ~/yt-auto/hold/.
GAPS (for next iter): (1) no viseme lip-sync — it's narrated over 2.5D parallax, not talking-character animation; (2) character consistency was SIDESTEPPED via silhouette / backlit / from-behind / faces-hidden framing (no repeated clear faces) instead of LoRA/IP-Adapter — looks cohesive + family-safe, but isn't an on-face consistent character; (3) DepthFlow parallax alone was too subtle to pass freezedetect n=-55dB:d=1.5 — needed the zoompan push on top; (4) this ffmpeg build has NO libass, so captions are PIL-PNG overlays, not burned .ass.
NEXT: add viseme mouth-swap for one hero close-up; try a character LoRA for a consistent visible face; explore stronger DepthFlow motion presets so the push isn't needed.

## Iteration log — 2026-11-14: /long-post build (longpost-mehmaan, "ghar pe mehmaan" desi comedy)
Built end-to-end at $0, FULLY ANIMATED this time (not pan-over-stills): story to Part-E spec (thesis hook "shaam ke paanch
baje ek phone aaya… ghar emergency mein", military-operation metaphor held throughout, Commander Mummy + forced-performer
child archetypes, 3 observation→absurd beats, quotable line "talent dikhao warna family ki izzat gayi", open loop = the
"bas aa rahe hain" wait paid at the end, comment-bait CTA) -> cloned voice (Chatterbox MPS, 111.4s, 19 lines) ->
Whisper (faster-whisper small) pronunciation check PASS -> 7 SD1.5 DreamShaper plates (silhouette/backlit/no-face framing
for cohesion + family-safe; regenerated s1+s3 which came out empty/masked) -> **DepthFlow 4K parallax per plate on the M4
GPU** (2376x4224 render for crop headroom, ~3.5 min for all 7) -> ffmpeg 2-pass composite (per-shot Ken-Burns crop-pan ON
TOP of DepthFlow parallax + per-scene grade + xfade crossfades + vignette + grain, then PIL caption PNG overlays + ducked
procedural mix) -> native 4K (2160x3840), qa_integrity PASS (**no freeze — DepthFlow + crop-pan clears freezedetect
n=-55dB:d=1.5 without the zoompan hack the meera build needed**). Staged to ~/yt-auto/hold/longpost-mehmaan/.
LEARNINGS (reusable):
- Grain (ffmpeg noise=alls=7:allf=t+u) on a 4K master BLOWS filesize to ~1GB (per-frame noise kills interframe
  compression). Fix: light `hqdn3d=1.5:1.5:6:6` + `-crf 22` re-encode -> 67MB, no visible loss at 4K. Prefer light grain
  (alls<=3) or none at 4K next time.
- Captions: a 2-way "best split" wrap CLIPS long narration sentences off both edges at 4K. Use greedy multi-line wrap +
  auto-shrink font, cap 3 lines, block centred ~y3080 (clear of the player UI). (caps.py)
- Cover: extract the frame from the CAPTION-FREE base.mp4 (pass1), not the final — else a burned-in caption ghosts through.
- The canvas/capture.mjs engine was NOT used (it can't host DepthFlow video + this ffmpeg has no libass); the ffmpeg-composite
  path (make_parallax.py -> caps.py -> gen_cues.py -> mix.py -> assemble.py, driven by build.sh) is the validated long-post route.
GAPS (next iter): still narrated-over-parallax, no viseme lip-sync; faces appear once each (woman s1, child s3) so no morph,
but still not an on-face consistent character via LoRA; 111s is ~20s over the ~90s sweet spot (completion risk on a cold
cohort) — fine for the story lane but trim to ~90s if retention data says so.
