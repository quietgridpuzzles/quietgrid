"""Create data/weekly/YYYY-Www.json: a mixed printable puzzle pack for one ISO week.
Seeded by the week, so re-running gives the same pack. Run by Actions with the daily job."""
import sys, os, json, random, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "gen"))
import make_puzzles as M
import ws, maze, nonogram
from themes import THEMES
from daily import graded_hard

def week_id(d):
    y, w, _ = d.isocalendar(); return f"{y}-W{w:02d}"

def make_week(d):
    y, w, _ = d.isocalendar()
    monday = datetime.date.fromisocalendar(y, w, 1)
    seed = y * 1000 + w * 17 + 5
    rng = random.Random(seed)
    out = dict(week=week_id(d), monday=monday.isoformat())
    out["sudoku_medium"] = M.make_sudoku("medium", rng)
    out["sudoku_hard"] = graded_hard(rng)
    out["logic"] = M.make_logic("medium", THEMES[(w * 7 + y) % len(THEMES)], seed)
    themes = ws.load_themes(os.path.join(ROOT, "gen", "ws_themes.txt"))
    names = sorted(themes); name = names[(w * 13 + y) % len(names)]
    out["wordsearch"] = M.make_ws(name, themes[name], rng, hard=False)
    out["futoshiki"] = M.make_numlogic("futoshiki", 5, rng)
    out["skyscrapers"] = M.make_numlogic("skyscrapers", 5, rng)
    out["nonogram"] = nonogram.random_puzzle(10, 10, rng, density=0.6, min_passes=3)
    s = seed
    while True:
        s += 1; r = maze.good(12, 15, s)
        if r: out["maze"] = dict(level="medium", w=12, h=15, grid=r[0], path=r[1]); break
    return out

if __name__ == "__main__":
    dates = [datetime.date.fromisoformat(a) for a in sys.argv[1:]] or [datetime.datetime.utcnow().date()]
    os.makedirs(os.path.join(ROOT, "data", "weekly"), exist_ok=True)
    for d in dates:
        f = os.path.join(ROOT, "data", "weekly", week_id(d) + ".json")
        if os.path.exists(f): continue
        json.dump(make_week(d), open(f, "w"), separators=(",", ":"))
        print("wrote", f)
