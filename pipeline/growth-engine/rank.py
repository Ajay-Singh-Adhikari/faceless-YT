#!/usr/bin/env python3
"""rank.py — rank collected Shorts by MULTIPLE OVER EACH CHANNEL'S OWN MEDIAN.

    python3 rank.py                # reads collected.json -> prints + writes ranked.json
    python3 rank.py --min 2.0      # only show outliers >= 2.0x (default 1.8)

Raw views rank channel size, not ideas. A 400k video on a 2M channel is a normal Tuesday; a 400k
video on a channel whose median is 30k is the thing worth studying. So every video is scored as a
multiple of its own channel's median — which needs >=4 videos per channel to mean anything, else
the channel is skipped and said so. The multiple is the signal; the title is the idea to study.
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    a = sys.argv[1:]
    lo = float(a[a.index("--min") + 1]) if "--min" in a else 1.8
    rows = json.load(open(os.path.join(HERE, "collected.json"), encoding="utf-8"))
    by = {}
    for r in rows:
        by.setdefault(r.get("channel", "?"), []).append(r)
    out, thin, medians = [], [], {}
    for ch, vids in by.items():
        views = [float(v.get("views", 0) or 0) for v in vids]
        med = statistics.median(views) if views else 0
        medians[ch] = int(med)
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            m = (float(v.get("views", 0) or 0) / med) if med else 0
            out.append({"lane": v.get("lane"), "channel": ch, "clean": v.get("clean", True),
                        "title": v.get("title", ""), "views": int(v.get("views", 0) or 0),
                        "median": int(med), "multiple": round(m, 2), "url": v.get("url", "")})
    out.sort(key=lambda r: -r["multiple"])

    print(f"\n  {len(rows)} videos / {len(by)} channels — outliers at {lo}x+ (CLEAN proxies starred)\n")
    for r in [x for x in out if x["multiple"] >= lo][:30]:
        star = "*" if r["clean"] else " "
        print(f"  {star}{r['multiple']:6.1f}x  {r['views']:>10,} vs {r['median']:>8,}  [{r['lane'][:13]:<13}] {r['title'][:52]}")
    if thin:
        print("\n  skipped (<4 videos, no real median): " + ", ".join(f"{c}({n})" for c, n in thin[:8]))

    # per-lane top (clean channels only) — the lane signal
    print("\n  === per-lane winners (clean proxies only) ===")
    lanes = {}
    for r in out:
        if r["clean"]:
            lanes.setdefault(r["lane"], []).append(r)
    for lane, v in lanes.items():
        print(f"\n  -- {lane} --")
        for r in sorted(v, key=lambda x: -x["multiple"])[:6]:
            print(f"     {r['multiple']:6.1f}x  {r['views']:>10,}  {r['title'][:56]}")

    dest = os.path.join(HERE, "ranked.json")
    json.dump({"min": lo, "medians": medians, "outliers": out, "skipped_thin": thin},
              open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n  wrote {dest}\n")


if __name__ == "__main__":
    main()
