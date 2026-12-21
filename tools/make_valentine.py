"""Extra Valentine's pack content: heart-shaped mazes, a Cupid's arrow picture nonogram, love-quote cryptograms."""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import shape_maze as S, nonogram as N, cryptogram as K

ARROW = """
...........####
.............##
...###...######
..#####.#####.#
.#############.
.#############.
.#############.
..###########..
...#########...
....#######....
....######.....
...##.###......
#.##...#.......
###............
####...........
"""
QUOTES = [
 ("If music be the food of love, play on.", "William Shakespeare, Twelfth Night"),
 ("How do I love thee? Let me count the ways.", "Elizabeth Barrett Browning, Sonnets from the Portuguese 43"),
 ("Whatever our souls are made of, his and mine are the same.", "Emily Bronte, Wuthering Heights"),
 ("Shall I compare thee to a summer's day? Thou art more lovely and more temperate.", "William Shakespeare, Sonnet 18"),
 ("Love looks not with the eyes, but with the mind, and therefore is winged Cupid painted blind.", "William Shakespeare, A Midsummer Night's Dream"),
 ("Doubt thou the stars are fire; doubt that the sun doth move; doubt truth to be a liar; but never doubt I love.", "William Shakespeare, Hamlet"),
]
def best_maze(w, h):
    return max((S.make_heart(w, h, sd) for sd in range(40)), key=lambda m: len(m["path"]))
pic = N.picture("Cupid's arrow", ARROW); assert pic["unique"]
rng = random.Random(214)
crypt = [K.make(t, s, rng, hints=3 if i < 3 else 2) for i, (t, s) in enumerate(QUOTES)]
out = dict(mazes=[best_maze(22, 20), best_maze(30, 27)], nonogram=pic, crypto=crypt)
json.dump(out, open(os.path.join(ROOT, "data", "valentine_extra.json"), "w"), separators=(",", ":"))
print(len(out["mazes"][0]["path"]), len(out["mazes"][1]["path"]), pic["passes"], crypt[0]["enc"])
