# /long-post — $0 Animated Storytelling Pipeline (production companion to brain/15)

> Decided 2026-11-13 after reverse-engineering HardToonz/MJO (brain/15) + researching the free Mac toolchain.
> brain/15 = WHAT to write (viral DNA). THIS = HOW to produce it, fully animated, at ₹0 on the M4.
> Goal metric order: **quality → retention → views → subscribers → revenue.** Everything here serves retention + quality; money follows.

## Honest reality (set expectations)
- HardToonz & Make Joke Of are **NOT AI and NOT $0** — hand-rigged puppet cartoons by small teams on paid pro tools. No one reproduces that exact look solo-free.
- AI **video** generation (Wan/LTX/Hunyuan/CogVideoX) is **not viable on a 16GB M4** (even 64GB → ~82 min for 2s). Skip it.
- What IS achievable free here: a distinctive **stylized animated story** = AI still art + real **2.5D motion** + lip-sync + a **human voice**. Not HardToonz-identical, but a big, genuine jump over the current pan-over-stills look.

## Hardware budget (this Mac)
M4, 16GB unified, ~70GB free. venv `~/.faceless-shorts/venv`: torch 2.15 + diffusers 0.43, **MPS live**. SD1.5 fits; SDXL marginal; FLUX-dev needs 24GB. Keep models small.

## The pipeline (5 stages) — all $0, local, commercial-safe
1. **WRITE** — long-form story to brain/15 DNA: thesis hook (<3s, not a question), archetypes, observation→absurd beats, open loop, ≥1 quotable line, series/comment CTA.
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
   - Assemble in a copy of the **sohni-mahiwal** engine (`src/main.js` + `tools/capture.mjs`) + word-synced captions + **CC0 music** (Pixabay/Mixkit) + Freesound CC0 SFX, voice-ducked (`mix.py`). Render **native 4K** (rule #12), verify `ffprobe` width=2160.

## Commercial-safety (revenue is a goal) — AVOID
ElevenLabs (non-commercial + attribution), CapCut asset library (non-commercial), YT Audio Library for IG/FB cross-posts, Nano Banana (20 img/day cap), paid image-to-video free tiers (watermark/720p), **Depth-Anything Base/Large (CC-BY-NC)**. Kokoro + cloned own-voice + CC0 assets = safe.

## The skill
`/long-post` orchestrates stages 1–5 autonomously, builds + QAs, and **STOPS before publishing** (confirm-step: CLAUDE.md + Mistakes #6/#11). See `~/.claude/skills/long-post/SKILL.md`.

## Iteration log — 2026-11-13: first /long-post build (longpost-meera, couple misunderstanding)
Shipped end-to-end at $0: story (Part-E spec) -> cloned voice (Chatterbox, 54.7s) -> 7 SD1.5 DreamShaper silhouette plates -> DepthFlow 4K parallax per plate + a slow zoompan camera push -> PIL caption PNG overlays -> sad music + night/heartbeat cues (ducked) -> native 4K (2160x3840), integrity gate PASS. Staged to ~/yt-auto/hold/.
GAPS (for next iter): (1) no viseme lip-sync — it's narrated over 2.5D parallax, not talking-character animation; (2) character consistency was SIDESTEPPED via silhouette / backlit / from-behind / faces-hidden framing (no repeated clear faces) instead of LoRA/IP-Adapter — looks cohesive + family-safe, but isn't an on-face consistent character; (3) DepthFlow parallax alone was too subtle to pass freezedetect n=-55dB:d=1.5 — needed the zoompan push on top; (4) this ffmpeg build has NO libass, so captions are PIL-PNG overlays, not burned .ass.
NEXT: add viseme mouth-swap for one hero close-up; try a character LoRA for a consistent visible face; explore stronger DepthFlow motion presets so the push isn't needed.
