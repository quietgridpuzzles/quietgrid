"""Create data/daily/YYYY-MM-DD.json for today (UTC) or the dates given as arguments.
Puzzles are seeded by date, so re-running a date gives the same puzzles."""
import sys, os, json, random, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "gen"))
import make_puzzles as M
import ws, maze
from themes import THEMES

def graded_hard(rng):
    """A hard puzzle that needs at least one technique beyond singles (but nothing past pairs)."""
    import sudoku_pool, grader
    while True:
        g, s = sudoku_pool.minimal(rng)
        ok, used, h = grader.grade(g)
        if ok and h in ("pointing pair", "box/line reduction", "naked pair", "hidden pair"):
            return dict(level="hard", grid=g, sol=s, givens=sum(1 for x in g if x), used=sorted(set(used), key=grader.RANK.get))

def make_day(d):
    seed = int(d.strftime("%Y%m%d")) * 7 + 13
    rng = random.Random(seed)
    out = dict(date=d.isoformat())
    out["sudoku"] = {lv: M.make_sudoku(lv, rng) for lv in ("easy", "medium")}
    out["sudoku"]["hard"] = graded_hard(rng)
    themes = ws.load_themes(os.path.join(ROOT, "gen", "ws_themes.txt"))
    names = sorted(themes)
    name = names[(d.toordinal() * 37) % len(names)]
    out["wordsearch"] = M.make_ws(name, themes[name], rng, hard=d.weekday() >= 5)
    s = seed
    while True:
        s += 1; r = maze.good(12, 15, s)
        if r: out["maze"] = dict(level="medium", w=12, h=15, grid=r[0], path=r[1]); break
    lv = ["easy", "medium", "easy", "medium", "hard", "medium", "hard"][d.weekday()]
    out["logic"] = M.make_logic(lv, THEMES[(d.toordinal() * 11) % len(THEMES)], seed)
    return out

if __name__ == "__main__":
    dates = [datetime.date.fromisoformat(a) for a in sys.argv[1:]] or [datetime.datetime.utcnow().date()]
    os.makedirs(os.path.join(ROOT, "data", "daily"), exist_ok=True)
    for d in dates:
        path = os.path.join(ROOT, "data", "daily", d.isoformat() + ".json")
        if os.path.exists(path): print("exists", path); continue
        json.dump(make_day(d), open(path, "w"), separators=(",", ":"))
        print("wrote", path)
