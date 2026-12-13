"""SVG teaching diagrams for sudoku techniques, drawn from real solver states."""
import copy, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gen"))
import grader

def capture(g, technique, skip=0):
    """Walk a puzzle with the human solver; return the state right before the first `technique` step."""
    G = grader.Grid(g); seen = 0
    while not all(G.v):
        before = (G.v[:], [set(x) for x in G.c])
        t, info = grader.step(G)
        if t is None: return None
        if t == technique:
            if seen == skip: return dict(v=before[0], c=before[1], info=info, given=[bool(x) for x in g], t=t)
            seen += 1
    return None

def svg(ex, cands=True, S=46):
    v, c, info, given = ex["v"], ex["c"], ex["info"], ex["given"]
    pad = 4; W = 9*S + 2*pad
    pattern = set(info.get("pattern", [])); unit = set(info.get("unit", []) or [])
    if ex["t"] in ("x-wing", "swordfish"):
        el_ = {i for i, _ in info.get("elim", [])}; prow = {i//9 for i in pattern}; pcol = {i%9 for i in pattern}
        unit = {i for i in range(81) if (i%9 in pcol)} if not ({i//9 for i in el_} & prow) else {i for i in range(81) if i//9 in prow}
    elim = set(map(tuple, info.get("elim", []))); place = tuple(info["place"]) if "place" in info else None
    digs = set(info.get("digits", []))
    o = [f'<svg class="diagram" viewBox="0 0 {W} {W}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Sudoku diagram showing a {ex["t"]}">',
         f'<rect x="{pad}" y="{pad}" width="{9*S}" height="{9*S}" fill="#fff"/>']
    for i in range(81):
        r, col = divmod(i, 9); X, Y = pad + col*S, pad + r*S
        fill = "#fde3a7" if i in pattern else ("#e3f0ef" if i in unit else None)
        if place and i == place[0]: fill = "#cdebd6"
        if fill: o.append(f'<rect x="{X}" y="{Y}" width="{S}" height="{S}" fill="{fill}"/>')
        if v[i]:
            o.append(f'<text x="{X+S/2}" y="{Y+S*0.7}" text-anchor="middle" font-size="{S*0.58}" font-weight="{700 if given[i] else 500}" fill="{"#1d2b36" if given[i] else "#2f6f79"}" font-family="system-ui,sans-serif">{v[i]}</text>')
        elif place and i == place[0]:
            o.append(f'<text x="{X+S/2}" y="{Y+S*0.7}" text-anchor="middle" font-size="{S*0.58}" font-weight="700" fill="#1d6b3a" font-family="system-ui,sans-serif">{place[1]}</text>')
        elif cands:
            for d in sorted(c[i]):
                dx, dy = (d-1) % 3, (d-1) // 3
                cx, cy = X + S*(0.2 + 0.3*dx), Y + S*(0.25 + 0.3*dy)
                if (i, d) in elim:
                    o.append(f'<circle cx="{cx}" cy="{cy-S*0.06}" r="{S*0.12}" fill="#f6c4bf"/>')
                    col_ = "#b03a2e"
                elif i in pattern and d in digs: col_ = "#8a5a00"
                else: col_ = "#7b858c"
                o.append(f'<text x="{cx}" y="{cy}" text-anchor="middle" font-size="{S*0.22}" fill="{col_}" font-weight="{700 if col_ != "#7b858c" else 400}" font-family="system-ui,sans-serif">{d}</text>')
    for k in range(10):
        w = 2.6 if k % 3 == 0 else 0.8
        o.append(f'<line x1="{pad}" y1="{pad+k*S}" x2="{pad+9*S}" y2="{pad+k*S}" stroke="#1d2b36" stroke-width="{w}"/>')
        o.append(f'<line x1="{pad+k*S}" y1="{pad}" x2="{pad+k*S}" y2="{pad+9*S}" stroke="#1d2b36" stroke-width="{w}"/>')
    o.append("</svg>")
    return "".join(o)

def cellname(i): return f"R{i//9+1}C{i%9+1}"
