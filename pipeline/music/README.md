# Background music library (emotion → track)

`pick_music.py` reads the `emotion` on each `script.json` and picks a track from the matching
folder here, ducked under the voice by `mix.py`. **Until a folder has tracks, that mood falls back
to the procedural `mix.py` bed** — so builds never break; fill the folders to upgrade.

## One-time setup — download from the YouTube Audio Library
1. Go to **studio.youtube.com → Audio Library** (left sidebar).
2. Filter: **Attribution → Not required** (safest; avoids attribution + fewest IG/FB claim issues), then by **Mood**.
3. Download **~3–5 tracks per mood** and drop the files into the folders below. Prefer tracks **≥ your video length** (≈60–90s+); shorter ones auto-loop.

| folder | YouTube "Mood" filters to pull from |
|---|---|
| `happy/`      | Happy, Bright, Funny |
| `sad/`        | Sad |
| `mysterious/` | Dark, Dramatic (eerie/suspense ones) |
| `epic/`       | Inspirational, Dramatic (big/cinematic ones) |
| `calm/`       | Calm, Peaceful |
| `tense/`      | Dramatic, Angry (driving/urgent ones) |

That's it. More variety per folder = less repetition (the picker rotates, avoiding the last track used).

## Cross-platform note
YouTube Audio Library tracks are cleared for YouTube; on IG/FB a few can still be content-matched.
The "Attribution: not required" set is the safest across all three. If you add a track that **does**
require attribution, record it in `tracks.json` and the pipeline appends the credit to the descriptions.

## `tracks.json` (optional per-track metadata)
Only needed for attribution-required tracks; no entry = treated as no-attribution.
```json
{
  "my_track.mp3": { "mood": "happy", "attribution_required": true,
                    "attribution": "Music: 'Title' by Artist (YouTube Audio Library)" }
}
```

## Moods
`happy · sad · mysterious · epic · calm · tense` — set as `emotion` on each `script.json`.
Fallback map (empty folder → procedural bed): happy/calm/epic→`bed`, sad→`sad`, mysterious/tense→`tension`.
