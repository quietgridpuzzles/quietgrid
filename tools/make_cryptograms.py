import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import cryptogram as K
rng = random.Random(2512)
out = dict(easy=[K.make(t, s, rng, hints=2) for t, s in K.EASY], hard=[K.make(t, s, rng, hints=1) for t, s in K.HARD])
json.dump(out, open(os.path.join(ROOT, "data", "cryptograms.json"), "w"), indent=0)
print(out["easy"][0], out["hard"][0]["enc"])
