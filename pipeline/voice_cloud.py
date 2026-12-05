#!/usr/bin/env python3
"""voice_cloud.py — Kokoro Hinglish narration in the cloud ($0, CPU, no account).

A repo-resident port of the proven faceless-shorts voice.py so a free Actions
runner (which can't see ~/.claude/skills/...) can narrate. kokoro-onnx (ONNX, CPU)
— needs espeak-ng (apt) for Hindi phonemes. Downloads the ~340MB model once.

  python3 -u pipeline/voice_cloud.py <project>   script.json -> data/narration.wav + data/lines.json

lines.json = {duration, voice, speed, lines:[{i,text,start,end}]} — the exact line
times the planner (build_plan.py) uses to sync captions and shots to the voice.
Mirrors the Mac voice.py sentence-grouping so intonation flows across cut lines.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HOME = Path(os.environ.get("FACELESS_HOME", Path.home() / ".faceless-shorts"))
KDIR = HOME / "kokoro"
FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}
SR = 24000


def ensure_models():
    KDIR.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        p = KDIR / name
        if p.exists() and p.stat().st_size > 1_000_000:
            continue
        print(f"downloading {name} (once)...", flush=True)
        tmp = p.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(p)


def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    a = max(0, idx[0] - int(0.01 * SR))
    b = min(len(x), idx[-1] + int(0.03 * SR))
    return x[a:b]


def silences(x, thr=0.012, min_len=0.06):
    hop = int(0.01 * SR)
    n = len(x) // hop
    if n == 0:
        return []
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    quiet = rms < thr * (np.abs(x).max() or 1.0)
    out, st = [], None
    for f, q in enumerate(quiet):
        if q and st is None:
            st = f
        if (not q or f == n - 1) and st is not None:
            if (f - st) * 0.01 >= min_len:
                out.append((st * 0.01, f * 0.01))
            st = None
    return out


def main():
    if len(sys.argv) < 2:
        print("usage: voice_cloud.py <project_dir>", file=sys.stderr)
        return 2
    ensure_models()
    from kokoro_onnx import Kokoro

    P = Path(sys.argv[1])
    S = json.loads((P / "script.json").read_text())
    voice = S.get("voice", "hf_beta")
    speed = S.get("speed", 1.0)
    k = Kokoro(str(KDIR / "kokoro-v1.0.onnx"), str(KDIR / "voices-v1.0.bin"))
    lang = "hi" if voice[0] == "h" else ("en-gb" if voice.startswith("b") else "en-us")

    def say(text):
        return trim(np.asarray(k.create(text, voice=voice, speed=speed, lang=lang)[0], dtype=np.float64))

    def spoken(ln):
        return ln.get("say", ln["text"])

    groups, cur = [], []
    for i, ln in enumerate(S["lines"]):
        cur.append(i)
        if re.search(r'[.?!]["\')]*$', ln["text"].strip()) or ln.get("break") or i == len(S["lines"]) - 1:
            groups.append(cur)
            cur = []

    out = [np.zeros(int(S.get("lead", 0.4) * SR))]
    t = len(out[0]) / SR
    lines = [None] * len(S["lines"])
    for g in groups:
        x = say(" ".join(spoken(S["lines"][i]) for i in g))
        cuts = [0.0]
        if len(g) > 1:
            lens = np.array([len(say(spoken(S["lines"][i]))) for i in g], dtype=float)
            pauses = silences(x)
            for c in np.cumsum(lens)[:-1] / lens.sum() * len(x) / SR:
                near = [p for p in pauses if abs((p[0] + p[1]) / 2 - c) < 0.4]
                if near:
                    p = min(near, key=lambda p: abs((p[0] + p[1]) / 2 - c))
                    cuts.append((p[0], p[1]))
                else:
                    cuts.append((c, c))
        n = len(x) / SR
        for j, i in enumerate(g):
            a = 0.0 if j == 0 else cuts[j][1]
            b = n if j == len(g) - 1 else cuts[j + 1][0]
            lines[i] = {"i": i, "text": S["lines"][i]["text"],
                        "start": round(t + a, 3), "end": round(t + b, 3)}
            print(f'{i:2d} {lines[i]["start"]:6.2f}-{lines[i]["end"]:6.2f}  {S["lines"][i]["text"]}', flush=True)
        gap = np.zeros(int(float(S["lines"][g[-1]].get("gap", S.get("gap", 0.3))) * SR))
        out += [x, gap]
        t += (len(x) + len(gap)) / SR

    out.append(np.zeros(int(float(S.get("outro", 0.9)) * SR)))
    y = np.concatenate(out)
    y = y / (np.abs(y).max() + 1e-9) * 0.9
    (P / "data").mkdir(exist_ok=True)
    wavfile.write(P / "data/narration.wav", SR, (y * 32767).astype(np.int16))
    dur = len(y) / SR
    (P / "data/lines.json").write_text(json.dumps(
        {"duration": round(dur, 3), "voice": voice, "speed": speed, "lines": lines}, indent=1))
    print(f"\nVOICE_OK data/narration.wav ({dur:.2f}s, {voice} x{speed}) + data/lines.json", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
