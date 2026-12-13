import random, json, sys

def peers():
    P = []
    for i in range(81):
        r, c = divmod(i, 9); b = (r//3)*3*9 + (c//3)*3
        s = set(range(r*9, r*9+9)) | set(range(c, 81, 9)) | {b + dr*9 + dc for dr in range(3) for dc in range(3)}
        s.discard(i); P.append(s)
    return P
PEERS = peers()
UNITS = [list(range(r*9, r*9+9)) for r in range(9)] + [list(range(c, 81, 9)) for c in range(9)] + \
        [[(br*3+dr)*9 + bc*3+dc for dr in range(3) for dc in range(3)] for br in range(3) for bc in range(3)]

def count_solutions(g, limit=2):
    g = g[:]
    def cands(i): return {1,2,3,4,5,6,7,8,9} - {g[p] for p in PEERS[i]}
    def rec():
        best, bc = -1, None
        for i in range(81):
            if g[i] == 0:
                c = cands(i)
                if not c: return 0
                if bc is None or len(c) < len(bc):
                    best, bc = i, c
                    if len(c) == 1: break
        if best < 0: return 1
        n = 0
        for v in bc:
            g[best] = v; n += rec(); g[best] = 0
            if n >= limit: break
        return n
    return rec()

def full_grid(rng):
    g = [0]*81
    def rec(i):
        if i == 81: return True
        vals = list(range(1, 10)); rng.shuffle(vals)
        for v in vals:
            if all(g[p] != v for p in PEERS[i]):
                g[i] = v
                if rec(i+1): return True
                g[i] = 0
        return False
    rec(0); return g

def human_solve(g):
    """naked + hidden singles only. returns (solved, steps)"""
    g = g[:]
    C = [set() if g[i] else {1,2,3,4,5,6,7,8,9} - {g[p] for p in PEERS[i]} for i in range(81)]
    steps = 0
    while True:
        moved = False
        for i in range(81):
            if not g[i] and len(C[i]) == 1:
                v = next(iter(C[i])); g[i] = v; C[i] = set(); moved = True; steps += 1
                for p in PEERS[i]: C[p].discard(v)
        if not moved:
            for u in UNITS:
                for v in range(1, 10):
                    spots = [i for i in u if not g[i] and v in C[i]]
                    if len(spots) == 1:
                        i = spots[0]; g[i] = v; C[i] = set(); moved = True; steps += 1
                        for p in PEERS[i]: C[p].discard(v)
        if not moved: break
    return all(g), steps

def make(rng, min_givens):
    sol = full_grid(rng)
    g = sol[:]
    cells = list(range(81)); rng.shuffle(cells)
    for i in cells:
        if sum(1 for x in g if x) <= min_givens: break
        j = 80 - i  # symmetric removal
        old = g[i], g[j]
        g[i] = g[j] = 0
        if count_solutions(g) != 1 or not human_solve(g)[0]:
            g[i], g[j] = old
    return g, sol

if __name__ == "__main__":
    rng = random.Random(77)
    out = []
    for lvl, n, mg in [("easy", 50, 38), ("medium", 50, 26)]:
        got = 0
        while got < n:
            g, s = make(rng, mg)
            givens = sum(1 for x in g if x)
            if lvl == "easy" and givens > 42: continue
            if lvl == "medium" and givens > 31: continue
            assert count_solutions(g) == 1 and human_solve(g)[0]
            out.append(dict(level=lvl, grid=g, sol=s, givens=givens)); got += 1
            print(lvl, got, givens, file=sys.stderr)
    json.dump(out, open("puzzles.json", "w"))
