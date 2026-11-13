#!/usr/bin/env python3
"""make_cover.py — compose a high-CTR vertical cover (1080x1920) for a faceless short.

Why this exists: the daily build used to grab a raw video frame as the cover (no text).
The niche's winning covers are TEXT-FORWARD — a 2-3 word dramatic headline + a series/part
badge over a darkened, punched-up frame. Our 3D figures are faceless, so the TEXT carries the
cover, not a face. This renders that, correctly (Devanagari shaped by headless Chrome).

    # from a finished render, auto-extract a strong frame:
    python3 make_cover.py --video renders/final.mp4 --t 9.5 \
        --kicker "रामायण" --badge "भाग 8" \
        --headline "शिव का धनुष *टूटा*" --accent gold \
        --out cover.jpg

    # or from an already-extracted frame:
    python3 make_cover.py --frame plate.jpg --headline "ये हुआ तो *खतरा*" --accent rose --out cover.jpg

Rules it bakes in (see pipeline/packaging.md):
- Headline <= 3 words (it warns if more). One word may be wrapped in *stars* to get the accent color.
- All key text is kept inside the central 1080x1080 "safe square" so it survives Instagram's
  profile-grid centre-crop AND shows full on the Reels/Shorts tab.
- Accent: `gold` (mythology/Ramayan — genre colour, best CTR with a devotional audience),
  `rose` (brand Rose Neon — science "kya hota hai" shorts), or any #RRGGBB.
- Brand wordmark (@addy_creates_83) always in the Rose Neon gradient, bottom, small.

No network needed; Space Grotesk falls back to a system sans if Google Fonts is unreachable.
"""
import argparse, base64, io, os, shlex, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

ACCENTS = {
    # name: (main accent, soft highlight) — used for the accent word + badge glow
    "gold": ("#FFC83D", "#FF9D2E"),
    "rose": ("#ec4899", "#f9a8d4"),
    "violet": ("#a855f7", "#f9a8d4"),
}
ROSE_GRAD = "linear-gradient(90deg,#f9a8d4,#ec4899,#a855f7)"


def enhance_plate(path):
    """Punch up contrast/colour and bake a readable base64 PNG (no external file deps in HTML)."""
    from PIL import Image, ImageEnhance
    im = Image.open(path).convert("RGB")
    # cover-fit to 1080x1920
    tw, th = 1080, 1920
    w, h = im.size
    scale = max(tw / w, th / h)
    im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    w, h = im.size
    im = im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.20)
    im = ImageEnhance.Brightness(im).enhance(1.03)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def extract_frame(video, t):
    fd, out = tempfile.mkstemp(suffix=".jpg")
    os.close(fd)
    cmd = ["ffmpeg", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
           "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
           out, "-loglevel", "error"]
    subprocess.run(cmd, check=True)
    return out


def split_accent(headline):
    """'शिव का *धनुष* टूटा' -> list of (text, is_accent)."""
    parts, cur, acc = [], "", False
    i = 0
    while i < len(headline):
        if headline[i] == "*":
            if cur:
                parts.append((cur, acc)); cur = ""
            acc = not acc
        else:
            cur += headline[i]
        i += 1
    if cur:
        parts.append((cur, acc))
    return parts


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_html(plate_data, kicker, badge, headline, accent, brand, pos):
    main, soft = (accent if accent.startswith("#") else ACCENTS.get(accent, ACCENTS["gold"])[0]), \
                 (ACCENTS.get(accent, ACCENTS["gold"])[1] if not accent.startswith("#") else accent)
    spans = "".join(
        f'<span class="{ "acc" if a else "" }">{esc(t)}</span>' for t, a in split_accent(headline)
    )
    kicker_html = f'<div class="kicker">{esc(kicker)}</div>' if kicker else ""
    badge_html = f'<div class="badge">{esc(badge)}</div>' if badge else ""
    # Devanagari breaks under wide letter-spacing (splits conjuncts) — tighten it for Hindi kickers
    deva = any(0x0900 <= ord(c) <= 0x097F for c in kicker)
    k_spacing = "2px" if deva else "10px"
    # vertical anchor for the headline block, kept inside the centre safe-square
    just = {"center": "center", "top": "flex-start", "bottom": "flex-end"}.get(pos, "flex-end")
    pad_bottom = {"center": 0, "top": 0, "bottom": 300}.get(pos, 300)
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html,body {{ width:1080px; height:1920px; overflow:hidden; }}
  .stage {{ position:relative; width:1080px; height:1920px;
            font-family:"Kohinoor Devanagari","Space Grotesk","Futura","Helvetica",sans-serif;
            background:#0a0a12; }}
  .plate {{ position:absolute; inset:0; background:url('{plate_data}') center/cover no-repeat; }}
  .scrim {{ position:absolute; inset:0;
            background:
              linear-gradient(180deg, rgba(10,10,18,.60) 0%, rgba(10,10,18,0) 20%),
              linear-gradient(0deg, rgba(7,6,12,.98) 16%, rgba(7,6,12,.93) 40%, rgba(7,6,12,.58) 56%, rgba(7,6,12,0) 70%); }}
  /* centre 1080x1080 safe square: y 420..1500 — keep all key text inside it */
  .safe {{ position:absolute; left:0; right:0; top:420px; height:1080px;
           display:flex; flex-direction:column; justify-content:{just};
           align-items:center; padding:0 70px {pad_bottom}px 70px; }}
  .badge {{ position:absolute; top:452px; left:50%; transform:translateX(-50%);
            font-family:"Space Grotesk","Kohinoor Devanagari",sans-serif; font-weight:700;
            font-size:46px; letter-spacing:1px; color:#fff; padding:14px 34px; border-radius:999px;
            background:{ROSE_GRAD}; box-shadow:0 8px 34px rgba(236,72,153,.55); white-space:nowrap; }}
  .kicker {{ font-family:"Kohinoor Devanagari","Space Grotesk",sans-serif; font-weight:700; font-size:52px;
             letter-spacing:{k_spacing}; text-transform:uppercase; color:{soft};
             text-shadow:0 2px 14px rgba(0,0,0,.85); margin-bottom:16px; }}
  .headline {{ text-align:center; font-weight:800; line-height:1.02; color:#fff;
               font-size:170px; letter-spacing:-1px;
               text-shadow:0 6px 0 rgba(0,0,0,.85), 0 14px 40px rgba(0,0,0,.9),
                           0 0 2px #000, 0 0 2px #000; }}
  .headline .acc {{ color:{main}; text-shadow:0 6px 0 rgba(0,0,0,.85),0 0 46px {main}99,0 0 2px #000; }}
  .brand {{ position:absolute; bottom:70px; left:50%; transform:translateX(-50%);
            font-family:"Space Grotesk",sans-serif; font-weight:700; font-size:40px;
            letter-spacing:1px; -webkit-background-clip:text; background-clip:text; color:transparent;
            background-image:{ROSE_GRAD}; opacity:.95; }}
</style></head>
<body><div class="stage">
  <div class="plate"></div><div class="scrim"></div>
  {badge_html}
  <div class="safe">{kicker_html}<div class="headline">{spans}</div></div>
  <div class="brand">{esc(brand)}</div>
</div>
<script>
  (function(){{
    var h=document.querySelector('.headline'), safe=document.querySelector('.safe');
    var size=parseInt(getComputedStyle(h).fontSize)||170, g=0;
    while(g++<90 && size>56){{
      var lh=parseFloat(getComputedStyle(h).lineHeight)||size*1.02;
      var lines=Math.round(h.offsetHeight/lh);
      var overflow=h.scrollWidth>h.clientWidth+2;
      if(lines>2 || overflow || h.offsetHeight>safe.clientHeight*0.60){{ size-=6; h.style.fontSize=size+'px'; }}
      else break;
    }}
  }})();
</script>
</body></html>"""


def render_cover(out, headline, frame=None, video=None, t=5.0, kicker="", badge="",
                 accent="gold", brand="@addy_creates_83", pos="bottom"):
    """Compose one 1080x1920 cover to `out`. Give either `frame` (an image) or `video` (+ t).
    Returns the output path. Raises RuntimeError if Chrome fails."""
    wc = len(headline.replace("*", " ").split())
    if wc > 3:
        print(f"  ! headline has {wc} words — 3 is the feed-size ceiling; shorten it.", file=sys.stderr)
    tmp_frame = None
    plate_src = frame if frame else (extract_frame(video, t))
    if not frame:
        tmp_frame = plate_src
    plate_data = enhance_plate(plate_src)
    html = build_html(plate_data, kicker, badge, headline, accent, brand, pos)
    try:
        with tempfile.TemporaryDirectory() as td:
            hp = os.path.join(td, "cover.html"); pp = os.path.join(td, "shot.png")
            open(hp, "w").write(html)
            cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--screenshot={pp}", "--window-size=1080,1920",
                   "--default-background-color=00000000", "--virtual-time-budget=2500", "file://" + hp]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if not os.path.exists(pp):
                raise RuntimeError("Chrome screenshot failed:\n" + r.stderr)
            from PIL import Image
            im = Image.open(pp).convert("RGB")
            if im.size != (1080, 1920):
                im = im.resize((1080, 1920), Image.LANCZOS)
            q = 92
            while q >= 70:
                im.save(out, "JPEG", quality=q)
                if os.path.getsize(out) <= 2_000_000:
                    break
                q -= 6
    finally:
        if tmp_frame:
            try: os.remove(tmp_frame)
            except OSError: pass
    print(f"  ok  {out}  ({os.path.getsize(out)//1024} KB, 1080x1920, accent={accent})")
    return out


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--frame"); g.add_argument("--video")
    ap.add_argument("--t", type=float, default=5.0, help="seconds into --video to grab the plate")
    ap.add_argument("--headline", required=True, help="2-3 words; wrap one in *stars* for the accent colour")
    ap.add_argument("--kicker", default="", help="small label above the headline (e.g. series name)")
    ap.add_argument("--badge", default="", help="pill at top (e.g. 'भाग 8')")
    ap.add_argument("--accent", default="gold", help="gold | rose | violet | #RRGGBB")
    ap.add_argument("--brand", default="@addy_creates_83")
    ap.add_argument("--pos", default="bottom", choices=["top", "center", "bottom"])
    ap.add_argument("--out", default="cover.jpg")
    a = ap.parse_args()
    try:
        render_cover(a.out, a.headline, frame=a.frame, video=a.video, t=a.t, kicker=a.kicker,
                     badge=a.badge, accent=a.accent, brand=a.brand, pos=a.pos)
    except RuntimeError as e:
        print(str(e), file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
