import itertools, random, json, sys, re
import numpy as np
import logic
from themes import THEMES
from wording import post

PERMS = {n: np.array(list(itertools.permutations(range(n))), dtype=np.int8) for n in (3, 4, 5)}

def cap(s): return s[0].upper() + s[1:]

def plural_fix(s, d):
    if d == 1 and s.endswith("s"):
        return s[:-1]
    return s

class Puzzle:
    def __init__(self, theme, n, k, rng):
        self.rng = rng
        self.theme = theme
        self.n, self.k = n, k
        tcats = theme["cats"][:]
        numc = [c for c in tcats if c["numeric"]][0]
        others = [c for c in tcats if not c["numeric"]]
        chosen = rng.sample(others, k - 2) + [numc]
        rng.shuffle(chosen)
        people = rng.sample(theme.get("people", NAMES), n)
        self.cats = [dict(label="Name", items=sorted(people), ref="{x}", fact="is {x}", neg="is not {x}", numeric=False)]
        for c in chosen:
            c = dict(c)
            if c["numeric"]:
                start = 0
                c["values"] = c["values"][start:start + n]
                c["items"] = c["items"][start:start + n]
            else:
                c["items"] = rng.sample(c["items"], n)
                c["items"].sort()
            self.cats.append(c)
        self.num = [i for i, c in enumerate(self.cats) if c["numeric"]][0]
        # true solution: sol[c][p] = item index
        self.sol = [list(range(n))] + [rng.sample(range(n), n) for _ in range(k - 1)]
        # candidate space
        P = PERMS[n]
        idx = np.array(list(itertools.product(range(len(P)), repeat=k - 1)), dtype=np.int32)
        self.M = len(idx)
        self.Pc = [np.tile(np.arange(n, dtype=np.int8), (self.M, 1))]
        self.Ic = [self.Pc[0]]
        for j in range(k - 1):
            pc = P[idx[:, j]]
            self.Pc.append(pc)
            self.Ic.append(np.argsort(pc, axis=1).astype(np.int8))
        self.rows = np.arange(self.M)
        vals = np.array(self.cats[self.num]["values"])
        self.valarr = vals

    # --- helpers on candidate arrays
    def person(self, ref):
        c, q = ref
        return self.Ic[c][:, q]
    def val(self, parr):
        return self.valarr[self.Pc[self.num][self.rows, parr]]
    def tperson(self, ref):
        c, q = ref
        return self.sol[c].index(q)
    def tval(self, p):
        return self.cats[self.num]["values"][self.sol[self.num][p]]

    # --- text
    def x(self, ref):
        c, q = ref
        cat = self.cats[c]
        if cat["numeric"] and not cat.get("use_item") and not cat["items"][q][0].isalpha():
            return str(cat["values"][q])
        return cat["items"][q]
    def ref(self, r): return self.cats[r[0]]["ref"].replace("{x}", self.x(r))
    def fact(self, r): return self.cats[r[0]]["fact"].replace("{x}", self.x(r))
    def negf(self, r): return self.cats[r[0]]["neg"].replace("{x}", self.x(r))

    def text(self, cl):
        t = re.sub(r"\ba ([aeiouAEIOU])", r"an \1", self._text(cl))
        t = re.sub(r"^A ([aeiouAEIOU])", r"An \1", t)   # only a sentence-initial capital A is an article
        return post(t)

    def _text(self, cl):
        t = cl["t"]
        if t == "pos": return cap(self.ref(cl["X"])) + " " + self.fact(cl["Y"]) + "."
        if t == "neg": return cap(self.ref(cl["X"])) + " " + self.negf(cl["Y"]) + "."
        if t == "either": return cap(self.ref(cl["X"])) + " is either " + self.ref(cl["Y"]) + " or " + self.ref(cl["Z"]) + "."
        if t == "pair": return "Of " + self.ref(cl["A"]) + " and " + self.ref(cl["B"]) + ", one " + self.fact(cl["P"]) + " and the other " + self.fact(cl["Q"]) + "."
        nc = self.cats[self.num]
        if t == "diff":
            steps = cl["d"]
            dtxt = plural_fix(nc["diff"].replace("{d}", str(steps)), steps)
            return cap(self.ref(cl["A"])) + " " + nc["more"].replace("{d}", dtxt) + " " + self.ref(cl["B"]) + "."
        if t == "gt": return cap(self.ref(cl["A"])) + " " + nc["gt"] + " " + self.ref(cl["B"]) + "."

    def mask(self, cl):
        t = cl["t"]
        if t == "pos": return self.person(cl["X"]) == self.person(cl["Y"])
        if t == "neg": return self.person(cl["X"]) != self.person(cl["Y"])
        if t == "either":
            px, py, pz = self.person(cl["X"]), self.person(cl["Y"]), self.person(cl["Z"])
            return ((px == py) ^ (px == pz)) & (py != pz)
        if t == "pair":
            a, b, p, q = (self.person(cl[k]) for k in "ABPQ")
            return ((a == p) & (b == q)) | ((a == q) & (b == p))
        va, vb = self.val(self.person(cl["A"])), self.val(self.person(cl["B"]))
        if t == "diff": return (va - vb) == cl["dv"]
        if t == "gt": return va > vb

    # --- random true clue
    def rref(self, p, avoid=()):
        cs = [c for c in range(self.k) if c not in avoid]
        c = self.rng.choice(cs)
        return (c, self.sol[c][p])

    def random_clue(self, weights):
        rng, n = self.rng, self.n
        t = rng.choices(list(weights), weights=list(weights.values()))[0]
        if t == "pos":
            p = rng.randrange(n); X = self.rref(p); Y = self.rref(p, avoid=(X[0],))
            if X[0] != 0 and Y[0] == 0: X, Y = Y, X
            return dict(t=t, X=X, Y=Y)
        if t == "neg":
            p, p2 = rng.sample(range(n), 2); X = self.rref(p); Y = self.rref(p2, avoid=(X[0],))
            if X[0] != 0 and Y[0] == 0: X, Y = Y, X
            return dict(t=t, X=X, Y=Y)
        if t == "either":
            p, p3 = rng.sample(range(n), 2); X = self.rref(p)
            Y = self.rref(p, avoid=(X[0],)); Z = self.rref(p3, avoid=(X[0],))
            if rng.random() < .5: Y, Z = Z, Y
            return dict(t=t, X=X, Y=Y, Z=Z)
        if t == "pair":
            p, p2 = rng.sample(range(n), 2)
            a = rng.randrange(self.k); b = rng.choice([c for c in range(self.k) if c != a])
            A, B = (a, self.sol[a][p]), (a, self.sol[a][p2]); P, Q = (b, self.sol[b][p]), (b, self.sol[b][p2])
            if rng.random() < .5: P, Q = Q, P
            return dict(t=t, A=A, B=B, P=P, Q=Q)
        # comparisons
        p, p2 = rng.sample(range(n), 2)
        if self.tval(p) < self.tval(p2): p, p2 = p2, p
        A = self.rref(p, avoid=(self.num,)); B = self.rref(p2, avoid=(self.num,))
        if t == "diff":
            dv = self.tval(p) - self.tval(p2)
            vals = self.cats[self.num]["values"]
            step = vals[1] - vals[0]
            nc = self.cats[self.num]
            # display: units where diff counts steps (months/days/places/cars) vs absolute
            if nc["items"][0][0].isalpha() or nc["label"] in ("Car", "Place"):
                d = dv // step if nc["items"][0][0].isalpha() else dv
            else:
                d = dv
            return dict(t=t, A=A, B=B, dv=dv, d=d)
        return dict(t="gt", A=A, B=B)

def build(theme, n, k, seed, weights, minimize, max_clues):
    rng = random.Random(seed)
    for attempt in range(40):
        pz = Puzzle(theme, n, k, rng)
        alive = np.ones(pz.M, dtype=bool)
        clues, seen = [], set()
        tries = 0
        best = 0
        while tries < 4000:
            tries += 1
            cl = pz.random_clue(weights)
            txt = pz.text(cl)
            if txt in seen: continue
            m = pz.mask(cl)
            new = alive & m
            if alive.sum() > 1:
                if new.sum() == alive.sum(): continue
            else:
                ok, _, s = logic.solve(pz, clues + [cl])
                if s <= best: continue
                best = s
            seen.add(txt); cl["m"] = m; clues.append(cl); alive = new
            if alive.sum() == 1:
                ok, _, best = logic.solve(pz, clues)
                if ok: break
        if alive.sum() != 1 or not logic.solve(pz, clues)[0]: continue
        if minimize:
            order = list(range(len(clues))); rng.shuffle(order)
            keep = set(range(len(clues)))
            for i in order:
                trial = keep - {i}
                if logic.solve(pz, [clues[j] for j in sorted(trial)])[0]:
                    keep = trial
            clues = [clues[i] for i in sorted(keep)]
        if len(clues) > max_clues: continue
        solved, rounds, _ = logic.solve(pz, clues)
        assert solved
        # verify
        a = np.ones(pz.M, dtype=bool)
        for c in clues: a &= pz.mask(c)
        w = np.flatnonzero(a)
        assert len(w) == 1
        got = [pz.Pc[c][w[0]].tolist() for c in range(k)]
        assert got == pz.sol, (got, pz.sol)
        rng.shuffle(clues)
        # sort: put negatives/pos mixed, keep shuffle
        return dict(title=theme["title"], intro=make_intro(theme, pz, n),
                    cats=[dict(label=c["label"], items=c["items"]) for c in pz.cats],
                    clues=[pz.text(c) for c in clues], sol=pz.sol, n=n, k=k, rounds=rounds)
    raise RuntimeError("failed")

NOUN = {"Spotted": "wildlife sighting", "Travel": "transport", "Dog": "dog's name", "Meals": "meals sold", "Hours": "hours spent", "Car": "train car", "Day": "lesson day", "Month": "hosting month", "Hot dogs": "number of hot dogs", "Grill": "barbecue food", "Game": "park game"}
def make_intro(theme, pz, n):
    first = theme["intro"].split(". ")[0].replace("{N}", {3:"Three",4:"Four",5:"Five"}[n]) + "."
    nouns = []
    for c in pz.cats[1:]:
        lab = c["label"]
        if lab == "Place" and c["numeric"]: nouns.append("final place")
        elif lab == "Place": nouns.append("destination")
        else: nouns.append(NOUN.get(lab, lab.lower()))
    return first + " Use the clues to match each " + theme.get("who", "person") + " to " + theme.get("their", "their") + " " + ", ".join(nouns[:-1]) + " and " + nouns[-1] + "."

NAMES = ["Alice", "Bruno", "Clara", "Dev", "Elena", "Felix", "Greta", "Hugo", "Iris", "Jonas", "Kira", "Leo", "Mila", "Nadia", "Oscar", "Priya", "Quinn", "Rosa", "Sam", "Tara", "Uma", "Victor", "Wren", "Yusuf", "Zoe"]

LEVELS = {
  "easy":   dict(n=4, k=3, weights=dict(pos=3, neg=4, gt=2, diff=2, either=1, pair=0), minimize=True, max_clues=9),
  "medium": dict(n=4, k=4, weights=dict(pos=2, neg=4, gt=2, diff=3, either=2, pair=1), minimize=True, max_clues=12),
  "hard":   dict(n=5, k=4, weights=dict(pos=1, neg=4, gt=2, diff=3, either=3, pair=2), minimize=True, max_clues=14),
}

if __name__ == "__main__":
    plan = [("easy", 25), ("medium", 40), ("hard", 35)]
    out, seed = [], 1000
    for lvl, count in plan:
        for i in range(count):
            th = THEMES[(len(out) * 7) % len(THEMES)]
            L = LEVELS[lvl]
            seed += 1
            p = build(th, L["n"], L["k"], seed, L["weights"], L["minimize"], L["max_clues"])
            p["level"] = lvl
            out.append(p)
            print(len(out), lvl, th["title"], len(p["clues"]), file=sys.stderr)
    json.dump(out, open("puzzles.json", "w"), indent=1)
