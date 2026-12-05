#!/usr/bin/env python3
"""safeguards.py — the enforceable publishing wall for the addy_creates factory.

Every hard lesson about publishing is encoded here as a CHECKED RULE, not prose:

  - Mistake #15 (Nov-17 flood): a hard daily ceiling + per-platform caps, held in
    a PERSISTENT ledger so a crash/restart can't reset the count.
  - Mistake #11 (duplicate / old-version post): idempotency by content key — the
    same staged video can't be published twice.
  - "Never post a duplicate topic": topic check against used-topics.log.
  - Mistakes #8/#16/#17 (transient failure handling): a circuit breaker that trips
    after repeated failures so the system stops instead of hammering.
  - Upload verification: a published URL must be reachable to count as success.

This module is pure/stdlib-only and side-effect-free except for the ledger file,
so it is unit-testable (see tests/test_safeguards.py) and callable from both the
local publisher and a future cloud publisher. It does NOT publish anything — it
decides whether publishing is ALLOWED and records what happened.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LEDGER = os.path.join(REPO, "state", "post-ledger.json")
DEFAULT_USED_TOPICS = os.path.join(REPO, "pipeline", "used-topics.log")

# ---- Hard invariants (not tunable by the autonomous system) ----------------
HARD_DAILY_CEILING = 3          # total posts/day across all platforms (flood guard)
PER_PLATFORM_DAILY = 3          # posts/day per platform
BREAKER_THRESHOLD = 3           # consecutive failures that trip the breaker
BREAKER_COOLDOWN_MIN = 60       # minutes the breaker stays open once tripped
PLATFORMS = ("youtube", "facebook", "instagram")


def _today() -> str:
    return dt.date.today().isoformat()


def _load(ledger_path: str) -> dict:
    if os.path.exists(ledger_path):
        try:
            with open(ledger_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {"daily": {}, "published_keys": {}, "breaker": {"consecutive_failures": 0, "open_until": None}}


def _save(ledger_path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
    tmp = ledger_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, ledger_path)  # atomic — a crash mid-write can't corrupt the ledger


# ---- Idempotency -----------------------------------------------------------
def content_key(video_path: str, extra: str = "") -> str:
    """Stable key for a staged video: sha256 of its bytes (+ optional salt like the
    title/slug). Re-staging the identical video yields the same key, so a second
    publish attempt is detected and refused."""
    h = hashlib.sha256()
    with open(video_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    if extra:
        h.update(b"\x00")
        h.update(extra.encode("utf-8"))
    return h.hexdigest()


def already_published(key: str, ledger_path: str = DEFAULT_LEDGER) -> bool:
    return key in _load(ledger_path).get("published_keys", {})


# ---- Duplicate topic -------------------------------------------------------
def is_duplicate_topic(topic: str, used_topics_path: str = DEFAULT_USED_TOPICS) -> bool:
    """True if a clearly-overlapping topic is already in used-topics.log. Uses a
    normalized token-overlap test (not exact match) to catch near-duplicates."""
    if not topic or not os.path.exists(used_topics_path):
        return False
    want = set(w for w in "".join(c.lower() if (c.isalnum() or c.isspace()) else " " for c in topic).split() if len(w) > 3)
    if not want:
        return False
    with open(used_topics_path, "r", encoding="utf-8") as f:
        for line in f:
            have = set(w for w in "".join(c.lower() if (c.isalnum() or c.isspace()) else " " for c in line).split() if len(w) > 3)
            if have and len(want & have) / len(want) >= 0.6:  # 60%+ of the topic's key words already used
                return True
    return False


# ---- Circuit breaker -------------------------------------------------------
def breaker_open(ledger_path: str = DEFAULT_LEDGER, now: dt.datetime | None = None) -> bool:
    now = now or dt.datetime.now()
    b = _load(ledger_path).get("breaker", {})
    ou = b.get("open_until")
    if not ou:
        return False
    try:
        return now < dt.datetime.fromisoformat(ou)
    except ValueError:
        return False


# ---- Rate cap / permission gate -------------------------------------------
def can_publish(platform: str, date: str | None = None, ledger_path: str = DEFAULT_LEDGER,
                now: dt.datetime | None = None) -> tuple[bool, str]:
    """The single gate every publish call must pass. Returns (allowed, reason)."""
    if platform not in PLATFORMS:
        return False, f"unknown platform '{platform}'"
    if breaker_open(ledger_path, now):
        return False, "circuit breaker is OPEN (too many recent failures) — publishing halted"
    date = date or _today()
    day = _load(ledger_path).get("daily", {}).get(date, {})
    total = day.get("total", 0)
    if total >= HARD_DAILY_CEILING:
        return False, f"hard daily ceiling reached ({total}/{HARD_DAILY_CEILING}) — flood guard"
    pcount = day.get(platform, 0)
    if pcount >= PER_PLATFORM_DAILY:
        return False, f"per-platform cap reached for {platform} ({pcount}/{PER_PLATFORM_DAILY})"
    return True, "ok"


# ---- Record outcomes -------------------------------------------------------
def record_success(key: str, platform: str, url: str, date: str | None = None,
                   ledger_path: str = DEFAULT_LEDGER) -> None:
    date = date or _today()
    data = _load(ledger_path)
    day = data.setdefault("daily", {}).setdefault(date, {"total": 0})
    day["total"] = day.get("total", 0) + 1
    day[platform] = day.get(platform, 0) + 1
    pk = data.setdefault("published_keys", {}).setdefault(key, {"platforms": {}, "first_at": dt.datetime.now().isoformat(timespec="seconds")})
    pk["platforms"][platform] = url
    data.setdefault("breaker", {})["consecutive_failures"] = 0  # a success resets the breaker
    data["breaker"]["open_until"] = None
    _save(ledger_path, data)


def record_failure(ledger_path: str = DEFAULT_LEDGER, now: dt.datetime | None = None) -> bool:
    """Record a failure; trip the breaker if the threshold is hit. Returns breaker_open."""
    now = now or dt.datetime.now()
    data = _load(ledger_path)
    b = data.setdefault("breaker", {"consecutive_failures": 0, "open_until": None})
    b["consecutive_failures"] = b.get("consecutive_failures", 0) + 1
    if b["consecutive_failures"] >= BREAKER_THRESHOLD:
        b["open_until"] = (now + dt.timedelta(minutes=BREAKER_COOLDOWN_MIN)).isoformat()
    _save(ledger_path, data)
    return bool(b.get("open_until"))


# ---- Upload verification ---------------------------------------------------
def verify_live(url: str, timeout: int = 15) -> bool:
    """Best-effort: a published URL must respond 2xx/3xx to count as truly live."""
    if not url or not url.startswith("http"):
        return False
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "addy-factory-verify"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return 200 <= getattr(r, "status", 200) < 400
    except Exception:
        return False


if __name__ == "__main__":
    # tiny status readout
    data = _load(DEFAULT_LEDGER)
    today = _today()
    print(f"safeguards: ceiling={HARD_DAILY_CEILING}/day, per-platform={PER_PLATFORM_DAILY}, "
          f"breaker>{BREAKER_THRESHOLD} fails")
    print(f"today {today}: {data.get('daily', {}).get(today, {})}")
    print(f"breaker: {data.get('breaker', {})}")
    for p in PLATFORMS:
        ok, why = can_publish(p)
        print(f"  can_publish({p}) -> {ok} ({why})")
