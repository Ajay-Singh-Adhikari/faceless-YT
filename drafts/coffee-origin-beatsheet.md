# Coffee Origin — Timestamped Beat-Sheet (reference-matched)

Blueprint for the Hyperframes build. Times are **planned** and lock to the actual narration once the voice is rendered (I'll re-time cuts to the waveform). Pacing mirrors the reference: **hook held ~3s → rapid 1.5–2.5s cutaways → longer payoff hold**.

## Global style spec
- **Aspect / rate:** 9:16, **native 4K (2160×3840)**, 24 fps (matches reference + channel rule).
- **Art style:** warm painterly **2D cartoon** — cinematic lighting, soft depth, god-ray shafts; Ghibli-meets-Western-animation, clean and uncluttered (the reference look, done "Apple-clean": generous negative space, no busy frames).
- **Consistent character:** *Kaldi* — young Ethiopian goat-herder, short curly hair, simple earth-tone tunic, wooden staff. Same face/outfit every shot (lock a character sheet before generating scenes).
- **Palette:** warm highland greens/golds (Ethiopia) → warm candle amber (aashram) → cool sea blue (voyage) → rich browns/brass (coffeehouse). One scene = one grade.
- **Motion (channel rule #11):** every shot has visible camera move AND subject motion — never a static frame. 2.5D parallax push-ins, slow pans, drifting light.
- **Voice:** Kokoro `hm_omega` (male, calm cinematic storyteller), Hinglish. **Music:** soft adventurous bed, builds into the "spread" beat (L9), settles on payoff. **Captions:** clean Hinglish, one `*yellow` word (toggle-off available to match the caption-less reference).
- **Motion-graphics system (Apple-clean):** thin SF-style type, spring eases, 1 accent (warm amber), numbers/labels pop with a soft scale+fade, never cover the subject.

## Pacing map
| Section | Time | Feel |
|---|---|---|
| Hook | 0.0–3.3 | held, curiosity (cup → goat) |
| Discovery | 3.3–21.5 | building, 2–3s cutaways |
| Spread | 21.5–38.0 | rhythm lifts, music builds, 2–2.5s |
| Meaning | 38.0–47.5 | montage, fast |
| Payoff | 47.5–60.0 | slow hold, loop back to goats |

## Shot-by-shot
| # | Time | Line | Visual (image-gen prompt, consistent style) | Camera / motion | On-screen text / graphic | SFX |
|---|---|---|---|---|---|---|
| 1 | 0.0–1.6 | L1 | Macro of a steaming modern coffee cup on a wooden table, warm morning light | slow push-in, steam drifts | **hook burned frame 1:** "ye sab ek *bakri se shuru hua" (small, clean, top) | soft café ambience, gentle riser |
| 2 | 1.6–3.3 | L1 | Hard whip to a goat silhouette on a green hill at dawn | quick whip-pan in | big clean counter **"~2,000,000,000 cups / day"** scales up then fades | whoosh on whip |
| 3 | 3.3–5.4 | L2 | Wide Ethiopian highlands, Kaldi walking with his goat herd, golden hour | slow drone-style push | location label **"Ethiopia"** fades in corner | wind, distant goat bleat |
| 4 | 5.4–7.5 | L2 | Mid shot of Kaldi (character lock), staff in hand, content | gentle parallax | name tag **"Kaldi"** soft pop | pastoral flute note |
| 5 | 7.5–9.0 | L3 | Goats clustered at a bush of bright red berries | push toward bush | caption `laal *berries` | leaves rustle |
| 6 | 9.0–10.5 | L3 | Macro: a goat mouth biting a red berry | fast macro punch-in | — | crisp bite/pop |
| 7 | 10.5–12.5 | L4 | Night: goats wide-eyed, jumping/energetic under stars | handheld bob, goats leap | — | playful bleats, light perc |
| 8 | 12.5–14.5 | L4 | Kaldi in the dark watching them, confused, firelight | slow dolly | caption `raat bhar *soyi nahi` | night crickets |
| 9 | 14.5–17.5 | L5 | Close-up Kaldi puzzled, a few berries in his open palm | push to palm | caption `hai *kya` + tiny "?" motes | thought-ting |
| 10 | 17.5–19.5 | L6 | Kaldi bites a berry, eyes widen (reference-style reaction close-up) | snap push on eyes | — | bite, bright sparkle rise |
| 11 | 19.5–21.5 | L6 | His POV: world looks brighter/alive, light blooms | bloom + subtle shake | caption `pehli baar *taazgi` | shimmer swell |
| 12 | 21.5–23.8 | L7 | Stone aashram at dusk; a sant receives the berries from a traveler | slow push to door | label **"Yemen · ~600 yrs later"** soft | low drone, soft bell |
| 13 | 23.8–25.5 | L7 | Hands dropping berries into a pot of water over fire | macro, steam curls | caption `*garam paani` | water bubbling |
| 14 | 25.5–28.5 | L8 | Sant awake in long night prayer, candle rows, cup beside | very slow push | caption `*aankh na lage` | soft chant hum |
| 15 | 28.5–31.0 | L9 | Old map; a glowing route line draws from Ethiopia → Yemen → Arabia | animated route draw | **animated route** + labels (map UI, Apple-clean) | **music lifts**, paper/whoosh |
| 16 | 31.0–33.3 | L9 | Wooden dhow boat crossing the sea with sacks of beans | parallax sail, waves | caption `*samundar paar` | sea, sail flap |
| 17 | 33.3–35.6 | L10 | Bustling Arabian coffeehouse exterior, lantern glow, crowd | push through arch | label **"schools of the wise"** fades | crowd murmur swells |
| 18 | 35.6–38.0 | L10 | Interior: people sipping from small cups, warm brass tones | slow pan across room | caption `*gyaan ke adde` | cups clink, chatter |
| 19 | 38.0–40.5 | L11 | Two merchants talking/trading over coffee; ideas spark | push to gesture | tiny spark/idea icons pop (clean) | lively murmur |
| 20 | 40.5–42.5 | L11 | Overhead of the busy room, many conversations | slow top-down drift | caption `nayi *soch` | layered chatter |
| 21 | 42.5–45.0 | L12 | A single red berry center-frame; world map behind lights up city by city | berry holds, map ignites | **world map** points light up (Apple-clean) | rising shimmer, soft booms |
| 22 | 45.0–47.5 | L12 | Fast montage flashes: harvest → roast → grind → pour | 4 quick 0.4s flashes | caption `*itihaas badla` | rhythmic ticks |
| 23 | 47.5–51.0 | L13 | Modern hands wrap around a warm cup (payoff, held) | very slow push, steam | caption `uski *kahani` | warm café hush |
| 24 | 51.0–54.5 | L13 | **Match-cut:** steam/cup dissolves back to the dawn goats on the hill (loop) | dissolve, gentle pan | caption `naachti *bakriyon` | flute reprise |
| 25 | 54.5–60.0 | outro | Cup + tiny goat motif, clean end card | hold, slow fade to loop frame | **CTA (caption only, not spoken):** "Aur kis cheez ki kahani jaanni hai? 👇" + channel mark | music settle, soft outro |

## Transitions & sound design (reference-matched)
- **Hard cuts on the beat** everywhere except two **match-cuts** (cup↔goat at #24, and the whip at #1→2). No wipes/spins — energy comes from rhythm, like the reference.
- Music bed runs the **whole 60s** (reference had zero silence gaps); **duck −8 to −10 dB under the voice**; build riser into #15 (spread), settle on #23.
- SFX accents: whoosh on every hard cut, bite/pop, water bubble, crowd swell, map paper-whoosh, soft "ding" on each text pop.

## QA rules (block staging if any fail — channel §2)
- **No prop/graphic/caption ever over the character's face** or the key subject (channel rule #11; the user's "nothing over my content" rule, applied to the character).
- **Motion check:** every shot's frames visibly differ (no "photo" shots).
- **Pronunciation check:** Whisper-transcribe narration; every `say` word reads correctly (Kaldi, berries, Yemen, prarthana, bakriyan).
- **Playback integrity:** `qa_integrity.sh` on the final (no frozen tail / silence / truncation).
- **Exposure:** no blown-white or crushed-black frames.
- **Cover:** non-black, text-forward (≤3 words), hook burned on frame 1.
- **Public wording:** no "AI"/"faceless" anywhere visible; honest title; legend framed as legend.

## Build pipeline (next phase, on your OK)
1. Lock Kaldi character sheet + scene style → generate the ~20 scene images (consistent style/character).
2. Render `hm_omega` Hinglish narration (Kokoro) → Whisper check → lock cut times to waveform.
3. Compose in **Hyperframes**: each scene as a 2.5D parallax layer with its camera move; add Apple-clean text/map/counter motion graphics per the table.
4. Music bed + SFX, duck under VO; add clean Hinglish captions (or off).
5. Render native 4K → `qa_integrity.sh` + motion/exposure/face QA → text-forward cover.
6. Stage in `drafts/` for your review. **No publish/schedule without your explicit "post it now."**
