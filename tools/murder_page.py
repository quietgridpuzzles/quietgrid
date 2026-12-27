import random, base64, json
"""Floor-plan murder puzzles ("murder mystery sudoku"): English page and Dutch page.
Cases come from data/murder.json (tools/make_murder.py); text from gen/murder_scenes.py."""
import json, os, html
E = html.escape
SOLID = {"tafel", "kast", "plant", "kachel", "koelkast", "tv", "kist", "boom", "wastafel", "kassa"}
# Book link slot: set to (heading, text, [(label, url)]) once a book is on sale. None = nothing shown.
BOOK = {"EN": None, "NL": ("Meer moordpuzzels? Er is een boek",
    "<em>Moord achter de Dijk</em> (paperback, door Elsie Gridwell): 50 nieuwe moordzaken in het dorpje Stilwoude, van makkelijk tot moeilijk, met een oefenzaak die stap voor stap is uitgelegd en alle oplossingen achterin.",
    [("Bekijk op Amazon.nl, €14,99", "https://www.amazon.nl/dp/B0HXXP6DYX")])}
# Paid printable pack slot (Payhip), same format. English pages only for now. None = nothing shown.
PACK = {"EN": ("Want 30 more cases?",
    "<em>Murder in Crumb Harbor</em>: 30 new printable murder mystery sudoku cases set in a small Maine town, easy (6 people) to hard (9 people), with a solved practice case and every solution. Instant PDF download, US Letter and A4.",
    [("Get the PDF pack, $3.99", "https://payhip.com/b/N0RmW")]), "NL": None}

PLAY = dict(
 EN=dict(title="Solve it on screen", how="Tap a name, then tap a square to put that person there. Tap the person again to take them off.",
         check="Check", hint="Hint", clear="Start again", block="Nobody can stand on furniture like that.", wrong="{0} in the wrong place (shown in red).",
         good="So far so good. {0} still to place.", done="Solved! {0} was alone with {1}, so {0} did it.", hinted="Hint: {0} goes in row {1}, column {2}.",
         more='Enjoyed it? Our <a href="https://www.amazon.com/dp/B0HWFR3LLM">Logic Grid Puzzles for Adults</a> (paperback, by Elsie Gridwell) has 100 deduction puzzles of a different kind: grids rather than floor plans.'),
 NL=dict(title="Los het op het scherm op", how="Tik op een naam en dan op een vakje om die persoon daar te zetten. Tik nog eens op de persoon om hem weg te halen.",
         check="Controleer", hint="Hint", clear="Opnieuw", block="Op meubels zoals deze kan niemand staan.", wrong="{0} staat nog niet goed (in het rood).",
         good="Tot nu toe goed. Nog {0} te plaatsen.", done="Opgelost! {0} was alleen met {1}, dus {0} heeft het gedaan.", hinted="Hint: {0} hoort in rij {1}, kolom {2}.",
         more=""),
)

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
def svg(case, spec, L, solved=False, show=None):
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
    if solved or show:
        for p, (r, c) in case["pos"].items():
            if show and p not in show: continue
            x, y = m + c*s, m + r*s; vic = p == case["victim"]
            out.append(f'<circle cx="{x+s/2}" cy="{y+s/2+4}" r="{s/2-6}" fill="{"#7a1f2b" if vic else "#22504d"}"/>'
                       f'<text x="{x+s/2}" y="{y+s/2+8}" class="pn"{" textLength=%d lengthAdjust=%s" % (s-14, "spacingAndGlyphs") if len(p) > 6 else ""}>{E(p)}</text>')
    out.append("</svg>")
    return "".join(out)

def listed(case, spec, salt=""):
    """Victim first, then the suspects in a shuffled order. The scenes list the killer first, which would give the answer away."""
    vic = [p for p in spec["people"] if p[0] == case["victim"]]
    rest = [p for p in spec["people"] if p[0] != case["victim"]]
    random.Random(f'order-{salt}-{case["id"]}-{spec["title"]}').shuffle(rest)
    return vic + rest

def case_html(case, spec, lang):
    L = W[lang]; vic = case["victim"]
    people = []
    for name, sex, role in listed(case, spec, lang):
        if name == vic:
            people.append(f'<li class="victim"><strong>{E(name)}</strong>, {E(role)}<ul class="clues victim" data-who="{E(name)}"></ul><p class="vnote">{E(L["victim"])}</p></li>')
        else:
            cl = "".join(f'<li class="clue">{E(clue(L, spec, name, c))}</li>' for c in case["clues"][name])
            people.append(f'<li><strong>{E(name)}</strong>, {E(role)}<ul class="clues" data-who="{E(name)}">{cl}</ul></li>')
    lv = L["level"][case["level"]]
    return (f'<section class="puzzle murder" id="case-{case["id"]}"><h2>{L["case"]} {case["id"]}: {E(spec["title"])} <span class="lvl">({lv})</span></h2>'
            f'<p class="mplace">{E(spec["place"])}</p><p class="mstory">{E(spec["story"])}</p>'
            f'<div class="mgrid"><div>{svg(case, spec, L)}' + play_html(case, spec, lang) + f'</div><ol class="people">{"".join(people)}</ol></div>'
            f'<p class="mask"><strong>{E(L["ask"].format(vic))}</strong></p>'

            f'<details class="solution"><summary>{L["show"]}</summary><div class="mgrid"><div>{svg(case, spec, L, True)}</div>'
            f'<div><p><strong>{E(L["did"].format(case["killer"]))}</strong></p><p>{E(L["motive"])}: {E(spec["end"])}</p></div></div></details></section>')

def play_html(case, spec, lang):
    """On-screen play block. Hidden until site.js starts it, never printed. The answer is base64 so it isn't readable at a glance."""
    P = PLAY[lang]; n = case["n"]
    order = [p[0] for p in listed(case, spec, lang)]
    sol = base64.b64encode(json.dumps({"p": {k: v for k, v in case["pos"].items()}, "k": case["killer"], "v": case["victim"]}).encode()).decode()
    block = [r * n + c for r, c, k in case["objs"] if k in SOLID]
    msgs = {k: P[k] for k in ("block", "wrong", "good", "done", "hinted")}
    chips = "".join(f'<button type="button" class="chip" data-p="{E(x)}">{E(x)}</button>' for x in order)
    more = (PACK[lang] and _pack_line(PACK[lang])) or (BOOK[lang] and _pack_line(BOOK[lang])) or P["more"]
    return (f'<div class="mplay noprint" hidden data-n="{n}" data-s="62" data-m="26" data-sol="{sol}" data-block="{",".join(map(str, block))}" data-msg="{E(json.dumps(msgs))}">'
            f'<h3>{E(P["title"])}</h3><p class="how">{E(P["how"])}</p><div class="chips">{chips}</div>'
            f'<p class="btns"><button type="button" class="btn" data-act="check">{E(P["check"])}</button> <button type="button" class="btn ghost" data-act="hint">{E(P["hint"])}</button> '
            f'<button type="button" class="btn ghost" data-act="clear">{E(P["clear"])}</button></p><p class="msg" aria-live="polite"></p>'
            f'<p class="more" hidden>{more}</p></div>')

def _pack_line(b):
    h, t, links = b
    return f'{E(h)}: {t} ' + " ".join(f'<a href="{u}">{E(l)}</a>' for l, u in links)

def book_slot(lang):
    out = ""
    for name, d in (("BOOK", BOOK), ("PACK", PACK)):
        b = d[lang]
        out += _slot(b) if b else f"<!-- {name.lower()} slot: set {name} in tools/murder_page.py when it is on sale -->"
    return out

def _slot(b):
    h, t, links = b
    return f'<aside class="promo noprint"><h2>{E(h)}</h2><p>{t}</p><p>' + "".join(f'<a class="btn" href="{u}">{E(l)}</a>' for l, u in links) + "</p></aside>"

def build(page, root, base):
    import importlib.util
    sp = importlib.util.spec_from_file_location("murder_scenes", os.path.join(root, "gen", "murder_scenes.py")); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    data = json.load(open(os.path.join(root, "data", "murder.json")))
    import murder_copy as C
    alt_hub = {"en": "/murder-mystery-sudoku/", "nl": "/nl/moordpuzzels/"}
    alt_hard = {"en": "/murder-mystery-sudoku/harder/", "nl": "/nl/moordpuzzels/moeilijk/"}
    alt_guide = {"en": "/guides/how-to-solve-murder-mystery-sudoku/", "nl": "/nl/moordpuzzels/zo-los-je-ze-op/"}
    for key, lang, path, alt in (("EN", "EN", alt_hub["en"], alt_hub), ("NL", "NL", alt_hub["nl"], alt_hub),
                                 ("EN2", "EN", alt_hard["en"], alt_hard), ("NL2", "NL", alt_hard["nl"], alt_hard)):
        specs = {s_["id"]: s_ for s_ in getattr(S, key)}
        cases = [case_html(c, specs[c["id"]], lang) for c in data[key]]
        T = C.TEXT[key]
        body = (T["intro"] + T["rules"] + cases[0] + book_slot(lang) + "".join(cases[1:]) + T["tips"] + book_slot(lang) + T.get("faq", "")).replace("{base}", base)
        page(path, T["title"], T["desc"], body, crumbs=T.get("crumbs"), jsonld=[T["faqld"]] if T.get("faqld") else None, h1=T["h1"], lang=lang.lower(), alt=alt)
    for key, lang in (("EXEN", "EN"), ("EXNL", "NL")):
        c = data[key][0]; spec = getattr(S, key)[0]; L = W[lang]; G = C.GUIDE[lang]
        plans = {"plan0": svg(c, spec, L)}
        for name, who in G["stages"].items(): plans[name] = svg(c, spec, L, show=who)
        plans["planall"] = svg(c, spec, L, True)
        clues = "".join(f'<li><strong>{E(n)}</strong>, {E(r)}: ' + (E(L["victim"]) if n == c["victim"] else " ".join(E(clue(L, spec, n, x)) for x in c["clues"][n])) + "</li>" for n, _, r in listed(c, spec, lang))
        body = G["body"].replace("{clues}", f"<ul>{clues}</ul>").replace("{story}", E(spec["story"]))
        for k, v in plans.items(): body = body.replace("{" + k + "}", f'<div class="mplanwrap">{v}</div>')
        body = (body + book_slot(lang)).replace("{base}", base)
        art = {"@context": "https://schema.org", "@type": "HowTo", "name": G["h1"], "step": [{"@type": "HowToStep", "text": t} for t in G["steps"]]}
        page(alt_guide[lang.lower()], G["title"], G["desc"], body, crumbs=G.get("crumbs"), printable=False, jsonld=[art], h1=G["h1"], lang=lang.lower(), alt=alt_guide)
