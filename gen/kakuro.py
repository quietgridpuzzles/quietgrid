"""Kakuro generator with a uniqueness check and a logic-only (no guessing) check."""
import random, itertools
from functools import lru_cache

@lru_cache(None)
def combos(total, length):
    return [set(c) for c in itertools.combinations(range(1, 10), length) if sum(c) == total]

def layout(W, H, rng, black_frac=0.22):
    """Grid of booleans (True = white) incl. clue row/col 0. Point symmetric, all runs length 2..9, connected."""
    for _ in range(5000):
        g = [[r > 0 and c > 0 for c in range(W)] for r in range(H)]
        cells = [(r, c) for r in range(1, H) for c in range(1, W)]
        rng.shuffle(cells)
        target = int(len(cells) * black_frac)
        k = 0
        for r, c in cells:
            if k >= target: break
            r2, c2 = H - r, W - c
            if not (1 <= r2 < H and 1 <= c2 < W): continue
            if g[r][c]:
                g[r][c] = False; g[r2][c2] = False; k += 2
        if valid(g): return g
    return None

def runs(g):
    H, W = len(g), len(g[0]); out = []
    for r in range(H):
        c = 0
        while c < W:
            if g[r][c]:
                s = c
                while c < W and g[r][c]: c += 1
                out.append(("a", r, s - 1, [(r, x) for x in range(s, c)]))
            else: c += 1
    for c in range(W):
        r = 0
        while r < H:
            if g[r][c]:
                s = r
                while r < H and g[r][c]: r += 1
                out.append(("d", s - 1, c, [(y, c) for y in range(s, r)]))
            else: r += 1
    return out

def valid(g):
    rs = runs(g)
    if any(not (2 <= len(cells) <= 9) for _, _, _, cells in rs): return False
    whites = [(r, c) for r in range(len(g)) for c in range(len(g[0])) if g[r][c]]
    if not whites: return False
    seen = {whites[0]}; st = [whites[0]]
    while st:
        r, c = st.pop()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (r+dr, c+dc)
            if n not in seen and 0 <= n[0] < len(g) and 0 <= n[1] < len(g[0]) and g[n[0]][n[1]]:
                seen.add(n); st.append(n)
    return len(seen) == len(whites)

def fill(g, rng):
    rs = runs(g); of = {}
    for i, (_, _, _, cells) in enumerate(rs):
        for x in cells: of.setdefault(x, []).append(i)
    cells = sorted(of, key=lambda x: (x[0], x[1])); val = {}
    def rec(k):
        if k == len(cells): return True
        x = cells[k]; used = set()
        for i in of[x]: used |= {val[y] for y in rs[i][3] if y in val}
        opts = [d for d in range(1, 10) if d not in used]; rng.shuffle(opts)
        for d in opts:
            val[x] = d
            if rec(k + 1): return True
            del val[x]
        return False
    return val if rec(0) else None

def propagate(rs, cand):
    changed = True
    while changed:
        changed = False
        for _, _, _, cells, total in rs:
            ok = [c for c in combos(total, len(cells)) if all(cand[x] & c for x in cells)]
            if not ok: return False
            allowed = set().union(*ok)
            for x in cells:
                # a digit must fit some combo AND be placeable: refine via permutations for short runs
                new = cand[x] & allowed
                if new != cand[x]: cand[x] = new; changed = True
                if not new: return False
            # fixed digits remove from others in run
            for x in cells:
                if len(cand[x]) == 1:
                    d = next(iter(cand[x]))
                    for y in cells:
                        if y != x and d in cand[y]: cand[y] = cand[y] - {d}; changed = True
                        if not cand[y]: return False
            # hidden single inside run: a digit required by all combos with only one possible cell
            req = set.intersection(*ok)
            for d in req:
                spots = [x for x in cells if d in cand[x]]
                if len(spots) == 1 and len(cand[spots[0]]) > 1: cand[spots[0]] = {d}; changed = True
                if not spots: return False
    return True

def count(rs, cand, limit=2):
    cand = {k: set(v) for k, v in cand.items()}
    if not propagate(rs, cand): return 0
    open_ = [x for x in cand if len(cand[x]) > 1]
    if not open_:
        for _, _, _, cells, total in rs:
            vals = [next(iter(cand[x])) for x in cells]
            if sum(vals) != total or len(set(vals)) != len(vals): return 0
        return 1
    x = min(open_, key=lambda y: len(cand[y])); n = 0
    for d in sorted(cand[x]):
        c2 = dict(cand); c2[x] = {d}
        n += count(rs, c2, limit - n)
        if n >= limit: break
    return n

def make(W, H, rng, black_frac=0.22, logic_only=True, tries=400):
    for _ in range(tries):
        g = layout(W, H, rng, black_frac)
        if not g: continue
        for _ in range(6):
            val = fill(g, rng)
            if not val: break
            rs = [(t, r, c, cells, sum(val[x] for x in cells)) for t, r, c, cells in runs(g)]
            cand = {x: set(range(1, 10)) for x in val}
            if count(rs, cand) != 1: continue
            c2 = {x: set(range(1, 10)) for x in val}
            pure = propagate(rs, c2) and all(len(v) == 1 for v in c2.values())
            if logic_only and not pure: continue
            clues = {}
            for t, r, c, cells, total in rs:
                clues.setdefault(f"{r},{c}", {})[t] = total
            return dict(w=W, h=H, white=[[1 if x else 0 for x in row] for row in g], sol={f"{r},{c}": v for (r, c), v in val.items()}, clues=clues)
    return None

def solutions(rs, cand, limit=2, out=None):
    out = [] if out is None else out
    cand = {k: set(v) for k, v in cand.items()}
    if not propagate(rs, cand): return out
    open_ = [x for x in cand if len(cand[x]) > 1]
    if not open_:
        for _, _, _, cells, total in rs:
            vals = [next(iter(cand[x])) for x in cells]
            if sum(vals) != total or len(set(vals)) != len(vals): return out
        out.append({x: next(iter(v)) for x, v in cand.items()}); return out
    x = min(open_, key=lambda y: len(cand[y]))
    for d in sorted(cand[x]):
        if len(out) >= limit: break
        c2 = dict(cand); c2[x] = {d}
        solutions(rs, c2, limit, out)
    return out

def make2(W, H, rng, black_frac=0.3, logic_only=True, tries=200, steps=60):
    for _ in range(tries):
        g = layout(W, H, rng, black_frac)
        if not g: continue
        val = fill(g, rng)
        if not val: continue
        base = runs(g); of = {}
        for i, (_, _, _, cells) in enumerate(base):
            for x in cells: of.setdefault(x, []).append(i)
        for _ in range(steps):
            rs = [(t, r, c, cells, sum(val[x] for x in cells)) for t, r, c, cells in base]
            sols = solutions(rs, {x: set(range(1, 10)) for x in val})
            if len(sols) == 1:
                c2 = {x: set(range(1, 10)) for x in val}
                pure = propagate(rs, c2) and all(len(v) == 1 for v in c2.values())
                if logic_only and not pure: break
                clues = {}
                for t, r, c, cells, total in rs: clues.setdefault(f"{r},{c}", {})[t] = total
                return dict(w=W, h=H, white=[[1 if x else 0 for x in row] for row in g], sol={f"{r},{c}": v for (r, c), v in val.items()}, clues=clues)
            other = [s for s in sols if s != val]
            if not other: break
            diff = [x for x in val if other[0][x] != val[x]]
            x = rng.choice(diff)
            used = set()
            for i in of[x]: used |= {val[y] for y in base[i][3] if y != x}
            opts = [d for d in range(1, 10) if d not in used and d != val[x]]
            if not opts: break
            # prefer extreme digits: they make sums with fewer combinations
            opts.sort(key=lambda d: -abs(d - 5) - rng.random())
            val[x] = opts[0]
    return None
