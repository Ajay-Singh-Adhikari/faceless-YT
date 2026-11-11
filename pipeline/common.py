"""Shared helpers for the yt-auto pipeline. Pure stdlib, no pip installs."""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import urllib.error

PIPELINE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(PIPELINE_DIR, ".env")


def load_env(path=ENV_PATH):
    """Minimal .env parser -> dict. Ignores blanks and # comments, strips quotes."""
    env = {}
    if not os.path.exists(path):
        return env
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                env[key] = val
    return env


def require(env, *keys):
    """Return values for keys, or exit with a clear message if any are missing/empty."""
    missing = [k for k in keys if not env.get(k)]
    if missing:
        die("Missing required keys in .env: " + ", ".join(missing)
            + f"\n  -> copy .env.example to .env and fill them in ({ENV_PATH})")
    return [env[k] for k in keys]


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def die(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr, flush=True)
    sys.exit(code)


def _request(url, data=None, headers=None, method=None, timeout=120):
    """Low-level HTTP. `data` may be bytes (sent as-is) or dict (form-encoded)."""
    headers = dict(headers or {})
    body = None
    if isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
        headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
    elif isinstance(data, (bytes, bytearray)):
        body = bytes(data)
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def get_json(url, headers=None):
    status, _, raw = _request(url, headers=headers, method="GET")
    return status, _safe_json(raw)


def post_form(url, data, headers=None):
    status, _, raw = _request(url, data=data, headers=headers, method="POST")
    return status, _safe_json(raw)


def post_json(url, obj, headers=None):
    headers = dict(headers or {})
    headers["Content-Type"] = "application/json"
    body = json.dumps(obj).encode()
    status, _, raw = _request(url, data=body, headers=headers, method="POST")
    return status, _safe_json(raw)


def _safe_json(raw):
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return {"_raw": raw.decode("utf-8", "replace")}


def load_package(slug_dir, fname="package.json"):
    """Read a settings json (e.g. youtube.json / instagram.json) from a queue/<slug>/
    folder; validate the video exists."""
    pkg_path = os.path.join(slug_dir, fname)
    if not os.path.exists(pkg_path):
        die(f"No {fname} in {slug_dir}")
    with open(pkg_path, "r", encoding="utf-8") as f:
        pkg = json.load(f)
    video = pkg.get("video", "video.mp4")
    video_path = os.path.join(slug_dir, video)
    if not os.path.exists(video_path):
        die(f"Video file not found: {video_path}")
    pkg["_video_path"] = video_path
    pkg["_slug_dir"] = slug_dir
    cover = pkg.get("cover")
    if cover:
        cover_path = os.path.join(slug_dir, cover)
        if os.path.exists(cover_path):
            pkg["_cover_path"] = cover_path
    return pkg


def write_result(slug_dir, key, value):
    """Append a result (e.g. the live URL) to result.json in the slug folder."""
    path = os.path.join(slug_dir, "result.json")
    data = {}
    if os.path.exists(path):
        try:
            data = json.load(open(path))
        except Exception:
            data = {}
    data[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
