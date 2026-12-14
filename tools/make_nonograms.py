import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import nonogram as N
from nonogram_art import ART
rng = random.Random(1514)
pics = [N.picture(k, a) for k, a in ART.items()]
assert all(p["unique"] for p in pics)
hard = [N.random_puzzle(15, 15, rng, min_passes=5) for _ in range(6)] + [N.random_puzzle(20, 20, rng, min_passes=5) for _ in range(2)]
json.dump(dict(easy=pics, hard=hard), open(os.path.join(ROOT, "data", "nonograms.json"), "w"), separators=(",", ":"))
print([p["passes"] for p in hard])
