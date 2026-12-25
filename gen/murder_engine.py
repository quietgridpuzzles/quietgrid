"""Murder-sudoku engine. n people on an n x n floor plan, one per row and one per column.
Every clue is a tuple; meaning lives only in holds(). The victim gets no clue."""
import random

BLOCK = {"tafel", "kast", "plant", "kachel", "koelkast", "tv", "kist", "boom", "wastafel", "kassa"}
SIT = {"stoel", "bed", "kleed", "kruk", "fiets", "ligstoel"}

class Plan:
    def __init__(s, n, rooms, objs):
        s.n, s.rooms, s.objs = n, rooms, objs            # rooms[r][c] -> index, objs {(r,c): kind}
        s.cells = [(r, c) for r in range(n) for c in range(n)]
        s.free = [x for x in s.cells if objs.get(x) not in BLOCK]
    def room(s, x): return s.rooms[x[0]][x[1]]
    def nb(s, x):                                        # orthogonal neighbours, not through walls
        r, c = x
        for y in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            if 0 <= y[0] < s.n and 0 <= y[1] < s.n and s.room(y) == s.room(x): yield y
    def corner(s, x):
        q = set(s.nb(x)); r, c = x
        v = [(r-1, c) in q, (r+1, c) in q]; h = [(r, c-1) in q, (r, c+1) in q]
        return not all(v) and not all(h)

def unary(pl, cl, x):
    k = cl[0]
    if k == "room": return pl.room(x) == cl[1]
    if k == "notroom": return pl.room(x) != cl[1]
    if k == "beside": return any(pl.objs.get(y) == cl[1] for y in pl.nb(x))
    if k == "on": return pl.objs.get(x) == cl[1]
    if k == "corner": return pl.corner(x)
    if k == "row": return x[0] == cl[1]
    if k == "col": return x[1] == cl[1]
    return True
BIN = {"same", "above", "below", "left", "right", "rowabove", "rowbelow", "colleft", "colright"}
def binary(pl, k, x, y):
    if k == "same": return pl.room(x) == pl.room(y)
    if k == "above": return x[0] < y[0]
    if k == "below": return x[0] > y[0]
    if k == "left": return x[1] < y[1]
    if k == "right": return x[1] > y[1]
    if k == "rowabove": return x[0] == y[0]-1
    if k == "rowbelow": return x[0] == y[0]+1
    if k == "colleft": return x[1] == y[1]-1
    if k == "colright": return x[1] == y[1]+1

def holds(pl, pos, p, cl):
    if cl[0] in BIN: return binary(pl, cl[0], pos[p], pos[cl[1]])
    if cl[0] == "alone": return all(pl.room(pos[q]) != pl.room(pos[p]) for q in pos if q != p)
    return unary(pl, cl, pos[p])

def count(pl, people, clues, limit=2):
    """Exact search: number of full placements that satisfy every clue."""
    dom = {p: [x for x in pl.free if all(unary(pl, c, x) for c in clues[p])] for p in people}
    order = sorted(people, key=lambda p: len(dom[p])); found = []
    def rec(i, rows, cols, pos):
        if len(found) >= limit: return
        if i == len(order):
            if all(holds(pl, pos, p, c) for p in people for c in clues[p]): found.append(dict(pos))
            return
        p = order[i]
        for x in dom[p]:
            if rows >> x[0] & 1 or cols >> x[1] & 1: continue
            pos[p] = x
            ok = all(binary(pl, c[0], pos[q], pos[c[1]]) for q in pos for c in clues[q] if c[0] in BIN and c[1] in pos)
            if ok: rec(i+1, rows | 1 << x[0], cols | 1 << x[1], pos)
            del pos[p]
    rec(0, 0, 0, {}); return found

class Masks:
    """Cell sets as bitmasks, so elimination is a few integer operations."""
    def __init__(s, pl):
        s.pl = pl; n = pl.n; s.free = sum(1 << r*n+c for r, c in pl.free); s.u = {}; s.b = {}
        s.line = [[sum(1 << r*n+c for c in range(n)) for r in range(n)], [sum(1 << r*n+c for r in range(n)) for c in range(n)]]
        s.room = [sum(1 << r*n+c for r, c in pl.cells if pl.room((r, c)) == i) for i in range(max(map(max, pl.rooms))+1)]
    def unary(s, c):
        if c not in s.u: s.u[c] = sum(1 << r*s.pl.n+q for r, q in s.pl.free if unary(s.pl, c, (r, q)))
        return s.u[c]
    def pair(s, k):
        """For each cell x: the cells y (another row and column) for which k(x, y) holds, and the reverse."""
        if k not in s.b:
            f = [0]*s.pl.n**2; g = [0]*s.pl.n**2; n = s.pl.n
            for x in s.pl.free:
                for y in s.pl.free:
                    if x[0] != y[0] and x[1] != y[1] and binary(s.pl, k, x, y): f[x[0]*n+x[1]] |= 1 << y[0]*n+y[1]; g[y[0]*n+y[1]] |= 1 << x[0]*n+x[1]
            s.b[k] = f, g
        return s.b[k]
def bits(m):
    while m: b = m & -m; yield b.bit_length()-1; m ^= b

def logic(pl, people, clues):
    """Human-style elimination only, no guessing. Returns (solved, rounds, hard_steps)."""
    M = pl.__dict__.get("masks") or pl.__dict__.setdefault("masks", Masks(pl)); D = {}
    for p in people:
        D[p] = M.free
        for c in clues[p]:
            if c[0] not in BIN: D[p] &= M.unary(c)
    n = pl.n; rounds = hard = 0; size = lambda: sum(d.bit_count() for d in D.values())
    def bite(p, q, k):                                               # keep only cells of p that still fit some cell of q, and back
        f, g = M.pair(k); a, b = D[p], D[q]
        a = sum(1 << x for x in bits(a) if f[x] & b); D[p] = a
        D[q] = sum(1 << y for y in bits(b) if g[y] & a)
    while True:
        before = size(); rounds += 1
        for p in people:                                             # own row or column claimed
            for L in M.line:
                for m in L:
                    if not D[p] & ~m:
                        for q in people:
                            if q != p: D[q] &= ~m
                        break
        for L in M.line:                                             # only one person can fill a line
            for m in L:
                who = [p for p in people if D[p] & m]
                if len(who) == 1: D[who[0]] &= m
        for p in people:                                             # relations between two people
            for c in clues[p]:
                if c[0] in BIN: bite(p, c[1], c[0])
                if c[0] == "alone":
                    for m in M.room:
                        if not D[p] & ~m:
                            for q in people:
                                if q != p: D[q] &= ~m
                        for q in people:
                            if q != p and D[q] and not D[q] & ~m: D[p] &= ~m
        if not all(D.values()): return False, rounds, hard
        if size() == before:                                         # two people share two lines
            for L in M.line:
                on = {p: tuple(i for i, m in enumerate(L) if D[p] & m) for p in people}
                for i, p in enumerate(people):
                    for q in people[i+1:]:
                        if len(on[p]) == 2 and on[p] == on[q]:
                            for t in people:
                                if t not in (p, q): D[t] &= ~(L[on[p][0]] | L[on[p][1]])
            if not all(D.values()): return False, rounds, hard
            if size() == before: break
            hard += 1
        if size() == n: return True, rounds, hard
    return size() == n, rounds, hard

def split(n, k, rng):
    """Cut the square into k rectangles, none thinner than 2 cells."""
    R = [(0, 0, n, n)]
    while len(R) < k:
        opts = [q for q in R if q[2]-q[0] >= 4 or q[3]-q[1] >= 4]
        if not opts: return None
        q = max(opts, key=lambda q: (q[2]-q[0])*(q[3]-q[1])+rng.random()*6); R.remove(q); a, b, c, d = q
        vert = (d-b >= 4) and (c-a < 4 or rng.random() < (d-b)/((d-b)+(c-a)))
        if vert: m = rng.randint(b+2, d-2); R += [(a, b, c, m), (a, m, c, d)]
        else: m = rng.randint(a+2, c-2); R += [(a, b, m, d), (m, b, c, d)]
    R.sort(key=lambda q: -(q[2]-q[0])*(q[3]-q[1])); g = [[0]*n for _ in range(n)]
    for i, (a, b, c, d) in enumerate(R):
        for r in range(a, c):
            for s in range(b, d): g[r][s] = i
    return g

def make(n, people, furn, level, rng, vroom=None, tries=300):
    """people[0] is the victim, people[1] the killer. furn: allowed object kinds per room. Returns a finished case or None."""
    victim, killer = people[:2]; done = tried = 0
    while done < tries and tried < tries*50:
        tried += 1
        g = split(n, len(furn), rng)
        if not g: continue
        objs = {}
        for i, kinds in enumerate(furn):
            cs = [(r, c) for r in range(n) for c in range(n) if g[r][c] == i]; tag = cs[0]; cs = cs[1:]; rng.shuffle(cs)   # first cell carries the name tag
            for x in cs[:max(2, round((len(cs)+1)*.42))]: objs[x] = rng.choice(kinds)
        pl = Plan(n, g, objs); cols = list(range(n)); pair = None
        for _ in range(60):
            rng.shuffle(cols); cells = list(enumerate(cols))
            if any(x not in pl.free for x in cells): continue
            by = {}
            for x in cells: by.setdefault(pl.room(x), []).append(x)
            two = [v for r, v in by.items() if len(v) == 2 and (vroom is None or r == vroom)]
            if two: pair = rng.choice(two); rng.shuffle(pair); break
        if not pair: continue
        rest = [x for x in cells if x not in pair]; rng.shuffle(rest); done += 1
        pos = dict(zip([victim, killer]+people[2:], pair+rest))
        for _ in range(6):
            pool = {p: options(pl, pos, p, people, victim, rng) for p in people if p != victim}
            cl = {p: [] for p in people}; used = {}
            for p in pool:
                best = min(pool[p], key=lambda c: used.get(c[0], 0)*1.3 + rng.random()*2)
                cl[p] = [best]; used[best[0]] = used.get(best[0], 0)+1
            for _ in range(n):
                ok, rounds, hard = logic(pl, people, cl)
                if ok: break
                left = [q for q in pool if len(cl[q]) < 2]
                if not left: break
                p = rng.choice(left); more = [c for c in pool[p] if c[0] != cl[p][0][0] and not redundant(pl, cl[p][0], c)]
                if more: cl[p].append(rng.choice(more))
            if not ok: continue
            for p in pool:                                           # drop clues that are not needed
                for c in cl[p][:]:
                    if len(cl[p]) > 1:
                        t = {**cl, p: [d for d in cl[p] if d != c]}
                        if logic(pl, people, t)[0]: cl = t
            ok, rounds, hard = logic(pl, people, cl)
            size = {p: sum(all(unary(pl, c, x) for c in cl[p]) for x in pl.free) for p in pool}; direct = sum(v <= 1 for v in size.values())
            if not {1: rounds <= 6 and hard == 0 and direct <= 2, 2: rounds >= 4 and direct <= 1}[level]: continue
            kinds = [c[0] for p in pool for c in cl[p]]
            if max(kinds.count(k) for k in kinds) > max(2, len(pool)//2) or len(count(pl, people, cl)) != 1: continue
            return dict(n=n, rooms=g, objs=objs, pos=pos, clues=cl, victim=victim, killer=killer, people=people,
                        rounds=rounds, hard=hard, level=level, start=min(size, key=size.get), start_n=min(size.values()))
    return None

def redundant(pl, a, b):
    if a[0] in BIN or b[0] in BIN or "alone" in (a[0], b[0]): return False
    A = {x for x in pl.free if unary(pl, a, x)}; B = {x for x in pl.free if unary(pl, b, x)}
    return A <= B or B <= A

def options(pl, pos, p, people, victim, rng):
    x = pos[p]; o = [("room", pl.room(x))]
    k = pl.objs.get(x)
    if k: o.append(("on", k))
    o += [("beside", q) for q in {pl.objs[y] for y in pl.nb(x) if y in pl.objs}]
    if pl.corner(x): o.append(("corner",))
    o += [("row", x[0]), ("col", x[1])] if rng.random() < .35 else []
    others = [q for q in people if q not in (p, victim)]
    if holds(pl, pos, p, ("alone",)): o.append(("alone",))
    for q in rng.sample(others, min(3, len(others))):
        o += [(b, q) for b in BIN if binary(pl, b, x, pos[q])]
    o.append(("notroom", rng.choice([r for r in range(max(map(max, pl.rooms))+1) if r != pl.room(x)])))
    return o
