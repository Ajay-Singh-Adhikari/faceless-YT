#!/usr/bin/env python3
"""gen_plates_cloud.py — $0 scene plates in the cloud (no Mac GPU, no key, no card).

Cloud replacement for gen_plates.py (DreamShaper/MPS). Fetches each plate from the
Pollinations FREE anonymous tier, strips the corner watermark, and upscales to the
locked 4K 9:16 (2160x3840). Same CLI + plan.json contract as gen_plates.py, so the
rest of the pipeline is unchanged.

  python3 -u pipeline/gen_plates_cloud.py <plan.json> <out_dir> [name1 name2 ...]

plan.json: { "plates": { "p01_name": {"prompt": "...", "seed": 101}, ... } }

Notes (proven 2026-12-05): model=flux and nologo are PAID gates (HTTP 402); the
default model is free but rate-limited, so we space requests and retry on 402.
Set STUB_PLATES=1 to write blank plates (fast offline test, no network).
"""
from __future__ import annotations

import io
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

W, H = 2160, 3840           # locked 4K 9:16 output
REQ_W, REQ_H = 896, 1600    # what we ask Pollinations for (it returns ~574x1026)
RATIO = 9 / 16

# Flux ignores "no face" negatives, so we steer it POSITIVELY toward an empty,
# environmental frame on every plate (the channel style forbids clear faces). The
# script's visual prompts already avoid human subjects; this is the second layer.
STYLE_SUFFIX = (", wide environmental cinematic shot, scenery and objects only, "
                "empty of people, no person, unoccupied, atmospheric, highly detailed")


def fetch(prompt, seed, timeout=180):
    q = urllib.parse.urlencode({"width": REQ_W, "height": REQ_H, "seed": seed})
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?" + q
    req = urllib.request.Request(url, headers={"User-Agent": "addy-plates/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def finish(data, Image, ImageFilter):
    """de-watermark (drop bottom strip), center-crop to 9:16, upscale to 4K."""
    img = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = img.size
    h2 = int(h * 0.93)                       # drop bottom ~7% (corner watermark)
    img = img.crop((0, 0, w, h2))
    w, h = img.size
    if w / h > RATIO:                        # too wide -> crop width
        nw = int(h * RATIO)
        x0 = (w - nw) // 2
        img = img.crop((x0, 0, x0 + nw, h))
    else:                                    # too tall -> crop height from top
        nh = int(w / RATIO)
        img = img.crop((0, 0, w, nh))
    img = img.resize((W, H), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=2, percent=80, threshold=3))
    return img


def main():
    import json
    if len(sys.argv) < 3:
        print("usage: gen_plates_cloud.py <plan.json> <out_dir> [names...]", file=sys.stderr)
        return 2
    plan = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    plates = plan["plates"]
    want = sys.argv[3:] or list(plates)

    from PIL import Image, ImageFilter

    if os.environ.get("STUB_PLATES") == "1":
        for name in want:
            Image.new("RGB", (W, H), (20, 24, 40)).save(out / f"{name}.png")
            print(f"{name}: STUB", flush=True)
        print("PLATES DONE (stub)", flush=True)
        return 0

    # 402 on the free tier = "slow down": back off hard and retry patiently.
    BACKOFF = [25, 45, 70, 100, 140, 180]
    ok, last_good = 0, None
    for idx, name in enumerate(want):
        if idx:
            time.sleep(25)                   # spacing between plates
        spec = plates[name]
        prompt = spec["prompt"] + STYLE_SUFFIX
        seed = int(spec.get("seed", abs(hash(name)) % 100000))
        data = None
        for attempt, wait in enumerate(BACKOFF, 1):
            try:
                data = fetch(prompt, seed)
                break
            except Exception as e:
                print(f"{name} attempt {attempt}: {e} (wait {wait}s)", flush=True)
                time.sleep(wait)
        dest = out / f"{name}.png"
        if data:
            finish(data, Image, ImageFilter).save(dest)
            last_good = dest
            print(f"{name}: OK {len(data)/1024:.0f}KB seed={seed} -> {dest}", flush=True)
            ok += 1
        elif last_good is not None:
            # graceful fallback: reuse the previous plate so one stubborn fetch
            # doesn't waste the whole build. Logged loudly for review.
            Image.open(last_good).save(dest)
            print(f"{name}: FALLBACK reused {last_good.name} (rate-limited out)", flush=True)
        else:
            print(f"ERROR: {name} failed and no prior plate to reuse", file=sys.stderr)
            return 1

    print(f"PLATES DONE {ok}/{len(want)} fetched ({len(want)-ok} fallback) at {W}x{H}", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
