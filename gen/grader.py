"""Technique-based sudoku solver/grader. Solves like a person, applying the simplest technique that
makes progress. Returns the list of techniques used, so puzzles can be graded honestly."""
from itertools import combinations
from sudoku import PEERS, UNITS

ROWS, COLS, BOXES = UNITS[:9], UNITS[9:18], UNITS[18:]
ORDER = ["naked single", "hidden single", "pointing pair", "box/line reduction", "naked pair",
         "hidden pair", "naked triple", "hidden triple", "x-wing", "swordfish"]
RANK = {t: i for i, t in enumerate(ORDER)}

class Grid:
    def __init__(self, g):
        self.v = list(g)
        self.c = [set() if g[i] else {1,2,3,4,5,6,7,8,9} - {g[p] for p in PEERS[i]} for i in range(81)]
    def place(self, i, d):
        self.v[i] = d; self.c[i] = set()
        for p in PEERS[i]: self.c[p].discard(d)
    def elim(self, cells, digits):
        out = []
        for i in cells:
            for d in sorted(self.c[i] & digits): out.append((i, d))
            self.c[i] -= digits
        return out

def step(G):
    v, c = G.v, G.c
    for i in range(81):
        if not v[i] and len(c[i]) == 1: d = next(iter(c[i])); G.place(i, d); return "naked single", dict(place=(i, d), pattern=[i], digits=[d])
    for u in UNITS:
        for d in range(1, 10):
            s = [i for i in u if d in c[i]]
            if len(s) == 1: G.place(s[0], d); return "hidden single", dict(place=(s[0], d), pattern=[s[0]], unit=u, digits=[d])
    for b in BOXES:  # pointing
        for d in range(1, 10):
            s = [i for i in b if d in c[i]]
            if len(s) < 2: continue
            for line in ROWS + COLS:
                if all(i in line for i in s):
                    e = G.elim([i for i in line if i not in b], {d})
                    if e: return "pointing pair", dict(elim=e, pattern=s, digits=[d], unit=b)
    for line in ROWS + COLS:  # box/line
        for d in range(1, 10):
            s = [i for i in line if d in c[i]]
            if len(s) < 2: continue
            for b in BOXES:
                if all(i in b for i in s):
                    e = G.elim([i for i in b if i not in line], {d})
                    if e: return "box/line reduction", dict(elim=e, pattern=s, digits=[d], unit=line)
    for size, nk, hk in ((2, "naked pair", "hidden pair"), (3, "naked triple", "hidden triple")):
        for u in UNITS:
            empt = [i for i in u if not v[i]]
            for combo in combinations(empt, size):
                ds = set().union(*(c[i] for i in combo))
                if len(ds) == size:
                    e = G.elim([i for i in empt if i not in combo], ds)
                    if e: return nk, dict(elim=e, pattern=list(combo), digits=sorted(ds), unit=u)
            for ds in combinations(range(1, 10), size):
                cells = [i for i in empt if c[i] & set(ds)]
                if len(cells) == size and all(any(d in c[i] for i in cells) for d in ds):
                    e = G.elim(cells, set(range(1, 10)) - set(ds))
                    if e: return hk, dict(elim=e, pattern=cells, digits=list(ds), unit=u)
    for n, name in ((2, "x-wing"), (3, "swordfish")):
        for d in range(1, 10):
            for base, cover, key in ((ROWS, COLS, lambda i: i % 9), (COLS, ROWS, lambda i: i // 9)):
                pos = [(bi, {key(i) for i in u if d in c[i]}) for bi, u in enumerate(base)]
                pos = [(bi, s) for bi, s in pos if 2 <= len(s) <= n]
                for combo in combinations(pos, n):
                    cs = set().union(*(s for _, s in combo))
                    if len(cs) != n: continue
                    rows = {bi for bi, _ in combo}
                    targets = [i for ci in cs for i in cover[ci] if (i // 9 if base is ROWS else i % 9) not in rows]
                    e = G.elim(targets, {d})
                    if e: return name, dict(elim=e, pattern=[i for bi, _ in combo for i in base[bi] if d in c[i]], digits=[d])
    return None, None

def grade(g):
    """returns (solved, techniques used in order, hardest technique)"""
    G = Grid(g); used = []
    while not all(G.v):
        t, info = step(G)
        if t is None: return False, used, None
        used.append(t)
    hardest = max(used, key=lambda t: RANK[t]) if used else "naked single"
    return True, used, hardest

if __name__ == "__main__":
    import random, sys, time, sudoku
    rng = random.Random(1); counts = {}
    t = time.time()
    for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):
        g, s = sudoku.make(rng, 0) if False else (None, None)
        sol = sudoku.full_grid(rng); g = sol[:]
        cells = list(range(81)); rng.shuffle(cells)
        for i in cells:
            j = 80 - i; old = g[i], g[j]; g[i] = g[j] = 0
            if sudoku.count_solutions(g) != 1: g[i], g[j] = old
        ok, used, h = grade(g)
        counts[h if ok else "unsolved"] = counts.get(h if ok else "unsolved", 0) + 1
    print(counts, round(time.time() - t, 1), "s")
