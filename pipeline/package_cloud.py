#!/usr/bin/env python3
"""package_cloud.py — write YT/IG/FB publish packages from a built script ($0, cloud).

Deterministic packaging for the cloud bridge: reads <project>/script.json (the hook +
caps the writer produced) and writes youtube.json / instagram.json / facebook.json into
<project>, in the exact schema the uploaders (upload_youtube/instagram/facebook.py) read.
Honest Hinglish copy, never the words "AI"/"faceless". No network, pure stdlib.

  python3 -u pipeline/package_cloud.py <project_dir>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BANNED = ("ai", "faceless", "artificial intelligence")
# niche tags every short carries (lowercase, no '#')
FIXED_TAGS = ["shorts", "facts", "hindi", "kyahotahai", "didyouknow", "gyan", "amazingfacts"]


def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()


def accent_words(lines):
    """The *starred caption words — good, specific hashtags/tags."""
    out = []
    for ln in lines:
        for tk in ln.get("caps", "").split():
            if "*" in tk:
                w = re.sub(r"[^a-z0-9]", "", tk.replace("*", "").lower())
                if w and w not in out and not w.isdigit():
                    out.append(w)
    return out


def guard(text):
    low = text.lower()
    for b in BANNED:
        if re.search(rf"\b{re.escape(b)}\b", low):
            raise SystemExit(f"package: banned word {b!r} in generated copy")
    return text


def main():
    if len(sys.argv) != 2:
        print("usage: package_cloud.py <project_dir>", file=sys.stderr)
        return 2
    P = Path(sys.argv[1])
    S = json.loads((P / "script.json").read_text())
    lines = S["lines"]
    if not lines:
        raise SystemExit("package: script has no lines")

    hook = clean(lines[0]["text"]).rstrip(".!?")
    title = hook
    if len(title) > 88:                      # leave room for " #Shorts", stay <100
        title = title[:87].rsplit(" ", 1)[0] + "…"
    title = f"{title} #Shorts"[:100]

    tags = []
    for w in accent_words(lines) + FIXED_TAGS:
        if w not in tags:
            tags.append(w)
    tags = tags[:20]
    hashtags = ["#" + t for t in tags[:8]]

    body_hook = clean(lines[0]["text"])
    payoff = clean(lines[-1]["text"])
    description = guard(f"{body_hook}\n\n{payoff}\n\n" + " ".join(hashtags))
    caption = guard(f"{body_hook}\n\n" + " ".join("#" + t for t in tags[:12]))
    guard(title)

    youtube = {"title": title, "description": description, "tags": tags,
               "privacy": "public", "category_id": "24", "language": "hi",
               "video": "video.mp4", "cover": "cover.jpg"}
    instagram = {"caption": caption, "hashtags": ["#" + t for t in tags[:12]],
                 "video": "video.mp4", "cover": "cover.jpg", "thumb_offset": 2000}
    facebook = {"title": title.replace(" #Shorts", ""), "description": description,
                "hashtags": hashtags, "video": "video.mp4", "cover": "cover.jpg"}

    for name, data in (("youtube.json", youtube), ("instagram.json", instagram),
                       ("facebook.json", facebook)):
        (P / name).write_text(json.dumps(data, ensure_ascii=False, indent=2))

    print(f"PACKAGE_OK title={title!r} tags={len(tags)} -> {P}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
