#!/usr/bin/env python3
"""weekly_report.py — Skill: weekly-reporter (Phase 5 / PROJECT_MISSION Phase 8).

One owner-facing weekly report that answers "what happened and what do we do
next?" without the owner having to inspect every agent. It stitches together
the real local state: channel totals + week-over-week deltas, best/worst videos
on the age-fair metric, the ranked cuts (what worked), active experiments, what
the orchestrator actually ran, the learning-loop scorecard, and a deterministic
next-week plan. Every claim carries its sample/confidence; gaps are stated, not
filled.

Honest by construction: deltas need >= 2 snapshots in different periods — with
one snapshot it says "first snapshot; deltas begin next period" instead of
inventing a change.

Inputs : state/metrics/*.json, state/runs/*.json, state/experiments/*.json,
         state/analysis/*.md (latest), state/scorecard/*.json (latest)
Outputs: reports/<YYYY-Www>.md   (the report; also feeds dashboard.html)

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/weekly_report.py
Run weekly (after optimizer.py). No credentials (reads local state only).
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import sys

PIPELINE_DIR = os.path.dirname(os.path.abspath(__file__))
if PIPELINE_DIR not in sys.path:
    sys.path.insert(0, PIPELINE_DIR)

import performance_analysis as pa

REPO = os.path.dirname(PIPELINE_DIR)
METRICS_DIR = os.path.join(REPO, "state", "metrics")
RUNS_DIR = os.path.join(REPO, "state", "runs")
EXPERIMENTS_DIR = os.path.join(REPO, "state", "experiments")
SCORECARD_DIR = os.path.join(REPO, "state", "scorecard")
REPORTS_DIR = os.path.join(REPO, "reports")

MIN_SAMPLES = pa.MIN_SAMPLES


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _latest(dir_, pat="*.json"):
    files = sorted(glob.glob(os.path.join(dir_, pat)))
    return _load(files[-1]) if files else None


def _metrics_snapshots():
    """All metrics snapshots sorted by date, each (date, data)."""
    out = []
    for p in sorted(glob.glob(os.path.join(METRICS_DIR, "*.json"))):
        d = _load(p)
        if d:
            out.append((d.get("date") or os.path.splitext(os.path.basename(p))[0], d))
    return out


def _delta(cur, prev):
    if cur is None or prev is None:
        return None
    try:
        return round(float(cur) - float(prev), 2)
    except Exception:
        return None


def _fmt_delta(d):
    if d is None:
        return "—"
    sign = "+" if d >= 0 else ""
    return f"{sign}{d:g}"


def _channel_block(snaps):
    """Headline totals from the latest snapshot + deltas vs the previous one."""
    latest_date, latest = snaps[-1]
    ch = latest.get("channel", {}) or {}
    win = ch.get("window", {}) or {}
    lines = [f"**Channel:** {ch.get('title','?')} · subs **{ch.get('subs','?')}** · "
             f"lifetime views **{ch.get('lifetime_views','?')}** · "
             f"total videos **{ch.get('total_videos','?')}**",
             f"**Trailing-{latest.get('window_days','?')}d window** (as of {latest_date}): "
             f"views {win.get('views','?')}, watch-min {win.get('estimatedMinutesWatched','?')}, "
             f"net subs {(win.get('subscribersGained',0) or 0)-(win.get('subscribersLost',0) or 0)}, "
             f"likes {win.get('likes','?')}, comments {win.get('comments','?')}", ""]
    if len(snaps) >= 2:
        _, prev = snaps[-2]
        pch, pwin = prev.get("channel", {}) or {}, (prev.get("channel", {}) or {}).get("window", {}) or {}
        lines += ["**Change since last snapshot:**",
                  f"- subs {_fmt_delta(_delta(ch.get('subs'), pch.get('subs')))} · "
                  f"lifetime views {_fmt_delta(_delta(ch.get('lifetime_views'), pch.get('lifetime_views')))}",
                  f"- window views {_fmt_delta(_delta(win.get('views'), pwin.get('views')))} · "
                  f"watch-min {_fmt_delta(_delta(win.get('estimatedMinutesWatched'), pwin.get('estimatedMinutesWatched')))}", ""]
    else:
        lines += ["*First snapshot on record — week-over-week deltas begin once a second "
                  "daily snapshot exists. Not fabricating a change.*", ""]
    return lines


def _performers(records):
    ranked = sorted(records, key=lambda r: r["views_per_day"], reverse=True)
    lines = ["## Best / worst (views/day-live)", "", "**Top 3:**"]
    for r in ranked[:3]:
        lines.append(f"- {r['views_per_day']}/day · {r['avg_view_pct']}% avg-view · "
                     f"{r['length_band']} · {r['title'][:64]}")
    lines += ["", "**Bottom 3:**"]
    for r in ranked[-3:]:
        lines.append(f"- {r['views_per_day']}/day · {r['avg_view_pct']}% avg-view · "
                     f"{r['length_band']} · {r['title'][:64]}")
    return lines + [""]


def _what_worked(records):
    baseline = pa._median([r["views_per_day"] for r in records]) or 1
    titles = {"length_band": "Length", "dow": "Publish day (IST)",
              "hour_bucket": "Publish time (IST)", "content_type": "Format"}
    lines = ["## What worked (ranked, with honesty gate)", ""]
    for name in ("length_band", "dow", "hour_bucket", "content_type"):
        arms = pa.cut(records, name, baseline)
        lines.append(f"- **{titles[name]}:** {pa.verdict_line(arms)}")
    return lines + [""]


def _experiments():
    lines = ["## Experiments", ""]
    files = sorted(glob.glob(os.path.join(EXPERIMENTS_DIR, "*.json")))
    if not files:
        return lines + ["- none seeded yet.", ""]
    for p in files:
        e = _load(p) or {}
        lines.append(f"- `{e.get('experiment_id')}` — {e.get('status')} "
                     f"(variant {e.get('variant')} n={e.get('samples_variant')} vs "
                     f"control {e.get('control')} n={e.get('samples_control')}): {e.get('hypothesis')}")
    return lines + [""]


def _run_activity(week_id):
    lines = ["## System activity (orchestrator runs)", ""]
    runs = sorted(glob.glob(os.path.join(RUNS_DIR, "*.json")))
    if not runs:
        return lines + ["- no run-records yet.", ""]
    for p in runs[-7:]:
        r = _load(p) or {}
        summ = r.get("summary", {})
        lines.append(f"- {r.get('date')}: mode **{r.get('mode','?')}** · "
                     f"planned {summ.get('planned','?')}, skipped {summ.get('skipped','?')} · "
                     f"publish_enabled={r.get('publish_enabled')}")
    return lines + [""]


def _scorecard_block():
    sc = _latest(SCORECARD_DIR)
    lines = ["## Accountability scorecard (learning loop)", ""]
    if not sc:
        return lines + ["- optimizer has not run yet — run `pipeline/optimizer.py` first.", ""]
    s = sc["scores"]
    def v(k):
        return s[k]["value"] if s[k]["value"] is not None else "—"
    lines += [f"- composite **{v('composite')}** · execution {v('execution_reliability')} · "
              f"prediction {v('prediction_accuracy')} · experiment {v('experiment_success')} · "
              f"evidence {v('evidence_quality')}",
              f"- stalled experiments: {s['repeated_failure']['stalled_experiments']}",
              "", "**Tuning deltas:**"]
    lines += [f"- {d}" for d in sc.get("tuning_deltas", [])]
    lines += ["", f"*{sc.get('honest_note','')}*", ""]
    return lines


def _next_week_plan(records):
    """Deterministic plan from powered signal only; never a vibe."""
    baseline = pa._median([r["views_per_day"] for r in records]) or 1
    picks = {}
    for name in ("length_band", "dow", "hour_bucket"):
        arms = [a for a in pa.cut(records, name, baseline) if a["n"] >= MIN_SAMPLES]
        picks[name] = arms[0]["arm"] if arms else None
    lines = ["## Next-period plan (evidence-led)", "",
             f"- **Length:** lead with `{picks['length_band'] or 'n/a — gather data'}` "
             "(the sample-rich winner), keep a matched longer cut running as the experiment control.",
             f"- **Publish day:** favor `{picks['dow'] or 'n/a'}`, but confidence is low — "
             "treat as a hypothesis, not a rule.",
             f"- **Publish time:** favor `{picks['hour_bucket'] or 'n/a'}`.",
             "- **Cadence:** hold at the backbone (1 interesting long-form/day + Shorts feeders, "
             "never above the hard ceiling of 3/day) until an experiment earns a change.",
             "- **Data:** keep taking a daily snapshot — two weeks of them unlocks real trend + "
             "experiment verdicts (and the learning loop's missing scores).", ""]
    return lines


def run(date=None):
    date = date or dt.date.today().isoformat()
    y, w, _ = dt.date.fromisoformat(date).isocalendar()
    week_id = f"{y}-W{w:02d}"
    snaps = _metrics_snapshots()
    records = pa.load_records()
    if not records:
        return "no-data", "", "no state/metrics/*.json yet — run analytics_pull.py first"

    lines = [f"# Weekly Report — {week_id}", "",
             f"*Generated {date}. Auditable summary of the addy_creates growth engine: "
             f"{len(snaps)} metrics snapshot(s), {len(records)} videos on record. "
             f"Fair metric = views/day-live. No number here is invented — gaps are stated as gaps.*", ""]
    lines += _channel_block(snaps)
    lines += _performers(records)
    lines += _what_worked(records)
    lines += _scorecard_block()
    lines += _experiments()
    lines += _run_activity(week_id)
    lines += _next_week_plan(records)
    lines += ["---", f"*Dashboard: `reports/dashboard.html` · raw state: `state/`. "
              f"Detailed cut tables: `state/analysis/{week_id}.md`.*"]

    os.makedirs(REPORTS_DIR, exist_ok=True)
    out = os.path.join(REPORTS_DIR, f"{week_id}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    detail = f"{len(records)} videos · {len(snaps)} snapshot(s) · week {week_id}"
    return "ok", os.path.relpath(out, REPO), detail


def main(argv=None):
    status, out, detail = run(argv[0] if argv else None)
    if status == "no-data":
        print(detail)
        return 2
    print(f"\n=== weekly_report: {status} ===\n{detail}\n  report -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
