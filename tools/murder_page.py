"""Floor-plan murder puzzles ("murder mystery sudoku"): English page and Dutch page.
Cases come from data/murder.json (tools/make_murder.py); text from gen/murder_scenes.py."""
import json, os, html
E = html.escape
SOLID = {"tafel", "kast", "plant", "kachel", "koelkast", "tv", "kist", "boom", "wastafel", "kassa"}
# Book link slot: set to (heading, text, [(label, url)]) once a book is on sale. None = nothing shown.
BOOK = {"EN": None, "NL": None}

W = dict(
 EN=dict(obj={"tafel": "a table", "kast": "a cupboard", "plant": "a plant", "kachel": "a stove", "koelkast": "a fridge", "tv": "a television", "kist": "a crate", "boom": "a tree",
              "wastafel": "a sink", "kassa": "a till", "stoel": "a chair", "bed": "a bed", "kleed": "a rug", "kruk": "a stool", "fiets": "a bicycle", "ligstoel": "a lounger"},
         label={"tafel": "table", "kast": "cupboard", "plant": "plant", "kachel": "stove", "koelkast": "fridge", "tv": "TV", "kist": "crate", "boom": "tree", "wastafel": "sink",
                "kassa": "till", "stoel": "chair", "bed": "bed", "kleed": "rug", "kruk": "stool", "fiets": "bicycle", "ligstoel": "lounger"},
         on={"stoel": "was sitting on a chair", "kruk": "was sitting on a stool", "bed": "was lying on a bed", "kleed": "was standing on a rug", "fiets": "was sitting on a bicycle", "ligstoel": "was lying on a lounger"},
         room="was {0}", notroom="was not {0}", beside="was right next to {0}", corner="was in a corner of a room", alone="was alone in a room",
         row="was in row {0}", col="was in column {0}", same="was in the same room as {0}",
         above="was in a row somewhere above {0}", below="was in a row somewhere below {0}", left="was in a column somewhere to the left of {0}", right="was in a column somewhere to the right of {0}",
         rowabove="was in the row directly above {0}", rowbelow="was in the row directly below {0}", colleft="was in the column directly to the left of {0}", colright="was in the column directly to the right of {0}",
         victim="The victim. No clues: the victim lay in the one square left over.", ask="Who was alone with {0} in the same room?", case="Case", show="Show the solution",
         did="{0} did it.", rowl="row", coll="column", level={1: "easier, 6 people", 2: "harder, 7 people"}, motive="Why"),
 NL=dict(obj={"tafel": "een tafel", "kast": "een kast", "plant": "een plant", "kachel": "een fornuis", "koelkast": "een koelkast", "tv": "een televisie", "kist": "een kist", "boom": "een boom",
              "wastafel": "een wastafel", "kassa": "een kassa", "stoel": "een stoel", "bed": "een bed", "kleed": "een kleed", "kruk": "een kruk", "fiets": "een fiets", "ligstoel": "een ligstoel"},
         label={"tafel": "tafel", "kast": "kast", "plant": "plant", "kachel": "fornuis", "koelkast": "koelkast", "tv": "tv", "kist": "kist", "boom": "boom", "wastafel": "wastafel",
                "kassa": "kassa", "stoel": "stoel", "bed": "bed", "kleed": "kleed", "kruk": "kruk", "fiets": "fiets", "ligstoel": "ligstoel"},
         on={"stoel": "zat op een stoel", "kruk": "zat op een kruk", "bed": "lag op een bed", "kleed": "stond op een kleed", "fiets": "zat op een fiets", "ligstoel": "lag op een ligstoel"},
         room="was {0}", notroom="was niet {0}", beside="was direct naast {0}", corner="was in een hoek van een ruimte", alone="was alleen in een ruimte",
         row="was in rij {0}", col="was in kolom {0}", same="was in dezelfde ruimte als {0}",
         above="was ergens in een rij boven {0}", below="was ergens in een rij onder {0}", left="was ergens in een kolom links van {0}", right="was ergens in een kolom rechts van {0}",
         rowabove="was in de rij direct boven {0}", rowbelow="was in de rij direct onder {0}", colleft="was in de kolom direct links van {0}", colright="was in de kolom direct rechts van {0}",
         victim="Het slachtoffer. Geen aanwijzingen: het slachtoffer lag op het ene vakje dat overbleef.", ask="Wie was als enige met {0} in dezelfde ruimte?", case="Zaak", show="Toon de oplossing",
         did="{0} heeft het gedaan.", rowl="rij", coll="kolom", level={1: "makkelijker, 6 personen", 2: "moeilijker, 7 personen"}, motive="Waarom"))

def clue(L, spec, who, c):
    k = c[0]
    if k in ("corner", "alone"): t = L[k]
    elif k == "on": t = L["on"][c[1]]
    elif k == "beside": t = L[k].format(L["obj"][c[1]])
    elif k in ("room", "notroom"): t = L[k].format(spec["rooms"][c[1]][1])
    elif k in ("row", "col"): t = L[k].format(c[1] + 1)
    else: t = L[k].format(c[1])
    return f"{who} {t}."

def fit(t, w):
    return f' textLength="{w}" lengthAdjust="spacingAndGlyphs"' if len(t) * 6.4 > w else ""

TONES = ["#fbf8f1", "#eef3f1", "#f6efe4", "#eceff6", "#f4ecef"]
def svg(case, spec, L, solved=False):
    n = case["n"]; s = 62; m = 26; g = case["rooms"]; ob = {(r, c): k for r, c, k in case["objs"]}; W_ = m + n*s + 4
    out = [f'<svg class="mplan" viewBox="0 0 {W_} {W_}" role="img" aria-label="{E(L["case"])} floor plan">']
    for r in range(n):
        for c in range(n):
            x, y = m + c*s, m + r*s; k = ob.get((r, c))
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{TONES[g[r][c] % 5]}" stroke="#b9bdb9" stroke-width="1"/>')
            if k in SOLID:
                out.append(f'<rect x="{x+5}" y="{y+18}" width="{s-10}" height="{s-24}" rx="4" fill="#8f9692"/><text x="{x+s/2}" y="{y+s/2+9}" class="ol solid"{fit(L["label"][k], s-14)}>{E(L["label"][k])}</text>')
            elif k:
                out.append(f'<rect x="{x+6}" y="{y+19}" width="{s-12}" height="{s-26}" rx="9" fill="none" stroke="#5f6763" stroke-width="2" stroke-dasharray="4 3"/><text x="{x+s/2}" y="{y+s/2+9}" class="ol"{fit(L["label"][k], s-16)}>{E(L["label"][k])}</text>')
    for i in range(n):
        out.append(f'<text x="{m + i*s + s/2}" y="{m-8}" class="num">{i+1}</text><text x="{m-12}" y="{m + i*s + s/2 + 5}" class="num">{i+1}</text>')
    seg = []
    for r in range(n):
        for c in range(n):
            x, y = m + c*s, m + r*s
            if c + 1 < n and g[r][c] != g[r][c+1]: seg.append((x+s, y, x+s, y+s))
            if r + 1 < n and g[r][c] != g[r+1][c]: seg.append((x, y+s, x+s, y+s))
    out += [f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="#1d2b2a" stroke-width="4" stroke-linecap="square"/>' for a, b, c, d in seg]
    out.append(f'<rect x="{m}" y="{m}" width="{n*s}" height="{n*s}" fill="none" stroke="#1d2b2a" stroke-width="5"/>')
    seen = set()
    for r in range(n):
        for c in range(n):
            i = g[r][c]
            if i in seen: continue
            seen.add(i); w = sum(1 for q in range(n) if g[r][q] == i) * s; name = spec["rooms"][i][0]
            rfit = fit(name, w - 10)
            out.append(f'<text x="{m + c*s + 5}" y="{m + r*s + 13}" class="rn"{rfit}>{E(name)}</text>')
    if solved:
        for p, (r, c) in case["pos"].items():
            x, y = m + c*s, m + r*s; vic = p == case["victim"]
            out.append(f'<circle cx="{x+s/2}" cy="{y+s/2+4}" r="{s/2-6}" fill="{"#7a1f2b" if vic else "#22504d"}"/>'
                       f'<text x="{x+s/2}" y="{y+s/2+8}" class="pn"{" textLength=%d lengthAdjust=%s" % (s-14, "spacingAndGlyphs") if len(p) > 6 else ""}>{E(p)}</text>')
    out.append("</svg>")
    return "".join(out)

def case_html(case, spec, lang):
    L = W[lang]; vic = case["victim"]
    people = []
    for name, sex, role in spec["people"]:
        if name == vic:
            people.append(f'<li class="victim"><strong>{E(name)}</strong>, {E(role)}<ul class="clues victim" data-who="{E(name)}"></ul><p class="vnote">{E(L["victim"])}</p></li>')
        else:
            cl = "".join(f'<li class="clue">{E(clue(L, spec, name, c))}</li>' for c in case["clues"][name])
            people.append(f'<li><strong>{E(name)}</strong>, {E(role)}<ul class="clues" data-who="{E(name)}">{cl}</ul></li>')
    lv = L["level"][case["level"]]
    return (f'<section class="puzzle murder" id="case-{case["id"]}"><h2>{L["case"]} {case["id"]}: {E(spec["title"])} <span class="lvl">({lv})</span></h2>'
            f'<p class="mplace">{E(spec["place"])}</p><p class="mstory">{E(spec["story"])}</p>'
            f'<div class="mgrid"><div>{svg(case, spec, L)}</div><ol class="people">{"".join(people)}</ol></div>'
            f'<p class="mask"><strong>{E(L["ask"].format(vic))}</strong></p>'
            f'<details class="solution"><summary>{L["show"]}</summary><div class="mgrid"><div>{svg(case, spec, L, True)}</div>'
            f'<div><p><strong>{E(L["did"].format(case["killer"]))}</strong></p><p>{E(L["motive"])}: {E(spec["end"])}</p></div></div></details></section>')

def book_slot(lang):
    b = BOOK[lang]
    if not b: return "<!-- book slot: set BOOK in tools/murder_page.py when the book is on sale -->"
    h, t, links = b
    return f'<aside class="promo noprint"><h2>{E(h)}</h2><p>{t}</p><p>' + "".join(f'<a class="btn" href="{u}">{E(l)}</a>' for l, u in links) + "</p></aside>"

def build(page, root, base):
    import importlib.util
    sp = importlib.util.spec_from_file_location("murder_scenes", os.path.join(root, "gen", "murder_scenes.py")); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    data = json.load(open(os.path.join(root, "data", "murder.json")))
    import murder_copy as C
    for lang, path in (("EN", "/murder-mystery-sudoku/"), ("NL", "/nl/moordpuzzels/")):
        specs = {s["id"]: s for s in getattr(S, lang)}
        cases = [case_html(c, specs[c["id"]], lang) for c in data[lang]]
        T = C.TEXT[lang]
        body = (T["intro"] + T["rules"] + cases[0] + book_slot(lang) + "".join(cases[1:]) + T["tips"] + book_slot(lang) + T["faq"]).replace("{base}", base)
        alt = {"en": "/murder-mystery-sudoku/", "nl": "/nl/moordpuzzels/"}
        page(path, T["title"], T["desc"], body, crumbs=[(T["crumb"], T["crumb_url"])] if T.get("crumb") else None,
             jsonld=[T["faqld"]], h1=T["h1"], lang=lang.lower(), alt=alt)
