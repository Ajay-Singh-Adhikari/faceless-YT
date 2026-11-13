# Ramayan Series — production tracker

Faceless Deep Dive 3D shorts, ~55s each, Hinglish, voice **hm_omega** (male, epic — locked for the whole
series for continuity), dignified figures (`face:false`, halos/crowns/auras, no gore). Narration = storyteller
style: complete sentences, correct Hindi grammar, natural punctuation (NOT comma-after-every-word), gripping —
never "reading a book." (See channel-mind.md Mistake #7.)

## Story arc (Balkand → …)
- **P1** — Origin: before Ram's birth, Ravan's tyranny, the three lok tremble.
- **P2** — Dukhi devta go to Bhagwan Vishnu; Vishnu agrees to incarnate as Ram.
- **P3** — Ram & 4 brothers born/grow into veer rajkumars in Ayodhya.
- **P4** — Vishwamitra takes Ram+Lakshman; Tadka rakshasi vadh.
- **P5** — Divine astras; yagya raksha; Maricha & Subahu attack.
- **P6** — Ahalya ka uddhaar (Ram's touch frees Ahalya from the stone curse).
- **P7** — Sita Swayamvar: Janak's Mithila, Shiv's divine bow none can lift; Ram steps up.
- **P8** — Shiv dhanush bhang + varmala + chaaron bhaiyon ka vivah; return to Ayodhya.
- **P9** — Ayodhya Kand opens: Dashrath names Ram Yuvraj; Ayodhya rejoices; Manthara poisons Kaikeyi.
- **P10** — Kaikeyi's two boons: Bharat raja + Ram 14-yr vanvaas; Dashrath shattered.

## ⚠️ REFLOW for <60s (2026-11-11) — user: keep Shorts under 60s, DON'T trim, carry overflow forward
Parts **1–12 are already scheduled → left as-is** (some are 1:04–1:06). For the rest, NO trimming: the
245 lines of the (approved) scripts for original parts 13–47 were **reflowed** (`scratchpad/reflow.py`, MAXW=153
words ≈ ~57s) into **42 shorts = new parts 13–54**, each <60s, every word preserved. So **part numbers 13–54 are
now sequential story SEGMENTS, not the original episode map** — the arc outline below is the CONTENT order, not the
part numbers. Produce 13→54 in order (voice → verify <60s → animate → GPU render → frame-QA → schedule).
- **Verify each ≤58s** after voicing (display safety): if a part voices ≥58.5s, move its LAST line into the next
  part (re-voice both) — e.g. Part 18 voiced 59.7s, nudge a line forward when producing it. (Word count isn't a
  perfect predictor — syllable-dense parts voice slower.)
- Status: 13–18 voiced (47–60s); Part 13 animated (Kevat/Ganga) + rendering. Parts 48–54 scaffolded.

## Full remaining arc (P11 → end, through Luv-Kush) — CONTENT order (not reflowed part numbers)
**Ayodhya Kand (cont.)**
- **P11** — Ram calmly accepts vanvaas; Sita & Lakshman insist on going with him; they wear bark (valkal).
- **P12** — Departure from Ayodhya in Sumant's chariot; the whole city weeps; Kaushalya & Sumitra's grief.
- **P13** — Kevat (boatman) lovingly washes Ram's feet, ferries them across the Ganga; they enter the forest.
- **P14** — Dashrath dies of grief crying "Ram! Ram!"; Bharat (away at his uncle's) is summoned back.
- **P15** — Bharat learns the truth, is furious at Kaikeyi, refuses the throne, vows to bring Ram back.
- **P16** — Bharat milaap at Chitrakoot; Ram refuses (dharma); Bharat takes Ram's paduka to rule from Nandigram.
**Aranya Kand**
- **P17** — Deeper into Dandaka van; rishis beg protection; Ram vows to rid the forest of rakshasas; Panchvati kutiya.
- **P18** — Shurpanakha (Ravan's sister) enchanted by Ram; spurned; Lakshman cuts off her nose.
- **P19** — Khar–Dushan's 14,000 rakshasas attack; Ram destroys them all alone; Shurpanakha flees to Ravan.
- **P20** — Shurpanakha incites Ravan, describes Sita's beauty; Ravan resolves to abduct her; goes to Maricha.
- **P21** — Maricha becomes the golden deer; Sita entranced, sends Ram to catch it; the deer cries "Hey Lakshman!" in Ram's voice.
- **P22** — Sita forces Lakshman away (Lakshman-rekha); Ravan as a sadhu abducts Sita; Jatayu fights, is mortally wounded.
- **P23** — Ram & Lakshman find Sita gone; grief; dying Jatayu tells them Ravan carried her south, then dies.
**Kishkindha Kand**
- **P24** — Shabari's devotion (the tasted ber); she guides them toward Sugriva.
- **P25** — Hanuman meets Ram & Lakshman; brings them to Sugriva at Rishyamukh; friendship sealed by fire.
- **P26** — **Hanuman's birth side-story:** Anjana & Kesari, Vayu's blessing, baby Hanuman leaps for the sun, Indra's vajra, the devtas' boons.
- **P27** — Bali–Sugriva backstory: the demon Mayavi, the cave, the misunderstanding; Bali exiles Sugriva, takes his wife.
- **P28** — Ram helps Sugriva; the Bali–Sugriva duel; Ram's arrow slays Bali; Sugriva crowned; Bali's dharma-question answered.
- **P29** — Vanar armies search every direction; Hanuman carries Ram's ring; the south party reaches the ocean; Sampati reveals Sita is in Lanka.
**Sundar Kand**
- **P30** — Hanuman's mighty leap across the ocean (Mainaka, Surasa, Simhika).
- **P31** — Hanuman searches Lanka; finds Sita in Ashok Vatika, grieving, Ravan threatening her.
- **P32** — Hanuman gives Ram's ring to Sita; comforts her; she gives her chudamani; he wrecks the garden.
- **P33** — Hanuman captured (Indrajit's Brahmastra), taken to Ravan; tail set afire; Lanka dahan.
- **P34** — Hanuman leaps back; gives Sita's chudamani to Ram; confirms Sita is in Lanka.
**Yuddha Kand**
- **P35** — The vanar army marches south; Vibhishan leaves Ravan and takes refuge with Ram (sharnagati).
- **P36** — Setu bandh: Nal–Neel build the floating bridge (Ram-naam stones); the army crosses to Lanka.
- **P37** — War begins; Angad's peace embassy fails; the mighty Kumbhakaran wakes, fights, is slain by Ram.
- **P38** — Indrajit (Meghnad) strikes Lakshman down; Hanuman flies for the Sanjeevani mountain; Lakshman revived.
- **P39** — Indrajit slain by Lakshman; Ravan, enraged and grieving, comes to the field himself.
- **P40** — The final Ram–Ravan battle; the secret of Ravan's navel-amrit; Ram's Brahmastra; **Ravan vadh**.
- **P41** — Vibhishan crowned king of Lanka; Sita's agni-pariksha; Ram & Sita reunited.
- **P42** — Return to Ayodhya on the Pushpak Viman; deep jalaye (Diwali); **Ram's rajyabhishek**; Ram Rajya begins.
**Uttar Kand**
- **P43** — The golden Ram Rajya; but a washerman's taunt (lok-apvaad) about Sita's purity reaches Ram.
- **P44** — Bound by raja-dharma, Ram sends the pregnant Sita away; Lakshman leaves her near Valmiki's ashram.
- **P45** — Valmiki shelters Sita; **Luv aur Kush ka janm** in the ashram; they grow; Valmiki teaches them the Ramayan.
- **P46** — Ram's Ashwamedh yagya; Luv–Kush seize the horse and battle their own father & uncles, unknowing; identities revealed.
- **P47** — Reunion; Sita calls on Mother Earth, who receives her back; Ram's grief; Luv–Kush as heirs. **The end.**

(~37 parts, P11–P47. Hanuman birth is one part, P26; expand to two if it runs long.)

## Status (updated 2026-11-11 ~16:40 IST)
| Part | State | YouTube | Facebook | Instagram |
|---|---|---|---|---|
| P1 | scheduled | Thu 12 Nov 5PM | ✓ | ✓ queued |
| P2 | scheduled | Fri 13 Nov 9AM | ✓ | ✓ queued |
| P3 | scheduled | Fri 13 Nov 5PM | ✓ | ✓ queued |
| P4 | scheduled | Sat 14 Nov 9AM ✓ (aFfVkZUVpv8) | ✓ | ✓ queued |
| P5 | scheduled (re-uploaded) ✓ | Sat 14 Nov 5PM ✓ (7HMwMxy6dOg) | ✓ | ✓ queued |
| P6 | scheduled ✓ | Sun 15 Nov 9AM ✓ (7KlWR20L73s) | ✓ 925057474023958 | ✓ queued |
| P7 | scheduled ✓ | Sun 15 Nov 5PM ✓ (7k0j6h_4Usk) | ✓ 2156994728523382 | ✓ queued |
| P8 | re-rendering (silent-bug fix) | to schedule | — | — |
| P9 | re-rendering (mix built) | to render | — | — |
| P10 | re-rendering (mix built) | to render | — | — |
| P11–47 | **scripts DRAFTED ✓** (need voice+shots+render) | — | — | — |

### Scripts drafted 2026-11-11 (6 agents, Parts 11–47) — all valid, ~55–90s each
Follow-ups to apply during voice/shots/render (NOT yet done):
- **Lengths:** most ~55–73s (good); **P30–34 run long (~77–89s)** — lightly trim at voice time if they exceed ~90s.
- **Music:** all set to `"tension"`. **P42 (Diwali/coronation) + P47 (closing)** want a warmer/triumphant bed if one exists — check `voice.py`/`mix.py` music options.
- **Pronunciation flags for Whisper check:** P17 "pratigya ki ki" (smooth the double ki); P26 "thuddi" ठुड्डी (chin, not thandi/thodi); P30/others "Surasa".
- Each part still needs: voice.py+words.py → shots.js (custom 3D) → cues+mix → render (render_v2) → schedule. Do in order, interleaved with the ship-as-built pipeline.

## ⚠️ Render collision with the Mahabharat session (2026-11-11)
A separate Claude session ("Mahabharat Part 1 script" [2dd223]) renders faceless-shorts too, and its render
recipe runs `pkill -f "fs-chrome-"` on startup — that **kills any in-flight Ramayan render** (it hung + killed
P6/P7 at 30 min). Two software-GL faceless-shorts renders also thrash the shared 10-core CPU. **Rule: render only
ONE series at a time.** Hold Ramayan renders while the Mahabharat session is rendering; render the Ramayan backlog
(P6,P7,P8,P9,P10…) once it's clear. Backlog ready to render: P6,P7 (redo), P8,P9 (shots done), P10 (needs voice).

## ✅ User authorization (2026-11-11 ~16:55 IST)
User said **"Render now anyway"** then **"Auto-schedule when done"** — explicit go to render Parts 6,7,8,9
(batch running) and, once rendered, **auto-schedule Parts 6-10 across YT+FB+IG on next free 9am/5pm slots**
(this is the fresh "post it now" that overrides channel-mind Mistake #6's confirm-default for this debug session).
User also said **"upload videos as soon as its built"** → schedule each part the moment its render finishes,
NOT batched at the end. Mechanism in use: b4kn3zrtr renders 6,7,8,9 (pipelined); a per-part waiter task
(`ffprobe` until final.mp4 valid+stable) fires when each is done → I stage + `cp final.mp4 ~/Downloads/ramayan-partN.mp4`
(safety) + `run.sh --post <dir>` (assigns next slot, YT+FB native + IG git-queue, --cleanup) + check YT result,
retry `upload_youtube.py` if it failed, then rm the Downloads copy on success. **Part 10 still needs rendering**
(not in b4kn3zrtr) — render + schedule it after P9. Then continue Part 11+.
- Staging schema (prompt.md §4): youtube.json {topic,style,title,description,tags,category_id:"24",privacy:"public",video,cover},
  instagram.json {caption,hashtags,video,cover}, facebook.json {title,description,hashtags,video,cover}, plus `.project`
  (abs path to the ~/faceless-shorts/<slug> project) + a used-topics.log line. Do NOT set publish_at — enqueue assigns the slot.

## YouTube upload — healthy (quota was a misdiagnosis)
P5's `FAILED (1)` was a **transient** upload error, not a quota limit — a plain manual retry succeeded
(see channel-mind.md Mistake #8). So schedule Parts 6+ **normally on all 3 platforms** (not pre-parked).
Safety net on a genuine failure: `cp renders/final.mp4 ~/Downloads/ramayan-part<N>.mp4`, retry
`upload_youtube.py` once or twice, and only keep the Downloads copy if it truly won't go up.

## Build facts
- Project: `~/faceless-shorts/ramayan-part<N>/` — `script.json` (text/say/caps), `src/shots.js`, `renders/final.mp4`.
- Voice: `scripts/py scripts/voice.py .` then `words.py .`  ·  check: `node tools/capture.mjs check` → CHECK OK.
- **Render NATIVE 4K (user rule, 2026-11-11): `QS='&res=2&aa=1&shadow=2048&out=2' FPS=24 node tools/capture.mjs video renders/final.mp4` — OMIT `SOFTWARE_GL`** (M4 GPU via Metal). → 2160×3840, ~3–4 min/part. Needs `src/main.js` with `?out` support (`pipeline/patch4k.py <project>`). Verify width = 2160. (See channel-mind #12, memory [[render-quality-full-res]].)
- **Delivery status (2026-11-11):** Parts 1–19 scheduled by the pipeline (1080p, left as-is). Parts 20–54 delivered as files to `~/Downloads/Ramayan-Shorts/` (+ covers + UPLOAD-GUIDE.txt) for the user to upload manually — 20–27 upscaled to 4K, 28–54 native 4K.
- shots.js reuses helpers: GOLD, glow, crown, halo, auraRing, baseScene, floorGlow, Human({face:false}). `cue()` must use `cut(i+1)-st` / `Le(i)-st` for duration (no bare `d` outside draw()). Mesh position via `.position.set()` (not Object.assign). Keep bloom ≤0.46 / exposure ~0.85 to avoid blown-white devtas.
- **shots.js TEMPLATE (from fixed Part 11 — copy it for 12+):**
  - **Costume change = SEPARATE figure instances.** The `Human` body is ONE vertex-colored material (`this.mat`) — you CANNOT recolor shirt/pants by setting `mesh.material.color`. Make a 2nd Human with the new colors (e.g. bark `{shirt:'#6B5236',pants:'#4A3A24'}`), hide it, and swap visibility at the change moment. (`setBodyMaterial(m)` flattens the WHOLE body incl. skin — avoid.)
  - **Framing presets that never crop heads** (figure head+halo reach ~y1.8): `frameOne` cam ~(x,1.5,3.05)→(x,1.45,2.65) lookAt (x,1.18,0); `frameTwo` cam ~(0,1.55,3.5)→(0,1.5,3.05) lookAt (0,1.2,0); `frameThree` cam ~(0,1.6,4.1)→(0,1.55,3.6) lookAt (0,1.2,0). Pull BACK and look LOW; distance ≥2.65 single / ≥3.0 two / ≥3.6 three.
  - **ONE caption pill per shot** at y≈300 — the word-synced `caps` already run a yellow-word caption at the bottom. Do NOT stack 2–3 pills (clutters the frame).
  - **Keep PROPS simple + behind the figures.** Complex primitive props (horses, carts, animals) render as confusing white/pale blobs, especially in wide shots that put them in the foreground. Favor figure-focused framing (figures render well); suggest props minimally and place them BEHIND the figures, not between them and the camera. (Part 12's horse-cart read as blobs → removed horses, pulled framing to the figures.)
  - **MANDATORY frame-QA before scheduling any part:** extract 2–3 frames (`ffmpeg -ss <t> ... frame.png`) and LOOK at them — verify costume swaps applied, heads/halos in frame, captions not stacked, no overexposure, figures not overlapping. (Part 11's silent costume-fail + head-crop + triple-caption were caught this way; see channel-mind Mistake log.)
