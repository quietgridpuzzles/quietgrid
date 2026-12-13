"""Generate minimal symmetric sudoku and sort them by the hardest technique a person needs.
Writes data/sudoku_graded.json: {technique: [ {grid, sol, givens, used:[...]} ]}"""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import sudoku, grader

def minimal(rng):
    sol = sudoku.full_grid(rng); g = sol[:]
    cells = list(range(81)); rng.shuffle(cells)
    for i in cells:
        j = 80 - i; old = g[i], g[j]; g[i] = g[j] = 0
        if sudoku.count_solutions(g) != 1: g[i], g[j] = old
    return g, sol

if __name__ == "__main__":
    n = int(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 4040
    rng = random.Random(seed); pool = {}
    path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "data", "sudoku_graded.json")
    if os.path.exists(path): pool = json.load(open(path))
    for k in range(n):
        g, s = minimal(rng)
        ok, used, h = grader.grade(g)
        if not ok or h in ("naked single", "hidden single"): continue
        pool.setdefault(h, []).append(dict(grid=g, sol=s, givens=sum(1 for x in g if x), used=sorted(set(used), key=grader.RANK.get)))
    json.dump(pool, open(path, "w"), separators=(",", ":"))
    print({k: len(v) for k, v in pool.items()})
