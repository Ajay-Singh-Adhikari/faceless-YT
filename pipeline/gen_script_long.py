#!/usr/bin/env python3
"""gen_script_long.py — autonomous LONG-FORM Hinglish story writer (cloud, $0).

Builds one 8-10 minute Indian-mythology story script (the channel's top archetype AND the
long-form watch-hours monetization path). Same line schema as gen_script.py so the rest of
the pipeline (voice -> plan -> plates -> render) is unchanged, just longer. Because 8-10 min
is ~100+ lines and won't fit one Gemini response, it generates in TWO chunks with continuity.

    GEMINI_API_KEY=... python3 -u pipeline/gen_script_long.py --out script.json

YouTube-only lane (owner's locked /long-post spec). Fails loudly if Gemini can't be reached.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "pipeline"))
from gen_script import (API, BANNED, DEVANAGARI, EMOTIONS, _post,  # noqa: E402
                        model_candidates, recent_topics, too_similar)

LINES_PER_CHUNK = 55          # x2 chunks ~= 110 lines ~= 8-9 min at ~4-5s/line


def _schema_note():
    return (
        'Each line is an object with FOUR fields:\n'
        '  "text": the line in Roman Hinglish (what it sounds like).\n'
        '  "say": the SAME line in correct Devanagari for the TTS.\n'
        '  "caps": 1-3 Roman words from the line for the caption, EXACTLY ONE with a leading * accent.\n'
        '  "visual": a cinematic ENGLISH image prompt, 9:16, NO human faces as the subject — temples, '
        'weapons, skies, fire, rivers, silhouettes from afar, objects, symbols; moody deep-blue + '
        'rose/gold palette, detailed digital painting. Describe only what IS in frame (no "no face").'
    )


def chunk1_prompt(topic, avoid):
    av = "\n".join(f"- {t}" for t in avoid[-40:]) or "- (none)"
    return f"""You write a Hinglish faceless YouTube LONG-FORM story video (8-10 minutes) about
Indian mythology (Ramayan / Mahabharat / Puranas). Tell this story, gripping and FAITHFUL to the
source, respectful (never mocking), family-safe: "{topic}".

Write PART 1 of 2 — about {LINES_PER_CHUNK} lines: a scroll-stopping opening hook (a secret / a
curse / a hidden reason the viewer must know), then the setup and rising action. End mid-story;
Part 2 will finish it. Keep every line one short spoken sentence (~3-5s), vivid and emotional.

DISTRIBUTION MODEL — build to these, they decide reach (validated algorithm model):
- RETENTION-FIRST: the first 3 lines must make leaving feel like a loss; sustain tension so average
  view duration stays high across the whole runtime — the single biggest driver of long-form reach.
- ONE BIG OPEN LOOP opened in line 1 (a question the viewer needs answered) that only resolves at the
  very end; seed smaller loops between beats so no stretch goes flat. Never satisfy the main loop early.
- ZERO FILLER: every line advances the story or raises stakes; cut anything that merely restates.
- ONE SHARE-WORTHY REVELATION mid-story — a fact/twist so striking a viewer wants to send it on.
- TRUE PAYOFF: the opening promise must be delivered faithfully (a fake hook earns drop-off that
  suppresses future reach). 100% original wording.

{_schema_note()}

Never use the words "AI", "artificial intelligence", or "faceless". Devanagari must be correct.

Return ONLY JSON: {{"topic":"<short english label>","emotion":"<happy|sad|mysterious|epic|calm|tense>",
"lines":[{{"text":"...","say":"...","caps":"... *...","visual":"..."}}]}}"""


def chunk2_prompt(topic, so_far):
    return f"""Continue this Hinglish mythology LONG-FORM story: "{topic}".

STORY SO FAR (do NOT repeat these beats):
{so_far}

Write PART 2 of 2 — about {LINES_PER_CHUNK} lines: the climax, the payoff/resolution, and a final
soft CTA line (e.g. "aisi aur anbataayi kahaniyon ke liye — follow karo."). Same four-field schema,
same style, faithful and respectful.

{_schema_note()}

Return ONLY JSON: {{"lines":[{{"text":"...","say":"...","caps":"... *...","visual":"..."}}]}}"""


def _loads_salvage(txt):
    """Parse the model JSON, tolerating a TRUNCATED response. A 55-line chunk can overflow the
    token cap and cut the JSON mid-string ('Unterminated string') — rather than lose the whole
    chunk, salvage every COMPLETE line-object and drop only the final partial one."""
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        objs = re.findall(r'\{[^{}]*"visual"\s*:\s*"[^"]*"[^{}]*\}', txt)
        lines = []
        for o in objs:
            try:
                lines.append(json.loads(o))
            except Exception:
                pass
        if lines:
            print(f"  salvaged {len(lines)} lines from truncated JSON", flush=True)
            return {"lines": lines}
        raise


def gen(key, model, prompt):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "temperature": 1.0, "maxOutputTokens": 32768}}
    resp = _post(f"{API}/models/{model}:generateContent?key={key}", body)
    cands = resp.get("candidates") or []
    if not cands:
        raise RuntimeError(f"no candidates ({resp.get('promptFeedback')})")
    txt = "".join(p.get("text", "") for p in cands[0].get("content", {}).get("parts") or []).strip()
    if not txt:
        raise RuntimeError(f"empty (finishReason={cands[0].get('finishReason')})")
    data = _loads_salvage(txt)
    if isinstance(data, list):          # some models return a bare array of lines
        data = {"lines": data}
    if not isinstance(data, dict):
        raise ValueError(f"unexpected JSON shape: {type(data).__name__}")
    return data


def clean_lines(raw):
    out = []
    for ln in raw or []:
        if not all(ln.get(f, "").strip() for f in ("text", "say", "caps", "visual")):
            continue
        if not DEVANAGARI.search(ln["say"]) or "*" not in ln["caps"]:
            continue
        blob = f"{ln['text']} {ln['caps']}".lower()
        if any(re.search(rf"\b{re.escape(b)}\b", blob) for b in BANNED):
            continue
        out.append({k: ln[k].strip() for k in ("text", "say", "caps", "visual")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "script.json"))
    ap.add_argument("--topic", default=None)
    ap.add_argument("--voice", default=None)
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("ERROR: GEMINI_API_KEY not set", file=sys.stderr)
        return 2

    voice = args.voice or random.choice(["hm_omega", "hf_beta"])
    candidates, usable = model_candidates(key)
    recent = recent_topics()

    # pick a mythology story topic from the mined viral targets, else let the model choose
    topic = args.topic
    if not topic:
        try:
            from insights import viral_targets
            myth = [t for t in viral_targets(20)
                    if not too_similar(t, recent)
                    and re.search(r"ram|raavan|ravan|krishna|karna|arjun|shiv|hanuman|mahabharat|"
                                  r"ramayan|barbarik|ashwatthama|kumbh|puran|yodhha|shraap|amar|"
                                  r"chiranjeevi|setu|draupadi|bhishma|kumbhkaran", t.lower())]
            topic = myth[0] if myth else None
        except Exception as e:
            print(f"viral_targets unavailable ({e})", flush=True)
    if not topic:
        topic = "ek kam-sunaayi gayi lekin sacchi pauranik katha (a lesser-known but true puranic tale)"
    print(f"long: topic={topic!r} voice={voice} models={candidates[:3]}", flush=True)

    model = None
    for cand in candidates[:5]:
        try:
            o1 = gen(key, cand, chunk1_prompt(topic, recent))
            l1 = clean_lines(o1.get("lines"))
            if len(l1) < 25:
                print(f"{cand}: part1 only {len(l1)} lines — next model", flush=True)
                continue
            emotion = (o1.get("emotion") or "epic").lower()
            if emotion not in EMOTIONS:
                emotion = "epic"
            so_far = " ".join(x["text"] for x in l1)[:4000]
            o2 = gen(key, cand, chunk2_prompt(topic, so_far))
            l2 = clean_lines(o2.get("lines"))
            lines = l1 + l2
            if len(lines) < 60:
                print(f"{cand}: only {len(lines)} total lines — next model", flush=True)
                continue
            model = cand
            break
        except (RuntimeError, json.JSONDecodeError, ValueError,
                AttributeError, TypeError, KeyError) as e:
            print(f"{cand}: {e} — next model", flush=True)
            continue
    if not model:
        print("ERROR: no model produced a full long story", file=sys.stderr)
        return 1

    script = {"voice": voice, "speed": 1.0, "lead": 0.4, "outro": 1.0, "gap": 0.28,
              "emotion": emotion, "music": "bed", "topic": topic, "longform": True,
              "lines": lines}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(script, f, ensure_ascii=False, indent=2)
    est = len(lines) * 4.5 / 60.0
    print(f"\nLONG_SCRIPT_OK topic={topic!r} emotion={emotion} lines={len(lines)} "
          f"(~{est:.1f} min) voice={voice} model={model}", flush=True)
    print("  hook:", lines[0]["text"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
