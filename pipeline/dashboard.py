#!/usr/bin/env python3
"""dashboard.py — the accountability dashboard (Phase 5 / PROJECT_MISSION Phase 8).

Renders ONE self-contained, offline HTML page from the real local state so the
owner can see the whole engine at a glance without inspecting every agent:
headline channel numbers, the learning-loop accountability scorecard, what
worked (ranked, honesty-gated), top/bottom videos, active experiments, and the
latest orchestrator activity.

$0 + offline by design: the data is baked into the HTML at generate time (a
file:// page can't fetch sibling JSON), so the committed reports/dashboard.html
opens anywhere with no server. Re-run it after optimizer.py + weekly_report.py.

Inputs : latest state/scorecard/*.json, state/metrics/*.json, state/experiments/*,
         state/runs/*.json
Outputs: reports/dashboard.html

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/dashboard.py
No credentials (reads local state only).
"""
from __future__ import annotations

import datetime as dt
import glob
import html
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
E = lambda s: html.escape(str(s))


def _load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _latest(d, pat="*.json"):
    fs = sorted(glob.glob(os.path.join(d, pat)))
    return _load(fs[-1]) if fs else None


def _tile(label, value, sub="", tone="neutral"):
    val = "—" if value in (None, "") else value
    return (f'<div class="tile {tone}"><div class="val">{E(val)}</div>'
            f'<div class="lbl">{E(label)}</div>'
            f'<div class="sub">{E(sub)}</div></div>')


def _score_tone(v):
    if v is None:
        return "muted"
    try:
        v = float(v)
    except Exception:
        return "neutral"
    return "good" if v >= 0.7 else "warn" if v >= 0.4 else "bad"


def build():
    sc = _latest(SCORECARD_DIR)
    met = _latest(METRICS_DIR)
    records = pa.load_records()
    snaps = sorted(glob.glob(os.path.join(METRICS_DIR, "*.json")))
    now = dt.datetime.now().isoformat(timespec="seconds")

    ch = (met or {}).get("channel", {}) if met else {}
    win = ch.get("window", {}) if ch else {}
    net_subs = (win.get("subscribersGained", 0) or 0) - (win.get("subscribersLost", 0) or 0)

    # headline tiles
    head = "".join([
        _tile("Subscribers", ch.get("subs", "—")),
        _tile("Lifetime views", ch.get("lifetime_views", "—")),
        _tile("Videos", ch.get("total_videos", "—")),
        _tile(f"Views (trailing {(met or {}).get('window_days','?')}d)", win.get("views", "—")),
        _tile("Net subs (window)", net_subs),
        _tile("Watch-min (window)", win.get("estimatedMinutesWatched", "—")),
    ])

    # scorecard tiles
    score_tiles = note = ""
    if sc:
        s = sc["scores"]
        order = [("composite", "Composite"), ("execution_reliability", "Execution"),
                 ("prediction_accuracy", "Prediction"), ("experiment_success", "Experiment"),
                 ("evidence_quality", "Evidence")]
        for key, lbl in order:
            v = s[key]["value"]
            score_tiles += _tile(lbl, v if v is not None else "—",
                                 s[key].get("detail", "")[:90], _score_tone(v))
        score_tiles += _tile("Stalled exp.", s["repeated_failure"]["stalled_experiments"])
        note = sc.get("honest_note", "")
    else:
        score_tiles = '<div class="empty">No scorecard yet — run pipeline/optimizer.py.</div>'

    # what worked
    cuts_html = ""
    if records:
        baseline = pa._median([r["views_per_day"] for r in records]) or 1
        names = [("length_band", "Length"), ("dow", "Publish day (IST)"),
                 ("hour_bucket", "Publish time (IST)"), ("content_type", "Format")]
        for name, lbl in names:
            cuts_html += f'<div class="cut"><b>{E(lbl)}:</b> {E(pa.verdict_line(pa.cut(records, name, baseline)))}</div>'

    # top / bottom videos
    vids_html = ""
    if records:
        ranked = sorted(records, key=lambda r: r["views_per_day"], reverse=True)
        def row(r, cls=""):
            return (f'<tr class="{cls}"><td class="num">{E(r["views_per_day"])}</td>'
                    f'<td class="num">{E(r["avg_view_pct"])}%</td>'
                    f'<td>{E(r["length_band"])}</td><td>{E(r["title"][:70])}</td></tr>')
        vids_html = "".join(row(r, "good") for r in ranked[:5]) + \
                    "".join(row(r, "bad") for r in ranked[-5:])

    # experiments
    exp_html = ""
    for p in sorted(glob.glob(os.path.join(EXPERIMENTS_DIR, "*.json"))):
        e = _load(p) or {}
        st = e.get("status", "?")
        exp_html += (f'<div class="exp"><span class="badge {E(st)}">{E(st)}</span> '
                     f'<code>{E(e.get("experiment_id"))}</code><br>'
                     f'<span class="dim">{E(e.get("hypothesis",""))} '
                     f'(variant n={E(e.get("samples_variant"))} vs control n={E(e.get("samples_control"))})</span></div>')
    if not exp_html:
        exp_html = '<div class="empty">No experiments seeded.</div>'

    # runs
    runs_html = ""
    for p in sorted(glob.glob(os.path.join(RUNS_DIR, "*.json")))[-7:]:
        r = _load(p) or {}
        sm = r.get("summary", {})
        runs_html = (f'<tr><td>{E(r.get("date"))}</td><td>{E(r.get("mode"))}</td>'
                     f'<td class="num">{E(sm.get("planned","—"))}</td>'
                     f'<td class="num">{E(sm.get("skipped","—"))}</td>'
                     f'<td>{E(r.get("publish_enabled"))}</td></tr>') + runs_html
    if not runs_html:
        runs_html = '<tr><td colspan="5" class="empty">No runs yet.</td></tr>'

    deltas_html = "".join(f"<li>{E(d)}</li>" for d in (sc.get("tuning_deltas", []) if sc else [])) \
        or '<li class="empty">No tuning deltas.</li>'

    history = f"{len(snaps)} snapshot(s)" + (f" · {sc['history']['span_weeks']}w span" if sc else "")

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>addy_creates — growth engine dashboard</title>
<style>
:root{{--bg:#0d1117;--card:#161b22;--line:#242c38;--fg:#e6edf3;--dim:#8b949e;
--good:#2ea043;--warn:#d29922;--bad:#da3633;--accent:#58a6ff;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;padding:28px}}
h1{{font-size:20px;margin:0 0 2px}} h2{{font-size:14px;text-transform:uppercase;letter-spacing:.06em;color:var(--dim);margin:28px 0 12px;border-bottom:1px solid var(--line);padding-bottom:6px}}
.meta{{color:var(--dim);font-size:12px;margin-bottom:8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}
.tile{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.tile .val{{font-size:24px;font-weight:600}} .tile .lbl{{color:var(--dim);font-size:12px;margin-top:2px}}
.tile .sub{{color:var(--dim);font-size:10.5px;margin-top:6px;line-height:1.35}}
.tile.good .val{{color:var(--good)}} .tile.warn .val{{color:var(--warn)}} .tile.bad .val{{color:var(--bad)}} .tile.muted .val{{color:var(--dim)}}
.note{{background:#1c2331;border-left:3px solid var(--accent);border-radius:6px;padding:10px 14px;color:var(--dim);font-size:12.5px;margin:14px 0}}
.cut{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin-bottom:8px}}
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{text-align:left;padding:8px 12px;border-bottom:1px solid var(--line);font-size:13px}}
th{{color:var(--dim);font-weight:500;font-size:11px;text-transform:uppercase}}
td.num{{text-align:right;font-variant-numeric:tabular-nums}}
tr.good td:first-child{{box-shadow:inset 3px 0 var(--good)}} tr.bad td:first-child{{box-shadow:inset 3px 0 var(--bad)}}
.exp{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin-bottom:8px}}
.badge{{font-size:10px;text-transform:uppercase;padding:2px 7px;border-radius:20px;background:var(--warn);color:#000}}
.badge.resolved{{background:var(--good)}} .dim{{color:var(--dim)}}
code{{background:#0d1117;padding:1px 5px;border-radius:4px;font-size:12px}}
ul{{margin:0;padding-left:18px}} li{{margin:3px 0}}
.empty{{color:var(--dim);font-style:italic;padding:8px 0}}
</style></head><body>
<h1>addy_creates — autonomous growth engine</h1>
<div class="meta">Generated {E(now)} · history: {E(history)} · {E(len(records))} videos · fair metric = views/day-live · nothing on this page is fabricated</div>

<h2>Channel</h2><div class="grid">{head}</div>

<h2>Accountability scorecard</h2><div class="grid">{score_tiles}</div>
{f'<div class="note">{E(note)}</div>' if note else ''}
<h2>Tuning deltas</h2><ul>{deltas_html}</ul>

<h2>What worked (honesty-gated)</h2>{cuts_html or '<div class="empty">No data.</div>'}

<h2>Top &amp; bottom videos (views/day-live)</h2>
<table><thead><tr><th>Views/day</th><th>Avg-view</th><th>Length</th><th>Title</th></tr></thead>
<tbody>{vids_html or '<tr><td colspan=4 class="empty">No data.</td></tr>'}</tbody></table>

<h2>Experiments</h2>{exp_html}

<h2>Orchestrator activity</h2>
<table><thead><tr><th>Date</th><th>Mode</th><th>Planned</th><th>Skipped</th><th>Publish?</th></tr></thead>
<tbody>{runs_html}</tbody></table>

</body></html>
"""


def run():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    out = os.path.join(REPORTS_DIR, "dashboard.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(build())
    return "ok", os.path.relpath(out, REPO)


def main():
    status, out = run()
    print(f"=== dashboard: {status} ===\n  wrote {out}\n  open: file://{os.path.join(REPO, out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
