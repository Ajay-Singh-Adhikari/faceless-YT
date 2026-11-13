#!/usr/bin/env python3
"""collect.py — pull recent Shorts (title + view count) for every channel in channels.json.

    python3 collect.py                 # -> collected.json
    python3 collect.py --n 40          # override per-channel count

Read, do not scrape: uses yt-dlp flat extraction of public /shorts listings only — no login,
no credentials. view_count is enough to rank by multiple-over-median (rank.py); duration/other
fields are not needed. Channels that fail (region block, no /shorts) are skipped with a note.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_channels():
    cfg = json.load(open(os.path.join(HERE, "channels.json"), encoding="utf-8"))
    n = cfg.get("per_channel", 30)
    rows = []
    for lane, chans in cfg.get("lanes", {}).items():
        for ch in chans:
            rows.append({"lane": lane, "name": ch["name"], "url": ch["url"], "clean": ch.get("clean", True)})
    return n, rows


def pull(url, n):
    p = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(n), "-J", url],
                       capture_output=True, text=True, timeout=120)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError((p.stderr or "no output").strip()[:120])
    return json.loads(p.stdout)


def main():
    a = sys.argv[1:]
    n_override = int(a[a.index("--n") + 1]) if "--n" in a else None
    n_cfg, chans = load_channels()
    n = n_override or n_cfg
    out = []
    for ch in chans:
        try:
            d = pull(ch["url"], n)
            got = 0
            for e in (d.get("entries") or []):
                v, t = e.get("view_count"), e.get("title")
                if v is None or not t:
                    continue
                out.append({"lane": ch["lane"], "channel": ch["name"], "clean": ch["clean"],
                            "title": t, "views": int(v), "url": e.get("url") or e.get("id", "")})
                got += 1
            print(f"OK   {ch['name']}: {got} videos with views", file=sys.stderr)
        except Exception as ex:
            print(f"SKIP {ch['name']}: {ex}", file=sys.stderr)
    dest = os.path.join(HERE, "collected.json")
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nwrote {dest} with {len(out)} videos across {len({r['channel'] for r in out})} channels", file=sys.stderr)


if __name__ == "__main__":
    main()
