---
format: 1080x1920
duration: 52s
message: "Space mein helmet utaarne pe tum phatte nahi — par sach usse bhi darawna hai"
arc: Hook → Myth-bust → What really happens (worked example on one astronaut) → Payoff/loop
audience: Hindi/Hinglish Shorts viewers, science-mystery + what-if lane (addy_creates)
mode: autonomous
style: Apple-clean motion graphics — deep-space bg, one focal element, SF-style type, restrained eases, transitions with a cause
render: author 1080x1920, deliver native 4K via `--resolution portrait-4k` (2160x3840)
---

# Visual system (applies to every frame)

- **Canvas** 1080×1920. Keep subject + all text inside the **168–1330 px** action band; captions at the band bottom (~1180 px). Nothing in top 168 px or under the right action rail.
- **Palette:** bg `#06070D` with a soft radial glow `#0E1430`; ink `#F4F7FF`; **accent cyan `#5EE7FF`** (facts), **amber `#FFB020`** (caution), **red `#FF4D4D`** (the one danger — lungs). One accent word per caption line.
- **Type:** bundled SF-like sans (Inter/Poppins). Hero words 8–12% frame height; quiet lines 3–4%. Captions: bold pill, one `*highlighted` word.
- **Living motion:** a slow star-field parallax drifting 3–4°/s behind everything (continuous, never a loop stutter). The astronaut floats with a gentle idle (acting, not a pulse).
- **Motion craft:** arrivals land on long tails (`expo.out`/`power4.out`) and then hold **dead still**; exits 40–50% shorter, blur-out. Overlap next element at 30–50%. `data-motion-blur="on"` on the root for fast 2D movers.
- **Captions:** word lands on its anchor time from `transcript.json` (word-synced); soft key-tick per word under the bed.

---

## Frame 1 — Hook (myth-bust)
- src: compositions/01-hook.html
- duration: 4s
- transition_in: cut
- status: outline
- voiceover: "Space mein helmet utaar do — tum phatoge nahi. Par jo hoga, wo filmon se bhi darawna hai."
- reads: astronaut + Earth limb already on screen, frame 0 (0.0-0.3s); hero line "HELMET UTAARO 🪖" lands (0.3-1.4s); "tum *PHATOGE NAHI*" strikes in, PHATOGE in cyan (1.4-2.6s); "par jo hoga, usse *darawna*…" caption (2.6-4.0s)
- sound: low space ambience bed enters strong; soft whoosh as astronaut settles; tick on each caption word
- B-roll/visual: vector astronaut (clean flat + subtle rim-light) floating against a star-field; thin cyan Earth limb lower-left; NO explosion — deliberately calm, contradicting the movie myth.

Frame 0 is the thumbnail: astronaut + the bold claim already up. Open cold on the myth-bust — this is the thesis the whole short pays off.

## Frame 2 — The movie myth, struck through
- src: compositions/02-myth.html
- duration: 4s
- transition_in: whip (0.2s horizontal smear from Frame 1)
- status: outline
- voiceover: "Filmein dikhati hain insaan gubbare jaisa phat jaata hai. Sach? Bilkul nahi."
- reads: a film-still vignette "movies 🎬" + a body-swells-and-💥 icon builds (0.2-1.6s); big red **struck-through** "PHAT JAATA HAI" (1.6-2.8s); "Sach? *Nahi*" stamps over it in cyan (2.8-4.0s)
- sound: whoosh on the whip-in; a dull "wrong-answer" thud (3-6 dB over bed) on the strike-through
- B-roll/visual: the "myth → turned over" shape (explainer.md) — the wrong idea printed, a red line drawn through it, the correct idea printed over.

The myth, named and killed, so the real science has room to land.

## Frame 3 — Vacuum = pressure zero → ebullism
- src: compositions/03-ebullism.html
- duration: 7s
- transition_in: object-becomes-world (the astronaut's helmet-ring grows past frame, becomes this scene)
- status: outline
- voiceover: "Vacuum mein pressure zero. Tumhari jeebh aur aankhon ka paani ubalne lagta hai — bina kisi garmi ke."
- reads: a pressure gauge sweeps to **0** and a "0 kPa" chip pops (0.3-1.8s); cut to astronaut face close-up; on "jeebh" tiny vapour bubbles rise from the tongue (2.0-4.0s); "aankhon ka paani *ubalta*" label on the eye (4.0-5.6s); quiet line "garmi ke bina — sirf pressure" (5.6-7.0s)
- sound: a soft descending tone as the gauge drops to 0 (a real on-screen action); pop on the "0 kPa" chip; faint bubbling tick layered low on "ubalta"
- B-roll/visual: one diagram that grows — gauge → face → labelled bubbles. Build each part as it is named; never the whole diagram at once.

The counter-intuitive truth: water boils with no heat, because pressure, not temperature, is the trigger.

## Frame 4 — Body swells, skin holds
- src: compositions/04-swell.html
- duration: 6s
- transition_in: blur-swap on one stage
- status: outline
- voiceover: "Body thodi phoolti hai, par tumhari skin itni mazboot hai ki tum phatte nahi."
- reads: astronaut silhouette slowly swells ~1.0→1.3× (0.3-2.6s); a cyan "~2× volume, but intact" caliper annotation (2.0-3.6s); "skin = strong pressure suit" label (3.6-5.0s); hold on "phatte *NAHI*" (5.0-6.0s)
- sound: a low stretch/creak on the swell (eases both ways); pop on the caliper number
- B-roll/visual: continuous transformation — the same silhouette morphs; the caliper measures it. No cut mid-swell.

Pays off the hook's promise with the reason: the circulatory system + skin hold the pressure.

## Frame 5 — THE one real danger: don't hold your breath  (PEAK)
- src: compositions/05-lungs.html
- duration: 8s
- transition_in: dip-cut (outgoing darkens ~40% for 3 frames, then hard cut) — signals the turn to danger
- status: outline
- voiceover: "Sabse badi galti? Saans rokna. Andar ki hawa phailegi aur phephde phaad degi. Hawa nikaalte raho."
- reads: red alert chip "GALTI #1" punches in (0.2-1.2s); x-ray lungs appear, air inside expands + glows red (1.4-3.6s) → **riser builds here**; impact on "phephde *PHAAD*" as the lungs flash red (3.6-4.2s, the one riser→impact of the film); then relief — a calm green "exhale →" arrow, "hawa *nikaalte* raho" (4.4-7.0s); hold (7.0-8.0s)
- sound: a **riser into a single impact** on "PHAAD" (the one big hit of the whole short, ~6 dB over bed) + screen-shake 2px; the bed drops out for 2 frames at impact, then the calm exhale cue (soft airy whoosh) on the green arrow
- B-roll/visual: x-ray chest, expanding lungs; the only red moment; resolves to the safe action (exhale). This is the retention peak + the actual survival tip.

The counterintuitive survival rule — the emotional + informational high point.

## Frame 6 — You do NOT freeze instantly
- src: compositions/06-cold.html
- duration: 6s
- transition_in: colour-flood (bg cools to deep blue while the astronaut stays)
- status: outline
- voiceover: "Aur turant barf ban jaoge? Nahi. Vacuum mein garmi nikalne mein time lagta hai."
- reads: frost crystals start to form then **stop/shatter** on "Nahi" (0.4-2.2s); a thermometer barely moves + "slow radiation only" label (2.4-4.2s); quiet line "vacuum = insulator" (4.2-6.0s)
- sound: a brittle ice-crackle that cuts off sharply on "Nahi"; soft tick on the label
- B-roll/visual: another myth turned over (instant-freeze), shown by frost that fails to take hold.

Second movie myth killed; keeps the "true-but-shocking" momentum.

## Frame 7 — The clock: 15 seconds → 2 minutes
- src: compositions/07-timeline.html
- duration: 9s
- transition_in: carry-across (the thermometer shrinks and lands as the first tick of a timeline)
- status: outline
- voiceover: "Kareeb 15 second hosh. Phir behoshi. Oxygen ke bina, do minute mein... khel khatam."
- reads: a horizontal time bar builds; "15s — hosh" tick pops (0.3-2.2s); bar dims to "behoshi" (2.4-4.2s); "~2 min — oxygen khatam" end tick, bar turns red (4.4-7.0s); beat of silence then "khel khatam" lands small + still (7.0-9.0s)
- sound: a soft metronome tick per segment; the bed thins toward the end; a low sub-drop on "khatam" (restrained, not a jumpscare — family-safe)
- B-roll/visual: steps-in-order shape — a clean growing timeline, one segment per named beat. Numbers trace to the sources.

The consequence chain resolves; the stakes are set for the payoff.

## Frame 8 — Payoff + loop back to the hook
- src: compositions/08-payoff.html
- duration: 5s
- transition_in: object-becomes-world (the red timeline tick grows into the helmet visor)
- status: outline
- voiceover: "Toh agli baar space mein — helmet kabhi mat utaarna."
- reads: astronaut back on screen, calmly latching the helmet (0.3-2.0s); hero line "HELMET *MAT* UTAARNA" lands dead still (2.0-3.6s); the frame visually rhymes with Frame 1 so a loop cut feels intentional (3.6-5.0s)
- sound: the bed resolves on a bar line; a soft click as the helmet latches (a real on-screen action); gentle up-lift to close
- B-roll/visual: mirror of the hook (astronaut + Earth limb) — closes the loop.

The last line loops back to the opening claim — rewatch bait.

## Frame 9 — End card / CTA
- src: compositions/09-endcard.html
- duration: 3s
- transition_in: blur-swap
- status: outline
- voiceover: (none)
- reads: "@addy_creates" handle pill lands (0.2-1.2s); "Space facts — follow for more" quiet line (1.2-2.4s); hold (2.4-3.0s)
- sound: bed fades out under the card on a bar line
- B-roll/visual: clean addy_creates end card — original branding, NO Kumaoni Chaliya anything.

---

# Build order (next steps)
1. Set root to 1080×1920, 30 fps; add star-field bg composition + `data-motion-blur="on"`.
2. Generate VO (`npx hyperframes tts`, Kokoro `hm_omega`, from SCRIPT.md `say` column) → `assets/audio/vo.m4a`.
3. `npx hyperframes transcribe` → `transcript.json` for word-synced caption timing.
4. Build 9 frame compositions (vector/SVG — Apple-clean; no external images needed).
5. Music: CC0 cinematic-space bed (Pixabay/Mixkit) → `assets/audio/bed.m4a`; SFX via bundled/Openverse. Mix: bed ~0.14 under VO, one riser→impact at Frame 5.
6. `npm run check` → fix; `snapshot --review`; preview; then render `--resolution portrait-4k`.
7. QA: ffprobe width=2160, audio present + hits aligned, non-black cover. Then show → post on OK.
