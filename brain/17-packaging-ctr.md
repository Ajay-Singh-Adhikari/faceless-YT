# 17 — Packaging & CTR Engine (titles · covers · hook-frames)

> Canonical. The daily build applies the operational mirror `../pipeline/packaging.md` to EVERY
> video; per-series ready packaging lives in `../pipeline/ramayan-packaging.md`. Goal of this doc:
> turn every upload into a click + a watch + a follow. Built 2026-11-13 from live niche research.
> Scope: addy_creates faceless Hinglish Shorts (science "kya hota hai" + the Ramayan series).
>
> **Companion to:** #15 viral-storytelling-playbook (story/comedy DNA + writing laws), #16
> competitive-intel (who wins at scale), `channel-mind.md` §6 (retention engine), and the sprint in
> `../pipeline/5-day-viral-plan.md` + `../pipeline/viral-playbook.md`. Those cover retention, format
> and topic selection; THIS covers the click + the binge. Packaging a weak video won't save it —
> package a video that already passes §6/#15.

---

## 0. The Shorts reality (why we don't copy long-form thumbnail advice)

A long-form video is sold by a **thumbnail**. A Short is sold by **four** surfaces, and the cover is
only one of them. We package all four:

1. **The first 1 second of video** — in the Shorts/Reels FEED there is *no* thumbnail; the video
   just plays. The opening frame + the on-screen hook text IS the thumbnail. This is lever #1.
2. **The title text** — shown as an overlay in the feed and in search; it is the promise.
3. **The cover image** — shown on the profile grid, the channel's Shorts/Reels tab, search, and
   "suggested". It drives **binge + subscribe** (someone who likes one taps the grid). This is where
   `make_cover.py` earns its keep.
4. **The description + first pinned comment + hashtags** — discovery + the one action (comment/follow).

Retention (did they finish + rewatch) is what the algorithm actually rewards, so packaging must not
over-promise — an honest hook that the video pays off beats a bait hook that tanks retention. This is
also Hard Rule #5 (honest titles). A lie gets the click and loses the channel.

---

## 1. What is working in the niche (live research, 2026-11-13)

Sampled the Hindi mythology/Ramayan field (YouTube results + the broader Hindu-mythology Shorts
space). Top reference points: *Ramayan – The Epic Animation* (8.3M), *Gurudev Odisha 3D* Ramayan
(242k, 1 mo), *LaadSaab* "**SITA HARAN 😱 | Ravana's Biggest Mistake!**" (3D animation), *Uljhan
Suljhan* (global top-50 religious channel, Krishna shorts 86M+), plus the viral single-fact Hanuman
shorts ("आखिर हनुमान जी ने क्यों लगाया पूरे शरीर पर सिंदूर 😱🙏").

**Visual formula (covers) that repeats:**
- A **single character** dominant, usually a **tight face/upper-body**, dramatic expression (not a
  wide scene). Divine figures carry a **halo / glow / aura**; villains are dark + red-lit.
- **High-saturation warm palette** — saffron, gold, deep red, with a divine-blue glow accent; dark
  background for contrast. Rarely pastel.
- **2–3 words of huge text**, Devanagari or bold Roman, heavy outline/shadow, one word colored
  (usually gold/red). The moment-name, not a sentence.
- A **badge**: part number / "सम्पूर्ण रामायण" / episode tag — signals a series to binge.
- Shock/awe punctuation: **😱 🙏 🔥**, an arrow or a glow pointing at the key object (bow, fire, deer).

**Emotional cues it triggers:** *awe + devotion* ("Jai Shri Ram" belonging), *curiosity gap* ("why
did he…", "biggest mistake"), *dread/drama* (abduction, betrayal, war), *reverence* (halo, chant).
For our audience the strongest combo = **a known sacred moment + a curiosity gap on the detail**.

**Title patterns that repeat:**
- **Bilingual**: a Devanagari phrase `|` an English phrase (doubles the surface: "SITA HARAN | Ravana's Biggest Mistake!").
- **Moment-name front-loaded** in caps/bold, then the hook ("… Biggest Mistake", "… ka Rahasya").
- **Question / curiosity hooks**: "आखिर … क्यों", "क्या हुआ जब …", "… kaise".
- **A concrete noun/number/name** beats adjectives (Ravan, Sita, 14 saal, Ek teer).
- **Series marker**: "Part N", "सम्पूर्ण रामायण", "भाग N".
- Devotional **keyword tail** for search + belonging: Shri Ram, Jai Shri Ram, Ramayan, Hanuman.

### Real Shorts view data (sampled 2026-11-13) — the honest ceiling + the breakout levers
Pulled actual Hindi Ramayan **Shorts** (not movies) with view counts:
- **Mega-hits (14M–88M)** are NOT retellings — they are **devotional/emotional** ("एक राम भक्त की कहानी
  🚩🙏 जय श्री राम" ≈ **88M**; "Story of a Ram devotee" 14M; "Ramayan Story 🙏 Akshay Nagwadiya" 51M) and
  **curiosity/mystery** ("रामायण काल का अनसुना रहस्य 😳" ≈ **10M**; "सितायण 🤔" 41M; controversy "रामायण और
  महाभारत दोनों झूठे हैं 😱" 1.3M).
- **Single dramatic MOMENT** shorts do millions ("शूर्पणखा का घमंड टूटा 🚩" 2.1M; "Shri Ram ne kiya rakshas
  ka vadh" 2.8M; "यही पर जटायू ने माँ सीता को बचाया था 🚩♥️" 6.6M).
- **Our EXACT format** — a 3D-animated Ramayan **भाग-series retelling** — sits at **~19k–59k**
  ("रामायण कथा भाग 11 … Jatayu Moksha 😢 | Ramayan 3D Animation" = 19k, 10 days; "राम-लक्ष्मण घायल… हनुमान
  पर्वत उठा लाए" 59k). **This is the honest ceiling of straight retelling.**

**Strategic consequence (drives our packaging + what to film):**
1. **Package each part as ONE emotional or curiosity MOMENT, not "Part N of a summary."** The title/cover
   sells the single most shocking/moving/devotional beat (Ghamand toota, Jatayu moksha 😢, dhanush toota).
2. **Emotion + curiosity emoji are genre signals, not clickbait** — every mega-hit carries 🚩🙏😱😢🤔. Use
   1–2, honestly (😱 only on a genuinely lesser-known detail; 😢 only on a real tragic beat). Hard Rule #5
   (honest) still holds — no bait, the video pays it off.
3. **The devotional/"Jai Shri Ram" belonging lane (88M, 14M) is a separate growth lever** — worth piloting
   a short emotional "Ram bhakt" / aarti-moment piece alongside the series, not only chronological katha.
4. Keep the **भाग badge** (binge/subscribe) but let the **title lead with the moment**, not the number.

> Our constraint vs. the niche: **our 3D figures are faceless** (series spec `face:false`). We can't
> sell a face close-up. So **text + a dramatic silhouette/moment + glow + brand color** carry our
> cover. Text-forward is not a compromise for us — it's the correct design for this art style.

---

## 2. Title formula

**Shape:** `<front-loaded dramatic moment with a concrete noun/number>` — honest, romanized Hinglish
(our house style, e.g. "Chheenk Rok Li Toh … Kya Hota Hai?"). Lint every title with
`~/.claude/skills/yt-package/title.py` and keep ones that score **90+**.

Rules the lint enforces (and why they matter here):
- **A number/name/date beats every adjective.** Use honest ones only: canonical facts (14 saal
  vanvaas, 2 vardaan, 4 bhai) or honest dramatizations (1 haath, 1 pal, 1 teer). **Never invent a
  statistic** (no "5000 raja" — that's a fabricated count; Hard Rule / `channel-mind` script rule).
- **≤ 60 chars** (desktop cut) ideally **≤ ~45**; front-load the subject so a mobile cut still reads.
- **≤ 2 ALL-CAPS Latin words**; no vague hype words (amazing/insane/secret/ultimate/best/complete).
- **1–2 emotion/curiosity emoji** (🚩🙏😱😢🤔) — the data shows every 10M–88M mythology Short carries them;
  they're genre signals, not clickbait. Use honestly: 😱 only for a genuinely lesser-known detail, 😢 only
  for a real tragic beat, 🚩🙏 for devotional moments. (title.py ignores emoji — add them after linting.)
- **No "AI"/"faceless"** anywhere (Hard Rule #4). **No bait** — the video must pay the title off.
- **Title ≠ cover text.** They are one unit; the cover says what the title does NOT (different words).

**Templates (fill the moment in):**
- `Jis <X> Ko <impossible>, <who> Ne <did it>` — "Jis dhanush ko koi utha na saka, Ram ne toda"
- `<Number> <noun> ne <big consequence>` — "Kaikeyi ke 2 vardaan ne Ayodhya ujaad di"
- `<Who> ne <shocking act> — <why/twist>` — honest curiosity.
- `Jis din <event>` / `<event> ke baad kya hua` — emotional beats (Ayodhya vilaap).
- `<Thing> kaise/kyun <happens>?` — the science lane's native question hook.

Write 10, score, keep the top 2–3; see `ramayan-packaging.md` for the scored backlog winners.

---

## 3. The on-screen hook-frame (lever #1 — the real "thumbnail")

The first **~1.0 s** must earn the next 3 s. Bake into the script/shots:
- **Frame 0 is NOT black.** The video fades from black → the feed sees black for the first beat and
  scrolls. Open on a visible, high-contrast shot (or hold a bright title card) from frame 0. (This is
  also why the cover must never be `t=0` — Mistake #5.)
- **Burn the hook as big on-screen text in the first second** — the spoken hook as 2–4 bold words,
  same promise as the title but *different words* (e.g. title "…Kya Hota Hai?", on-screen "ANDAR YE
  HOTA HAI"). Most top Hindi shorts show a text hook at 0 s.
- **Motion from frame 1** (Mistake #3): a push/orbit or the subject acting — never a still open.
- **Open loop:** the hook promises a payoff that only lands at the end, so they watch through + rewatch.

---

## 4. The cover formula  →  `pipeline/make_cover.py`

Text-forward cover, 1080×1920, composed by headless Chrome (correct Devanagari shaping; PIL can't
shape Hindi). It bakes in:
- **Headline ≤ 3 words**, the dramatic moment, auto-fit, heavy shadow/stroke for feed-size legibility;
  one word accent-colored (`*stars*`). **Accent = gold** for mythology/Ramayan (genre color, best CTR
  with a devotional audience), **= rose** (brand Rose Neon) for the science lane.
- **Badge** pill (Rose Neon gradient): series + part — "रामायण · भाग 8" — signals a bingeable series.
- **Kicker** (small): series name. **Wordmark** `@addy_creates_83` in the Rose Neon gradient, bottom.
- **Safe square**: all key text kept inside the centre 1080×1080 so it survives Instagram's
  profile-grid centre-crop AND shows full on the Reels/Shorts tab.
- **Plate**: pick a frame at a **dramatic, caption-light moment** (a scene change / wide beat), never
  `t=0`. Ideal = a clean plate with no burned caption; the scrim suppresses residual caption text.

```bash
python3 pipeline/make_cover.py --video renders/final.mp4 --t 9.5 \
    --kicker "रामायण" --badge "भाग 8" --headline "धनुष *टूट* गया" --accent gold --out cover.jpg
# science lane:
python3 pipeline/make_cover.py --video renders/final.mp4 --t 6 \
    --headline "ANDAR *YE* HOTA HAI" --accent rose --out cover.jpg
```
Brand palette: Rose Neon `#f9a8d4 → #ec4899 → #a855f7`; mythology accent gold `#FFC83D`.
Platform plumbing is unchanged (Mistake #5): YT `thumbnails.set` (still 403 until channel verify
propagates → YT uses auto thumb meanwhile), IG `cover_url`+`thumb_offset`, FB `thumb`. The composed
cover lands on IG/FB now; wire it to YT the day `thumbnails.set` starts returning 200.

---

## 5. Description + hashtags + the one action

- **Description:** 2 honest Hinglish lines that restate the curiosity (different words again) + a soft
  CTA for the ONE action, then tags. Ends with `#shorts`. No "AI"/"faceless".
- **Pinned first comment** = the engagement driver: ask the exact question the video opens
  ("Tumhe pata tha ye? 👇") — comments are a top ranking signal on Shorts.
- **Hashtags (5, mixed reach):** 1 broad (#shorts), 1 niche-series (#ramayan / #ramayana), 1
  character/moment (#shriram / #sitaharan), 1 devotional (#jaishreeram), 1 format (#animation /
  #story). Science lane: #shorts #facts #kyahotahai #science #gyan.

---

## 6. Retention + series binge-chaining (this is where subs come from)

- **End card / last line = a forward hook** to the next part ("Aage kya hua? Agla bhaag kal.") so the
  viewer follows to not miss it. A numbered series is a subscribe machine *if* every cover shows the
  number and the end points forward.
- **Consistent cover system** = a recognizable grid → one video → taps the grid → binges → follows.
  Keep the badge + wordmark + accent system identical across the series.
- **Playlist** every series part so "watch next" chains them.
- **Post at the fixed slots** (08/12/17/22 IST) so returning viewers learn the rhythm.

---

## 7. Five cover concepts — flagship: Part 8, Shiv Dhanush Bhang

(5 distinct directions; all text-forward because the figures are faceless. Headline is the cover, a
different phrase from the title so the pair covers two ideas.)

1. **"धनुष टूट गया"** — gold accent on **टूट**, badge "रामायण · भाग 8", plate on the snap moment.
   *Why:* the payoff image everyone knows; the broken bow = instant recognition + awe. Cleanest, highest-contrast.
2. **"कोई हिला ना सका"** — gold accent on **कोई**, plate wide on the failed kings/bow.
   *Why:* leads with the impossibility (curiosity gap) — "who finally did it?" pulls the tap; pairs with a "Ram ne toda" title.
3. **"1 हाथ में"** — big **1** in gold + हाथ में, plate tight on the lifting arm/bow.
   *Why:* a number does the work; the single hand = the flex. Mobile-legible at tiny size.
4. **"शिव का धनुष"** + small kicker "जिसे कोई उठा ना पाया" — reverent, divine-blue glow on the bow.
   *Why:* devotional/awe lane (Shiv's bow) for the Jai-Shri-Ram audience; belonging over shock.
5. **"फिर जो हुआ…"** (open loop) — gold accent on **हुआ**, plate on Ram reaching for the bow.
   *Why:* pure curiosity gap; strong on the Reels tab where the cover must tease, not tell.

Recommended default: **Concept 1** (payoff + recognition) for the feed-adjacent surfaces; **Concept 2
or 5** (curiosity) when testing the Reels/Shorts tab. Rotate and watch `10-performance-analytics.md`.

---

## 8. Daily packaging checklist (what the build runs every time)

1. Title: write 10 → `title.py` → keep a 90+ winner (honest, number, front-loaded, ≠ cover text).
2. Hook-frame: non-black frame 0 + burned 2–4 word hook in the first second + motion.
3. Cover: `make_cover.py` with a clean dramatic plate, ≤3-word headline, correct accent, series badge.
4. Description (2 lines, soft CTA, #shorts) + 5 mixed hashtags + a pinned-comment question.
5. End line points to the next part (series) / loops to the hook (science).
6. Log which title/cover was used so performance can be read back (`10-performance-analytics.md`).
