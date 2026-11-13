# Ramayan series — ready packaging (titles · covers · hooks)

> Apply `packaging.md` / `../brain/17-packaging-ctr.md`. Titles below are lint-scored
> (`title.py`, 2026-11-13) and honest (canonical numbers: 14 saal vanvaas, 2 vardaan, 4 bhai).
> Cover headline is a DIFFERENT phrase from the title (the pair covers two ideas). Accent = **gold**
> (mythology). Badge = `रामायण · भाग N`. Pick `--t` at a dramatic, caption-light moment (never t=0).
> On each part add a pinned-comment question + a forward end-line to the next part.

Reusable cover command:
```bash
python3 pipeline/make_cover.py --video renders/final.mp4 --t <sec> \
    --kicker "रामायण" --badge "भाग N" --headline "<=3 words, *accent*" --accent gold --out cover.jpg
```
Hashtags (all parts): `#shorts #ramayan #shriram #jaishreeram #animation`
(swap the 3rd/4th for the part's star: #sitaharan #hanuman #ravan #lakshman as relevant).

**Two upgrades from the real-Shorts data (brain/17 §1):** (a) **add 1 honest emoji to each title** — 🚩/🙏
devotional, 😢 tragic, 😱 a genuinely lesser-known detail (every 10M–88M mythology Short carries them); (b)
the cover fields below map 1:1 to the staged **`cover.json`** `{headline, accent, badge, kicker, t}` that
`compose_cover.py` renders — just add `"t"` (a clean, caption-light second) at build time.

---

### Part 8 — Shiv Dhanush Bhang (Sita Swayamvar payoff)
- **Title:** `Shiv Ka Dhanush Ram Ne 1 Haath Se Utha Liya` (94) · alt `1 Pal Mein Toot Gaya Shiv Ji Ka Dhanush` (100)
- **Cover headline:** `धनुष *टूट* गया`  ·  plate on the snap/varmala moment
- **On-screen hook (0–1 s):** `JISE KOI UTHA NA SAKA`
- **Desc:** "Shiv ka woh dhanush jise bade-bade raja hila tak na paye — Ram ne ek pal mein utha ke tod diya. Sita ka swayamvar jeeta gaya. #shorts"
- **Pinned Q:** "Ram ne dhanush uthaya — tumhe laga tha itni aasaani se? 👇"
- **End line →** "Ayodhya laut ke Ram raja banne wale the… par ek daasi sab palatne wali thi."

### Part 9 — Rajyabhishek aur Manthara
- **Title:** `1 Dasi Ne Ram Ka Rajtilak Rukwa Diya` (100) · alt `Manthara Ne 1 Baat Se Poori Ayodhya Badal Di` (94)
- **Cover headline:** `रुक गया *राजतिलक*`  ·  plate on Manthara/Kaikeyi in shadow (dark, red-lit = villain cue)
- **On-screen hook:** `EK DASI, PURI AYODHYA PALAT`
- **Desc:** "Ram ka rajtilak hone hi wala tha… tabhi Manthara ne Kaikeyi ke kaan bhar diye. Ek daasi ne poori Ramayan ka rukh mod diya. #shorts"
- **Pinned Q:** "Manthara galat thi ya kismat? 👇"
- **End line →** "Agle din Kaikeyi ne woh maanga jisne Ayodhya ujaad di…"

### Part 10 — Kaikeyi ke do Vardaan
- **Title:** `Kaikeyi Ke 2 Vardaan Ne Ayodhya Ujaad Di` (100) · alt `Maa Ne Maange 2 Vardaan: Ram Ko 14 Saal Jungle` (94)
- **Cover headline:** `दो *वरदान*`  ·  big "2", plate on Dashrath shattered
- **On-screen hook:** `2 VARDAAN, 14 SAAL VANVAAS`
- **Desc:** "Kaikeyi ne apne do puraane vardaan maange — Bharat raja, aur Ram ko 14 saal ka vanvaas. Dashrath toot gaye. #shorts"
- **Pinned Q:** "Kaikeyi ko maaf kiya ja sakta hai? 👇"
- **End line →** "Ram ne ye sunke kya kiya? Jo kiya, kisi ne socha na tha."

### Part 11 — Vanvaas ka Faisla
- **Title:** `Ram Ne 14 Saal Ka Vanvaas Bina Gusse Maan Liya` (94) · alt `Sita Aur Lakshman Ne Bhi Chuna 14 Saal Vanvaas` (94)
- **Cover headline:** `बिना *गुस्से* के`  ·  plate on calm Ram in valkal (bark) clothes
- **On-screen hook:** `RAJA BANNE SE 1 DIN PEHLE`
- **Desc:** "Raja banne se theek pehle Ram ko 14 saal ka vanvaas mila — aur Ram muskura ke maan gaye. Sita aur Lakshman bhi saath chal diye. #shorts"
- **Pinned Q:** "Itna shaant kaise? Ram jaisa kaun ban sakta hai? 👇"
- **End line →** "Jis din woh teeno nikle, poori Ayodhya ro padi…"

### Part 12 — Ayodhya ka Vilaap
- **Title:** `Jis Din Poori Ayodhya Ro Padi` (90) · alt `Ayodhya Ka Woh Din Jab Har Aankh Roi` (90)
- **Cover headline:** `पूरी अयोध्या *रोई*`  ·  plate on the departing chariot / weeping crowd
- **On-screen hook:** `JIS DIN SABNE ROYA`
- **Desc:** "Ram, Sita aur Lakshman jab vanvaas ke liye nikle, poori Ayodhya peeche-peeche roti rahi. Dashrath ye sadma seh na paaye. #shorts"
- **Pinned Q:** "Sabse dukhad kiska tha — Dashrath, Kaushalya ya Ayodhya? 👇"
- **End line →** "Ganga paar ek kevat Ram ka intezaar kar raha tha…"

---

## Blockbuster future beats (package these with extra care — biggest cold-feed pull)
- **Sita Haran (P22):** title `Ravan Ne Sita Ko Kaise Churaya` · cover `सीता *हरण*` · the niche's proven winner ("SITA HARAN 😱"). Star tags #sitaharan #ravan.
- **Lanka Dahan (P33):** title `Hanuman Ne 1 Poonchh Se Lanka Jala Di` · cover `लंका *दहन*`. Hanuman beats over-index on Indian shorts.
- **Ravan Vadh (P40):** title `Ravan Ke Pet Mein Chhupa Tha Uska Raaz` · cover `रावण *वध*`. Secret-of-the-navel = curiosity gap.
- **Shurpanakha (P18):** title `Lakshman Ne Kyun Kaat Di Shurpanakha Ki Naak` · cover `नाक *कट* गई`. Shock + curiosity.
- **Hanuman's leap/birth (P26/P30):** lead with Hanuman — strongest standalone character pull; make these can't-miss covers.
