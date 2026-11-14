# PLAN-GUIDE — authoring `plan.json` for the locked Hyperframes-illustrated style

This is the one creative step. Given a written `script.json` (+ `data/lines.json` from `voice.py`),
you author `plan.json`, then the toolkit is deterministic:

```
gen_plates.py plan.json <proj>/video/assets/plates     # DreamShaper scene art
build_video.py <proj>                                   # -> video/index.html + data/cues.json
pick_music.py <emotion> <proj>  ·  mix.py <proj>        # -> data/mix.wav
cp data/mix.wav video/assets/mix.wav
cd video && npx hyperframes check && npx hyperframes render -o renders/final.mp4
```

Reference: **`builds/coffee-origin/`** (full worked example — `plan.json`, `gen_plates.py` prompts, rendered `video/`).

## `plan.json` schema (seconds)
```json
{
  "total": 76.2, "fps": 24, "w": 2160, "h": 3840,
  "plates": { "p01_cup": {"prompt": "<scene, no style suffix>", "seed": 101}, ... },
  "shots":    [ ["c01", 0.0, 3.7, "p01_cup", "push_in"], ... ],
  "captions": [ [3.95, 7.0, "ek bakri se", "bakri"], ... ],
  "overlays": [ {"type": "...", "id": "o-x", "start": 0.2, "dur": 3.3, ...}, ... ],
  "cues_extra": [ {"t": 1.0, "type": "pop", "gain": 0.8}, ... ]
}
```
- **Audio** is always `video/assets/mix.wav` (built from the voice + picked music). Don't reference it in the plan.
- A **whoosh** SFX is auto-added on every shot cut; `cues_extra` adds the rest (types: pop, sparkle, thud, bubbles, sizzle, boing, wind, river, rain, thunder — see `mix.py`).

## Plates — the no-clear-face rule (SD1.5 can't keep a face consistent)
Carry the story with **silhouettes / backlit figures / from-behind / hands / objects / environments / light** — not clear recurring faces. One prompt per *distinct* scene; reuse a plate across several shots with different Ken-Burns moves. Prompt the subject only; the shared cinematic STYLE + NEG are added by `gen_plates.py` (override via `plan["style"]`/`plan["neg"]`). Seeds fixed for determinism. Generate, build a contact sheet, **read it**, regenerate bad ones.

## Shots — pacing (reference-matched)
`["id", start, end, "plate_name", "kb_preset"]`, in order, abutting (hard cuts). Hold the **hook ~3s**, then **~1.5–2.5s** cutaways through the body (one visual per narration beat), **micro-cuts** on emphasis, a **longer payoff** hold; last shot ≈ first for a clean loop. KB presets: `push_in, push_in_slow, push_in_fast, zoom_out, pan_left, pan_right, pan_up, pan_down`.

## Captions — clean Hinglish, one yellow word
`[start, end, "text", "highlight word"]`. Roman Hinglish, everyday word the voice says (muh not mouth), **one** `*highlight` word per chunk, timed inside its line's window from `lines.json`. Rendered as a bottom glass-pill; never over a face/key subject.

## Overlays — Apple-clean motion graphics (all optional, use what fits)
| type | fields | use |
|---|---|---|
| `headline` | `text` (use `<hl>word</hl>`) | hook line burned on frame 1 (top) |
| `label` | `text`, `wide?` | place/era tag (e.g. ETHIOPIA); `wide:true` for a phrase |
| `counter` | `to`, `sub`, `prefix?` | a big count-up stat |
| `map_route` | `path` (SVG d), `points` [[x,y]...], `origin` [x,y] | animated route draw + moving dot over a map plate |
| `glow` | — | soft warm bloom on a discovery/taste beat |
| `qmote` | — | a floating "?" on a curiosity beat |
| `endcard` | `q`, `mark` | closing CTA (hold ≥2s so it reads) |

Every overlay needs `id`, `start`, `dur`. Keep it minimal and clean — a couple of overlays per video, not a wall.

## QA before render (channel-mind §2)
Hyperframes `check` = 0 errors; read a snapshot sheet; nothing over a face/key subject; motion visible every shot; no black/blown frames; captions readable; `qa_integrity.sh` PASS on the final; native 4K (width 2160); non-black text-forward cover.
