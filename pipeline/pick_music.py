#!/usr/bin/env python3
"""Pick an emotion-matched background track for a build, from the user's local YouTube Audio Library.

  python3 pick_music.py <emotion> <project_dir> [duration]

<emotion> is one of: happy sad mysterious epic calm tense  (the script.json "emotion" field).
Chooses a track from pipeline/music/<emotion>/; if that folder is empty, falls back to the procedural
mix.py bed for that mood so the build never breaks. Writes the choice into <project_dir>/script.json["music"]
and prints JSON {music, attribution, mood, fallback}. Rotation state (pipeline/music/.rotation.json)
avoids repeating the same track back-to-back.
"""
import json
import random
import sys
from pathlib import Path

MUSIC = Path(__file__).resolve().parent / "music"
MOODS = ["happy", "sad", "mysterious", "epic", "calm", "tense"]
# procedural fallback (mix.py built-ins) when a mood folder has no tracks yet
FALLBACK = {"happy": "bed", "calm": "bed", "epic": "bed", "sad": "sad", "mysterious": "tension", "tense": "tension"}
AUDIO_EXT = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")


def pick(emotion, project_dir, duration=0.0):
    mood = emotion if emotion in MOODS else "calm"
    folder = MUSIC / mood
    tracks = sorted(p for p in folder.glob("*") if p.suffix.lower() in AUDIO_EXT) if folder.exists() else []

    meta = {}
    tj = MUSIC / "tracks.json"
    if tj.exists():
        try:
            meta = json.loads(tj.read_text())
        except Exception:
            meta = {}

    if not tracks:
        choice = {"music": FALLBACK[mood], "attribution": "", "mood": mood, "fallback": True}
    else:
        rot = MUSIC / ".rotation.json"
        state = {}
        if rot.exists():
            try:
                state = json.loads(rot.read_text())
            except Exception:
                state = {}
        last = state.get(mood)
        pool = [t for t in tracks if t.name != last] or tracks
        t = random.choice(pool)
        state[mood] = t.name
        rot.write_text(json.dumps(state, indent=1))
        m = meta.get(t.name, {})
        attribution = m.get("attribution", "") if m.get("attribution_required") else ""
        choice = {"music": str(t.resolve()), "attribution": attribution, "mood": mood, "fallback": False}

    sp = Path(project_dir) / "script.json"
    if sp.exists():
        d = json.loads(sp.read_text())
        d["music"] = choice["music"]
        sp.write_text(json.dumps(d, indent=2, ensure_ascii=False))
    return choice


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: pick_music.py <emotion> <project_dir> [duration]", file=sys.stderr)
        sys.exit(2)
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    print(json.dumps(pick(sys.argv[1], sys.argv[2], dur)))
