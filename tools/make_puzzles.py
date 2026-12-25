"""Build the fixed puzzle library for the website (data/library.json).
Seeds differ from the books so the site never gives away book puzzles."""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import sudoku, gen as lg, numlogic, ws, maze
from themes import THEMES
from mthemes import T as MTHEMES

SUDOKU_LEVELS = {"easy": (36, 40), "medium": (28, 31), "hard": (22, 26)}
LOGIC_LEVELS = {
  "easy": dict(n=4, k=3, weights=dict(pos=3, neg=4, gt=2, diff=2, either=1, pair=0), minimize=True, max_clues=9),
  "medium": dict(n=4, k=4, weights=dict(pos=2, neg=4, gt=2, diff=3, either=2, pair=1), minimize=True, max_clues=12),
  "hard": dict(n=5, k=4, weights=dict(pos=1, neg=4, gt=2, diff=3, either=3, pair=2), minimize=True, max_clues=14),
}
MAZE_LEVELS = {"easy": (8, 10), "medium": (12, 15), "hard": (18, 22)}
NUMW = {3: "Three", 4: "Four", 5: "Five"}

def make_sudoku(level, rng):
    lo, hi = SUDOKU_LEVELS[level]
    while True:
        g, s = sudoku.make(rng, lo)
        n = sum(1 for x in g if x)
        if lo <= n <= hi and sudoku.count_solutions(g) == 1 and sudoku.human_solve(g)[0]:
            return dict(level=level, grid=g, sol=s, givens=n)

def make_logic(level, theme, seed):
    L = LOGIC_LEVELS[level]
    for s in range(seed, seed + 50):
        try:
            p = lg.build(theme, L["n"], L["k"], s, L["weights"], L["minimize"], L["max_clues"])
            p["level"] = level; return p
        except RuntimeError: continue
    raise RuntimeError(theme["title"])

def make_mystery(level, theme, seed):
    import re
    p = make_logic(level, theme, seed)
    rng = random.Random(seed)
    n, k = p["n"], p["k"]
    culprit = rng.randrange(n); c = rng.randrange(1, k)
    lab = p["cats"][c]["label"]
    tc = [x for x in theme["cats"] if x["label"] == lab][0]
    q = p["sol"][c][culprit]; item = p["cats"][c]["items"][q]
    x = str(tc["values"][q]) if tc["numeric"] and not item[0].isalpha() else item
    txt = theme["crime"].replace("{fact}", tc["fact"].replace("{x}", x))
    from wording import post
    p["evidence"] = post(re.sub(r"\ba ([aeiouAEIOU])", r"an \1", txt))
    p["culprit"] = p["cats"][0]["items"][culprit]
    p["intro"] = theme["intro"].replace("{N}", NUMW[n])
    return p

def make_ws(theme, words, rng, hard, N=14, maxw=15):
    w = ws.clean_words(words, N, maxw)
    r = ws.make(w, ws.DIR_ALL if hard else ws.DIR_EASY, rng, N)
    assert r, theme
    return dict(theme=theme, words=w, grid=r[0], place=r[1], N=N, hard=hard)

def make_numlogic(kind, n, rng):
    while True:
        p = numlogic.make_fut(n, rng, n_ineq=int(n*n*0.45), n_giv=0) if kind == "futoshiki" else numlogic.make_sky(n, rng)
        if p: return p

WS_PAGES = ["Christmas", "Winter Weather", "New Year", "Valentines Day", "Easter", "Spring", "Summer", "Autumn",
            "Halloween", "Thanksgiving", "Garden Birds", "In the Garden", "Baking Day", "By the Sea", "Ocean Life",
            "Woodland Animals", "Space", "Camping", "Tea Time", "Board Games", "On the Farm", "Pets"]  # "Mothers Day" (22 Dec) and 10 more themes (23 Dec) were added separately with their own rng; see WORKLOG

if __name__ == "__main__":
    rng = random.Random(20261213)
    lib = {}
    lib["sudoku"] = {lv: [make_sudoku(lv, rng) for _ in range(8)] for lv in SUDOKU_LEVELS}
    lib["sudoku"]["large-print"] = [make_sudoku("easy", rng) for _ in range(6)]
    print("sudoku done", file=sys.stderr)
    lib["logic"] = {}
    seed = 910000
    for li, lv in enumerate(LOGIC_LEVELS):
        lst = []
        for i in range(6):
            th = THEMES[(li * 6 + i) * 3 % len(THEMES)]
            seed += 100; lst.append(make_logic(lv, th, seed))
        lib["logic"][lv] = lst
    print("logic done", file=sys.stderr)
    lib["mystery"] = []
    for i, lv in enumerate(["easy", "easy", "medium", "medium", "hard", "hard"]):
        seed += 100; lib["mystery"].append(make_mystery(lv, MTHEMES[(i * 3 + 1) % len(MTHEMES)], seed))
    print("mystery done", file=sys.stderr)
    themes = ws.load_themes(os.path.join(ROOT, "gen", "ws_themes.txt"))
    lib["wordsearch"] = {}
    for name in WS_PAGES:
        lib["wordsearch"][name] = [make_ws(name, themes[name], rng, False), make_ws(name, themes[name], rng, True)]
    print("ws done", file=sys.stderr)
    lib["maze"] = {}
    ms = 770000
    for lv, (w, h) in MAZE_LEVELS.items():
        lst = []
        while len(lst) < 6:
            ms += 1; r = maze.good(w, h, ms)
            if r: lst.append(dict(level=lv, w=w, h=h, grid=r[0], path=r[1]))
        lib["maze"][lv] = lst
    lib["futoshiki"] = [make_numlogic("futoshiki", n, rng) for n in (5, 5, 5, 6, 6, 6)]
    lib["skyscrapers"] = [make_numlogic("skyscrapers", n, rng) for n in (5, 5, 5, 6, 6, 6)]
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump(lib, open(os.path.join(ROOT, "data", "library.json"), "w"), separators=(",", ":"))
    print("saved", file=sys.stderr)
