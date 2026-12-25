"""Independent check of the floor-plan murder puzzles on the website.

Reads the printed clue sentences from the built HTML with its own regexes, turns them back into rules and
tries every placement by brute force. Shares no code with gen/murder_engine.py or the wording in tools/build.py;
it only reads data/murder.json (grid, objects, answer) and the room display names in gen/murder_scenes.py.

Usage: python3 tools/check_murder.py [site_dir]   (default _site). Exit code is nonzero on any failure."""
import sys, os, re, json, html, itertools, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOLID = {"tafel", "kast", "plant", "kachel", "koelkast", "tv", "kist", "boom", "wastafel", "kassa"}
PAGES = dict(EN="murder-mystery-sudoku/index.html", NL="nl/moordpuzzels/index.html",
             EN2="murder-mystery-sudoku/harder/index.html", NL2="nl/moordpuzzels/moeilijk/index.html")
OBJ = dict(
    EN={"table": "tafel", "cupboard": "kast", "plant": "plant", "stove": "kachel", "fridge": "koelkast", "television": "tv",
        "crate": "kist", "tree": "boom", "sink": "wastafel", "till": "kassa", "chair": "stoel", "bed": "bed", "rug": "kleed",
        "stool": "kruk", "bicycle": "fiets", "lounger": "ligstoel"},
    NL={"tafel": "tafel", "kast": "kast", "plant": "plant", "fornuis": "kachel", "koelkast": "koelkast", "televisie": "tv",
        "kist": "kist", "boom": "boom", "wastafel": "wastafel", "kassa": "kassa", "stoel": "stoel", "bed": "bed", "kleed": "kleed",
        "kruk": "kruk", "fiets": "fiets", "ligstoel": "ligstoel"})
# the "on" verb must fit the object
ON = dict(EN={("sitting", "chair"), ("sitting", "stool"), ("lying", "bed"), ("standing", "rug"), ("sitting", "bicycle"), ("lying", "lounger")},
          NL={("zat", "stoel"), ("zat", "kruk"), ("lag", "bed"), ("stond", "kleed"), ("zat", "fiets"), ("lag", "ligstoel")})
N = r"(\S+)"   # another person's name
# (regex on the text after "P ", tag); tried in order, room sentences are handled separately
PATS = dict(
    EN=[(r"was in row (\d+)", "row"), (r"was in column (\d+)", "col"), (r"was in the same room as " + N, "same"),
        (r"was in a row somewhere above " + N, "above"), (r"was in a row somewhere below " + N, "below"),
        (r"was in a column somewhere to the left of " + N, "left"), (r"was in a column somewhere to the right of " + N, "right"),
        (r"was in the row directly above " + N, "above1"), (r"was in the row directly below " + N, "below1"),
        (r"was in the column directly to the left of " + N, "left1"), (r"was in the column directly to the right of " + N, "right1"),
        (r"was right next to an? (\w+)", "beside"), (r"was in a corner of a room", "corner"), (r"was alone in a room", "alone"),
        (r"was (sitting|lying|standing) on an? (\w+)", "on")],
    NL=[(r"was in rij (\d+)", "row"), (r"was in kolom (\d+)", "col"), (r"was in dezelfde ruimte als " + N, "same"),
        (r"was ergens in een rij boven " + N, "above"), (r"was ergens in een rij onder " + N, "below"),
        (r"was ergens in een kolom links van " + N, "left"), (r"was ergens in een kolom rechts van " + N, "right"),
        (r"was in de rij direct boven " + N, "above1"), (r"was in de rij direct onder " + N, "below1"),
        (r"was in de kolom direct links van " + N, "left1"), (r"was in de kolom direct rechts van " + N, "right1"),
        (r"was direct naast een (\w+)", "beside"), (r"was in een hoek van een ruimte", "corner"), (r"was alleen in een ruimte", "alone"),
        (r"(zat|lag|stond) op een (\w+)", "on")])
NOT = dict(EN="was not ", NL="was niet ")


def load_scenes():
    spec = importlib.util.spec_from_file_location("murder_scenes_data", os.path.join(ROOT, "gen", "murder_scenes.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {k: {s["id"]: s for s in getattr(m, k)} for k in PAGES}


def parse_page(text):
    """{case id: {"lists": [(who, is_victim, [sentences])]}}"""
    out = {}
    secs = list(re.finditer(r'<section\b[^>]*\bclass="puzzle murder"[^>]*\bid="case-(\d+)"[^>]*>|<section\b[^>]*\bid="case-(\d+)"[^>]*\bclass="puzzle murder"[^>]*>', text))
    for i, m in enumerate(secs):
        cid = int(m[1] or m[2]); end = text.find("</section>", m.end())
        body = text[m.end(): end if end >= 0 else len(text)]
        lists = []
        for u in re.finditer(r'<ul\s+class="clues( victim)?"\s+data-who="([^"]*)"[^>]*>(.*?)</ul>', body, re.S):
            items = [html.unescape(re.sub(r"<[^>]+>", "", li)).strip() for li in re.findall(r'<li class="clue">(.*?)</li>', u[3], re.S)]
            stray = len(re.findall(r"<li\b", u[3])) - len(items)
            lists.append((html.unescape(u[2]), bool(u[1]), items, stray))
        out[cid] = lists
    return out


def check_case(lang, k, sc, lists):
    """returns (ok, message)"""
    errs = []; n, g = k["n"], k["rooms"]; ob = {(r, c): o for r, c, o in k["objs"]}
    ppl = list(k["people"]); vic = k["victim"]
    if ppl[0] != vic: errs.append(f"victim {vic} is not first in people")
    if [p[0] for p in sc["people"]] != ppl: errs.append("people differ between murder.json and murder_scenes.py")
    disp = {html.unescape(d): j for j, (_, d, _) in enumerate(sc["rooms"])}
    who_seen = [w for w, _, _, _ in lists]
    if sorted(who_seen) != sorted(ppl): errs.append(f"clue lists for {who_seen}, expected {ppl}")
    rules = []   # (person, tag, arg)
    for who, isvic, items, stray in lists:
        if stray: errs.append(f"{who}: {stray} <li> without class=clue")
        if isvic != (who == vic): errs.append(f"{who}: victim class wrong")
        if who == vic:
            if items: errs.append(f"victim {who} has {len(items)} clue(s)")
            continue
        if not items: errs.append(f"{who} has no clues")
        for s in items:
            s1 = " ".join(s.split())
            if not s1.endswith(".") or not s1.startswith(who + " "):
                print("UNREADABLE", lang, k["id"], who, repr(s)); errs.append(f"unreadable/subject: {s!r}"); continue
            rest = s1[len(who) + 1:-1]; rule = None
            for rx, tag in PATS[lang]:
                m = re.fullmatch(rx, rest)
                if not m: continue
                if tag in ("row", "col"):
                    v = int(m[1]); rule = (tag, v - 1) if 1 <= v <= n else None
                elif tag == "beside":
                    rule = (tag, OBJ[lang][m[1]]) if m[1] in OBJ[lang] else None
                elif tag == "on":
                    rule = (tag, OBJ[lang][m[2]]) if (m[1], m[2]) in ON[lang] else None
                elif tag in ("corner", "alone"):
                    rule = (tag, None)
                else:
                    rule = (tag, m[1]) if m[1] in ppl and m[1] != who else None
                break
            else:
                if rest.startswith(NOT[lang]) and rest[len(NOT[lang]):] in disp:
                    rule = ("notroom", disp[rest[len(NOT[lang]):]])
                elif rest.startswith("was ") and rest[4:] in disp:
                    rule = ("room", disp[rest[4:]])
            if rule is None:
                print("UNREADABLE", lang, k["id"], who, repr(s)); errs.append(f"unreadable: {s!r}"); continue
            rules.append((who,) + rule)

    same = lambda a, b: g[a[0]][a[1]] == g[b[0]][b[1]]
    def near(x):
        return [(x[0] + a, x[1] + b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))
                if 0 <= x[0] + a < n and 0 <= x[1] + b < n and same(x, (x[0] + a, x[1] + b))]
    def corner(x):
        m = near(x)
        return not ((x[0] - 1, x[1]) in m and (x[0] + 1, x[1]) in m) and not ((x[0], x[1] - 1) in m and (x[0], x[1] + 1) in m)
    one = {"row": lambda x, v: x[0] == v, "col": lambda x, v: x[1] == v, "room": lambda x, v: g[x[0]][x[1]] == v,
           "notroom": lambda x, v: g[x[0]][x[1]] != v, "beside": lambda x, v: v in [ob.get(y) for y in near(x)],
           "on": lambda x, v: ob.get(x) == v, "corner": lambda x, v: corner(x)}
    two = {"same": same, "above": lambda a, b: a[0] < b[0], "below": lambda a, b: a[0] > b[0],
           "left": lambda a, b: a[1] < b[1], "right": lambda a, b: a[1] > b[1],
           "above1": lambda a, b: a[0] + 1 == b[0], "below1": lambda a, b: a[0] - 1 == b[0],
           "left1": lambda a, b: a[1] + 1 == b[1], "right1": lambda a, b: a[1] - 1 == b[1]}
    dom = {p: [(r, c) for r in range(n) for c in range(n) if ob.get((r, c)) not in SOLID
               and all(one[t]((r, c), v) for q, t, v in rules if q == p and t in one)] for p in ppl}
    pair = [(p, t, v) for p, t, v in rules if t in two]; alone = [p for p, t, _ in rules if t == "alone"]
    sols = []
    for rows in itertools.permutations(range(n)):
        opts = [[x[1] for x in dom[p] if x[0] == rows[j]] for j, p in enumerate(ppl)]
        if not all(opts): continue
        for cols in itertools.product(*opts):
            if len(set(cols)) < n: continue
            pos = {p: (rows[j], cols[j]) for j, p in enumerate(ppl)}
            if all(two[t](pos[p], pos[v]) for p, t, v in pair) and \
               all(not same(pos[p], pos[q]) for p in alone for q in ppl if q != p):
                sols.append(pos)
    want = {p: tuple(v) for p, v in k["pos"].items()}
    if len(sols) != 1: errs.append(f"{len(sols)} solutions")
    elif sols[0] != want: errs.append(f"solution {sols[0]} differs from pos {want}")
    comp = [p for p in ppl if p != vic and same(want[p], want[vic])] if set(want) == set(ppl) else None
    if comp != [k["killer"]]: errs.append(f"victim's room holds {comp}, killer is {k['killer']}")
    msg = f"{len(sols)} solution(s); killer {comp}; {len(rules)} clues read"
    return not errs, msg + ("" if not errs else " -- " + "; ".join(errs))


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site")
    data = json.load(open(os.path.join(ROOT, "data", "murder.json"))); scenes = load_scenes(); bad = 0
    for key in PAGES:
        lang = key[:2]
        path = os.path.join(site, PAGES[key])
        if not os.path.exists(path): print(lang, "MISSING", path); bad += 1; continue
        page = parse_page(open(path, encoding="utf-8").read())
        want_ids = sorted(k["id"] for k in data[key])
        if sorted(page) != want_ids: print(key, "FAIL cases on page", sorted(page), "expected", want_ids); bad += 1
        for k in data[key]:
            if k["id"] not in page: print(key, k["id"], "FAIL missing on page"); bad += 1; continue
            ok, msg = check_case(lang, k, scenes[key][k["id"]], page[k["id"]])
            bad += not ok; print(key, k["id"], "OK" if ok else "FAIL", msg)
    print("ALL OK" if not bad else f"{bad} FAILURE(S)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
