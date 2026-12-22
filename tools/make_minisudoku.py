import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import minisudoku as S
rng = random.Random(46)
out = {"4x4": [S.make(4, rng, 8) for _ in range(2)] + [S.make(4, rng, 6) for _ in range(4)], "6x6": [S.make(6, rng, 14) for _ in range(4)] + [S.make(6, rng, 11) for _ in range(4)]}
for k, v in out.items():
    for p in v:
        g = {(r, c): x for r, row in enumerate(p["grid"]) for c, x in enumerate(row) if x}
        assert S.count(p["n"], g) == 1 and S.singles_solve(p["n"], g)
json.dump(out, open(os.path.join(ROOT, "data", "minisudoku.json"), "w"), separators=(",", ":"))
print({k: [p["givens"] for p in v] for k, v in out.items()})
