#!/usr/bin/env python3
"""optimizer.py — Skill: learning-optimizer (Phase 5).

The weekly learning loop + agent-accountability scorer. It does NOT generate
content and it does NOT publish. It reads what the system DID and what actually
HAPPENED, scores the quality of the system's decisions, scores each active
experiment, and writes honest tuning deltas — never a fabricated win.

Implements the owner's accountability mandate (PROJECT_MISSION — "Accountability
and punishment mechanism" + Phase 8). Five scores, each computed only from real
local state, each allowed to be `null` with a reason when it can't be computed:

  - prediction_accuracy    did past recommendations beat baseline? (needs recs)
  - experiment_success     resolved experiments that confirmed their hypothesis
  - execution_reliability  skills that ran OK vs attempted (from run-records)
  - evidence_quality       share of conclusions backed by a powered sample
  - repeated_failure       experiments stalled 'gathering' / recurring mistakes

Honest-statistics gate (brain/19): nothing is declared a 'winner' or a
'regression' below MIN_SAMPLES, and no experiment is resolved without enough
observations recorded AFTER it was seeded. With too little history the scorer
writes "insufficient history" and marks experiments 'gathering'. It never
invents a metric it cannot compute from real state — a missing input yields a
null score with a reason, not a guess.

Inputs : state/metrics/*.json, state/runs/*.json, state/experiments/*.json,
         state/recommendations/*.json (predictions, once content-strategy writes them)
Outputs: state/scorecard/<date>.json           (machine-readable; the dashboard reads this)
         brain/10-performance-analytics.md      (appended tuning-delta log entry)
         state/experiments/*.json               (status advanced only when honest)

    cd /Users/ajay/Downloads/YT && python3 -u pipeline/optimizer.py
Run weekly. No credentials (reads local state only).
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

import performance_analysis as pa  # reuse the same dedup + fair-metric logic

REPO = os.path.dirname(PIPELINE_DIR)
METRICS_DIR = os.path.join(REPO, "state", "metrics")
RUNS_DIR = os.path.join(REPO, "state", "runs")
EXPERIMENTS_DIR = os.path.join(REPO, "state", "experiments")
RECS_DIR = os.path.join(REPO, "state", "recommendations")
SCORECARD_DIR = os.path.join(REPO, "state", "scorecard")
BRAIN_ANALYTICS = os.path.join(REPO, "brain", "10-performance-analytics.md")

MIN_SAMPLES = pa.MIN_SAMPLES          # 10 — the honest-statistics floor
MIN_POST_SEED_OBS = MIN_SAMPLES       # observations recorded AFTER a seed before it can resolve
STALLED_WEEKS = 4                     # a 'gathering' experiment older than this is flagged stalled

# status values an experiment can reach
GATHERING, RESOLVED = "gathering", "resolved"


# ---------- small IO helpers ----------

def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _snapshot_dates() -> list[str]:
    """Distinct metrics-snapshot dates we have on disk (ISO yyyy-mm-dd), sorted."""
    out = []
    for p in sorted(glob.glob(os.path.join(METRICS_DIR, "*.json"))):
        d = _load(p) or {}
        date = d.get("date") or os.path.splitext(os.path.basename(p))[0]
        if date not in out:
            out.append(date)
    return sorted(out)


def _weeks_between(d1: str, d2: str) -> int:
    try:
        a = dt.date.fromisoformat(d1[:10])
        b = dt.date.fromisoformat(d2[:10])
        return max(0, (b - a).days) // 7
    except Exception:
        return 0


# ---------- the five accountability scores ----------

def score_execution_reliability():
    """From run-records: of the skills the orchestrator ATTEMPTED to execute,
    how many finished OK? Dry-run runs execute nothing, so this is honestly null
    until the system actually runs skills. Returns (score|None, detail, raw)."""
    ok = attempted = 0
    runs = 0
    for p in sorted(glob.glob(os.path.join(RUNS_DIR, "*.json"))):
        rec = _load(p) or {}
        runs += 1
        for s in rec.get("skills", []):
            st = (s.get("status") or "").lower()
            if st in ("ran", "ok", "done", "executed", "success"):
                ok += 1
                attempted += 1
            elif st in ("error", "failed", "timeout"):
                attempted += 1
            # 'planned' / 'skipped' / 'would run' (dry-run) are NOT attempts
    raw = {"runs": runs, "attempted": attempted, "ok": ok}
    if attempted == 0:
        return None, f"no executions yet ({runs} run-record(s), all dry-run/planned) — reliability starts once skills actually run", raw
    return round(ok / attempted, 3), f"{ok}/{attempted} executed skills finished OK across {runs} run(s)", raw


def score_prediction_accuracy():
    """Join recorded recommendations (a predicted direction/target on a metric)
    to the actuals we observe. No recommendations recorded yet -> null, not a
    guess. Returns (score|None, detail, raw)."""
    recs = sorted(glob.glob(os.path.join(RECS_DIR, "*.json")))
    if not recs:
        return None, "no recommendations recorded yet — nothing to score (expected this early; content-strategy has not written predictions)", {"recs": 0}
    records = {r["video_id"]: r for r in pa.load_records()}
    scored = hits = 0
    for p in recs:
        rec = _load(p) or {}
        vid = rec.get("video_id")
        target = rec.get("target")           # e.g. {"metric":"views_per_day","min":5}
        actual = records.get(vid)
        if not (vid and target and actual):
            continue
        metric = target.get("metric", "views_per_day")
        val = actual.get(metric)
        if val is None:
            continue
        scored += 1
        lo = target.get("min")
        if lo is not None and val >= lo:
            hits += 1
    raw = {"recs": len(recs), "scored": scored, "hits": hits}
    if scored == 0:
        return None, f"{len(recs)} recommendation file(s) present but none carry a scorable target/actual yet", raw
    return round(hits / scored, 3), f"{hits}/{scored} recommendations hit their target", raw


def score_experiments():
    """Score each experiment honestly. An experiment resolves ONLY when it has
    >= MIN_POST_SEED_OBS observations recorded after its start AND both arms clear
    MIN_SAMPLES — otherwise it stays 'gathering'. Cross-sectional seeds never
    auto-resolve. Returns (success_rate|None, detail, exp_summaries, changed)."""
    snap_dates = _snapshot_dates()
    latest = snap_dates[-1] if snap_dates else None
    exps, resolved, confirmed, changed = [], 0, 0, []
    for p in sorted(glob.glob(os.path.join(EXPERIMENTS_DIR, "*.json"))):
        exp = _load(p)
        if not exp:
            continue
        started = exp.get("started_on", latest or "")
        # how many distinct snapshots exist strictly AFTER this experiment was seeded
        post = [d for d in snap_dates if d > started[:10]] if started else []
        nv = exp.get("samples_variant", 0)
        nc = exp.get("samples_control", 0)
        powered = nv >= MIN_SAMPLES and nc >= MIN_SAMPLES
        age_w = _weeks_between(started, latest) if (started and latest) else 0
        stalled = exp.get("status") == GATHERING and age_w >= STALLED_WEEKS

        if exp.get("status") != RESOLVED and powered and len(post) >= MIN_POST_SEED_OBS:
            # enough prospective observations AND powered arms -> safe to resolve
            exp["status"] = RESOLVED
            exp["resolved_on"] = latest
            exp["outcome"] = "see weekly analysis for the arm comparison"
            with open(p, "w", encoding="utf-8") as f:
                json.dump(exp, f, indent=2)
            changed.append(os.path.relpath(p, REPO))

        if exp.get("status") == RESOLVED:
            resolved += 1
            if (exp.get("outcome") or "").startswith("confirmed"):
                confirmed += 1
        exps.append({
            "experiment_id": exp.get("experiment_id"),
            "status": exp.get("status"),
            "powered": powered, "samples_variant": nv, "samples_control": nc,
            "post_seed_snapshots": len(post), "age_weeks": age_w,
            "stalled": stalled,
            "note": ("stalled — gathering for >= %dw; revise or retire" % STALLED_WEEKS) if stalled
                    else ("needs %d post-seed snapshots to resolve (have %d)" % (MIN_POST_SEED_OBS, len(post))
                          if exp.get("status") == GATHERING else "resolved"),
        })
    if resolved == 0:
        return None, f"{len(exps)} experiment(s), none resolved yet (all still gathering — honest)", exps, changed
    return round(confirmed / resolved, 3), f"{confirmed}/{resolved} resolved experiments confirmed their hypothesis", exps, changed


def score_evidence_quality(records):
    """What share of the system's conclusions rest on a POWERED sample? We
    recompute the same cuts the analysis uses and measure how many leading arms
    clear MIN_SAMPLES. High evidence quality = few conclusions drawn from thin
    data. Returns (score|None, detail, raw)."""
    if not records:
        return None, "no records — nothing to judge", {}
    baseline = pa._median([r["views_per_day"] for r in records]) or 1
    powered_cuts = total_cuts = 0
    for name in ("content_type", "length_band", "dow", "hour_bucket"):
        arms = pa.cut(records, name, baseline)
        if not arms:
            continue
        total_cuts += 1
        if arms[0]["n"] >= MIN_SAMPLES:
            powered_cuts += 1
    raw = {"powered_cuts": powered_cuts, "total_cuts": total_cuts}
    if total_cuts == 0:
        return None, "no cuts computable", raw
    return round(powered_cuts / total_cuts, 3), f"{powered_cuts}/{total_cuts} cuts have a powered leading arm (n>={MIN_SAMPLES})", raw


# ---------- tuning deltas (what the system should change) ----------

def tuning_deltas(records, exp_summaries):
    """Deterministic, evidence-gated adjustments. Only emits a delta when a
    powered arm actually supports it; otherwise emits 'hold — insufficient data'."""
    deltas = []
    if not records:
        return ["hold — no metrics yet; gather data before tuning anything."]
    baseline = pa._median([r["views_per_day"] for r in records]) or 1
    for name, label in (("length_band", "length"), ("dow", "publish-day"),
                        ("hour_bucket", "publish-time")):
        arms = [a for a in pa.cut(records, name, baseline) if a["n"] >= MIN_SAMPLES]
        if len(arms) >= 2 and (arms[0]["median_views_per_day"] or 0) > (arms[1]["median_views_per_day"] or 0):
            best = arms[0]
            deltas.append(f"lean {label} -> '{best['arm']}' (n={best['n']}, "
                          f"{best['median_views_per_day']} views/day, {best['confidence']} confidence) "
                          f"— directional, confirm prospectively.")
        else:
            deltas.append(f"hold {label} — no two powered arms to compare yet.")
    stalled = [e for e in exp_summaries if e.get("stalled")]
    for e in stalled:
        deltas.append(f"revise/retire stalled experiment '{e['experiment_id']}' "
                      f"(gathering {e['age_weeks']}w with no resolution).")
    return deltas


# ---------- orchestration ----------

def run(date=None):
    date = date or dt.date.today().isoformat()
    y, w, _ = dt.date.fromisoformat(date).isocalendar()
    week_id = f"{y}-W{w:02d}"
    records = pa.load_records()
    snap_dates = _snapshot_dates()
    history_weeks = _weeks_between(snap_dates[0], snap_dates[-1]) if len(snap_dates) >= 2 else 0

    exec_s, exec_d, exec_raw = score_execution_reliability()
    pred_s, pred_d, pred_raw = score_prediction_accuracy()
    exp_s, exp_d, exp_summaries, exp_changed = score_experiments()
    evid_s, evid_d, evid_raw = score_evidence_quality(records)

    # composite: mean of the scores we could actually compute; null if none
    computable = [s for s in (exec_s, pred_s, exp_s, evid_s) if s is not None]
    composite = round(sum(computable) / len(computable), 3) if computable else None

    deltas = tuning_deltas(records, exp_summaries)
    stalled_ct = sum(1 for e in exp_summaries if e.get("stalled"))

    scorecard = {
        "week": week_id,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "history": {
            "snapshots": len(snap_dates), "span_weeks": history_weeks,
            "videos": len(records),
            "enough_for_trends": len(snap_dates) >= 2,
            "enough_for_experiment_verdicts": history_weeks >= 2,
        },
        "scores": {
            "execution_reliability": {"value": exec_s, "detail": exec_d, "raw": exec_raw},
            "prediction_accuracy": {"value": pred_s, "detail": pred_d, "raw": pred_raw},
            "experiment_success": {"value": exp_s, "detail": exp_d},
            "evidence_quality": {"value": evid_s, "detail": evid_d, "raw": evid_raw},
            "repeated_failure": {"stalled_experiments": stalled_ct,
                                 "detail": f"{stalled_ct} experiment(s) stalled >= {STALLED_WEEKS}w"},
            "composite": {"value": composite,
                          "detail": f"mean of {len(computable)} computable score(s); "
                                    f"null while none are computable (honest, not zero)"},
        },
        "experiments": exp_summaries,
        "experiments_resolved_this_run": exp_changed,
        "tuning_deltas": deltas,
        "honest_note": ("Composite and most scores are intentionally sparse: the system has "
                        f"{len(snap_dates)} metrics snapshot(s) over {history_weeks} week(s). "
                        "Trends need >= 2 snapshots; experiment verdicts need >= 2 weeks of "
                        "post-seed observations. Nothing here is fabricated to fill a gap."),
    }

    os.makedirs(SCORECARD_DIR, exist_ok=True)
    out = os.path.join(SCORECARD_DIR, f"{date}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(scorecard, f, indent=2)

    _append_brain_log(week_id, date, scorecard)

    detail = (f"composite={composite} · exec={exec_s} pred={pred_s} exp={exp_s} evid={evid_s} · "
              f"{len(snap_dates)} snapshot(s)/{history_weeks}w · {len(exp_changed)} experiment(s) resolved")
    return "ok", os.path.relpath(out, REPO), detail


def _append_brain_log(week_id, date, sc):
    """Append a dated tuning-delta entry to brain/10 (never invents analytics)."""
    s = sc["scores"]
    lines = [
        f"\n### Learning loop — {week_id} ({date})",
        f"- History: {sc['history']['snapshots']} snapshot(s) over {sc['history']['span_weeks']}w, "
        f"{sc['history']['videos']} videos. "
        f"Trends-ready: {sc['history']['enough_for_trends']}; "
        f"experiment-verdict-ready: {sc['history']['enough_for_experiment_verdicts']}.",
        f"- Scores — execution_reliability={s['execution_reliability']['value']} · "
        f"prediction_accuracy={s['prediction_accuracy']['value']} · "
        f"experiment_success={s['experiment_success']['value']} · "
        f"evidence_quality={s['evidence_quality']['value']} · "
        f"composite={s['composite']['value']}.",
        "- Tuning deltas:",
    ]
    lines += [f"  - {d}" for d in sc["tuning_deltas"]]
    lines.append(f"- Note: {sc['honest_note']}")
    try:
        with open(BRAIN_ANALYTICS, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception:
        pass


def main(argv=None):
    status, out, detail = run(argv[0] if argv else None)
    print(f"\n=== optimizer (learning loop): {status} ===\n{detail}\n  scorecard -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
