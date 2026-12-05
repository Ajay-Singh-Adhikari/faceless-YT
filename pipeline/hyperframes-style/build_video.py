#!/usr/bin/env python3
"""Reusable composition generator for the locked Hyperframes-illustrated style.
Reads <project>/plan.json (shots + captions + overlays, data-driven) and emits
<project>/video/index.html + <project>/data/cues.json to the HyperFrames contract
(9:16 4K, 24fps, Inter, hard cuts, Ken-Burns, glass-pill Hinglish captions, Apple-clean overlays).

  python build_video.py <project_dir>

plan.json schema (all times in seconds):
  { "total": 76.2, "fps": 24, "w": 2160, "h": 3840,
    "shots":    [ ["c01", start, end, "plate_name", "kb_preset"], ... ],
    "captions": [ [start, end, "text", "highlight word"], ... ],
    "overlays": [ {"type": "headline|label|counter|endcard|map_route|glow|qmote", "id": "...", "start":, "dur":, ...}, ... ],
    "cues_extra": [ {"t":, "type":, "gain"?:, "dur"?:}, ... ]   # whooshes are auto-added on every shot cut
  }
Plate PNGs must already be in <project>/video/assets/plates/<plate_name>.png (gen_plates.py), and
<project>/video/assets/mix.wav is the soundtrack (voice.py + pick_music.py + mix.py)."""
import html
import json
import sys
from pathlib import Path

KB = {
    "push_in":      ((1.00, 0, 0), (1.10, 0, 0)),
    "push_in_slow": ((1.00, 0, 0), (1.06, 0, 0)),
    "push_in_fast": ((1.03, 0, 0), (1.17, 0, 0)),
    "zoom_out":     ((1.13, 0, 0), (1.00, 0, 0)),
    "pan_right":    ((1.10, -4, 0), (1.10, 4, 0)),
    "pan_left":     ((1.10, 4, 0), (1.10, -4, 0)),
    "pan_up":       ((1.12, 0, 4), (1.12, 0, -4)),
    "pan_down":     ((1.12, 0, -4), (1.12, 0, 4)),
}


def hl(text, word):
    if not word:
        return html.escape(text)
    i = text.lower().find(word.lower())
    if i < 0:
        return html.escape(text)
    return (html.escape(text[:i]) + '<span class="hl">' + html.escape(text[i:i + len(word)])
            + '</span>' + html.escape(text[i + len(word):]))


def _hl_markup(text):
    """convert <hl>word</hl> in a headline to an accent span (escaping the rest)"""
    out, i = [], 0
    while True:
        a = text.find("<hl>", i)
        if a < 0:
            out.append(html.escape(text[i:])); break
        out.append(html.escape(text[i:a]))
        b = text.find("</hl>", a)
        out.append('<span class="hl">' + html.escape(text[a + 4:b]) + '</span>')
        i = b + 5
    return "".join(out)


def overlay(o):
    """return (html, [js lines]) for one declarative overlay"""
    t, i, s, d = o["type"], o["id"], o["start"], o["dur"]
    e = round(s + d, 3)
    if t == "headline":
        h = f'      <div class="clip ovl-hook" id="{i}" data-start="{s}" data-duration="{d}"><span class="hooktxt">{_hl_markup(o["text"])}</span></div>'
        js = [f'  tl.fromTo("#{i} .hooktxt",{{opacity:0,yPercent:-40}},{{opacity:1,yPercent:0,duration:0.4,ease:"power3.out"}},{s});',
              f'  tl.to("#{i} .hooktxt",{{opacity:0,duration:0.3,ease:"power2.in"}},{round(e-0.3,3)});']
        return h, js
    if t == "label":
        cls = "lab-tag lab-wide" if o.get("wide") else "lab-tag"
        h = f'      <div class="clip ovl-lab" id="{i}" data-start="{s}" data-duration="{d}"><span class="{cls}">{html.escape(o["text"])}</span></div>'
        js = [f'  tl.fromTo("#{i} span",{{opacity:0,xPercent:-30}},{{opacity:1,xPercent:0,duration:0.4,ease:"power3.out"}},{s});',
              f'  tl.to("#{i} span",{{opacity:0,duration:0.22,ease:"power2.in"}},{round(e-0.22,3)});']
        return h, js
    if t == "counter":
        sub = html.escape(o.get("sub", ""))
        h = (f'      <div class="clip ovl-count" id="{i}" data-start="{s}" data-duration="{d}">'
             f'<div class="countinner"><div class="countnum" id="{i}-num">0</div>'
             f'<div class="countsub">{sub}</div></div></div>')
        pfx = o.get("prefix", "")
        cv = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in i) + "o"  # valid JS identifier (ids may contain '-')
        js = [f'  var {cv}={{v:0}};',
              f'  tl.fromTo("#{i} .countinner",{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.6)"}},{s});',
              f'  tl.to({cv},{{v:{int(o["to"])},duration:1.5,ease:"power2.out",onUpdate:function(){{document.getElementById("{i}-num").textContent="{pfx}"+Math.round({cv}.v).toLocaleString("en-US");}}}},{s});',
              f'  tl.to("#{i} .countinner",{{opacity:0,duration:0.25,ease:"power2.in"}},{round(e-0.25,3)});']
        return h, js
    if t == "glow":
        h = f'      <div class="clip ovl-glow" id="{i}" data-start="{s}" data-duration="{d}"><div class="glow"></div></div>'
        js = [f'  tl.fromTo("#{i} .glow",{{opacity:0,scale:0.6}},{{opacity:0.9,scale:1.2,duration:0.5,ease:"power2.out"}},{s});',
              f'  tl.to("#{i} .glow",{{opacity:0,duration:0.7,ease:"power2.in"}},{round(s+0.6,3)});']
        return h, js
    if t == "qmote":
        h = f'      <div class="clip ovl-q" id="{i}" data-start="{s}" data-duration="{d}"><span class="qmark">?</span></div>'
        js = [f'  tl.fromTo("#{i} .qmark",{{opacity:0,scale:0.4,rotate:-15}},{{opacity:1,scale:1,rotate:0,duration:0.4,ease:"back.out(2)"}},{s});',
              f'  tl.to("#{i} .qmark",{{yPercent:-12,duration:2.0,ease:"sine.inOut"}},{round(s+0.4,3)});',
              f'  tl.to("#{i} .qmark",{{opacity:0,duration:0.3,ease:"power2.in"}},{round(e-0.3,3)});']
        return h, js
    if t == "endcard":
        h = (f'      <div class="clip ovl-end" id="{i}" data-start="{s}" data-duration="{d}">'
             f'<div class="endwrap"><div class="endq">{html.escape(o["q"])}</div>'
             f'<div class="endmark">{html.escape(o.get("mark",""))}</div></div></div>')
        js = [f'  tl.fromTo("#{i} .endwrap",{{opacity:0,yPercent:20,scale:0.95}},{{opacity:1,yPercent:0,scale:1,duration:0.5,ease:"power3.out"}},{s});']
        return h, js
    if t == "map_route":
        pts = "".join(f'{{x:{p[0]},y:{p[1]}}},' for p in o["points"])
        ox, oy = o["origin"]
        h = (f'      <div class="clip ovl-map" id="{i}" data-start="{s}" data-duration="{d}">'
             f'<svg viewBox="0 0 2160 3840" preserveAspectRatio="xMidYMid slice">'
             f'<path id="{i}-route" d="{o["path"]}" fill="none" stroke="var(--accent)" stroke-width="12" '
             f'stroke-linecap="butt" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
             f'<circle id="{i}-dot" cx="{ox}" cy="{oy}" r="20" fill="#fff"/>'
             f'<circle cx="{ox}" cy="{oy}" r="16" fill="var(--accent)"/></svg></div>')
        js = [f'  tl.fromTo("#{i} svg",{{opacity:0}},{{opacity:1,duration:0.3}},{s});',
              f'  tl.fromTo("#{i}-route",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{round(d-1,3)},ease:"power1.inOut"}},{round(s+0.2,3)});',
              f'  var {i}p={{x:{ox},y:{oy}}};',
              f'  tl.to({i}p,{{keyframes:[{pts}],duration:{round(d-1,3)},ease:"power1.inOut",onUpdate:function(){{var dd=document.getElementById("{i}-dot");dd.setAttribute("cx",{i}p.x);dd.setAttribute("cy",{i}p.y);}}}},{round(s+0.2,3)});',
              f'  tl.to("#{i} svg",{{opacity:0,duration:0.25,ease:"power2.in"}},{round(e-0.25,3)});']
        return h, js
    raise ValueError(f"unknown overlay type: {t}")


def main():
    if len(sys.argv) != 2:
        print("usage: build_video.py <project_dir>", file=sys.stderr); sys.exit(2)
    proj = Path(sys.argv[1])
    plan = json.loads((proj / "plan.json").read_text())
    W = plan.get("w", 2160); H = plan.get("h", 3840); FPS = plan.get("fps", 24); TOTAL = plan["total"]
    shots = plan["shots"]; caps = plan["captions"]; overlays = plan.get("overlays", [])
    plate_names = set(plan.get("plates", {}).keys())

    shot_divs, js = [], []
    for z, sh in enumerate(shots, start=1):
        cid, s, e, plate, preset = sh
        if plate_names and plate not in plate_names:
            raise SystemExit(f"shot {cid} references plate '{plate}' not in plan['plates']")
        d = round(e - s, 3)
        shot_divs.append(f'    <div class="clip shot" id="{cid}" data-start="{s}" data-duration="{d}" '
                         f'data-track-index="0" style="z-index:{z}"><img class="kb" id="{cid}-img" '
                         f'src="assets/plates/{plate}.png" alt=""></div>')
        (a, b) = KB.get(preset, KB["push_in"])
        js.append(f'  tl.fromTo("#{cid}-img",{{scale:{a[0]},xPercent:{a[1]},yPercent:{a[2]}}},'
                  f'{{scale:{b[0]},xPercent:{b[1]},yPercent:{b[2]},duration:{d},ease:"none"}},{s});')

    cap_divs = []
    for k, (s, e, text, word) in enumerate(caps):
        d = round(e - s, 3); cid = f"cap{k:02d}"
        cap_divs.append(f'      <div class="clip cap" id="{cid}" data-start="{s}" data-duration="{d}">'
                        f'<span class="capinner">{hl(text, word)}</span></div>')
        js.append(f'  tl.fromTo("#{cid} .capinner",{{opacity:0,yPercent:34,scale:0.96}},'
                  f'{{opacity:1,yPercent:0,scale:1,duration:0.26,ease:"power3.out"}},{s});')
        js.append(f'  tl.to("#{cid} .capinner",{{opacity:0,duration:0.14,ease:"power2.in"}},{round(e-0.14,3)});')

    ovl_divs = []
    for o in overlays:
        h, jl = overlay(o); ovl_divs.append(h); js += jl

    scrim = '      <div class="scrim" data-layout-ignore></div>'
    INDEX = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground:#0d0a07; --ink:#f7efe2; --accent:#e9a33a; --font-display:Inter, sans-serif; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); }}
      #root {{ width:100%; height:100%; position:relative; font-family:var(--font-display); }}
      .shot {{ position:absolute; inset:0; overflow:hidden; }}
      .kb {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; transform-origin:center center; will-change:transform; }}
      .scrim {{ position:absolute; left:0; right:0; bottom:0; height:1400px; z-index:40;
        background:linear-gradient(to top, rgba(8,6,4,0.78) 0%, rgba(8,6,4,0.45) 38%, rgba(8,6,4,0) 100%); }}
      #caps {{ position:absolute; inset:0; z-index:60; }}
      .cap {{ position:absolute; left:0; right:0; bottom:1180px; text-align:center; padding:0 150px;
        font-weight:800; font-size:116px; line-height:1.14; color:var(--ink); letter-spacing:-0.01em; }}
      .cap .hl {{ color:var(--accent); }}
      .capinner {{ display:inline-block; background:rgba(8,6,5,0.62); padding:16px 44px; border-radius:30px;
        -webkit-backdrop-filter:blur(10px); backdrop-filter:blur(10px);
        text-shadow:0 6px 22px rgba(0,0,0,0.7), 0 0 10px rgba(0,0,0,0.85); }}
      #ovl {{ position:absolute; inset:0; z-index:70; }}
      .ovl-hook {{ position:absolute; left:0; right:0; top:560px; text-align:center; padding:0 150px; }}
      .hooktxt {{ display:inline-block; font-weight:800; font-size:104px; color:var(--ink); letter-spacing:-0.02em; text-shadow:0 8px 34px rgba(0,0,0,0.6); }}
      .hooktxt .hl {{ color:var(--accent); }}
      .ovl-count {{ position:absolute; left:0; right:0; top:1720px; text-align:center; }}
      .countnum {{ font-weight:900; font-size:176px; color:var(--accent); letter-spacing:-0.03em; text-shadow:0 10px 40px rgba(0,0,0,0.6); }}
      .countsub {{ font-weight:700; font-size:72px; color:var(--ink); opacity:0.92; margin-top:6px; text-shadow:0 6px 24px rgba(0,0,0,0.6); }}
      .ovl-lab {{ position:absolute; left:150px; top:470px; }}
      .lab-tag {{ display:inline-block; font-weight:700; font-size:72px; letter-spacing:0.16em; color:var(--ink);
        text-transform:uppercase; padding:18px 36px; border-left:10px solid var(--accent);
        background:rgba(10,7,4,0.42); backdrop-filter:blur(4px); text-shadow:0 4px 18px rgba(0,0,0,0.6); }}
      .lab-wide {{ letter-spacing:0.04em; text-transform:none; font-style:italic; }}
      .ovl-map {{ position:absolute; inset:0; }}
      .ovl-map svg {{ position:absolute; inset:0; width:100%; height:100%; }}
      .ovl-glow {{ position:absolute; inset:0; }}
      .glow {{ position:absolute; left:50%; top:52%; width:1400px; height:1400px; transform:translate(-50%,-50%);
        border-radius:50%; background:radial-gradient(circle, rgba(255,226,170,0.85) 0%, rgba(255,210,130,0.25) 35%, rgba(255,210,130,0) 70%); }}
      .ovl-q {{ position:absolute; left:0; right:0; top:900px; text-align:center; }}
      .qmark {{ display:inline-block; font-weight:900; font-size:260px; color:var(--accent); text-shadow:0 10px 40px rgba(0,0,0,0.6); }}
      .ovl-end {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }}
      .endwrap {{ text-align:center; padding:0 160px; }}
      .endq {{ font-weight:800; font-size:110px; color:var(--ink); letter-spacing:-0.01em; line-height:1.12; text-shadow:0 10px 40px rgba(0,0,0,0.7); }}
      .endmark {{ margin-top:40px; font-weight:700; font-size:62px; color:var(--accent); letter-spacing:0.04em; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}"
         data-width="{W}" data-height="{H}" data-fps="{FPS}">
{scrim}
{chr(10).join(shot_divs)}
      <div class="clip" id="caps" data-start="0" data-duration="{TOTAL}" data-track-kind="captions">
{chr(10).join(cap_divs)}
      </div>
      <div class="clip" id="ovl" data-start="0" data-duration="{TOTAL}" data-track-kind="graphics">
{chr(10).join(ovl_divs)}
      </div>
      <audio id="narration" src="assets/mix.wav" data-start="0" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
    (proj / "video").mkdir(parents=True, exist_ok=True)
    (proj / "video" / "index.html").write_text(INDEX)

    # cues: a whoosh on every shot cut (start > 0.2) + any extras from the plan
    cues = [{"t": round(sh[1], 2), "type": "whoosh", "gain": 0.8} for sh in shots if sh[1] > 0.2]
    cues += plan.get("cues_extra", [])
    cues.sort(key=lambda c: c["t"])
    (proj / "data").mkdir(parents=True, exist_ok=True)
    (proj / "data" / "cues.json").write_text(json.dumps({"duration": TOTAL, "cues": cues}, indent=1))
    print(f"wrote video/index.html ({len(shots)} shots, {len(caps)} captions, {len(ovl_divs)} overlays) "
          f"+ data/cues.json ({len(cues)} cues), {TOTAL}s @ {FPS}fps {W}x{H}")


if __name__ == '__main__':
    main()
