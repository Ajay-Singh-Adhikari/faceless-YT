#!/usr/bin/env python3
"""stage1.py — the dependency-free Stage-1 skills the orchestrator can EXECUTE.

These are safe to run autonomously: they are cloud/CPU, read-only against the
repo, and PUBLISH NOTHING. They turn "planned" registry entries into real work:

  - run_post_planning(date): read the queue + the safeguards ledger, compute how
    many posts today's hard ceiling still allows, and write state/plan/<date>.json.
    (Read-only planning — it never posts.)
  - performance-logging is the orchestrator's own run-record, so it isn't here.

content-strategy is intentionally NOT wired yet: it depends on real analytics
(YouTube Analytics scope — owner-gated), so running it now would be guessing.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os

import safeguards as sg

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE_DIR = os.path.join(REPO, "queue")
PLAN_DIR = os.path.join(REPO, "state", "plan")


def run_post_planning(date: str | None = None, ledger_path: str = sg.DEFAULT_LEDGER) -> tuple[str, str, str]:
    """Decide today's publishing capacity + candidates. Returns (status, out_path, detail).
    Read-only: computes a plan, writes it, posts nothing."""
    date = date or dt.date.today().isoformat()
    day = sg._load(ledger_path).get("daily", {}).get(date, {})
    posted_today = day.get("total", 0)
    capacity = max(0, sg.HARD_DAILY_CEILING - posted_today)

    queue = sorted(os.path.basename(p) for p in glob.glob(os.path.join(QUEUE_DIR, "*.json")))
    # Backbone policy (brain/19): 1 long-form/day + feeders, never above the ceiling.
    selected = queue[:capacity]

    plan = {
        "date": date,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "hard_daily_ceiling": sg.HARD_DAILY_CEILING,
        "posted_today": posted_today,
        "capacity_remaining": capacity,
        "queue_depth": len(queue),
        "selected_candidates": selected,
        "policy": "backbone = 1 interesting long-form/day + Shorts feeders; never exceed ceiling",
        "note": "read-only plan; publishing stays disabled until Stage-3 arm",
    }
    os.makedirs(PLAN_DIR, exist_ok=True)
    out = os.path.join(PLAN_DIR, f"{date}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
    detail = f"capacity {capacity}/{sg.HARD_DAILY_CEILING} (posted {posted_today}), queue depth {len(queue)}"
    return "ok", os.path.relpath(out, REPO), detail


def run_analytics(date: str | None = None) -> tuple[str, str, str]:
    """Skill 1 — Daily Channel Intelligence. Pulls real per-video metrics (read-only,
    no publishing). Delegates to analytics_pull so the orchestrator can run it too.
    Note: this is the slow Stage-1 skill (~minutes — one API call per recent video)."""
    import analytics_pull
    return analytics_pull.run(date)


# dispatch table the orchestrator uses for safe execution
SAFE_EXEC = {
    "post-planning": run_post_planning,
    "analytics": run_analytics,
}


if __name__ == "__main__":
    status, path, detail = run_post_planning()
    print(f"post-planning -> {status}: {detail}\n  wrote {path}")
