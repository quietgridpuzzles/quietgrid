"""Large print logic puzzles for /large-print-puzzles/: easy 4-person puzzles from friendly themes, new seeds."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "gen"), os.path.join(ROOT, "tools")]
import make_puzzles as M
from themes import THEMES
PICK = ["The Village Pie Contest", "Garden Club", "Knitting Circle", "Pottery Class", "Holiday Postcards", "Lighthouse Keepers"]
by = {t["title"]: t for t in THEMES}
out = [M.make_logic("easy", by[t], 9100000 + i * 997) for i, t in enumerate(PICK)]
for p in out: print(p["title"], len(p["clues"]), p["clues"][:2])
json.dump(out, open(os.path.join(ROOT, "data", "lp_logic.json"), "w"), indent=0)
