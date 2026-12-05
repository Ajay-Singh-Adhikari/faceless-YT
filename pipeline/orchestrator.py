#!/usr/bin/env python3
"""orchestrator.py — the central brain of the addy_creates software factory.

PHASE 0 (this version): DRY-RUN ONLY. It discovers every skill from
pipeline/skills.registry.json, validates each contract, resolves a safe
execution order (by stage then order, with dependency checks), and writes a
structured daily run-record to state/runs/<date>.json. It EXECUTES NOTHING and
PUBLISHES NOTHING — it is the scaffolding the later phases hang off (see
brain/18 §10 phased plan, and docs/architecture/).

Why dry-run first: the Nov-17 flood (channel-mind Mistake #15) came from
automating *volume*. So autonomy is re-introduced behind a machine-enforced
wall: this skeleton proves discovery + sequencing + logging + checkpointing
with zero live side effects, and the publisher stays disabled until the Stage-3
safeguards are built, verified, and the owner arms the system.

Usage:
    python3 pipeline/orchestrator.py                 # dry-run for today
    python3 pipeline/orchestrator.py --date 2026-12-05
    python3 pipeline/orchestrator.py --json          # machine-readable plan to stdout
    python3 pipeline/orchestrator.py --execute       # refused in Phase 0 (by design)
"""
import argparse
import datetime as dt
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(REPO, "pipeline", "skills.registry.json")
RUNS_DIR = os.path.join(REPO, "state", "runs")

# ---- HARD SAFETY INVARIANT -------------------------------------------------
# Phase 0 can never publish. This is a code-level guard, not a config knob:
# the orchestrator has no publishing code path, and refuses --execute until a
# later, reviewed phase flips this intentionally.
PUBLISH_ENABLED = False
EXECUTION_IMPLEMENTED = False  # Phase 0 sequences + logs only; no skill is invoked.

REQUIRED_SKILL_FIELDS = (
    "id", "responsibility", "inputs", "outputs", "dependencies", "env",
    "trigger", "frequency", "timeout_s", "retries", "success_criteria",
    "failure_handling", "entry", "stage", "order", "implemented", "enabled",
)


def load_registry(path=REGISTRY_PATH):
    with open(path, "r", encoding="utf-8") as f:
        reg = json.load(f)
    if "skills" not in reg or not isinstance(reg["skills"], list):
        raise ValueError("registry has no 'skills' array")
    return reg


def validate(reg):
    """Return a list of human-readable problems; empty list means valid."""
    problems = []
    ids = set()
    for i, s in enumerate(reg["skills"]):
        sid = s.get("id", f"<index {i}>")
        for field in REQUIRED_SKILL_FIELDS:
            if field not in s:
                problems.append(f"skill '{sid}' is missing required field '{field}'")
        if sid in ids:
            problems.append(f"duplicate skill id '{sid}'")
        ids.add(sid)
    # dependency targets must exist
    for s in reg["skills"]:
        for dep in s.get("dependencies", []):
            if dep not in ids:
                problems.append(f"skill '{s.get('id')}' depends on unknown skill '{dep}'")
    return problems


def plan_run(reg, date):
    """Build the day's execution plan as an ordered list of per-skill records.

    Dry-run status for each skill:
      planned  — enabled + implemented + all deps are enabled   -> would run
      blocked  — enabled but a dependency is not enabled, or blocked_by is set
      skipped  — disabled in the registry (not part of today's run)
    """
    skills = sorted(reg["skills"], key=lambda s: (s["stage"], s["order"]))
    enabled_ids = {s["id"] for s in skills if s.get("enabled")}
    records = []
    for s in skills:
        rec = {
            "id": s["id"],
            "stage": s["stage"],
            "order": s["order"],
            "env": s["env"],
            "responsibility": s["responsibility"],
            "implemented": s["implemented"],
            "enabled": s["enabled"],
        }
        if not s.get("enabled"):
            rec["status"] = "skipped"
            rec["reason"] = s.get("blocked_by", "disabled in registry")
        elif s.get("blocked_by"):
            rec["status"] = "blocked"
            rec["reason"] = s["blocked_by"]
        else:
            unmet = [d for d in s.get("dependencies", []) if d not in enabled_ids]
            if unmet:
                rec["status"] = "blocked"
                rec["reason"] = f"dependencies not enabled: {', '.join(unmet)}"
            elif not s.get("implemented"):
                rec["status"] = "blocked"
                rec["reason"] = "not yet implemented"
            else:
                rec["status"] = "planned"
                rec["reason"] = "would run (dry-run: not executed in Phase 0)"
        records.append(rec)
    return records


def build_run_record(reg, date, records):
    counts = {}
    for r in records:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {
        "date": date,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "orchestrator_phase": 0,
        "mode": "dry-run",
        "publish_enabled": PUBLISH_ENABLED,
        "registry_version": reg.get("meta", {}).get("version"),
        "hard_daily_post_ceiling": reg.get("meta", {}).get("safety", {}).get("hard_daily_post_ceiling"),
        "summary": counts,
        "skills": records,
    }


def write_run_record(record):
    os.makedirs(RUNS_DIR, exist_ok=True)
    path = os.path.join(RUNS_DIR, f"{record['date']}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    return path


def print_summary(record, registry_problems):
    print(f"\n=== addy_creates orchestrator — Phase 0 (DRY-RUN) — {record['date']} ===")
    print(f"publish_enabled={record['publish_enabled']}  "
          f"daily_ceiling={record['hard_daily_post_ceiling']}  "
          f"registry v{record['registry_version']}")
    if registry_problems:
        print("\n  REGISTRY PROBLEMS:")
        for p in registry_problems:
            print(f"    ! {p}")
    else:
        print("  registry: valid")
    print("\n  execution order:")
    icon = {"planned": "▶", "blocked": "⏸", "skipped": "·"}
    for r in record["skills"]:
        print(f"    {icon.get(r['status'],'?')} [{r['status']:<7}] "
              f"S{r['stage']} {r['id']:<20} ({r['env']:<9}) — {r['reason']}")
    s = record["summary"]
    print(f"\n  summary: {s}")
    print("  note: Phase 0 executes/publishes nothing. 'planned' = would run once "
          "execution is wired in a later, reviewed phase.\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="addy_creates autonomous orchestrator (Phase 0, dry-run)")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    ap.add_argument("--json", action="store_true", help="print the run-record JSON to stdout")
    ap.add_argument("--execute", action="store_true", help="(refused in Phase 0 by design)")
    args = ap.parse_args(argv)

    if args.execute and (not EXECUTION_IMPLEMENTED or not PUBLISH_ENABLED):
        print("REFUSED: --execute is not available in Phase 0. The orchestrator is "
              "dry-run only (it sequences + logs; it never invokes a skill or "
              "publishes). Execution is wired in a later, reviewed phase behind the "
              "rate-cap + QA + idempotency safeguards.", file=sys.stderr)
        return 2

    reg = load_registry()
    problems = validate(reg)
    records = plan_run(reg, args.date)
    record = build_run_record(reg, args.date, records)
    path = write_run_record(record)

    if args.json:
        print(json.dumps(record, indent=2))
    else:
        print_summary(record, problems)
        print(f"  run-record written: {os.path.relpath(path, REPO)}")

    # A registry that doesn't validate is a hard failure (fail loud, never silent).
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
