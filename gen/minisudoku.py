"""Small sudoku for children: 4x4 (2x2 boxes) and 6x6 (2 rows x 3 columns boxes).
Every puzzle has one solution and can be finished with singles only (no guessing)."""
import random

def dims(n): return (2, 2) if n == 4 else (2, 3)

def units(n):
    br, bc = dims(n); U = []
    U += [[(r, c) for c in range(n)] for r in range(n)]
    U += [[(r, c) for r in range(n)] for c in range(n)]
    U += [[(r0 + i, c0 + j) for i in range(br) for j in range(bc)] for r0 in range(0, n, br) for c0 in range(0, n, bc)]
    return U

def peers(n):
    P = {(r, c): set() for r in range(n) for c in range(n)}
    for u in units(n):
        for a in u: P[a] |= set(u)
    for a in P: P[a].discard(a)
    return P

def full(n, rng):
    P = peers(n); g = {}
    cells = [(r, c) for r in range(n) for c in range(n)]
    def bt(i):
        if i == len(cells): return True
        a = cells[i]; vals = list(range(1, n + 1)); rng.shuffle(vals)
        for v in vals:
            if all(g.get(p) != v for p in P[a]):
                g[a] = v
                if bt(i + 1): return True
                del g[a]
        return False
    bt(0); return g

def count(n, giv, limit=2):
    P = peers(n); g = dict(giv); cells = [(r, c) for r in range(n) for c in range(n) if (r, c) not in g]; k = [0]
    def bt(i):
        if k[0] >= limit: return
        if i == len(cells): k[0] += 1; return
        a = cells[i]
        for v in range(1, n + 1):
            if all(g.get(p) != v for p in P[a]):
                g[a] = v; bt(i + 1); del g[a]
    bt(0); return k[0]

def singles_solve(n, giv):
    P = peers(n); U = units(n); g = dict(giv); steps = 0
    while len(g) < n * n:
        prog = False
        for r in range(n):
            for c in range(n):
                if (r, c) in g: continue
                cand = {v for v in range(1, n + 1) if all(g.get(p) != v for p in P[(r, c)])}
                if len(cand) == 1: g[(r, c)] = cand.pop(); prog = True
        for u in U:
            for v in range(1, n + 1):
                if any(g.get(a) == v for a in u): continue
                spots = [a for a in u if a not in g and all(g.get(p) != v for p in P[a])]
                if len(spots) == 1: g[spots[0]] = v; prog = True
        steps += 1
        if not prog: return None
    return g

def make(n, rng, target):
    """Remove givens down to about `target` while the puzzle stays unique and singles-solvable."""
    sol = full(n, rng); giv = dict(sol)
    cells = list(giv); rng.shuffle(cells)
    for a in cells:
        if len(giv) <= target: break
        v = giv.pop(a)
        if count(n, giv) != 1 or singles_solve(n, giv) is None: giv[a] = v
    grid = [[giv.get((r, c), 0) for c in range(n)] for r in range(n)]
    return dict(n=n, grid=grid, sol=[[sol[(r, c)] for c in range(n)] for r in range(n)], givens=len(giv))
