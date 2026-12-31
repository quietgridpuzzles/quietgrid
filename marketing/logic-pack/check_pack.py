"""Reads the clues back from the printed PDF and solves them without using the generator. Every puzzle must have one solution = the stored one."""
import json, os, re, subprocess, itertools
H = os.path.dirname(os.path.abspath(__file__)); ps = json.load(open(H + "/pack.json"))
txt = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", H + "/../../static/downloads/free-logic-grid-puzzles.pdf", "-"], capture_output=True, text=True).stdout)
def stem(it, lab):
    m = re.fullmatch(r"(\d+)( hours| balls| miles| years)?", it)
    if m: return r"(?<![\d.])" + m[1] + {" hours": r" hours?(?! longer)", " balls": r" balls?(?! more)", " miles": r" miles?(?! farther)", " years": r" years(?! longer)", None: r"(?! more| lessons? more| days?)"}[m[2]]
    it = re.escape(it); it = {"burgers": "burgers?", "dumplings": "dumplings?", "tacos": "tacos?"}.get(it, it)
    return r"\b" + it + r"\b"
NUM = {"Pottery Class": 1, "Dog Show": 2, "Morning Train": 2, "Knitting Circle": 3, "Weekend Hikers": 3, "Food Truck Festival": 3, "Book Club Picks": 1, "Quiz Night": 1, "Music Lessons": 1, "Lighthouse Keepers": 2, "Tuesday Dance Class": 4}
bad = 0
for no, p in enumerate(ps, 1):
    cats, n, k, nc = p["cats"], p["n"], p["k"], NUM[p["title"]]
    vals = [int(re.search(r"\d+", x)[0]) if re.search(r"\d", x) else i for i, x in enumerate(cats[nc]["items"])]
    cons = []
    for c in p["clues"]:
        if re.sub(r"\s+", " ", c) not in txt.replace("- ", "-") and c not in txt: bad += 1; print("NOT PRINTED", no, c)
        body = re.sub(r"\b\d+ more (points|meals|lessons|balls?)|\b\d+ (hours?|miles?|years?|days?|months?|cars?|places?) (longer|farther|later|behind|further|more)", "", c)
        men = sorted((m.start(), ci, ii) for ci, x in enumerate(cats) for ii, it in enumerate(x["items"]) for m in [re.search(stem(it, x["label"]), body)] if m)
        e = [(a, b) for _, a, b in men]
        dm = re.search(r"\b(\d+) (?:more )?(points|meals|lessons|balls?|hours?|miles?|years?|days?|months?|cars?|places?)\b(?= more| longer| farther| later| behind| than)", c)
        if re.match(r"Of .* and .*, one .* and the other", c): cons.append(("pair", e, c)); want = 4
        elif "are three different people" in c: cons.append(("diff3", e, c)); want = 3
        elif c.startswith("Neither"): cons.append(("neither", e, c)); want = 3
        elif " is either " in c: cons.append(("either", e, c)); want = 3
        elif " than " in c or "finished behind" in c or "places behind" in c or "place behind" in c: cons.append(("cmp", e, c, int(dm[1]) if dm else None)); want = 2
        elif re.search(r"\bnot\b", c): cons.append(("neg", e, c)); want = 2
        else: cons.append(("pos", e, c)); want = 2
        if len(e) != want: bad += 1; print("PARSE", no, c, e)
    perms = list(itertools.permutations(range(n))); sols = []
    def ok(asg, x):
        w = lambda t: t[1] if t[0] == 0 else asg[t[0]].index(t[1]); f = [w(t) for t in x[1]]
        if x[0] == "pos": return f[0] == f[1]
        if x[0] == "neg": return f[0] != f[1]
        if x[0] == "neither": return f[0] != f[2] and f[1] != f[2] and f[0] != f[1]
        if x[0] == "diff3": return len(set(f)) == 3
        if x[0] == "either": return (f[0] == f[1]) != (f[0] == f[2])
        if x[0] == "pair": return f[0] != f[1] and {f[0], f[1]} == {f[2], f[3]}
        a, b = vals[asg[nc][f[0]]], vals[asg[nc][f[1]]]; return a - b == x[3] if x[3] else a > b
    def rec(asg, left):
        if not left: sols.append([asg[i] for i in range(1, k)]); return
        q = left[0]
        for pm in perms:
            asg[q] = pm
            if all(ok(asg, x) for x in cons if all(t[0] in asg or t[0] == 0 for t in x[1]) and (x[0] != "cmp" or nc in asg) and (any(t[0] == q for t in x[1]) or x[0] == "cmp")): rec(asg, left[1:])
            del asg[q]
    rec({}, [nc] + [i for i in range(1, k) if i != nc])
    inv = [[p["sol"][c][p["sol"][0].index(i)] for i in range(n)] for c in range(1, k)]
    good = len(sols) == 1 and [list(x) for x in sols[0]] == inv; bad += not good
    print(no, p["title"], "solutions:", len(sols), "OK" if good else "FAIL")
print("ALL OK" if not bad else f"{bad} PROBLEMS")
