#!/usr/bin/env python3
"""Slot scheduling for the posting queue.

Posts go out at two fixed slots every day — 09:00 and 17:00 IST (Asia/Kolkata,
UTC+5:30, no DST). Each queued video is assigned to the EARLIEST future slot that
is not already taken by another queued video, so queueing N videos fills the next
ceil(N/2) days, 2 per day — nothing is published immediately.

Used by:
  enqueue.py  -> next_free_slot()  to stamp each new queue entry with scheduled_for
  dequeue.py  -> is_due()          so the 9am/5pm GitHub Action posts only what's due

CLI:
  python3 slotplan.py            # --list: show the current schedule
  python3 slotplan.py --next     # print the next free slot (ISO 8601, IST)
"""
import glob
import json
import os
import sys
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
SLOTS = ((9, 0), (17, 0))  # 09:00 and 17:00 IST
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
QUEUE = os.path.join(REPO, "queue")


def _future_slots(now):
    """Yield successive slot datetimes (IST) strictly after `now`, in order."""
    day = now.astimezone(IST).date()
    while True:
        for h, m in SLOTS:
            t = datetime(day.year, day.month, day.day, h, m, tzinfo=IST)
            if t > now:
                yield t
        day = day + timedelta(days=1)


def taken_slots(queue_dir=QUEUE):
    """ISO timestamps already claimed by queued entries."""
    taken = set()
    for f in glob.glob(os.path.join(queue_dir, "*.json")):
        try:
            s = json.load(open(f, encoding="utf-8")).get("scheduled_for")
        except Exception:
            s = None
        if s:
            try:
                taken.add(datetime.fromisoformat(s))
            except ValueError:
                pass
    return taken


def next_free_slot(now=None, queue_dir=QUEUE):
    """ISO 8601 (IST) of the earliest future 9am/5pm slot not already queued."""
    now = now or datetime.now(timezone.utc)
    taken = taken_slots(queue_dir)
    for t in _future_slots(now):
        if t not in taken:
            return t.isoformat()


def is_due(scheduled_for, now=None, grace_min=20):
    """True if a queue entry's slot has arrived (small grace for cron jitter).

    Legacy entries without a scheduled_for are always due (post FIFO)."""
    if not scheduled_for:
        return True
    now = now or datetime.now(timezone.utc)
    try:
        t = datetime.fromisoformat(scheduled_for)
    except ValueError:
        return True
    return now >= (t - timedelta(minutes=grace_min))


def _fmt(iso):
    try:
        return datetime.fromisoformat(iso).astimezone(IST).strftime("%a %d %b %Y, %I:%M %p IST")
    except Exception:
        return iso or "(unscheduled)"


def _label(entry):
    yt = entry.get("youtube") or {}
    ig = entry.get("instagram") or {}
    fb = entry.get("facebook") or {}
    return (yt.get("title") or fb.get("title") or (ig.get("caption") or "")[:60] or "(untitled)")[:60]


def _list():
    files = sorted(glob.glob(os.path.join(QUEUE, "*.json")))
    if not files:
        print("Queue is empty — nothing scheduled.")
        return
    rows = []
    for f in files:
        try:
            e = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        rows.append((e.get("scheduled_for") or "", _label(e)))
    rows.sort()
    print(f"{len(rows)} video(s) scheduled:")
    for sched, label in rows:
        print(f"  {_fmt(sched):>30}   {label}")


if __name__ == "__main__":
    if "--next" in sys.argv:
        print(next_free_slot())
    else:
        _list()
