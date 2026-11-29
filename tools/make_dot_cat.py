#!/usr/bin/env python3
"""Builds assets/dot-cat.svg: a sitting cat drawn in gold dots, for the profile README.
The tail sways, the eyes blink, one ear twitches and a light wave runs across the dots. Plain SVG + CSS, no scripts,
so GitHub shows it animated. Run: python3 tools/make_dot_cat.py"""
import math, os

W, H, STEP = 300, 300, 6.0
GOLD, TEAL = "#e3b45a", "#2dc4b2"

def ellipse(x, y, cx, cy, rx, ry):          # >0 inside; value ~ distance from edge in units of the radius
    return 1 - math.hypot((x - cx) / rx, (y - cy) / ry)

def tri(x, y, a, b, c):                      # >0 inside a triangle: distance (px) to the nearest side
    def side(p, q):
        (x1, y1), (x2, y2) = p, q
        return ((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / math.hypot(x2 - x1, y2 - y1)
    s = [side(a, b), side(b, c), side(c, a)]
    if all(v <= 0 for v in s): s = [-v for v in s]   # either winding
    return min(s)

def body(x, y):
    # "inside depth" in px (>0 inside) for the cat without its tail and right ear
    d = []
    d.append(ellipse(x, y, 150, 102, 56, 44) * 44)       # head, wider than tall
    d.append(ellipse(x, y, 112, 116, 22, 18) * 18)       # cheeks
    d.append(ellipse(x, y, 188, 116, 22, 18) * 18)
    top = ellipse(x, y, 150, 190, 46, 64) * 46            # chest, narrower than the head
    base = ellipse(x, y, 150, 232, 66, 46) * 46           # haunches
    d += [top, min(base, (270 - y))]
    d.append(ellipse(x, y, 130, 266, 17, 10) * 10)       # front paws
    d.append(ellipse(x, y, 170, 266, 17, 10) * 10)
    d.append(tri(x, y, (98, 92), (104, 40), (136, 66)))   # left ear
    v = max(d)
    if 238 < y < 276 and abs(x - 150) < 2.6: v = min(v, -1)   # gap between the front legs
    return v

def ear_right(x, y):
    return tri(x, y, (164, 66), (196, 40), (202, 92))

def tail(x, y):
    # thick curve from the right haunch, out and up, ending in a curl
    best = -99
    for i in range(61):
        t = i / 60
        px = 206 + 46 * math.sin(t * 2.4)
        py = 258 - 140 * t + 26 * t * t
        r = 13 - 5 * t
        best = max(best, r - math.hypot(x - px, y - py))
    return best

dots = {"body": [], "ear": [], "tail": []}
for j in range(int(H / STEP)):
    for i in range(int(W / STEP)):
        x, y = (i + 0.5) * STEP, (j + 0.5) * STEP
        for key, f in (("body", body), ("ear", ear_right), ("tail", tail)):
            v = f(x, y)
            if v > 0:
                r = STEP * 0.46 * min(1, 0.45 + v / 14)   # dots shrink toward the edge
                dots[key].append((x, y, r))
                break

# inner details drawn as gaps: eyes and nose replaced by coloured dots
eyes = [(130, 102), (170, 102)]
def near_eye(x, y): return any(math.hypot(x - ex, (y - ey) * 1.6) < 9 for ex, ey in eyes) or math.hypot(x - 150, y - 120) < 6
dots["body"] = [d for d in dots["body"] if not near_eye(d[0], d[1])]

def circles(ds):
    out = []
    for x, y, r in ds:
        band = int((x + y * 0.6) / 36) % 8                # diagonal light wave
        out.append(f'<circle class="w{band}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>')
    return "".join(out)

css = f"""
circle{{fill:{GOLD}}}
.w0,.w1,.w2,.w3,.w4,.w5,.w6,.w7{{animation:wave 3.2s ease-in-out infinite}}
{''.join(f'.w{k}{{animation-delay:{k*0.2:.1f}s}}' for k in range(8))}
@keyframes wave{{0%,100%{{opacity:.72}}50%{{opacity:1}}}}
.tail{{transform-origin:206px 258px;animation:sway 3.6s ease-in-out infinite}}
@keyframes sway{{0%,100%{{transform:rotate(-7deg)}}50%{{transform:rotate(9deg)}}}}
.ear{{transform-origin:184px 80px;animation:twitch 6s ease-in-out infinite}}
@keyframes twitch{{0%,86%,100%{{transform:rotate(0)}}89%{{transform:rotate(-12deg)}}92%{{transform:rotate(4deg)}}}}
.eye{{fill:{TEAL};transform-box:fill-box;transform-origin:center;animation:blink 5s infinite}}
@keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
.nose{{fill:#c5463a}} .wh{{fill:{GOLD};opacity:.8}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
whiskers = ''.join(f'<circle class="wh" cx="{cx + k * dx}" cy="{cy + k * dy}" r="1.3"/>' for (cx, cy, dx, dy) in [(100, 116, -6, -1.2), (100, 124, -6, 0.8), (200, 116, 6, -1.2), (200, 124, 6, 0.8)] for k in range(4))
eye_svg = "".join(f'<ellipse class="eye" cx="{ex}" cy="{ey}" rx="6.5" ry="8"/>' for ex, ey in eyes)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A cat drawn in gold dots, swishing its tail">'
       f'<title>Dot cat</title><style>{css}</style>'
       f'<g class="tail">{circles(dots["tail"])}</g><g>{circles(dots["body"])}</g><g class="ear">{circles(dots["ear"])}</g>'
       f'{eye_svg}{whiskers}<ellipse class="nose" cx="150" cy="120" rx="4.5" ry="3.2"/></svg>\n')
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "dot-cat.svg")
open(out, "w").write(svg)
print(out, len(svg) // 1024, "KB,", sum(len(v) for v in dots.values()), "dots")
