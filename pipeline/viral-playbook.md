# Viral Playbook — addy_creates (data-driven)

> Built 2026-11-13 from a live competitor study. The daily build + `/post` should read this to
> pick the LANE + ARCHETYPE + HOOK before picking a topic. Pairs with `niche.md` (what we are) and
> `channel-mind.md` (hard rules). Honest-title + family-safe rules in `channel-mind.md` §1 still win
> over everything here.

## How this was measured
Ranked ~380 recent Shorts across 14 channels by **multiple over each channel's own median views**
(not raw views — that just ranks channel size). Method: `yt-viral` skill (`swipe.py`). Clean,
on-niche proxies: **DiscoverFact** (Hindi mystery/science, median 12k, top 13M), **HINDU STORIES**
(standalone mythology, median 3k), **SupercoolFact** (relatable animated comedy, median 2.3M, top
44M), benchmark **Zack D. Films** (median 6.25M). Noisy/off-niche and excluded from conclusions:
Mysterious Mind (English Pixar theories), Epic Tales Hindi (Telugu cinema), Mythika Yatra (AI school
skits), Pakdam Toons (dead, median 19).

## The one-line verdict
We are currently making the **low-ceiling version** of our lanes. Three fixes:
1. **Science: pivot "body-mechanics" → "mystery / what-if / true-but-shocking".** Same pipeline, 100×
   the ceiling. On a Hindi mystery channel, body-mechanic clips (`stubbing your toe` 0.3×, `Sun's
   birth` 0.3×) *lose*; `Dinosaurs still alive?` did **13M (1083×)**, `What if aliens contact` 646k,
   `Russia revealed Kailash Parvat's secret` 532k.
2. **Mythology: de-serialize.** Every serialized "Part/Trailer" clip underperformed (0.6–0.9×).
   Standalone curiosity hooks won: `Ravan's 8 last wishes` 4.6×, `When Kumbhkaran woke` 2.2×. Keep
   the Ramayan knowledge, ship it as **standalone hooks**, not Part 1→19.
3. **Comedy is the biggest untapped ceiling.** One recurring character + one everyday mishap + a
   one-line Hinglish caption = 11–44M (SupercoolFact's "Alex"). This is the couple-misunderstanding
   lane. Highest ceiling, hardest to build well — **pilot it, don't bet the sprint on it.**

Raw-views reality check: in *this* market the **science-mystery** lane has the highest *demonstrated
short-term* ceiling (millions). Mythology wins on **subscribers + evergreen + revenue**, not peak
views. So the 5-day slate blends both.

## The 6 archetypes + reusable hook templates
Use these as the hook formula. `*` marks the single stressed caption word.

| # | Archetype | Hook template (Hinglish) | Proof | Retention device |
|---|-----------|--------------------------|-------|------------------|
| 1 | **Rahasya reveal** | "[Big subject] ka *rahasya* — jo science/[authority] ab bata rahi hai" | Kailash 532k, Black Hole 256k | one secret, one payoff, loop |
| 2 | **What-if** | "Agar [cosmic/everyday event] ho jaaye *toh*?" | Aliens 646k; Zack hummingbird 23M | consequence chain to a twist |
| 3 | **Impossible-but-true** | "[Shocking TRUE claim] — aur ye *sach* hai" (chaunk jaoge, but real) | Dinosaurs 13M, hens-no-rooster 249k | disbelief → proof |
| 4 | **Curiosity list / count** | "[N] [things/people] jo [surprising] — aakhri tak *ruko*" | 8 Chiranjeevi topic; Ravan's 8 wishes 14k | "stay for #1 / the last one" |
| 5 | **"Why did X do Y"** | "[Deity/character] ne [surprising act] *kyun* kiya?" | Krishna 100 insults 4.5k | question held till the end |
| 6 | **Relatable one-liner comedy** | recurring character + one mishap + one-word caption + emoji, loopable | Alex 44M/35M/22M | instant relatability + loop |

**Shared retention spine of every winner:** open the curiosity gap in the first 1–2s (no slow
intro), deliver exactly one payoff, loop the last line back to the hook. Lists promise a "best/last"
payoff to hold watch-through — best single lever for retention + rewatch.

## Honest-title guardrail (do not break)
`channel-mind.md` §1.5 = honest titles, accurate + sourced, family-safe. So:
- Use "rahasya / sach / chaunk jaoge" ONLY when the payoff is genuinely surprising AND true.
- "What-if" must resolve to real science. "Impossible claim" must be a real, verifiable fact.
- Mythology stays reverent + story-first; never communal/political (note: `niche.md` still lists
  "no religion" — resolve that line now that mythology is an active lane; keep it devotional, not
  communal).

## Scored idea bank (ranked)
Scored 1–10 on: **Sdem** search/audience demand · **Vel** trend velocity · **Opp** opportunity
(= 10 − saturation) · **Fea** production feasibility in our 4K 3D + cloned-voice pipeline · **Mon**
monetization/long-term (evergreen, subs, series, RPM). Weighted: Sdem .25 / Vel .20 / Opp .15 /
Fea .20 / Mon .20. All are non-duplicates vs `used-topics.log`.

| Rk | Wtd | Arche | Idea | Sdem | Vel | Opp | Fea | Mon |
|----|-----|-------|------|------|-----|-----|-----|-----|
| 1 | 8.30 | B | 8 Chiranjeevi — jo aaj bhi zinda hain (immortals list) | 9 | 9 | 7 | 7 | 9 |
| 2 | 8.30 | B | Ravan ne marne se pehle Lakshman ko kya sikhaya? (3 lessons) | 9 | 8 | 7 | 8 | 9 |
| 3 | 8.15 | B | Ram Setu ka sach — kahani + science | 9 | 8 | 6 | 8 | 9 |
| 4 | 8.05 | B | Barbarik — sabse bada yodhha jo lada hi nahi (Khatu Shyam) | 8 | 9 | 7 | 7 | 9 |
| 5 | 8.05 | B | Karna ke 3 shraap — Mahabharat | 8 | 8 | 7 | 8 | 9 |
| 6 | 7.85 | B | Ashwatthama aaj bhi bhatak raha hai? (cursed immortal) | 8 | 9 | 7 | 7 | 8 |
| 7 | 7.85 | B | Krishna ki mrityu kaise hui? (the hunter's arrow) | 8 | 8 | 7 | 8 | 8 |
| 8 | 7.85 | B | Kumbhkaran 6 mahine kyun sota tha? (the boon mistake) | 8 | 8 | 7 | 8 | 8 |
| 9 | 7.80 | A | Agar tum black hole mein gir jaao toh? (spaghettification) | 9 | 9 | 5 | 8 | 7 |
| 10 | 7.80 | A | Insaan bina soye kitne din zinda? (max days + what happens) | 9 | 8 | 5 | 9 | 7 |
| 11 | 7.80 | A | Space mein helmet utaar do toh body ke saath kya hoga? | 9 | 9 | 5 | 8 | 7 |
| 12 | 7.80 | A | Agar Sun 5 minute gayab ho jaaye toh? | 9 | 9 | 5 | 8 | 7 |
| 13 | 7.70 | A | Samundar ki sabse gehri jagah mein kya hai? (Mariana Trench) | 8 | 8 | 6 | 8 | 8 |
| 14 | 7.65 | A | Dinosaur aaj bhi zinda hain? (honest answer: birds) | 9 | 8 | 4 | 9 | 7 |
| 15 | 7.60 | A | Roz tumhara body kitni baar cancer rok deta hai? (true) | 7 | 8 | 7 | 9 | 7 |
| 16 | 7.40 | B | Ravan ke 10 sir ka asli matlab (not 10 people) | 7 | 7 | 7 | 8 | 8 |
| 17 | 7.40 | B | Shiv ne Ganga ko jata mein kyun baandha? | 7 | 7 | 7 | 8 | 8 |
| 18 | 7.40 | A | Bermuda Triangle ka sach — science kya kehti hai | 9 | 7 | 5 | 8 | 7 |
| 19 | 7.35 | A | Earth ghoomna band kar de toh? | 8 | 8 | 5 | 8 | 7 |
| 20 | 7.30 | A | Marne ke baad dimaag kitni der kaam karta hai? | 8 | 8 | 6 | 8 | 6 |
| 21 | 7.10 | D | Neutron star ka ek chammach = ek pahaad ka weight | 8 | 7 | 6 | 8 | 6 |
| 22 | 7.00 | D | Tumhare body mein itna loha ki ek keel ban jaaye | 7 | 6 | 7 | 9 | 6 |
| 23 | 6.75 | D | Tumhari eye 1 crore colour dekhti hai par dimaag...? | 6 | 6 | 7 | 9 | 6 |
| 24 | 6.75 | D | Banana radioactive hai? (true + harmless) | 6 | 6 | 7 | 9 | 6 |
| 25 | 6.60 | C | Jab biwi maayke gayi — pati ki 'azadi' backfire | 8 | 9 | 4 | 5 | 6 |
| 26 | 6.60 | C | Salary aane ke din: pati vs biwi | 8 | 9 | 4 | 5 | 6 |
| 27 | 6.60 | C | Couple: 'Main moti lag rahi hoon kya?' — pati ka dilemma | 8 | 9 | 4 | 5 | 6 |
| 28 | 5.95 | C | Online order vs reality — couple reaction | 7 | 8 | 4 | 5 | 5 |

Archetype means (weighted): **B Mythology 7.92 · A Science-mystery 7.62 · D Fact 6.90 · C Comedy 6.44**
(C scores low only on *feasibility* — its raw ceiling is the highest of all).

## The 5-day sprint slate (blended for views + subs + revenue)
Front-load science-mystery for raw-view velocity; launch ONE mythology sub-series for subs/evergreen;
drop ONE comedy pilot to test the biggest ceiling. Cadence = pick what we can make at QUALITY; 2
strong/day beats 4 rushed (channel-mind §1.7: never ship a defective video to hit a schedule).

- **Day 1** — A7 *Black hole mein gir jaao toh?* (science-mystery, proven ceiling) · B2 *8 Chiranjeevi*
  (launches the "jo aaj bhi zinda hain" mini-series; best sub-magnet + showcase for the cinematic
  cloned voice with a shloka cold-open).
- **Day 2** — A1 *Sun 5 min gayab* · B4 *Kumbhkaran 6 mahine kyun soya*.
- **Day 3** — A10 *Space mein helmet utaar do* · B1 *Ravan ki aakhri seekh*.
- **Day 4** — A5 *Body roz cancer rok deta hai* (true biology, our science strength) · **C pilot**:
  *Jab biwi maayke gayi* (one couple-comedy test — measure vs our baseline before scaling).
- **Day 5** — A4 *Mariana Trench* · B7 *Barbarik* (second immortal-series beat; builds binge).

Review on Day 5: whichever lane beat our own median hardest → that becomes the Day-6+ default.

## The honest "make-this-week-in-our-voice" line
The cinematic cloned voice (Ajay-Raj shloka cold-open, measured pauses) is a *perfect* fit for
mythology curiosity hooks — that is our unfair advantage no facts-channel has. Lead the sub-growth
with mythology-as-standalone-hooks; use science-mystery for the view spikes; treat comedy as an R&D
bet, not the core. Ship it, or change it?
