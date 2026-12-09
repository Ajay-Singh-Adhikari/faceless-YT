#!/usr/bin/env python3
"""gen_script.py — autonomous Hinglish script writer (cloud, $0).

The missing "writing brain" of the cloud pipeline. Calls the free Gemini API
(key in env GEMINI_API_KEY) to produce ONE fresh faceless-short script in the
exact schema the HyperFrames build engine consumes (see builds/_smoke/script.json):

    { voice, speed, lead, outro, gap, emotion, music, lines:[{text,say,caps}] }

Rules baked into the prompt (from the channel brain / CLAUDE.md):
  - Hinglish ONLY: `say` = Devanagari (for TTS), `text` = Roman Hinglish,
    `caps` = 1-3 Roman words with exactly one *starred accent word.
  - Science / "kya hota hai" curiosity short, ~9-12 lines, ~30-45s.
  - Hook line (line 1) is a statement, NOT a question, no "aaj"/"dosto"/"AI".
  - NEVER the words "AI"/"faceless"/"artificial" anywhere a viewer sees.
  - A fresh topic NOT already in pipeline/used-topics.log.
  - emotion in {happy,sad,mysterious,epic,calm,tense}; voice random hf_beta/hm_omega.

Pure stdlib (urllib) so it runs on a free Actions runner with no pip install.

    GEMINI_API_KEY=... python3 -u pipeline/gen_script.py [--out script.json] [--topic "..."]

Exit 0 + writes the file on success; non-zero with a clear reason otherwise.
It never fabricates a script locally — if Gemini can't be reached it fails loudly.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USED_TOPICS = os.path.join(REPO, "pipeline", "used-topics.log")
API = "https://generativelanguage.googleapis.com/v1beta"
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
BANNED = ("ai", "faceless", "artificial intelligence")
EMOTIONS = {"happy", "sad", "mysterious", "epic", "calm", "tense"}


def _http(req, timeout):
    """Do the request with retries on TRANSIENT network errors (slow thinking models
    read-time out), but surface an HTTP error body immediately (that's a real answer,
    not a blip). An autonomous daily build must not die on one slow response."""
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            last = e
            print(f"  network blip (attempt {attempt + 1}/3): {e} — retrying", flush=True)
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"network failed after retries: {last}")


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "addy-script/1.0"})
    return _http(req, timeout)


def _post(url, body, timeout=180):
    data = json.dumps(body).encode()
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json",
                                 "User-Agent": "addy-script/1.0"})
    return _http(req, timeout)


NON_TEXT = ("image", "tts", "audio", "embedding", "live", "vision", "aqa", "learnlm")


def model_candidates(key):
    """Prove the key works AND return callable TEXT flash models, best first."""
    data = _get(f"{API}/models?key={key}")
    usable = [m["name"].split("/")[-1] for m in data.get("models", [])
              if "generateContent" in m.get("supportedGenerationMethods", [])
              and not any(b in m["name"].lower() for b in NON_TEXT)]
    if not usable:
        raise RuntimeError("key works but no text model supports generateContent")
    # alias that tracks the current stable flash (answered in testing) first,
    # then the current-gen lites Google recommends, then older, then the rest.
    pref = ["gemini-flash-latest", "gemini-flash-lite-latest",
            "gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.1-flash",
            "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-2.0-flash-001"]
    ordered = [p for p in pref if p in usable]
    rest = [m for m in usable if m not in ordered]
    rest.sort(key=lambda m: ("flash" not in m, "preview" in m or "exp" in m, m))
    return ordered + rest, usable


_STOP = set((
    "the a an of in on to is are and or for with from this that what why how when kya hai kyun "
    "par ka ke ki hota hain baad se mein ho jaata jaati htain your you our behind science real "
    "about does do happens happen when after before into"
).split())


def _content_words(s):
    return {w for w in re.findall(r"[a-z]+", (s or "").lower()) if len(w) > 3 and w not in _STOP}


def too_similar(topic, recents, thresh=0.4):
    """True if `topic` substantially overlaps a recent one (stops theme clustering,
    e.g. a 3rd 'brain freeze' under a new title). Content-word Jaccard."""
    tw = _content_words(topic)
    if not tw:
        return False
    for r in recents:
        rw = _content_words(r)
        if not rw:
            continue
        inter = len(tw & rw)
        if inter and inter / len(tw | rw) >= thresh:
            return True
        if inter >= 2 and inter >= len(tw) - 1:   # new topic is a near-subset of a past one
            return True
    return False


def recent_topics(n=80):
    try:
        with open(USED_TOPICS, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
        return lines[-n:]
    except FileNotFoundError:
        return []


def build_prompt(voice, avoid, topic=None, brief="", targets=None):
    avoid_block = "\n".join(f"- {t}" for t in avoid) or "- (none yet)"
    targets_block = ""
    if targets and not topic:
        tl = "\n".join(f"- {t}" for t in targets)
        targets_block = (
            "\nVIRAL TARGET TOPICS — these scored HIGHEST for demand in your niche right now "
            "(mined from competitor breakout Shorts). Your #1 job is a VIRAL short, so BASE this "
            "short on ONE of these (pick the one you can make most gripping), told in your OWN "
            "original words — adapt, never copy a title verbatim. Prefer one NOT already in the "
            f"AVOID list:\n{tl}\n")
    if topic:
        topic_line = f'Use EXACTLY this topic: "{topic}".'
    elif targets:
        topic_line = ("Choose ONE VIRAL TARGET TOPIC below and build an original, gripping short on it. "
                      "It must NOT duplicate anything in the AVOID list.")
    else:
        topic_line = ("Pick ONE fresh, specific, genuinely surprising topic — Indian mythology "
                      "(Ramayan/Mahabharat/puranic), OR science/body/nature \"kya hota hai\", OR a "
                      "counterintuitive fact. It must be COMPLETELY DIFFERENT from every item in the "
                      "AVOID list and the PERFORMANCE SIGNAL (match the winners' curiosity shape, never "
                      "their subject).")
    signal_block = (f"\n{brief}\n" if brief else "")
    return f"""You write scripts for a Hinglish faceless YouTube Shorts channel. Your ONE goal is a
VIRAL breakout short (mass appeal, maximum curiosity). Lanes: Indian mythology, surprising
science/body/nature, and counterintuitive facts. Write ONE complete short script.

{topic_line}
{targets_block}{signal_block}

DISTRIBUTION MODEL — build to these, they DECIDE reach (from the channel's validated algorithm model):
- RETENTION IS #1. Shorts reach is gated by viewed-vs-swiped and average % viewed. Win the swipe bet
  in the first second (line 1 + its visual) and HOLD every second after — any slack line is a swipe.
- ONE OPEN LOOP. Line 1 opens a curiosity gap that is paid off ONLY in the final line, so viewers must
  watch to the end (and rewatch to catch it). Never resolve the mystery early.
- ESCALATE, ZERO FILLER. Every line raises the stakes or adds a new turn; cut anything that merely restates.
- ONE SHARE TRIGGER. Include exactly one beat so surprising or useful that a viewer SENDS it to a friend
  (shares/sends amplify reach hardest). Make that one line quotable on its own.
- TRUE PAYOFF. The hook's promise MUST be delivered — a fake/clickbait hook earns swipe-aways and
  "not interested", which SUPPRESS future reach. Honest and faithful, always.
- 100% ORIGINAL words and visuals (originality gates recommendation eligibility) — adapt ideas, never copy phrasing.

HARD RULES (breaking any = rejected):
- Hinglish, spoken casual Delhi style. For EACH line give FOUR fields:
  - "text": the line in Roman Hinglish (what it sounds like), e.g. "Neend mein dimaag safai karta hai."
  - "say": the SAME line in correct Devanagari for the TTS, e.g. "नींद में दिमाग सफाई करता है।"
  - "caps": 1 to 3 Roman words pulled from that line for the on-screen caption, with EXACTLY ONE
    word wrapped in a leading star as the accent, e.g. "dimaag *safai".
  - "visual": a vivid cinematic ILLUSTRATION prompt in ENGLISH for a 9:16 vertical image that fits
    this line. The SUBJECT must NEVER be a person. Choose an object, a place, a landscape, a macro
    close-up, an organ/anatomy cutaway, weather, light, or abstract energy — NOT a human. Do not
    write "man", "woman", "boy", "girl", "person", "face", "portrait", "figure", or any body part
    that would show a face. If a human presence is unavoidable, it may ONLY be a single tiny distant
    backlit silhouette seen from far away or from behind, never close, never facing the camera.
    Moody, atmospheric, deep-blue and rose-neon palette, highly detailed digital painting, wide
    cinematic framing. Describe ONLY what IS in the frame (objects, places, light, textures, macro) —
    do NOT write negations like "no people" or "no face". e.g. "swirling blue dream energy above an
    empty pillow in a dark room, rose-neon rim light, cinematic" or "extreme macro of a frozen water
    droplet cracking, cold blue light".
- Line 1 is the HOOK and it decides whether the short goes viral: a SCROLL-STOPPING statement
  (never a question), no "aaj"/"dosto", under ~12 words, that opens an irresistible curiosity gap or
  drops a shocking/counterintuitive claim a viewer MUST resolve. Specific and vivid, not generic.
- 9 to 12 lines total. Each line one short spoken sentence (~2-4s). Keep EVERY line tight (no filler) —
  front-load the payoff tension, hold it, pay it off; last line is a soft curiosity CTA
  (e.g. "aur bhi hairan karne wali baatein? follow karo.").
- For mythology: tell it as a gripping story beat (a secret, a curse, a hidden reason), accurate to the
  source (Ramayan/Mahabharat/puranic); respectful, never mocking. Family-safe.
- Every fact/story must be ACCURATE and real/faithful to the source. Family-safe. Honest (no "you won't believe").
- NEVER use the words "AI", "artificial intelligence", or "faceless" anywhere.
- Devanagari spelling must be correct (e.g. sneeze = छींक not चींक, mouth = मुँह).

AVOID these already-used topics:
{avoid_block}

Return ONLY a JSON object, no markdown, in EXACTLY this shape:
{{
  "topic": "<short english label of the topic>",
  "emotion": "<one of: happy, sad, mysterious, epic, calm, tense>",
  "lines": [
    {{"text": "...", "say": "...", "caps": "... *...", "visual": "..."}}
  ]
}}
The "emotion" is the dominant mood of the story (drives the background music)."""


def generate(key, model, prompt):
    # 8192 leaves ample room for a ~1.5KB JSON even after a thinking model
    # spends part of its output budget on hidden reasoning.
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "temperature": 1.05, "maxOutputTokens": 8192}}
    resp = _post(f"{API}/models/{model}:generateContent?key={key}", body)
    cands = resp.get("candidates") or []
    if not cands:
        raise RuntimeError(f"no candidates (feedback={resp.get('promptFeedback')})")
    parts = cands[0].get("content", {}).get("parts") or []
    txt = "".join(p.get("text", "") for p in parts).strip()
    if not txt:
        raise RuntimeError(f"empty text (finishReason={cands[0].get('finishReason')})")
    return json.loads(txt)


def validate(obj):
    """Hard gate — raise on anything that would make a defective video."""
    lines = obj.get("lines")
    if not isinstance(lines, list) or not (8 <= len(lines) <= 13):
        raise ValueError(f"need 8-13 lines, got {len(lines) if isinstance(lines,list) else 'none'}")
    emo = obj.get("emotion", "").lower()
    if emo not in EMOTIONS:
        raise ValueError(f"bad emotion {emo!r}")
    for i, ln in enumerate(lines, 1):
        for fld in ("text", "say", "caps", "visual"):
            if not ln.get(fld, "").strip():
                raise ValueError(f"line {i}: empty {fld}")
        if not DEVANAGARI.search(ln["say"]):
            raise ValueError(f"line {i}: 'say' is not Devanagari: {ln['say']!r}")
        if "*" not in ln["caps"]:
            raise ValueError(f"line {i}: 'caps' has no *accent word: {ln['caps']!r}")
        blob = f"{ln['text']} {ln['caps']}".lower()
        for b in BANNED:
            if re.search(rf"\b{re.escape(b)}\b", blob):
                raise ValueError(f"line {i}: banned word {b!r}")
    return emo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "script.json"))
    ap.add_argument("--topic", default=None)
    ap.add_argument("--voice", default=None, help="hf_beta|hm_omega (default: random)")
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("ERROR: GEMINI_API_KEY not set", file=sys.stderr)
        return 2

    voice = args.voice or random.choice(["hf_beta", "hm_omega"])
    candidates, usable = model_candidates(key)
    print(f"gemini: key OK, {len(usable)} models; trying {candidates[:5]}; voice {voice}", flush=True)

    # self-improving edge: steer topic choice with the channel's own measured results
    # (from the daily intelligence loop). Optional — never block the write if it's absent.
    brief = ""
    targets = []
    if not args.topic:
        try:
            from insights import performance_brief, viral_targets
            brief = performance_brief()
            targets = viral_targets()
            print(f"insights: perf signal {'on' if brief else 'off'}; "
                  f"{len(targets)} mined viral targets", flush=True)
        except Exception as e:
            print(f"insights unavailable ({e}) — writing unguided", flush=True)

    recent = recent_topics()
    # don't hand the writer a viral target we've already made (keeps the loop fresh)
    targets = [t for t in targets if not too_similar(t, recent)]
    prompt = build_prompt(voice, recent, args.topic, brief, targets)
    obj = emotion = model = None
    # find a model that actually answers, then get a valid script from it
    for cand in candidates[:6]:
        for attempt in (1, 2, 3):
            try:
                cand_obj = generate(key, cand, prompt)
                emotion = validate(cand_obj)
                if not args.topic and too_similar(cand_obj.get("topic", ""), recent):
                    raise ValueError(f"topic too similar to a recent one: {cand_obj.get('topic')!r}")
                obj, model = cand_obj, cand
                break
            except (ValueError, json.JSONDecodeError) as e:
                print(f"{cand} attempt {attempt}: invalid script ({e}) — retrying", flush=True)
            except RuntimeError as e:
                print(f"{cand}: {e} — next model", flush=True)
                break  # endpoint/model problem: move on
        if obj is not None:
            break
    if obj is None:
        print("ERROR: no Gemini model returned a valid script", file=sys.stderr)
        return 1
    print(f"gemini: generated with {model}", flush=True)

    script = {"voice": voice, "speed": 1.0, "lead": 0.3, "outro": 0.8, "gap": 0.2,
              "emotion": emotion, "music": "bed", "topic": (obj.get("topic") or "").strip(),
              "lines": [{"text": ln["text"].strip(), "say": ln["say"].strip(),
                         "caps": ln["caps"].strip(), "visual": ln["visual"].strip()}
                        for ln in obj["lines"]]}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(script, f, ensure_ascii=False, indent=2)

    print(f"\nSCRIPT_OK topic={obj.get('topic')!r} emotion={emotion} "
          f"lines={len(script['lines'])} voice={voice}", flush=True)
    print(f"  wrote {args.out}", flush=True)
    print("  hook:", script["lines"][0]["text"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
