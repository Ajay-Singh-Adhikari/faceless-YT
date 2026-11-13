#!/usr/bin/env python3
"""Make a faceless-shorts project render a native-resolution multiple via ?out=N (default 1, unchanged).
The 2D canvas becomes 1080*N x 1920*N and every frame's drawing is scaled by N, so captions/labels stay
in the same place but crisp; combine with ?res=N so the 3D layer is rendered at the same size."""
import sys, pathlib
for proj in sys.argv[1:]:
    p = pathlib.Path(proj) / 'src' / 'main.js'
    s = p.read_text()
    if 'const OUT =' in s:
        print(f'{proj}: already patched'); continue
    a = "const cv = document.getElementById('cv'), GL = document.getElementById('gl');"
    b = "  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.letterSpacing = '0px';"
    assert a in s and b in s, f'{proj}: main.js layout changed, not patching'
    s = s.replace(a, a + "\nconst OUT = +(new URLSearchParams(location.search).get('out') || 1); cv.width = 1080 * OUT; cv.height = 1920 * OUT;")
    s = s.replace(b, "  ctx.setTransform(OUT, 0, 0, OUT, 0, 0); ctx.globalAlpha = 1; ctx.letterSpacing = '0px';")
    p.write_text(s); print(f'{proj}: patched')
