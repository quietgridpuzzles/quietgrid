import random, itertools, json, sys

def latin(n, rng):
    base = [[(r + c) % n for c in range(n)] for r in range(n)]
    rows = list(range(n)); cols = list(range(n)); syms = list(range(n))
    rng.shuffle(rows); rng.shuffle(cols); rng.shuffle(syms)
    g = [[syms[base[r][c]] + 1 for c in cols] for r in rows]
    # extra randomization via random row/col swaps already; add transposition
    if rng.random() < .5: g = [list(x) for x in zip(*g)]
    return g

def vis(line):
    m = 0; k = 0
    for h in line:
        if h > m: m = h; k += 1
    return k

PERMS = {n: list(itertools.permutations(range(1, n + 1))) for n in (4, 5, 6)}

def line_ok_fut(perm, cells, ineq):
    pos = {cell: v for cell, v in zip(cells, perm)}
    for (a, b) in ineq:  # a < b
        if a in pos and b in pos and not pos[a] < pos[b]: return False
    return True

def propagate(n, cand, lines, line_filter):
    """cand: dict cell->set. lines: list of (cells, extra) ; line_filter(perm, cells, extra, cand)->bool"""
    changed = True; rounds = 0
    while changed:
        changed = False; rounds += 1
        for cells, extra in lines:
            ok = [p for p in PERMS[n] if all(p[i] in cand[c] for i, c in enumerate(cells)) and line_filter(p, cells, extra, cand)]
            if not ok: return False, rounds
            for i, c in enumerate(cells):
                s = {p[i] for p in ok}
                if s != cand[c]: cand[c] = s; changed = True
        if rounds > 50: break
    return all(len(v) == 1 for v in cand.values()), rounds

# ---------- Futoshiki ----------
def fut_solve(n, givens, ineq):
    cand = {(r, c): ({givens[(r, c)]} if (r, c) in givens else set(range(1, n + 1))) for r in range(n) for c in range(n)}
    lines = [([(r, c) for c in range(n)], None) for r in range(n)] + [([(r, c) for r in range(n)], None) for c in range(n)]
    def f(p, cells, extra, cand):
        pos = dict(zip(cells, p))
        for a, b in ineq:
            va = pos.get(a); vb = pos.get(b)
            if va is not None and vb is not None:
                if not va < vb: return False
            elif va is not None:
                if va >= max(cand[b]): return False
            elif vb is not None:
                if vb <= min(cand[a]): return False
        return True
    return propagate(n, cand, lines, f)

def make_fut(n, rng, n_ineq, n_giv):
    g = latin(n, rng)
    pairs = [((r, c), (r, c + 1)) for r in range(n) for c in range(n - 1)] + [((r, c), (r + 1, c)) for r in range(n - 1) for c in range(n)]
    rng.shuffle(pairs)
    ineq = []
    for a, b in pairs[:n_ineq]:
        ineq.append((a, b) if g[a[0]][a[1]] < g[b[0]][b[1]] else (b, a))
    cells = [(r, c) for r in range(n) for c in range(n)]; rng.shuffle(cells)
    givens = {}
    for cl in cells:
        if fut_solve(n, givens, ineq)[0]: break
        givens[cl] = g[cl[0]][cl[1]]
    ok, rounds = fut_solve(n, givens, ineq)
    if not ok: return None
    # minimize givens then ineqs
    for cl in list(givens):
        v = givens.pop(cl)
        if not fut_solve(n, givens, ineq)[0]: givens[cl] = v
    for e in list(ineq):
        ineq.remove(e)
        if not fut_solve(n, givens, ineq)[0]: ineq.append(e)
    ok, rounds = fut_solve(n, givens, ineq)
    assert ok
    return dict(kind="futoshiki", n=n, sol=g, givens=[[r, c, v] for (r, c), v in givens.items()], ineq=[[list(a), list(b)] for a, b in ineq], rounds=rounds)

# ---------- Skyscrapers ----------
def sky_solve(n, clues, givens):
    # clues: dict side-> list length n (0 = none). top: col c looking down; bottom: up; left: row r looking right; right: left
    cand = {(r, c): ({givens[(r, c)]} if (r, c) in givens else set(range(1, n + 1))) for r in range(n) for c in range(n)}
    lines = []
    for r in range(n): lines.append(([(r, c) for c in range(n)], (clues["left"][r], clues["right"][r])))
    for c in range(n): lines.append(([(r, c) for r in range(n)], (clues["top"][c], clues["bottom"][c])))
    def f(p, cells, extra, cand):
        a, b = extra
        if a and vis(p) != a: return False
        if b and vis(p[::-1]) != b: return False
        return True
    return propagate(n, cand, lines, f)

def make_sky(n, rng):
    g = latin(n, rng)
    full = dict(top=[vis([g[r][c] for r in range(n)]) for c in range(n)],
                bottom=[vis([g[r][c] for r in range(n)][::-1]) for c in range(n)],
                left=[vis(g[r]) for r in range(n)], right=[vis(g[r][::-1]) for r in range(n)])
    clues = {k: v[:] for k, v in full.items()}; givens = {}
    if not sky_solve(n, clues, givens)[0]:
        cells = [(r, c) for r in range(n) for c in range(n)]; rng.shuffle(cells)
        for cl in cells:
            givens[cl] = g[cl[0]][cl[1]]
            if sky_solve(n, clues, givens)[0]: break
    slots = [(k, i) for k in clues for i in range(n)]; rng.shuffle(slots)
    for k, i in slots:
        v = clues[k][i]; clues[k][i] = 0
        if not sky_solve(n, clues, givens)[0]: clues[k][i] = v
    for cl in list(givens):
        v = givens.pop(cl)
        if not sky_solve(n, clues, givens)[0]: givens[cl] = v
    ok, rounds = sky_solve(n, clues, givens)
    if not ok: return None
    return dict(kind="skyscrapers", n=n, sol=g, clues=clues, givens=[[r, c, v] for (r, c), v in givens.items()], rounds=rounds)

if __name__ == "__main__":
    rng = random.Random(4242); out = []
    for n, cnt in [(5, 25), (6, 25)]:
        got = 0
        while got < cnt:
            p = make_fut(n, rng, n_ineq=int(n * n * 0.45), n_giv=0)
            if p: out.append(p); got += 1; print("fut", n, got, len(p["givens"]), len(p["ineq"]), p["rounds"], file=sys.stderr)
    for n, cnt in [(5, 25), (6, 25)]:
        got = 0
        while got < cnt:
            p = make_sky(n, rng)
            if p: out.append(p); got += 1; print("sky", n, got, sum(1 for k in p["clues"] for x in p["clues"][k] if x), len(p["givens"]), p["rounds"], file=sys.stderr)
    json.dump(out, open("puzzles.json", "w"))
