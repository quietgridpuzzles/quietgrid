"""Small fill-in crosswords for children: place a themed word list on a grid with crossings.
Every word crosses at least one other; no two words touch side by side except at crossings."""
import random
DEBUG = False

def _fits(G, w, r, c, d, N):
    dr, dc = (0, 1) if d == "A" else (1, 0)
    er, ec = r + dr * (len(w) - 1), c + dc * (len(w) - 1)
    if not (0 <= r < N and 0 <= c < N and 0 <= er < N and 0 <= ec < N): return None
    br, bc = r - dr, c - dc; ar, ac = er + dr, ec + dc
    if 0 <= br < N and 0 <= bc < N and G[br][bc]: return None
    if 0 <= ar < N and 0 <= ac < N and G[ar][ac]: return None
    cross = 0
    for i, ch in enumerate(w):
        y, x = r + dr * i, c + dc * i
        g = G[y][x]
        if g:
            if g != ch: return None
            cross += 1
        else:
            # side neighbours must be empty for a new letter
            for sy, sx in ((y + dc, x + dr), (y - dc, x - dr)):
                if 0 <= sy < N and 0 <= sx < N and G[sy][sx]: return None
    return cross

def build(words, rng, N=13, tries=40, node_limit=4000, min_words=None):
    """Backtracking placement; keeps the most compact of several random solutions."""
    best = None
    if min_words is None: min_words = len(words)
    for _ in range(tries):
        ws = sorted(words, key=lambda w: (-len(w), rng.random()))
        k0 = rng.randrange(min(3, len(ws))); ws = [ws[k0]] + ws[:k0] + ws[k0 + 1:]
        G = [[""] * N for _ in range(N)]; place = []; nodes = [0]; partial = [[], None]
        def put(w, r, c, d, val):
            dr, dc = (0, 1) if d == "A" else (1, 0)
            old = []
            for i, ch in enumerate(w):
                y, x = r + dr * i, c + dc * i
                old.append(G[y][x]); G[y][x] = ch if val else ""
            return old
        def options(w):
            o = []
            for r in range(N):
                for c in range(N):
                    for d in "AD":
                        k = _fits(G, w, r, c, d, N)
                        if k: o.append((k, rng.random(), r, c, d))
            return o
        def dfs(left):
            if len(place) > len(partial[0]) or (len(place) == len(partial[0]) and rng.random() < 0.1):
                partial[0] = list(place); partial[1] = [row[:] for row in G]
            if not left: return True
            nodes[0] += 1
            if nodes[0] > node_limit: return False
            cand = [(options(w), w) for w in left]
            cand = [(o, w) for o, w in cand if o]
            if not cand: return False
            opts, w = min(cand, key=lambda t: (len(t[0]), -len(t[1])))
            rng.shuffle(opts); opts.sort(key=lambda o: -o[0])
            rest = [x for x in left if x != w]
            for _, _, r, c, d in opts[:12]:
                dr, dc = (0, 1) if d == "A" else (1, 0)
                was = [G[r + dr * j][c + dc * j] for j in range(len(w))]
                for j, ch in enumerate(w): G[r + dr * j][c + dc * j] = ch
                place.append((w, r, c, d))
                if dfs(rest): return True
                place.pop()
                for j in range(len(w)): G[r + dr * j][c + dc * j] = was[j]
            return False
        w0 = ws[0]; r0 = N // 2; c0 = (N - len(w0)) // 2
        for j, ch in enumerate(w0): G[r0][c0 + j] = ch
        place.append((w0, r0, c0, "A"))
        if not dfs(ws[1:]):
            if len(partial[0]) < min_words: continue
            place = partial[0]; G = partial[1]
        rows = [r for r in range(N) if any(G[r])]; cols = [c for c in range(N) if any(G[r][c] for r in range(N))]
        area = len(rows) * len(cols) - 1000 * len(place)
        if best is None or area < best[0]: best = (area, [row[:] for row in G], list(place), rows, cols)
    if not best: return None
    _, G, place, rows, cols = best
    r0, c0 = rows[0], cols[0]; h, w = rows[-1] - r0 + 1, cols[-1] - c0 + 1
    grid = [[G[r][c] for c in range(c0, c0 + w)] for r in range(r0, r0 + h)]
    place = [(wd, r - r0, c - c0, d) for wd, r, c, d in place]
    starts = sorted({(r, c) for _, r, c, _ in place}); num = {s: i + 1 for i, s in enumerate(starts)}
    entries = sorted([dict(word=wd, r=r, c=c, dir=d, n=num[(r, c)]) for wd, r, c, d in place], key=lambda e: (e["dir"], e["n"]))
    return dict(w=w, h=h, grid=grid, entries=entries)
