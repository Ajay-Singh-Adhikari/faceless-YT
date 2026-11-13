#!/usr/bin/env python3
"""compose_cover.py — guarantee a composed, text-forward cover for a staged post dir.

Wired into run.sh (post_dir) so it ALWAYS runs before scheduling, independent of whether the
build remembered to compose one. Best-effort: it never aborts posting — on any failure it keeps
an existing cover.jpg, or falls back to a non-black video frame, so the Cover check still passes.

What it does, in order of preference for the PLATE (the background image):
  1. `<dir>/cover.json` "plate"  — an explicit (clean) plate the build rendered
  2. `<project>/renders/cover-plate.png` — a caption-free plate (if the build made one)
  3. a frame from `<dir>/video.mp4` at `t` (the final render — may carry burned captions;
     the scrim suppresses small ones, so the build should pick a caption-light `t`)

Editorial text comes from `<dir>/cover.json` (written by the build, per packaging.md):
  { "headline": "धनुष *टूट* गया", "accent": "gold", "badge": "भाग 8",
    "kicker": "रामायण", "t": 9.5, "plate": "renders/cover-plate.png" }
If cover.json is absent it falls back to a headline derived from the title, and picks the accent
from the topic (gold for mythology/Ramayan, rose otherwise).

    python3 compose_cover.py <staged_dir>
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_cover import render_cover  # noqa: E402

MYTH = re.compile(r"ramayan|ramayana|mahabharat|shiv|ram\b|sita|ravan|hanuman|krishna|myth|katha|vanvaas|dhanush", re.I)
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why","ka","ke","ki","ko","se","mein","ne","hai","kya","par",
        "aur","jo","ye","woh","na","bhi"}


def first_json(dir_, *names):
    for n in names:
        p = os.path.join(dir_, n)
        if os.path.exists(p):
            try: return json.load(open(p))
            except Exception: pass
    return {}


def video_duration(v):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=noprint_wrappers=1:nokey=1", v],
                             capture_output=True, text=True).stdout.strip()
        return float(out)
    except Exception:
        return 0.0


def fallback_headline(title):
    """Pick up to 3 content words from the title; accent the last one."""
    words = [w for w in re.findall(r"[^\s|:·,.!?]+", title) if w.lower() not in STOP]
    words = words[:3] if words else ["DEKHO"]
    words[-1] = "*" + words[-1] + "*"
    return " ".join(words)


def resolve_plate(dir_, project, meta):
    # 1. explicit plate in cover.json (abs, or rel to dir / project)
    p = meta.get("plate")
    for base in ([""] if (p and os.path.isabs(p)) else [dir_, project or ""]):
        if p:
            cand = p if os.path.isabs(p) else os.path.join(base, p)
            if cand and os.path.exists(cand):
                return cand, None
    # 2. a caption-free plate the build rendered
    if project:
        cand = os.path.join(project, "renders", "cover-plate.png")
        if os.path.exists(cand):
            return cand, None
    # 3. fall back to the video (render_cover extracts a frame at t)
    return None, os.path.join(dir_, "video.mp4")


def main():
    if len(sys.argv) < 2:
        print("usage: compose_cover.py <staged_dir>", file=sys.stderr); sys.exit(2)
    dir_ = sys.argv[1]
    out = os.path.join(dir_, "cover.jpg")
    meta = first_json(dir_, "cover.json")
    yt = first_json(dir_, "youtube.json", "facebook.json")
    project = None
    pf = os.path.join(dir_, ".project")
    if os.path.exists(pf):
        project = open(pf).read().strip()

    headline = meta.get("headline") or fallback_headline(yt.get("title", "") or yt.get("topic", ""))
    topic_blob = " ".join([str(yt.get("topic", "")), str(yt.get("title", "")), " ".join(yt.get("tags", []) or [])])
    accent = meta.get("accent") or ("gold" if MYTH.search(topic_blob) else "rose")
    badge = meta.get("badge", "")
    kicker = meta.get("kicker", "")

    frame, video = resolve_plate(dir_, project, meta)
    t = float(meta.get("t") or (min(8.0, (video_duration(video) or 30) * 0.4) if video else 5.0))

    try:
        render_cover(out, headline, frame=frame, video=video, t=t,
                     kicker=kicker, badge=badge, accent=accent)
        print(f"  compose_cover: wrote {out} (headline={headline!r}, accent={accent}, "
              f"plate={'clean' if frame else 'video@%.1fs' % t})")
        return 0
    except Exception as e:
        print(f"  compose_cover: compose FAILED ({e})", file=sys.stderr)
        if os.path.exists(out) and os.path.getsize(out) > 10_000:
            print("  compose_cover: keeping the existing cover.jpg", file=sys.stderr); return 0
        # last resort: a non-black frame so the Cover check still passes
        v = os.path.join(dir_, "video.mp4")
        if os.path.exists(v):
            subprocess.run(["ffmpeg", "-y", "-ss", "3", "-i", v, "-frames:v", "1",
                            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                            out, "-loglevel", "error"])
            print("  compose_cover: wrote a plain fallback frame cover", file=sys.stderr)
        return 0  # never block posting


if __name__ == "__main__":
    sys.exit(main())
