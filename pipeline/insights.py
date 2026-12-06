#!/usr/bin/env python3
"""insights.py — distill "what's working" from the intelligence loop, for the writer.

Reads the newest state/metrics/<date>.json (written daily, 24/7, by analytics_pull.py in
the cloud intelligence loop) and returns a compact, honesty-gated performance brief that
the script writer (gen_script.py) uses to lean toward the channel's own proven curiosity
shapes and away from weak ones — WITHOUT ever reusing an exact topic. This is the feedback
edge that makes topic choice self-improving: yesterday's measured results steer today's write.

Fair metric = views/day-live (cumulative views are age-biased), matching performance_analysis.py.
Honesty: if there aren't enough judgeable videos, it returns "" and the writer proceeds
unguided — it never fabricates a signal from thin data.

    python3 pipeline/insights.py            # print the brief (debug)
    from insights import performance_brief   # -> str  ("" when not enough data)
"""
from __future__ import annotations

import glob
import json
import os
import statistics
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = os.path.join(REPO, "state", "metrics")
GROWTH_IDEAS = os.path.join(REPO, "pipeline", "growth-engine", "ranked-ideas.json")


def viral_targets(top_n=12):
    """The niche's current highest-demand topics, mined from competitor outliers by
    growth.yml (scored in ranked-ideas.json, best 'wtd' first). These are PROVEN-demand
    ideas to adapt into original shorts — the engine's path to a breakout. [] if none."""
    try:
        d = json.load(open(GROWTH_IDEAS, encoding="utf-8"))
    except Exception:
        return []
    items = d if isinstance(d, list) else (d.get("ranked") or d.get("ideas") or [])
    items = [i for i in items if isinstance(i, dict) and (i.get("title") or "").strip()]
    items.sort(key=lambda x: x.get("wtd", x.get("score", 0)), reverse=True)
    return [i["title"].strip() for i in items[:top_n]]
MIN_AGE_DAYS = 2.0     # a video younger than this hasn't had a fair chance; ignore it
MIN_SAMPLE = 10        # honesty gate: don't steer on fewer than this many judgeable videos


def _age_days(published_at, metric_date):
    try:
        p = datetime.fromisoformat((published_at or "").replace("Z", "+00:00"))
        m = datetime.fromisoformat(metric_date)
        if m.tzinfo is None:
            m = m.replace(tzinfo=timezone.utc)
        return max(1.0, (m - p).total_seconds() / 86400.0)
    except Exception:
        return 1.0


def latest_metrics():
    files = sorted(glob.glob(os.path.join(METRICS, "*.json")))
    for f in reversed(files):
        try:
            return json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
    return None


def ranked(data):
    """Videos old enough to judge, best-first by views/day-live."""
    out = []
    default_date = data.get("date", "")
    for v in data.get("videos", []):
        m = v.get("metrics") or {}
        views = m.get("views", 0) or 0
        age = _age_days(v.get("published_at", ""), v.get("metric_date", default_date))
        if age < MIN_AGE_DAYS:
            continue
        out.append({
            "title": (v.get("title") or "").strip(),
            "views": views,
            "vpd": views / age,
            "ret": m.get("averageViewPercentage", 0) or 0,
            "dur": v.get("duration_s", 0) or 0,
        })
    out.sort(key=lambda x: x["vpd"], reverse=True)
    return out


def performance_brief(top_n=8, weak_n=5):
    data = latest_metrics()
    if not data:
        return ""
    rk = ranked(data)
    if len(rk) < MIN_SAMPLE:
        return ""
    median_vpd = statistics.median(r["vpd"] for r in rk)
    median_ret = statistics.median(r["ret"] for r in rk if r["ret"] > 0) if any(r["ret"] > 0 for r in rk) else 0
    top = rk[:top_n]
    seen = {r["title"] for r in top}
    # "weak" = low on BOTH reach AND retention. A low-reach / HIGH-retention video is a
    # distribution problem, not a bad content shape — never tell the writer to avoid it.
    weak = [r for r in rk if r["views"] > 0 and r["title"] not in seen
            and r["vpd"] < median_vpd and r["ret"] < median_ret]
    weak = sorted(weak, key=lambda x: (x["vpd"], x["ret"]))[:weak_n]
    top_durs = [r["dur"] for r in top if r["dur"]]
    len_hint = int(statistics.median(top_durs)) if top_durs else 0

    def line(r):
        return f'  - "{r["title"]}" — {r["vpd"]:.1f} views/day, {r["ret"]:.0f}% watched'

    out = [f"PERFORMANCE SIGNAL — from this channel's OWN last {len(rk)} measured shorts "
           f"(fair metric: views/day-live; channel median {median_vpd:.1f}/day)."]
    if len_hint:
        out.append(f"Winners mostly run ~{len_hint}s — keep it that tight.")
    out.append("These shapes WON. Match their curiosity energy, specificity and payoff — "
               "but pick a DIFFERENT topic (never reuse one of these):")
    out += [line(r) for r in top]
    if weak:
        out.append("These UNDERPERFORMED. Avoid this shape / framing:")
        out += [line(r) for r in weak]
    out.append("Choose a fresh topic whose curiosity shape resembles the winners above.")
    return "\n".join(out)


if __name__ == "__main__":
    b = performance_brief()
    print(b if b else "(no usable performance signal yet — need >=%d judgeable videos)" % MIN_SAMPLE)
