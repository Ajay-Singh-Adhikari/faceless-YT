#!/usr/bin/env python3
"""performance_analysis.py — Skill 2: Historical Performance Analysis (Phase 2).

Reads the accumulated per-video metrics (state/metrics/*.json from analytics_pull)
and answers the owner's real question: WHICH format / length / publish-day / publish-
time / hook actually performs — each cut reported with a **sample count + confidence
label**, never a bare average. Enforces the brain/19 honest-statistics gate:

  - At ~26 subs / ~150 recent videos almost every cut is UNDERPOWERED. So we:
    * normalize for exposure time (views-per-day-live — cumulative views are age-biased),
    * report effect size (× vs the format's median) AND n for every arm,
    * label confidence high|medium|low|insufficient-data,
    * NEVER call a "winner" below min_samples per arm — we say "lean toward X (n=…, low confidence)",
    * never fabricate: a cut with no powered arm is written as "insufficient data".

Also: scores past prediction accuracy (if any recommendations exist) and seeds the
experiments framework with the single highest-leverage test to run next.

Outputs:
  - state/analysis/<YYYY-Www>.md   — ranked cuts with n + confidence
  - state/experiments/<id>.json    — proposed next experiment (status: gathering)

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/performance_analysis.py
Run weekly + on-demand. No credentials (reads local metrics only).
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import statistics as st

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS_DIR = os.path.join(REPO, "state", "metrics")
ANALYSIS_DIR = os.path.join(REPO, "state", "analysis")
EXPERIMENTS_DIR = os.path.join(REPO, "state", "experiments")
RECS_DIR = os.path.join(REPO, "state", "recommendations")

MIN_SAMPLES = 10          # matches schema.sql experiments.min_samples; no "winner" below this
IST = dt.timedelta(hours=5, minutes=30)


def confidence(n: int) -> str:
    if n >= 30:
        return "medium"          # at this channel size we never claim 'high'
    if n >= MIN_SAMPLES:
        return "low"
    return "insufficient-data"


def _ist(published_at: str):
    try:
        u = dt.datetime.fromisoformat(published_at.replace("Z", "+00:00"))
        return (u + IST).replace(tzinfo=None)
    except Exception:
        return None


def length_band(d):
    if d is None:
        return "unknown"
    if d <= 30:
        return "0-30s"
    if d <= 60:
        return "31-60s"
    if d <= 180:
        return "61-180s"
    return "181s+ (long)"


def time_bucket(h):
    return ("night 0-5" if h < 6 else "morning 6-11" if h < 12
            else "afternoon 12-17" if h < 18 else "evening 18-23")


def load_records():
    """Latest row per video_id across all metrics snapshots. Derives fair fields."""
    by_id = {}
    today = dt.date.today()
    for path in sorted(glob.glob(os.path.join(METRICS_DIR, "*.json"))):
        snap = json.load(open(path, encoding="utf-8"))
        for v in snap.get("videos", []):
            m = v.get("metrics")
            if not m:
                continue
            pub = v.get("published_at") or ""
            ist = _ist(pub)
            try:
                days_live = max(1, (today - dt.date.fromisoformat(pub[:10])).days)
            except Exception:
                days_live = 1
            views = m.get("views") or 0
            rec = {
                "video_id": v["video_id"],
                "title": v.get("title", ""),
                "content_type": v.get("content_type") or "unknown",
                "duration_s": v.get("duration_s"),
                "published_at": pub,
                "days_live": days_live,
                "views": views,
                "views_per_day": round(views / days_live, 2),
                "avg_view_pct": m.get("averageViewPercentage"),
                "avg_view_dur_s": m.get("averageViewDuration"),
                "subs_net": (m.get("subscribersGained") or 0) - (m.get("subscribersLost") or 0),
                "likes": m.get("likes") or 0,
                "comments": m.get("comments") or 0,
                "dow": ist.strftime("%a") if ist else None,
                "hour_bucket": time_bucket(ist.hour) if ist else None,
                "length_band": length_band(v.get("duration_s")),
            }
            by_id[rec["video_id"]] = rec  # later snapshot overwrites earlier
    return list(by_id.values())


def _median(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(st.median(xs), 2) if xs else None


def cut(records, keyname, baseline_vpd):
    """Group by a field; per arm: n, median views/day, median avg-view-%, ×baseline, confidence."""
    groups = {}
    for r in records:
        k = r.get(keyname)
        if k is None:
            continue
        groups.setdefault(k, []).append(r)
    arms = []
    for k, rs in groups.items():
        mvpd = _median([r["views_per_day"] for r in rs])
        arms.append({
            "arm": k, "n": len(rs),
            "median_views_per_day": mvpd,
            "median_avg_view_pct": _median([r["avg_view_pct"] for r in rs]),
            "x_baseline": round(mvpd / baseline_vpd, 2) if (mvpd is not None and baseline_vpd) else None,
            "confidence": confidence(len(rs)),
        })
    arms.sort(key=lambda a: (a["median_views_per_day"] or 0), reverse=True)
    return arms


def verdict_line(arms):
    """Honest verdict: only lean on arms that clear min_samples; else say underpowered."""
    powered = [a for a in arms if a["n"] >= MIN_SAMPLES]
    if not powered:
        return f"insufficient data — every arm is below n={MIN_SAMPLES}; gather more before concluding."
    best = powered[0]
    if len(powered) == 1:
        return (f"only '{best['arm']}' is powered (n={best['n']}); can't compare arms yet.")
    second = powered[1]
    b, s = best['median_views_per_day'] or 0, second['median_views_per_day'] or 0
    if s > 0:
        comp = f"{round(b / s, 2)}× the next arm '{second['arm']}'"
    elif b > 0:
        comp = f"far ahead — the next arm '{second['arm']}' sits at ~0 views/day"
    else:
        comp = "but all powered arms are at ~0 views/day (nothing is working here)"
    return (f"lean toward '{best['arm']}' (n={best['n']}, {b} views/day, {comp}) "
            f"— {best['confidence']} confidence.")


def prediction_accuracy():
    """Score past recommendations vs actuals, if any exist yet."""
    recs = sorted(glob.glob(os.path.join(RECS_DIR, "*.json")))
    if not recs:
        return 0, "no recommendations recorded yet — nothing to score (expected this early)."
    # scaffold: real join to metrics happens once content-strategy writes predictions
    return len(recs), f"{len(recs)} recommendation file(s) present; accuracy join runs once predictions carry a target metric."


def propose_experiment(cuts_by_name, week_id):
    """Seed ONE highest-leverage experiment (hook > packaging > length > time), honestly
    labeled 'gathering'. We only propose where there's at least a weak signal to chase."""
    # length is the most sample-rich lever we can test cleanly here
    length_arms = [a for a in cuts_by_name.get("length_band", []) if a["n"] >= MIN_SAMPLES]
    if len(length_arms) >= 2:
        top, nxt = length_arms[0], length_arms[1]
        exp = {
            "experiment_id": f"{week_id}-length-{str(top['arm']).split()[0]}-vs-{str(nxt['arm']).split()[0]}",
            "hypothesis": f"{top['arm']} videos out-perform {nxt['arm']} on views/day",
            "variable": "length", "variant": top["arm"], "control": nxt["arm"],
            "metric": "views_per_day", "started_on": dt.date.today().isoformat(),
            "min_samples": MIN_SAMPLES,
            "samples_variant": top["n"], "samples_control": nxt["n"],
            "status": "gathering",
            "confidence": "low",
            "notes": "seeded cross-sectionally; confirm prospectively by publishing matched pairs.",
        }
        os.makedirs(EXPERIMENTS_DIR, exist_ok=True)
        path = os.path.join(EXPERIMENTS_DIR, exp["experiment_id"] + ".json")
        json.dump(exp, open(path, "w", encoding="utf-8"), indent=2)
        return exp, os.path.relpath(path, REPO)
    return None, None


def run(date=None):
    records = load_records()
    if not records:
        return "no-data", "", "no state/metrics/*.json yet — run analytics_pull.py first"
    today = dt.date.today()
    y, w, _ = today.isocalendar()
    week_id = f"{y}-W{w:02d}"

    baseline_vpd = _median([r["views_per_day"] for r in records]) or 1
    baseline_avp = _median([r["avg_view_pct"] for r in records])

    cuts = {name: cut(records, name, baseline_vpd)
            for name in ("content_type", "length_band", "dow", "hour_bucket")}

    n_recs, acc_note = prediction_accuracy()
    exp, exp_path = propose_experiment(cuts, week_id)

    # top + bottom videos by the fair metric
    ranked = sorted(records, key=lambda r: r["views_per_day"], reverse=True)

    lines = [f"# Historical Performance Analysis — {week_id}", "",
             f"*Generated {today.isoformat()} from {len(records)} videos "
             f"(state/metrics). Fair metric = **views/day-live** (cumulative views are "
             f"age-biased). Baseline (channel median) = {baseline_vpd} views/day, "
             f"{baseline_avp}% avg-view. Honest-statistics gate: no 'winner' below "
             f"n={MIN_SAMPLES}; 'high' confidence is never claimed at this channel size.*", ""]

    titles = {"content_type": "By format", "length_band": "By length band",
              "dow": "By publish day (IST)", "hour_bucket": "By publish time (IST)"}
    for name, arms in cuts.items():
        lines.append(f"## {titles[name]}")
        lines.append("| arm | n | views/day | avg-view-% | ×baseline | confidence |")
        lines.append("|---|---|---|---|---|---|")
        for a in arms:
            lines.append(f"| {a['arm']} | {a['n']} | {a['median_views_per_day']} | "
                         f"{a['median_avg_view_pct']} | {a['x_baseline']} | {a['confidence']} |")
        lines.append(f"\n**Read:** {verdict_line(arms)}\n")

    lines.append("## Top 5 videos (views/day-live)")
    for r in ranked[:5]:
        lines.append(f"- {r['views_per_day']}/day ({r['views']} total, {r['days_live']}d) · "
                     f"{r['avg_view_pct']}% avg-view · {r['length_band']} · {r['title'][:60]}")
    lines.append("\n## Bottom 5 videos (views/day-live)")
    for r in ranked[-5:]:
        lines.append(f"- {r['views_per_day']}/day · {r['avg_view_pct']}% avg-view · "
                     f"{r['length_band']} · {r['title'][:60]}")

    lines += ["", "## Prediction accuracy", f"- {acc_note}"]
    lines += ["", "## Next experiment (seeded)"]
    lines.append(f"- {exp['experiment_id']}: {exp['hypothesis']} (n variant={exp['samples_variant']}, "
                 f"control={exp['samples_control']}, {exp['confidence']} confidence) → {exp_path}"
                 if exp else "- no cut has two powered arms yet — nothing honest to seed.")
    lines += ["", "## Honest limitations",
              f"- Cross-sectional on the current window; longitudinal trends need more daily snapshots.",
              "- `lane`/`archetype` not yet tagged per video (analytics has no such field) — "
              "add a lane map (used-topics.log join) to unlock lane cuts.",
              "- Views/day normalizes exposure but not topic/packaging differences — treat all as directional."]

    os.makedirs(ANALYSIS_DIR, exist_ok=True)
    out = os.path.join(ANALYSIS_DIR, f"{week_id}.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    detail = (f"{len(records)} videos · baseline {baseline_vpd} views/day · "
              f"cuts: {', '.join(cuts)} · experiment {'seeded' if exp else 'none'}")
    return "ok", os.path.relpath(out, REPO), detail


def main(argv=None):
    status, out, detail = run(argv[0] if argv else None)
    if status == "no-data":
        print(detail)
        return 2
    print(f"\n=== performance_analysis: {status} ===\n{detail}\n  analysis -> {out}")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
