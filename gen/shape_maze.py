"""Mazes inside a shape (e.g. a heart): perfect maze on the cells of a mask, SVG renderer."""
import random
from collections import deque

def heart_mask(w, h):
    m = []
    for y in range(h):
        row = []
        for x in range(w):
            X = (x + 0.5 - w / 2) / (w / 2) * 1.25
            Y = (h / 2 - (y + 0.5)) / (h / 2) * 1.25 + 0.2
            row.append((X*X + Y*Y - 1) ** 3 - X*X * Y**3 <= 0)
        m.append(row)
    m = [r for r in m if any(r)]
    cols = [x for x in range(w) if any(r[x] for r in m)]
    return [[r[x] for x in cols] for r in m]

def gen(mask, seed, start, end):
    h, w = len(mask), len(mask[0]); rng = random.Random(seed)
    D = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}; OPP = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
    op = {(x, y): set() for y in range(h) for x in range(w) if mask[y][x]}
    seen = {start}; st = [start]
    while st:
        x, y = st[-1]
        nb = [(d, (x+dx, y+dy)) for d, (dx, dy) in D.items() if (x+dx, y+dy) in op and (x+dx, y+dy) not in seen]
        if not nb: st.pop(); continue
        d, n = rng.choice(nb); op[(x, y)].add(d); op[n].add(OPP[d]); seen.add(n); st.append(n)
    assert len(seen) == len(op), "mask not connected"
    prev = {start: None}; q = deque([start])
    while q:
        c = q.popleft()
        for d in op[c]:
            n = (c[0]+D[d][0], c[1]+D[d][1])
            if n not in prev: prev[n] = c; q.append(n)
    p = []; n = end
    while n: p.append(n); n = prev[n]
    return op, p[::-1]

def make_heart(w, h, seed):
    mask = heart_mask(w, h); h, w = len(mask), len(mask[0])
    cells = [(x, y) for y in range(h) for x in range(w) if mask[y][x]]
    top = min(y for x, y in cells if x < w // 2)
    start = min((c for c in cells if c[1] == top and c[0] < w // 2), key=lambda c: c[0])
    bot = max(y for x, y in cells)
    bc = [c for c in cells if c[1] == bot]; end = bc[len(bc) // 2]
    op, path = gen(mask, seed, start, end)
    return dict(w=w, h=h, mask=mask, open={f"{x},{y}": "".join(sorted(v)) for (x, y), v in op.items()}, start=start, end=end, path=path)

def svg(m, solve=False, s=26, label="heart-shaped maze"):
    w, h = m["w"], m["h"]; op = {tuple(map(int, k.split(","))): v for k, v in m["open"].items()}
    pad = s; W, H = w*s + 2*pad, h*s + 2*pad
    sx, sy = m["start"]; ex, ey = m["end"]
    L = []
    for (x, y), o in op.items():
        X, Y = pad + x*s, pad + y*s
        if "N" not in o and (x, y) != (sx, sy): L.append(f"M{X} {Y}h{s}")
        if "W" not in o: L.append(f"M{X} {Y}v{s}")
        if (x+1, y) not in op: L.append(f"M{X+s} {Y}v{s}")
        if (x, y+1) not in op and (x, y) != (ex, ey): L.append(f"M{X} {Y+s}h{s}")
    sw = max(2, s // 9); a = s * 0.35
    out = [f'<svg class="maze" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}">',
           f'<path d="{"".join(L)}" stroke="#1d2b36" stroke-width="{sw}" stroke-linecap="square" fill="none"/>']
    ax = pad + sx*s + s/2; ay = pad + sy*s
    out.append(f'<path d="M{ax} {ay - s*0.85} v{s*0.6} m-{a/2} -{a/2} l{a/2} {a/2} l{a/2} -{a/2}" stroke="#2e8b57" stroke-width="{sw}" fill="none"/>')
    bx = pad + ex*s + s/2; by = pad + (ey+1)*s
    out.append(f'<path d="M{bx} {by + s*0.25} v{s*0.6} m-{a/2} -{a/2} l{a/2} {a/2} l{a/2} -{a/2}" stroke="#c0392b" stroke-width="{sw}" fill="none"/>')
    if solve:
        pts = " ".join(f"{pad + x*s + s/2},{pad + y*s + s/2}" for x, y in m["path"])
        out.append(f'<polyline points="{ax},{ay - s*0.3} {pts} {bx},{by + s*0.3}" stroke="#d9534f" stroke-width="{max(2, s//5)}" fill="none" stroke-linejoin="round" stroke-linecap="round" opacity=".85"/>')
    out.append("</svg>")
    return "".join(out)
