import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import kakuro as K
size, bf, n, seed, out = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rng = random.Random(seed); res = []
while len(res) < n:
    p = K.make2(size, size, rng, bf, tries=40)
    if p: res.append(p); json.dump(res, open(out, "w")); print(len(res), flush=True)
