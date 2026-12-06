#!/usr/bin/env python3
"""build_plan.py — turn a voiced script into a HyperFrames plan.json ($0, cloud).

Reads <project>/script.json (lines with caps + visual) and <project>/data/lines.json
(exact per-line voice times) and writes <project>/plan.json in the build_video.py
contract: one plate per line, contiguous Ken-Burns shots synced to the voice,
glass-pill captions timed to each spoken line, a hook headline on frame 1, and an
end-card CTA. Deterministic — no fabrication, timings come straight from the voice.

  python3 -u pipeline/build_plan.py <project_dir>
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

FPS, W, H = 24, 2160, 3840
# cap network fetches (the free image tier is rate-limited); long-form sets MAX_PLATES higher
MAX_PLATES = int(os.environ.get("MAX_PLATES", "6"))
KB = ["push_in_slow", "pan_right", "zoom_out", "push_in", "pan_left",
      "pan_up", "push_in_fast", "pan_down"]


def parse_caps(caps):
    """'girne ka *jhatka' -> (text='girne ka jhatka', highlight='jhatka')."""
    toks = caps.split()
    hl = ""
    for tk in toks:
        if "*" in tk:
            hl = tk.replace("*", "")
            break
    return caps.replace("*", "").strip(), hl


def main():
    if len(sys.argv) != 2:
        print("usage: build_plan.py <project_dir>", file=sys.stderr)
        return 2
    P = Path(sys.argv[1])
    S = json.loads((P / "script.json").read_text())
    L = json.loads((P / "data" / "lines.json").read_text())
    slines = S["lines"]
    tlines = L["lines"]
    total = round(float(L["duration"]), 3)
    n = len(slines)
    if n != len(tlines):
        print(f"ERROR: {n} script lines vs {len(tlines)} voiced lines", file=sys.stderr)
        return 1

    # group adjacent lines so we fetch at most MAX_PLATES images (rate-limit safe);
    # each line still gets its own Ken-Burns shot, sharing its group's plate.
    gsize = max(1, math.ceil(n / MAX_PLATES))
    nplates = math.ceil(n / gsize)
    plates, shots, captions = {}, [], []
    for p in range(nplates):
        plates[f"p{p:02d}"] = {"prompt": slines[p * gsize]["visual"], "seed": 1001 + p}

    # the hook headline (top) shows line 0's words on frame 1; compute its window
    # first so the bottom caption for line 0 never duplicates it at the same instant.
    HOOK_START = 0.25
    hook_dur = round(min(2.6, max(1.4, float(tlines[0]["end"]))), 3)
    hook_end = round(HOOK_START + hook_dur, 3)

    for i in range(n):
        name = f"p{i // gsize:02d}"
        start = 0.0 if i == 0 else round(float(tlines[i]["start"]), 3)
        end = total if i == n - 1 else round(float(tlines[i + 1]["start"]), 3)
        shots.append([f"c{i:02d}", start, end, name, KB[i % len(KB)]])
        text, hl = parse_caps(slines[i]["caps"])
        c_start = round(float(tlines[i]["start"]), 3)
        c_end = round(float(tlines[i]["end"]), 3)
        if i == 0:
            # don't echo the headline: start the caption only once the headline has
            # cleared; if that leaves no real window, skip it (the headline said it).
            c_start = max(c_start, hook_end)
            if c_end - c_start < 0.35:
                continue
        captions.append([c_start, c_end, text, hl])

    # hook headline on frame 1 (from line 0's accent caption)
    htext, hhl = parse_caps(slines[0]["caps"])
    if hhl:
        htext = htext.replace(hhl, f"<hl>{hhl}</hl>", 1)
    overlays = [
        {"type": "headline", "id": "hook", "start": HOOK_START, "dur": hook_dur, "text": htext},
        {"type": "endcard", "id": "end", "start": round(max(0.0, total - 2.2), 3),
         "dur": 2.2, "q": "Aur bhi? Follow karo", "mark": "▶"},
    ]

    plan = {"total": total, "fps": FPS, "w": W, "h": H,
            "plates": plates, "shots": shots, "captions": captions, "overlays": overlays}
    (P / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    print(f"PLAN_OK {n} plates/shots, {len(captions)} captions, total {total}s -> {P/'plan.json'}",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
