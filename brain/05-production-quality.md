# 5 · Video Production & Quality Settings

## Engine — there are now TWO (know which you're using)
The `faceless-shorts` skill (`~/.claude/skills/faceless-shorts`) renders in code: canvas + headless Chrome, local
Kokoro voice (or the own-voice clone, see below), local Whisper word-timing, numpy sound → MP4. No paid AI credits.
- **Engine A — code-drawn 3D "clay"** (`styles/deep-dive/example/src/**`: `engine.js`, `human.js`, `sets.js`, `shots.js`).
  What `pipeline/prompt.md` §3 and `/post` currently default to. Capable, but `pipeline/engine-quality-loop.md` found it
  has a **hard ceiling** (can't reach a painterly/photoreal look).
- **Engine B — AI-plate 2.5D compositor** (`~/faceless-shorts/sohni-mahiwal/src/main.js`, `wet-wrinkle`): SD1.5
  DreamShaper plates (`gen_plates.py`) + Ken-Burns + per-scene grade + grain + fog/rain. **Better-looking path** — the
  quality loop's verdict: *"reference quality = generated art + motion/sound craft, not pure code."* Already spreading into
  the science lane (`wet-wrinkle`). **But** it regressed three things Engine A did right — captions, cut rhythm, loop —
  and the automated pipeline isn't wired to it yet. Finishing Engine B is the medium-term quality direction (see roadmap).

## Styles (pick per topic)
- **Deep Dive 3D** (primary) — sculpted 3D people, glowing x-ray body, macro journeys inside. Body/science "kya hota hai".
- **Inside Out** — flat 2D x-ray explainer, lighter/faster topics.
- (Night File, Stick Story, Paper Atlas, Tall Tale available but off-niche for now.)

## Specs
- Vertical 9:16, **2160×3840 (native 4K)**, 24 fps, **< 60 s** (target 52–57s). Keep final file reasonable for upload.
- **Everything is native 4K from 2026-11-11 (CLAUDE.md + channel-mind #12).** 1080p is a defect.

## Render — NATIVE 4K on the M4 GPU (this Mac HAS a GPU; the old "no GPU" note was wrong)
```
QS='&res=2&aa=1&shadow=2048&out=2' FPS=24 node tools/capture.mjs video renders/final.mp4
```
- **OMIT `SOFTWARE_GL`** — the M4 renders via Metal in ~3–4 min/part. `SOFTWARE_GL` forces the slow CPU path (hours) and
  was the basis of the obsolete "true 4K isn't practical" guidance — **ignore that; it caused the 1080p regression (#12).**
- Needs `src/main.js` with `?out` support (`pipeline/patch4k.py <project>` adds it to older projects).
- **Verify width = 2160** on every render:
  `ffprobe -v error -select_streams v:0 -show_entries stream=width -of default=nw=1:nk=1 F | head -1`
  (NOT `-of csv=p=0` — it prints `2160,` with a trailing comma and fails a correct 4K file; see #12).
- Covers are scaled to **1080×1920** (2 MB thumbnail limit).
- Only **upscale** (`finish_hq.sh … 2160`) when native is impossible (2D style, or the project was already deleted).

## Cinematic = MOTION (mandatory — see Mistake #3). Resolution ≠ cinematic.
A sharp but still video looks like a photo ("garbage", user 0/10). Every shot must MOVE:
- **Camera moves in every shot** — a real push-in, orbit, tilt or dolly, big enough to see across the shot (not a 2–3 cm
  micro-move). Parallax sells depth.
- **The subject acts** — the character does something each beat (bites, winces, grabs forehead, reacts), not a fixed pose.
  Structures animate clearly (constrict/dilate, signal travels, glow pulses).
- **Cut every 1.5–3.5 s** — never hold one framing for 4–5 s. (Engine B watch-out: `buildShots` groups lines sharing a
  plate into one long Ken-Burns hold — add a per-line punch-in so the picture still changes every 1.5–3.5s. Roadmap P5.)
- **Never park a prop over the character's face** (the ice-cream scoop read as a smeared photo). Keep the face visible.
- **Expose for the structure** — x-ray/abstract shapes must read as *shapes*, never blown to white or crushed to black.

## QA (mandatory, before staging) — see validation in `../pipeline/channel-mind.md` §2
- Read the contact sheet (`node tools/capture.mjs sheet review/all.jpg 1 10`); every frame must make sense and match the
  narration; captions 1–3 words, one yellow, correct spelling, on the right word.
- **Motion check** — consecutive frames of the SAME shot must visibly differ. (Upgrade: make this a *programmatic* pixel-
  delta gate, not an eyeball check — roadmap P8.)
- **Exposure check** — no blown-white / crushed-black frames.
- **Pronunciation check** — transcribe `data/narration.wav` with Whisper; key terms must be the intended words
  (no चींक→"cheenk"); fix `say` spelling + re-voice if wrong.
- **Playback-integrity** — `bash ../pipeline/qa_integrity.sh <final.mp4>` must PASS (no frozen tail / silence / truncation).
- **Width = 2160**, **< 60 s**, cover attached + non-black, Hinglish language/voice, no "AI"/"faceless" wording.

---

## Engine upgrade roadmap (from the 2026-11-13 engine audit)
Ranked by impact-per-effort. All $0. The fastest "stops the scroll" combo is **P1+P2+P3+P6** (first-second + real voice +
loop); the fastest "looks like the references" path is **finishing Engine B** (P4 captions, P5 pacing, then P12 parallax)
rather than polishing Engine A. **The #1 bottleneck is narration (P2) — and the fix is already built.**

| # | Enhancement | Lever | Effort | Where |
|---|---|---|---|---|
| **P1** | Kill the opening black fade — open on the hook frame (frame 0 ≠ black) | Hook/retention | **S** | `deep-dive/example/src/main.js:23-24`; Engine B `sohni-mahiwal/src/main.js:195` |
| **P2** | **Wire the already-built own-voice clone** as a drop-in for story/emotional content | Narration (THE bottleneck) | **S–M** | `~/.faceless-shorts/voiceclone/voice_clone.py` (writes `data/narration.wav`+`lines.json` in the pipeline's format); add a `"voice":"clone"` switch to `prompt.md` §3 + `/post` |
| **P3** | Loop the ending — no fade-to-black; last frame echoes shot 1 | Loopability | **S** | same `main.js` files |
| **P4** | Port word-synced yellow captions into Engine B | Captions/identity | **M** | copy `core/captions.js`+`timing.js` `Wd()` into `sohni-mahiwal/src/main.js` (replaces primitive `subtitle()`) |
| **P5** | Fix Engine B cut rhythm (1 plate ≠ 7–9s hold) | Pacing | **S–M** | `sohni-mahiwal/src/main.js:61 buildShots()` — new shot per line, add in-plate punch-in |
| **P6** | Persistent 1.5s hook title-card on frame 1 | Hook | **S** | reuse `look2d.js pill()` in the compositor/shots |
| **P7** | LUFS-normalize the master to −14 LUFS | Audio punch | **S** | ffmpeg `loudnorm=I=-14:TP=-1:LRA=11` after `tools/mix.py` |
| **P8** | Guaranteed-motion camera helper + programmatic motion gate in QA | Motion | **M** | `shots.js` helper + contact-sheet pixel-delta check |
| **P9** | Render a *designed* cover (hook text), not a frame grab | Thumbnail/CTR | **M** | already partly done via `pipeline/make_cover.py` (see #15 packaging); add a dedicated cover shot |
| **P10** | Emotional music beds (`sad`/`epic`) + a riser before the twist | Audio/retention | **M** | `tools/mix.py` (only `bed`+`tension` exist today) |
| **P11** | ✅ Reconcile this doc's stale GPU/4K guidance | Hygiene | **S** | done in this rewrite |
| **P12** | Parallax multi-layer plates; character consistency (fixed seed/LoRA); higher-res (SDXL) plates | Motion/craft | **L** | Engine B / `gen_plates.py` |

**The narration fix, in detail (P2 — do this first):** Kokoro has one fixed emotion and cannot act a line (Mistake #14,
OPEN — *"felt like reading a book… wtf is this"*). The own-voice clone is **already a finished drop-in**:
`~/.faceless-shorts/voiceclone/voice_clone.py` reads the project's `script.json`, speaks each line's `say`, and writes
`data/narration.wav` + `data/lines.json` in the exact format `words.py`/the pipeline expects (per-line generation even
gives exact cut times + natural pauses). Chatterbox Multilingual (MIT = commercial-safe) is installed in the voiceclone
venv; the reference sample is `samples/ref_roopkund.wav`. **Minimum fix:** add a voice-engine switch (`voice_clone.py`
for story/emotional topics, keep Kokoro for calm science), tune the three knobs per mood (`exaggeration`, `cfg_weight`,
`temperature` — `voice_clone.py:43`), and QA that `narration.wav` < 60s. No new models, no money, no new architecture.
