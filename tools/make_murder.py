"""Makes the floor-plan murder cases for the website: python3 tools/make_murder.py [seeds per case]
Writes data/murder.json. Each case: one placement only (exact search) and solvable by plain elimination."""
import sys, os, json, random
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "gen"))
from murder_engine import make, count, logic, Plan
import murder_scenes as S
SETS = ("EN", "NL", "EN2", "NL2", "EXEN", "EXNL")

def job(a):
    lang, i, seed = a
    case = {c["id"]: c for c in getattr(S, lang)}[i]
    c = make(case["n"], [p[0] for p in case["people"]], [r[2] for r in case["rooms"]], case["level"], random.Random(seed), case.get("vroom"), 40)
    return lang, i, c

ONE = {"kachel", "koelkast", "tv", "kassa", "wastafel"}   # a room with two stoves or two tills looks odd
def plausible(c):
    seen = set()
    for (r, q), k in c["objs"].items():
        if k in ONE:
            key = (c["rooms"][r][q], k)
            if key in seen: return False
            seen.add(key)
    return True

def score(c):
    k = [x[0] for v in c["clues"].values() for x in v]
    place = sum(x in ("room", "beside", "on", "corner", "alone", "notroom") for x in k)
    rowcol = sum(x in ("row", "col") for x in k)
    return len(set(k)) + .8*min(place, len(k)*.65) - .7*(len(k)-c["n"]+1) + .3*c["rounds"] - .6*rowcol

if __name__ == "__main__":
    per = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    keep = {}
    if "--missing" in sys.argv:   # keep the cases already in data/murder.json, only make the missing ones
        old = json.load(open(os.path.join(ROOT, "data", "murder.json")))
        keep = {(lang, c["id"]): c for lang in old for c in old[lang]}
    jobs = [(lang, c["id"], 7770000 + SETS.index(lang)*100000 + c["id"]*1000 + s) for s in range(per) for lang in SETS for c in getattr(S, lang) if (lang, c["id"]) not in keep]
    best = {}
    with Pool(4) as p:
        for lang, i, c in p.imap_unordered(job, jobs, 1):
            if c and plausible(c) and ((lang, i) not in best or score(c) > score(best[lang, i])): best[lang, i] = c
    out = {k: [] for k in SETS}
    for (lang, i), c in keep.items(): best[lang, i] = dict(c, objs={(r, q): k for r, q, k in c["objs"]}, clues={p: [tuple(x) for x in v] for p, v in c["clues"].items()}, pos={p: tuple(x) for p, x in c["pos"].items()})
    for (lang, i), c in sorted(best.items()):
        pl = Plan(c["n"], c["rooms"], c["objs"]); people = c["people"]
        assert len(count(pl, people, c["clues"])) == 1 and logic(pl, people, c["clues"])[0]
        c["id"] = i; c["objs"] = [[r, q, k] for (r, q), k in c["objs"].items()]; c.pop("start", None)
        out[lang].append(c); print(lang, i, "rounds", c["rounds"], "clues", sum(map(len, c["clues"].values())), c["clues"])
    json.dump(out, open(os.path.join(ROOT, "data", "murder.json"), "w"), ensure_ascii=False)
