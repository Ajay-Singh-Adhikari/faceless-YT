#!/usr/bin/env python3
"""Tests for pipeline/safeguards.py — the publishing wall.

Run:  python3 -I tests/test_safeguards.py
Pure stdlib, uses a temp ledger so it never touches real state. Exit 0 = all pass.
"""
import datetime as dt
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pipeline"))
import safeguards as sg  # noqa: E402

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}")


def test_daily_ceiling(ledger):
    # Flood guard: 3 posts allowed, 4th blocked (Mistake #15).
    d = "2026-12-05"
    for i in range(sg.HARD_DAILY_CEILING):
        ok, _ = sg.can_publish("youtube" if i == 0 else "facebook" if i == 1 else "instagram", d, ledger)
        check(f"post {i+1} within ceiling allowed", ok)
        sg.record_success(f"k{i}", "youtube" if i == 0 else "facebook" if i == 1 else "instagram", "http://x", d, ledger)
    ok, why = sg.can_publish("youtube", d, ledger)
    check("4th post blocked by hard ceiling", (not ok) and "ceiling" in why)


def test_per_platform_cap(ledger):
    d = "2026-12-06"
    # Lower the global ceiling pressure: per-platform cap must bite even under the ceiling.
    sg.record_success("a", "youtube", "http://x", d, ledger)
    sg.record_success("b", "youtube", "http://x", d, ledger)
    sg.record_success("c", "youtube", "http://x", d, ledger)
    ok, why = sg.can_publish("youtube", d, ledger)
    check("per-platform cap blocks 4th youtube", (not ok))


def test_idempotency(ledger, video):
    key = sg.content_key(video, extra="my-title")
    key2 = sg.content_key(video, extra="my-title")
    check("content_key stable for same bytes+salt", key == key2)
    check("not published before record", not sg.already_published(key, ledger))
    sg.record_success(key, "youtube", "http://x", "2026-12-07", ledger)
    check("published after record (idempotency catches re-post)", sg.already_published(key, ledger))


def test_breaker(ledger):
    now = dt.datetime(2026, 12, 8, 10, 0, 0)
    check("breaker starts closed", not sg.breaker_open(ledger, now))
    for i in range(sg.BREAKER_THRESHOLD):
        sg.record_failure(ledger, now)
    check("breaker opens after threshold failures", sg.breaker_open(ledger, now))
    ok, why = sg.can_publish("youtube", "2026-12-08", ledger, now)
    check("can_publish refused while breaker open", (not ok) and "breaker" in why)
    # after cooldown it closes
    later = now + dt.timedelta(minutes=sg.BREAKER_COOLDOWN_MIN + 1)
    check("breaker closes after cooldown", not sg.breaker_open(ledger, later))
    # a success resets the failure count (then the breaker stays closed)
    sg.record_success("reset", "facebook", "http://x", "2026-12-08", ledger)
    check("success clears breaker state", not sg.breaker_open(ledger, later))


def test_duplicate_topic():
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as f:
        f.write("2026-12-05  Jab teacher class se bahar jaati thi desi school comedy  (long-post)\n")
        used = f.name
    try:
        check("near-duplicate topic detected",
              sg.is_duplicate_topic("Jab teacher class se bahar chali jaati thi school comedy story", used))
        check("fresh topic not flagged",
              not sg.is_duplicate_topic("Chandragupta Maurya empire history documentary", used))
    finally:
        os.unlink(used)


def main():
    print("=== safeguards test suite ===")
    with tempfile.TemporaryDirectory() as tmp:
        ledger = os.path.join(tmp, "ledger.json")
        video = os.path.join(tmp, "v.mp4")
        with open(video, "wb") as f:
            f.write(b"fake video bytes" * 1000)
        test_daily_ceiling(ledger)
        test_per_platform_cap(ledger)
        test_idempotency(ledger, video)
        test_breaker(ledger)
        test_duplicate_topic()
    print(f"\n{PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
