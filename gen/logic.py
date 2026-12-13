import itertools

def refs_of(cl):
    t = cl["t"]
    if t in ("pos", "neg"): return [cl["X"], cl["Y"]]
    if t == "either": return [cl["X"], cl["Y"], cl["Z"]]
    if t == "pair": return [cl["A"], cl["B"], cl["P"], cl["Q"]]
    return [cl["A"], cl["B"]]

def solve(pz, clues, max_rounds=60):
    """Human-style propagation: all-different + per-clue consistency. Returns (solved, rounds)."""
    n, k, num = pz.n, pz.k, pz.num
    vals = pz.cats[num]["values"]
    D = {}
    for c in range(k):
        for q in range(n):
            D[(c, q)] = {q} if c == 0 else set(range(n))
    def dom(r): return D[r]
    rounds = 0
    changed = True
    while changed and rounds < max_rounds:
        changed = False
        rounds += 1
        # all-different per category
        for c in range(1, k):
            for q in range(n):
                if len(D[(c, q)]) == 1:
                    p = next(iter(D[(c, q)]))
                    for q2 in range(n):
                        if q2 != q and p in D[(c, q2)]:
                            D[(c, q2)].discard(p); changed = True
            for p in range(n):
                where = [q for q in range(n) if p in D[(c, q)]]
                if len(where) == 1 and len(D[(c, where[0])]) > 1:
                    D[(c, where[0])] = {p}; changed = True
        # clues
        for cl in clues:
            R = refs_of(cl)
            t = cl["t"]
            uniq = list(dict.fromkeys(R))
            doms = [sorted(D[r]) for r in uniq]
            sup = [set() for _ in uniq]
            numsup = {}  # (ref index) -> set of (q,p)
            for combo in itertools.product(*doms):
                ok = True
                for i in range(len(uniq)):
                    for j in range(i + 1, len(uniq)):
                        if uniq[i][0] == uniq[j][0] and combo[i] == combo[j]:
                            ok = False
                if not ok: continue
                P = dict(zip(uniq, combo))
                if t == "pos": good = P[R[0]] == P[R[1]]
                elif t == "neg": good = P[R[0]] != P[R[1]]
                elif t == "either":
                    x, y, z = P[R[0]], P[R[1]], P[R[2]]
                    good = ((x == y) != (x == z)) and y != z
                elif t == "pair":
                    a, b, p_, q_ = (P[r] for r in R)
                    good = (a == p_ and b == q_) or (a == q_ and b == p_)
                else:
                    pa, pb = P[R[0]], P[R[1]]
                    qa = [q for q in range(n) if pa in D[(num, q)]]
                    qb = [q for q in range(n) if pb in D[(num, q)]]
                    good = False
                    for x in qa:
                        for y in qb:
                            if (x == y) != (pa == pb): continue
                            if t == "diff" and vals[x] - vals[y] == cl["dv"] or t == "gt" and vals[x] > vals[y]:
                                good = True
                                numsup.setdefault(pa, set()).add(x); numsup.setdefault(pb, set()).add(y)
                if good:
                    for i, p in enumerate(combo): sup[i].add(p)
            for i, r in enumerate(uniq):
                if sup[i] != D[r]:
                    D[r] = D[r] & sup[i]; changed = True
            if t in ("diff", "gt"):
                for r in uniq:
                    if len(D[r]) == 1:
                        p = next(iter(D[r]))
                        allowed = numsup.get(p, set())
                        for q in range(n):
                            if q not in allowed and p in D[(num, q)]:
                                D[(num, q)].discard(p); changed = True
        if any(len(D[r]) == 0 for r in D):
            return False, rounds, 0
    singles = sum(len(D[r]) == 1 for r in D)
    return singles == len(D), rounds, singles

def nsingles(pz, clues):
    # cheap progress metric: run solve and count singletons
    import copy
    return None
