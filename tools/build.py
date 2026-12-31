"""Render the static site into _site/ from data/library.json and data/daily/*.json."""
import base64, os, json, glob, html, shutil, datetime, re
import content as C
import guide_sudoku as GS, diagrams as DG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
SITE = os.environ.get("SITE_URL", "https://quietgridpuzzles.github.io/quietgrid").rstrip("/")
BASE = re.sub(r"^https?://[^/]+", "", SITE)  # "/quietgrid"
NAME = "Quiet Grid Puzzles"
E = html.escape

SHOP = "https://payhip.com/QuietGridPuzzles"
PAY = {k: "https://payhip.com/b/" + v for k, v in dict(sampler="QmsLw", bundle="0xCqY", mazes="yJ4w0", numlogic="Oy6s5",
       sudoku="Iov5w", logic2="oDJb6", logic1="XwvQP", column="g3PEp").items()}
# Paperbacks are under the pen name Elsie Gridwell (the brand name was rejected by KDP as an author name).
# Live books link straight to their product page; books still in review fall back to the author search.
AMAZON = "https://www.amazon.com/s?k=Elsie+Gridwell&i=stripbooks"
AMZ = dict(logic1="https://www.amazon.com/dp/B0HWFR3LLM", logic2="https://www.amazon.com/dp/B0HWFQGS1P",
           logic3="https://www.amazon.com/dp/B0HY4YKKD6", cozy="https://www.amazon.com/dp/B0HXS6TWTH", numlogic="https://www.amazon.com/dp/B0HXSV9CDW",
           sudoku="https://www.amazon.com/dp/B0HWLJRKNG", ws="https://www.amazon.com/dp/B0HWL7K88Z")

PROMO = {
 "sudoku": ("Want 100 more?", "<em>Large Print Sudoku for Adults</em>: 100 easy and medium puzzles, one big grid per page, with answers.",
            [("Printable PDF, $3.99", PAY["sudoku"]), ("Paperback on Amazon, $11.99", AMZ["sudoku"])]),
 # Logic offers match the page's level, paperback first, so each page points at the one book that fits it.
 "logic": ("Love logic grids?", "<em>Logic Grid Puzzles for Adults</em> by Elsie Gridwell: Volume 1 builds up from easy, Volume 2 has 100 hard and expert puzzles, and Volume 3 has 60 giant grids.",
           [("Vol. 1, easy to hard, $9.99", AMZ["logic1"]), ("Vol. 2, hard and expert, $9.99", AMZ["logic2"]), ("Vol. 3, giant grids, $12.99", AMZ["logic3"])]),
 "logic_easy": ("100 more, from easy to hard", "<em>Logic Grid Puzzles for Adults</em> by Elsie Gridwell starts with easy puzzles and builds up to hard ones. One puzzle per page with its own solving grid, plus hints and full answers.",
           [("Paperback on Amazon, $9.99", AMZ["logic1"]), ("Printable PDF, $4.99", PAY["logic1"])]),
 "logic_hard": ("Ready for 100 harder ones?", "<em>Logic Grid Puzzles for Adults, Volume 2</em> by Elsie Gridwell has 50 hard and 50 expert puzzles, all with five people and four categories. One puzzle per page with its own solving grid, plus hints and full answers.",
           [("Vol. 2 paperback on Amazon, $9.99", AMZ["logic2"]), ("Vol. 2 printable PDF, $4.99", PAY["logic2"])]),
 "logic_mystery": ("100 more cases to crack", "<em>Cozy Mystery Logic Puzzles</em> by Elsie Gridwell: 100 different whodunits in one village, from easy to hard. Every one ends with a culprit to name.",
           [("Paperback on Amazon, $13.99", AMZ["cozy"])]),
 "ws": ("A whole book of these", "<em>Large Print Word Search for Adults</em>: 100 themed puzzles in big, bold letters, one per page, with answers.",
        [("Paperback on Amazon, $12.99", AMZ["ws"])]),
 "maze": ("100 mazes in one pack", "<em>Mazes for Kids Ages 6 to 9</em>: 100 mazes from easy to challenge, one per page, with answers. Print as many copies as you need.",
          [("Printable PDF, $3.99", PAY["mazes"])]),
 "numlogic": ("100 more number puzzles", "<em>Number Logic Puzzles</em>: 50 futoshiki and 50 skyscraper puzzles, 5x5 and 6x6, with rules, tips and answers.",
              [("Printable PDF, $3.99", PAY["numlogic"])]),
}

def write(path, text):
    full = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith((".xml", ".txt", ".html", ".css", ".js")) else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(text)

NAV = [("Sudoku", "/sudoku/"), ("Logic Puzzles", "/logic-puzzles/"), ("Word Search", "/word-search/"),
       ("Kids", "/kids/"), ("Mazes", "/mazes/"), ("Nonograms", "/nonograms/"), ("Number Puzzles", "/futoshiki/"), ("Daily", "/daily/"), ("Guides", "/guides/"), ("Books", "/books/")]
PAGES = []  # (path, priority) for sitemap

def og_image(path):
    slug = path.strip("/").replace("/", "-") or "home"
    if os.path.exists(os.path.join(ROOT, "assets", "pins", slug + ".png")):
        return f'<meta property="og:image" content="{SITE}/assets/pins/{slug}.png"><meta name="twitter:card" content="summary_large_image">'
    return ""

APOS = [("Fathers Day", "Father's Day"), ("Mothers Day", "Mother's Day"), ("Valentines Day", "Valentine's Day"), ("St Patricks Day", "St Patrick's Day")]
def apos(t):
    """Theme names are stored without apostrophes (file keys); print them properly."""
    for a, b in APOS:
        t = t.replace(a, b).replace(a.lower(), b.lower().replace("father", "Father").replace("mother", "Mother").replace("valentine", "Valentine").replace("st patrick", "St Patrick"))
    return t

def page(path, title, desc, body, crumbs=None, noindex=False, printable=True, jsonld=None, h1=None, lang="en", alt=None):
    title, desc, body, h1 = (apos(x) if x else x for x in (title, desc, body, h1))
    if not noindex: PAGES.append(path)
    canon = SITE + path
    nav = "".join(f'<a href="{BASE}{u}">{E(t)}</a>' for t, u in NAV)
    bc = ""
    if crumbs:
        bc = '<nav class="crumbs" aria-label="Breadcrumb"><a href="' + BASE + '/">Home</a>' + "".join(
            f' / <a href="{BASE}{u}">{E(t)}</a>' for t, u in crumbs) + "</nav>"
        items = [("Home", "/")] + crumbs + [(h1 or title, path)]
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(items)]}
        jsonld = (jsonld or []) + [ld]
    nl = lang == "nl"
    tools = ('<div class="printbar noprint"><button onclick="qgPrint(false)">' + ("Puzzels printen" if nl else "Print puzzles") + '</button>'
             '<button onclick="qgPrint(true)">' + ("Printen met oplossingen" if nl else "Print with answers") + '</button></div>') if printable else ""
    alts = "".join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{u}">' for k, u in (alt or {}).items())
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in (jsonld or []))
    full_title = title if title.endswith(NAME) or path == "/" else f"{title} | {NAME}"
    write(path, f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="google-site-verification" content="1sZldQqkfM1zsKNEKj28fWg-MgHxnGAKxDJVTQMw3aw">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">{alts}
{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
{og_image(path)}<meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:site_name" content="{NAME}">
<link rel="icon" href="{BASE}/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{BASE}/assets/site.css">
{ld}
</head><body>
<header class="noprint"><div class="wrap"><a class="logo" href="{BASE}/"><span class="mark"></span>{NAME}</a><nav class="main">{nav}</nav></div></header>
<main class="wrap">{bc}<h1>{E(h1 or title)}</h1>{tools}
{with_strip(body)}
<div class="printonly">{print_line(path, nl)}</div>
</main>
<footer class="noprint"><div class="wrap">
<p><strong>{NAME}</strong>: free printable puzzles, checked by computer for exactly one solution.</p>
<p><a href="{BASE}/books/">Puzzle books</a> · <a href="{SHOP}">Printable shop</a> · <a href="{BASE}/about/">About</a> · <a href="{BASE}/privacy/">Privacy</a></p>
<p class="small">Free for personal, family and classroom use. © {datetime.date.today().year} {NAME}</p>
</div></footer>
<script src="{BASE}/assets/site.js"></script>
</body></html>""")

def print_line(path, nl=False):
    """Last line of every printout. Logic pages name the matching book, because a printed page has no buttons."""
    url = "quietgridpuzzles.github.io/quietgrid"
    if nl: return f"Meer gratis puzzels: {url}"
    book = {"/logic-puzzles/": "Logic Grid Puzzles for Adults", "/logic-puzzles/easy/": "Logic Grid Puzzles for Adults",
            "/logic-puzzles/medium/": "Logic Grid Puzzles for Adults, Volume 2", "/logic-puzzles/hard/": "Logic Grid Puzzles for Adults, Volume 2",
            "/mystery-logic-puzzles/": "Cozy Mystery Logic Puzzles"}.get(path)
    if book: return f"100 more puzzles like these: <em>{book}</em> by Elsie Gridwell, on Amazon. Free puzzles: {url}"
    return f"More free puzzles and 100-puzzle books: {url}"

def with_strip(body):
    """Repeat the page's product offer as a one-line strip right after the first puzzle,
    so visitors who print one puzzle and leave still see it (the full promo sits at the bottom)."""
    m = re.search(r'<aside class="promo noprint"><h2>(.*?)</h2><p>.*?</p><p>(.*?)</p></aside>', body)
    cut = body.find("</section>")
    if not m or cut < 0:
        return body
    strip = f'<aside class="strip noprint"><strong>{m.group(1)}</strong> {m.group(2)}</aside>'
    return body[:cut + 10] + strip + body[cut + 10:]

COVER = {"logic_easy": ("logic1", "Logic Grid Puzzles for Adults"), "logic_hard": ("logic2", "Logic Grid Puzzles for Adults, Volume 2"),
         "logic_mystery": ("cozy", "Cozy Mystery Logic Puzzles")}

def promo(key):
    h, t, links = PROMO[key]
    if key in COVER:
        img, alt = COVER[key]
        t = f'<img class="cover" src="{BASE}/assets/books/{img}.jpg" width="120" height="155" loading="lazy" alt="Cover of {alt}">' + t
    btns = "".join(f'<a class="btn" href="{u}">{E(l)}</a>' for l, u in links)
    return f'<aside class="promo noprint"><h2>{E(h)}</h2><p>{t}</p><p>{btns}</p></aside>'

def sampler():
    return (f'<aside class="promo soft noprint"><h2>Free puzzle sampler</h2><p>Get a free printable sampler with a few puzzles from every one of our books. '
            f'Download it, print it, and see which kind you like best.</p><p><a class="btn" href="{PAY["sampler"]}">Get the free sampler</a></p></aside>')

# ---------- puzzle renderers ----------
def sudoku_html(p, big=False, pid=""):
    g = p["grid"]; rows = []
    for r in range(9):
        cells = []
        for c in range(9):
            v = g[r*9+c]
            cells.append(f'<td class="given">{v}</td>' if v else '<td><input inputmode="numeric" maxlength="1" aria-label="row %d column %d"></td>' % (r+1, c+1))
        rows.append("<tr>" + "".join(cells) + "</tr>")
    sol = "".join(map(str, p["sol"]))
    return f'<table class="sudoku{" big" if big else ""}" data-sol="{sol}" id="{pid}">' + "".join(rows) + "</table>" + \
           '<p class="noprint actions"><button onclick="qgCheckSudoku(this)">Check</button> <button onclick="qgClear(this)">Clear</button> <span class="msg"></span></p>'

def sudoku_sol_html(p, big=False):
    s = p["sol"]; g = p["grid"]
    rows = ["<tr>" + "".join(f'<td class="{"given" if g[r*9+c] else "filled"}">{s[r*9+c]}</td>' for c in range(9)) + "</tr>" for r in range(9)]
    return f'<table class="sudoku small{" big" if big else ""}">' + "".join(rows) + "</table>"

def logic_grid_html(p, marks=None):
    cats = p["cats"]; k = p["k"]; n = p["n"]
    cols = cats[1:]                      # column categories: 1..k-1
    rowcats = [cats[0]] + cats[:0:-1][:-1]  # 0, k-1, ..., 2
    key = ""
    if marks is None and "sol" in p:   # answer key for the on-screen Check button, base64 so it isn't readable at a glance
        bits = []
        for ri, rc in enumerate(rowcats):
            ncols = len(cols) if ri == 0 else (k - 1 - ri)
            a = cats.index(rc)
            for j in range(n):
                for ci in range(ncols):
                    b = cats.index(cols[ci])
                    for jj in range(n): bits.append("1" if any(p["sol"][a][e] == j and p["sol"][b][e] == jj for e in range(n)) else "0")
        key = ' data-key="' + base64.b64encode("".join(bits).encode()).decode() + '"'
    h = [f'<table class="lgrid"{key}><thead><tr><th class="corner" colspan="2"></th>']
    for c in cols: h.append(f'<th class="cat" colspan="{n}">{E(c["label"])}</th>')
    h.append('</tr><tr><th class="corner" colspan="2"></th>')
    for ci, c in enumerate(cols):
        for j, it in enumerate(c["items"]):
            h.append(f'<th class="v{" sep" if j == 0 and ci else ""}"><span>{E(it)}</span></th>')
    h.append("</tr></thead><tbody>")
    for ri, rc in enumerate(rowcats):
        ncols = len(cols) if ri == 0 else (k - 1 - ri)  # staircase
        for j, it in enumerate(rc["items"]):
            cls = ' class="gsep"' if j == 0 and ri else ""
            h.append(f"<tr{cls}>")
            if j == 0: h.append(f'<th class="rcat" rowspan="{n}"><span>{E(rc["label"])}</span></th>')
            h.append(f'<th class="h">{E(it)}</th>')
            for ci in range(len(cols)):
                for jj in range(n):
                    if ci < ncols:
                        mk = (marks or {}).get((cats.index(rc), j, cats.index(cols[ci]), jj), "")
                        h.append(f'<td class="m{" sep" if jj == 0 and ci else ""}{" " + mk if mk else ""}">{ {"x": "✕", "o": "●"}.get(mk, "")}</td>')
                    else: h.append('<td class="void"></td>')
            h.append("</tr>")
    h.append("</tbody></table>")
    return "".join(h)

def logic_sol_html(p):
    cats = p["cats"]; n = p["n"]
    head = "".join(f"<th>{E(c['label'])}</th>" for c in cats)
    rows = []
    for i in range(n):
        rows.append("<tr>" + "".join(f"<td>{E(c['items'][p['sol'][ci][i]])}</td>" for ci, c in enumerate(cats)) + "</tr>")
    return f'<table class="answer"><tr>{head}</tr>{"".join(rows)}</table>'

def logic_html(p, num, mystery=False):
    clues = "".join(f"<li>{E(c)}</li>" for c in p["clues"])
    ev = f'<p class="evidence"><strong>The evidence:</strong> {E(p["evidence"])} <strong>Who did it?</strong> ________________</p>' if mystery else ""
    ans = logic_sol_html(p) + (f'<p><strong>Culprit:</strong> {E(p["culprit"])}</p>' if mystery else "")
    return (f'<section class="puzzle"><h2>{num}{": " if isinstance(num, str) else ". "}{E(p["title"])} <span class="lvl">{p["level"].title()}</span></h2>'
            f'<p class="intro">{E(p["intro"])}</p><div class="logicwrap"><ol class="clues">{clues}</ol>{logic_grid_html(p)}</div>'
            '<p class="noprint lcheck" hidden><button type="button" onclick="qgCheckLogic(this)">Check my grid</button> <button type="button" class="ghost" onclick="qgClearLogic(this)">Clear</button> <span class="msg" aria-live="polite"></span></p>'
            f'{ev}'
            f'<details class="solution"><summary>Show answer</summary>{ans}</details></section>')

def ws_html(p, show=False, lp=False):
    N = p["N"]; hit = set()
    if show:
        for w, (x, y, dx, dy) in p["place"].items():
            for i in range(len(w)): hit.add((x+dx*i, y+dy*i))
    rows = []
    for y, row in enumerate(p["grid"]):
        rows.append("<tr>" + "".join(f'<td data-x="{x}" data-y="{y}"{" class=hit" if (x, y) in hit else ""}>{ch}</td>' for x, ch in enumerate(row)) + "</tr>")
    t = f'<table class="ws{" small" if show else ""}{" lp" if lp else ""}">' + "".join(rows) + "</table>"
    if show: return t
    words = "".join(f'<li data-w="{w}">{w}</li>' for w in sorted(p["words"]))
    return t + f'<ul class="words{" lp" if lp else ""}">{words}</ul><p class="noprint small wsmsg">Drag across a word (or click its first and last letter) to mark it.</p>'

def maze_svg(m, solve=False, scale=None):
    w, h, g = m["w"], m["h"], m["grid"]
    s = scale or min(36, int(560 / max(w, h * 0.8)))
    pad = s
    W, H = w*s + 2*pad, h*s + 2*pad
    L = []
    for y in range(h):
        for x in range(w):
            o = g[y][x]; X, Y = pad + x*s, pad + y*s
            if "N" not in o and not (x == 0 and y == 0): L.append(f"M{X} {Y}h{s}")
            if "W" not in o: L.append(f"M{X} {Y}v{s}")
            if x == w-1: L.append(f"M{X+s} {Y}v{s}")
            if y == h-1 and x != w-1: L.append(f"M{X} {Y+s}h{s}")
    sw = max(2, s // 9)
    out = [f'<svg class="maze" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{m["level"]} maze">',
           f'<path d="{"".join(L)}" stroke="#1d2b36" stroke-width="{sw}" stroke-linecap="square" fill="none"/>']
    a = s * 0.35
    out.append(f'<path d="M{pad + s/2} {pad - s*0.85} v{s*0.6} m-{a/2} -{a/2} l{a/2} {a/2} l{a/2} -{a/2}" stroke="#2e8b57" stroke-width="{sw}" fill="none"/>')
    ex, ey = pad + (w-1)*s + s/2, pad + h*s + s*0.25
    out.append(f'<path d="M{ex} {ey} v{s*0.6} m-{a/2} -{a/2} l{a/2} {a/2} l{a/2} -{a/2}" stroke="#c0392b" stroke-width="{sw}" fill="none"/>')
    if solve:
        pts = " ".join(f"{pad + x*s + s/2},{pad + y*s + s/2}" for x, y in m["path"])
        out.append(f'<polyline points="{pad + s/2},{pad - s*0.3} {pts} {ex},{pad + h*s + s*0.3}" stroke="#d9534f" stroke-width="{max(2, s//5)}" fill="none" stroke-linejoin="round" stroke-linecap="round" opacity=".85"/>')
    out.append("</svg>")
    return "".join(out)

def fut_html(p, solved=False):
    n = p["n"]; giv = {(r, c): v for r, c, v in p["givens"]}
    sign = {}
    for a, b in p["ineq"]:
        (r1, c1), (r2, c2) = a, b
        if r1 == r2: sign[("h", r1, min(c1, c2))] = "&lt;" if c1 < c2 else "&gt;"
        else: sign[("v", min(r1, r2), c1)] = "∧" if r1 < r2 else "∨"
    cells = []
    for R in range(2*n - 1):
        for Cc in range(2*n - 1):
            r, c = R // 2, Cc // 2
            if R % 2 == 0 and Cc % 2 == 0:
                cls = "c given" if (r, c) in giv else "c"
                if solved or (r, c) in giv:
                    v = p["sol"][r][c] if solved else giv[(r, c)]
                    cells.append(f'<div class="{cls}">{v}</div>')
                else:
                    cells.append(f'<div class="c"><input inputmode="numeric" maxlength="1" data-p="{p["sol"][r][c]}" data-n="{n}" aria-label="row {r+1} column {c+1}"></div>')
            elif R % 2 == 0: cells.append(f'<div class="s">{sign.get(("h", r, c), "")}</div>')
            elif Cc % 2 == 0: cells.append(f'<div class="s">{sign.get(("v", r, c), "")}</div>')
            else: cells.append('<div class="s"></div>')
    chk = "" if solved else '<p class="noprint actions"><button onclick="qgCheckGrid(this)">Check</button> <span class="msg"></span></p>'
    return f'<div class="fut{" small" if solved else ""}" style="--n:{n}">' + "".join(cells) + "</div>" + chk

def sky_html(p, solved=False):
    n = p["n"]; cl = p["clues"]; giv = {(r, c): v for r, c, v in p["givens"]}
    def z(v): return v if v else ""
    rows = ["<tr><td class=k></td>" + "".join(f"<td class=k>{z(cl['top'][c])}</td>" for c in range(n)) + "<td class=k></td></tr>"]
    for r in range(n):
        cells = "".join((f'<td class="c{" given" if (r, c) in giv else ""}">{p["sol"][r][c] if solved else giv[(r, c)]}</td>' if solved or (r, c) in giv
                         else f'<td class="c"><input inputmode="numeric" maxlength="1" data-p="{p["sol"][r][c]}" data-n="{n}" aria-label="row {r+1} column {c+1}"></td>') for c in range(n))
        rows.append(f"<tr><td class=k>{z(cl['left'][r])}</td>{cells}<td class=k>{z(cl['right'][r])}</td></tr>")
    rows.append("<tr><td class=k></td>" + "".join(f"<td class=k>{z(cl['bottom'][c])}</td>" for c in range(n)) + "<td class=k></td></tr>")
    chk = "" if solved else '<p class="noprint actions"><button onclick="qgCheckGrid(this)">Check</button> <span class="msg"></span></p>'
    return f'<table class="sky{" small" if solved else ""}">' + "".join(rows) + "</table>" + chk

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# ---------- pages ----------
HARD_T = ["pointing pair", "box/line reduction", "naked pair", "hidden pair"]
EXPERT_T = ["swordfish", "hidden triple", "naked triple", "x-wing"]

def graded_sets(pool):
    def take(techs, n, skip=set()):
        out, k = [], 0
        lists = [[p for p in pool.get(t, []) if id(p) not in skip] for t in techs]
        while len(out) < n and any(lists):
            l = lists[k % len(lists)]
            if l: out.append(l.pop(0))
            k += 1
        return out
    hard = take(HARD_T, 8)
    expert = take(EXPERT_T, 8)
    used = {id(p) for p in expert}
    xw = [p for p in pool.get("x-wing", []) if id(p) not in used][:8]
    return hard, expert, xw

def techline(p):
    t = [x for x in p.get("used", []) if x not in ("naked single", "hidden single")]
    return f'<p class="small">Techniques needed beyond singles: {", ".join(t)}.</p>' if t else ""

def mini_html(p, solved=False):
    n = p["n"]; br, bc = (2, 2) if n == 4 else (2, 3); rows = []
    for r in range(n):
        tds = []
        for c in range(n):
            cl = ("bt " if r % br == 0 and r else "") + ("bl" if c % bc == 0 and c else "")
            v = p["grid"][r][c]
            if solved or v:
                tds.append(f'<td class="{cl}{" given" if v else ""}">{v or p["sol"][r][c]}</td>')
            else:
                tds.append(f'<td class="{cl}"><input inputmode="numeric" maxlength="1" data-p="{p["sol"][r][c]}" data-n="{n}" aria-label="row {r+1} column {c+1}"></td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    chk = "" if solved else '<p class="noprint actions"><button onclick="qgCheckGrid(this)">Check</button> <span class="msg"></span></p>'
    return f'<table class="mini m{n}{" small" if solved else ""}">' + "".join(rows) + "</table>" + chk

def build_kids_sudoku():
    d = json.load(open(os.path.join(ROOT, "data", "minisudoku.json")))
    def secs(lst, size, start):
        return "".join(f'<section class="puzzle"><h2>{size} sudoku #{i+start} <span class="lvl">{"starter" if p["givens"] >= (8 if p["n"] == 4 else 14) else "a bit harder"}</span></h2>{mini_html(p)}'
                       f'<details class="solution"><summary>Show answer</summary>{mini_html(p, True)}</details></section>' for i, p in enumerate(lst))
    body = f"""<p>Full-size sudoku is a lot to take in for a child: 81 squares and nine digits. These smaller puzzles teach exactly the same idea on a grid a child can hold in their head. A <strong>4x4 sudoku</strong> uses only the numbers 1 to 4, and a <strong>6x6 sudoku</strong> uses 1 to 6. Every puzzle here has one solution and can be finished by simple logic, without guessing, and every one comes with its answer.</p>
<p class="noprint">Jump to: <a href="#four">4x4 puzzles (ages 5 to 7)</a> · <a href="#six">6x6 puzzles (ages 7 to 10)</a> · <a href="#teach">how to teach sudoku to a child</a></p>
<h2>The rules, in kid language</h2>
<ul>
<li>Every <strong>row</strong> (going across) has each number once.</li>
<li>Every <strong>column</strong> (going down) has each number once.</li>
<li>Every <strong>box</strong> (the squares inside the thick lines) has each number once.</li>
</ul>
<p>That is all. No adding, no maths: the numbers could just as well be colours or animals.</p>
<h2 id="four">4x4 sudoku for beginners</h2>
<p>Boxes are 2 by 2. The first two puzzles give 8 of the 16 numbers, which suits a first try; the others give 6.</p>
{secs(d["4x4"], "4x4", 1)}
<h2 id="six">6x6 sudoku</h2>
<p>Boxes are 2 squares tall and 3 squares wide. The first four give 14 of the 36 numbers; the last four give fewer and need a little more thought.</p>
{secs(d["6x6"], "6x6", 1)}
<h2 id="teach">How to teach sudoku to a child</h2>
<ol>
<li><strong>Start with one missing number.</strong> Point to a row that has three numbers in a 4x4 puzzle and ask: which number is missing? That is the whole game, repeated.</li>
<li><strong>Say it out loud.</strong> "This row already has 1, 2 and 4, so the empty square must be 3." Children learn the reasoning by hearing it.</li>
<li><strong>Use a pencil.</strong> Mistakes are part of it. If a row ends up with two 3s, rub one out and look again.</li>
<li><strong>Check rows, then columns, then boxes.</strong> When stuck, look for a row, column or box with only one gap.</li>
<li><strong>Stop while it is fun.</strong> One or two puzzles a day is plenty. Move to 6x6 when 4x4 feels easy, then to our <a href="{BASE}/sudoku/easy/">easy 9x9 sudoku</a>.</li>
</ol>
<p>On screen, type a number into a square and press Check to see how you are doing. On paper, print the page: each puzzle goes on its own sheet in big squares.</p>
<p>More for children: <a href="{BASE}/mazes/easy/">easy mazes</a> · <a href="{BASE}/logic-puzzles/easy/">easy logic puzzles</a> · <a href="{BASE}/guides/puzzles-for-the-classroom/">puzzles for the classroom</a></p>""" + promo("maze")
    page("/sudoku/kids/", "Sudoku for Kids Printable: Free 4x4 and 6x6 Puzzles with Answers",
         "Free printable sudoku for kids: easy 4x4 puzzles for ages 5 to 7 and 6x6 puzzles for ages 7 to 10, with answers, on-screen checking and tips for teaching.",
         body, crumbs=[("Sudoku", "/sudoku/")], h1="Sudoku for Kids: 4x4 and 6x6 Printables")

def build_sudoku(lib):
    lv_names = {"easy": "Easy", "medium": "Medium", "hard": "Hard", "expert": "Expert", "large-print": "Large Print", "x-wing": "X-Wing"}
    pool = json.load(open(os.path.join(ROOT, "data", "sudoku_graded.json")))
    lib["sudoku"]["hard"], lib["sudoku"]["expert"], lib["sudoku"]["x-wing"] = graded_sets(pool)
    if len(lib["sudoku"]["x-wing"]) < 4: del lib["sudoku"]["x-wing"]; del lv_names["x-wing"]
    cards = "".join(f'<a class="card" href="{BASE}/sudoku/{lv}/"><strong>{lv_names[lv]} sudoku</strong><span>{len(lib["sudoku"][lv])} free puzzles</span></a>' for lv in lv_names)
    cards += f'<a class="card" href="{BASE}/sudoku/kids/"><strong>Sudoku for kids</strong><span>4x4 and 6x6 puzzles</span></a>'
    cards += f'<a class="card" href="{BASE}/guides/how-to-solve-sudoku/"><strong>How to solve sudoku</strong><span>Illustrated guide, beginner to X-wing</span></a>'
    first = lib["sudoku"]["easy"][0]
    body = (C.SUDOKU_HUB + f'<div class="cards noprint">{cards}</div>'
            + f'<section class="puzzle"><h2>Try one now: easy sudoku</h2>{sudoku_html(first, pid="s0")}<details class="solution"><summary>Show answer</summary>{sudoku_sol_html(first)}</details></section>'
            + C.SUDOKU_TIPS + f'<p>Ready for more? Our <a href="{BASE}/guides/how-to-solve-sudoku/">illustrated sudoku guide</a> covers pointing pairs, naked pairs and the X-wing with diagrams.</p>' + promo("sudoku") + sampler())
    page("/sudoku/", "Free Printable Sudoku Puzzles with Answers", "Free printable sudoku in easy, medium, hard, expert and large print, each with answers and graded by solving technique. Print or play online.",
         body, h1="Free Printable Sudoku Puzzles")
    for lv, (title, desc, intro) in C.SUDOKU_LEVEL.items():
        if lv not in lv_names: continue
        big = lv == "large-print"
        ps = lib["sudoku"][lv]
        secs = "".join(f'<section class="puzzle"><h2>{lv_names[lv]} sudoku #{i+1}</h2>{sudoku_html(p, big, f"s{i}")}'
                       f'<details class="solution"><summary>Show answer</summary>{sudoku_sol_html(p, big)}{techline(p)}</details></section>' for i, p in enumerate(ps))
        others = " · ".join(f'<a href="{BASE}/sudoku/{o}/">{lv_names[o]}</a>' for o in lv_names if o != lv)
        page(f"/sudoku/{lv}/", title, desc, intro.replace("{base}", BASE) + secs + f'<p class="noprint">More sudoku: {others} · <a href="{BASE}/daily/">Today\'s daily sudoku</a></p>' + promo("sudoku"),
             crumbs=[("Sudoku", "/sudoku/")], h1=title.split(":")[0])

def scramble_html(items, show=False):
    if show:
        return '<ol class="scr ans">' + "".join(f"<li><span>{x['clue']}</span> {x['answer']}</li>" for x in items) + "</ol>"
    return '<ol class="scr">' + "".join(f"<li><span>{x['clue']}</span> <i></i></li>" for x in items) + "</ol>"

def valentine_extras():
    import shape_maze as SM
    v = json.load(open(os.path.join(ROOT, "data", "valentine_extra.json")))
    o = '<h2 id="mazes">Heart-shaped mazes</h2><p>Enter at the green arrow on the top of the heart and find your way out at the red arrow on its point. The first maze is gentle enough for children of six or seven; the second is a proper challenge for adults.</p>'
    for m, nm in zip(v["mazes"], ("gentle", "tricky")):
        o += (f'<section class="puzzle"><h2>Heart maze ({nm})</h2>{SM.svg(m, label=f"{nm} heart-shaped maze")}'
              f'<details class="solution"><summary>Show answer</summary>{SM.svg(m, True, label=f"{nm} heart-shaped maze, solved")}</details></section>')
    pic = v["nonogram"]
    o += (f'<h2 id="picture">Hidden picture puzzle</h2><p>Shade squares so that each row and column matches its numbers: a clue of 3 2 means a run of three shaded squares, a gap, then a run of two, in that order. '
          f'Solve it and a Valentine picture appears. New to these? Read <a href="{BASE}/nonograms/#how-to-solve">how to solve nonograms</a>.</p>'
          f'<section class="puzzle"><h2>Valentine picture nonogram <span class="lvl">15x15</span></h2>{nono_html(pic)}'
          f'<details class="solution"><summary>Show answer</summary>{nono_html(pic, True)}<p>It is Cupid\'s arrow through a heart.</p></details></section>')
    o += (f'<h2 id="cryptograms">Love-letter cryptograms</h2><p>Each line below is a famous line about love, written in a secret code where every letter stands for another letter. '
          f'A few letters are given to start you off. Short words like THE, I and A are the best way in. More tips: <a href="{BASE}/cryptograms/#how-to-solve">how to solve cryptograms</a>.</p>')
    for i, p in enumerate(v["crypto"]):
        o += (f'<section class="puzzle"><h2>Love-letter cryptogram {i+1}</h2>{crypto_html(p)}<details class="solution"><summary>Show answer</summary>'
              f'<p class="quote">{E(p["text"])}</p><p class="small">{E(p["source"])}</p></details></section>')
    return o

def build_holidays(lib):
    data = json.load(open(os.path.join(ROOT, "data", "seasonal.json")))
    cards = []
    for key, H in C.HOLIDAYS.items():
        d = data[key]; nm = H["name"]
        body = H["intro"]
        body += (f'<section class="puzzle"><h2>{E(nm)} word scramble</h2><p>Unscramble the letters to find {len(d["scramble"])} {E(nm)} words.</p>'
                 f'{scramble_html(d["scramble"])}<details class="solution"><summary>Show answers</summary>{scramble_html(d["scramble"], True)}</details></section>')
        for i, p in enumerate(d["logic"]):
            body += logic_html(p, f"{nm} logic puzzle {i+1}")
        if key == "valentines": body += valentine_extras()
        body += H["ideas"].replace("{base}", BASE)
        more = " · ".join(f'<a href="{BASE}/word-search/{w}/">{E(w.replace("-", " ").title().replace(" The ", " the "))} word search</a>' for w in H["ws"])
        body += f'<p class="noprint">More {E(nm)} printables: {more} · <a href="{BASE}/holidays/">All holiday puzzles</a></p>' + promo("logic") + sampler()
        path = f"/holidays/{key}-puzzles/"
        page(path, H["title"], H["desc"], body, crumbs=[("Holiday Puzzles", "/holidays/")], h1=f"{nm} Puzzles Printable")
        sub = "Heart mazes, scramble, logic, picture puzzle and cryptograms" if key == "valentines" else f'Word scramble and {len(d["logic"])} logic puzzles'
        cards.append(f'<a class="card" href="{BASE}{path}"><strong>{E(nm)} puzzles</strong><span>{sub}</span></a>')
    page("/holidays/", "Free Printable Holiday Puzzles for Every Season", "Free printable holiday puzzles: Christmas, New Year, Valentine's Day, St Patrick's Day, Mother's Day and Easter word scrambles, logic puzzles and word searches, with answers.",
         "<p>Seasonal puzzle packs for the holidays, each with an original word scramble and themed logic puzzles, plus matching word searches. New packs are added well before each holiday.</p>"
         f'<div class="cards">{"".join(cards)}</div>' + f'<p>Seasonal word searches: <a href="{BASE}/word-search/halloween/">Halloween</a> · <a href="{BASE}/word-search/thanksgiving/">Thanksgiving</a> · <a href="{BASE}/word-search/easter/">Easter</a> · <a href="{BASE}/word-search/">all themes</a></p>',
         printable=False, h1="Holiday Puzzles")

def nono_html(p, solved=False):
    w, h = p["w"], p["h"]
    mc = max(len(c) for c in p["cols"]); mr = max(len(r) for r in p["rows"])
    cls = "nono" + (" sol" if solved else "") + (" big" if w > 15 else "")
    o = [f'<table class="{cls}">']
    if not solved:
        for k in range(mc):
            o.append("<tr>" + f'<td class="corner" colspan="{mr}"></td>' + "".join(
                f'<td class="cc{" b5" if c % 5 == 0 and c else ""}">{(p["cols"][c][::-1][mc-1-k] if mc-1-k < len(p["cols"][c]) else "")}</td>' if True else "" for c in range(w)) + "</tr>")
    for r in range(h):
        row = "<tr" + (' class="b5"' if r % 5 == 0 and r else "") + ">"
        if not solved:
            rc = [""] * (mr - len(p["rows"][r])) + p["rows"][r]
            row += "".join(f'<td class="rc">{x}</td>' for x in rc)
        row += "".join(f'<td class="g{" f" if solved and p["grid"][r][c] else ""}{" b5" if c % 5 == 0 and c else ""}"></td>' for c in range(w))
        o.append(row + "</tr>")
    o.append("</table>")
    return "".join(o)

def line_svg(n, clue, title):
    import nonogram as NG
    S = 30; pad = 4
    blocks = [b for b in clue if b]
    def place(left):
        cells = [0]*n
        if left:
            i = 0
            for b in blocks:
                for k in range(i, i+b): cells[k] = 1
                i += b + 1
        else:
            i = n
            for b in reversed(blocks):
                for k in range(i-b, i): cells[k] = 1
                i -= b + 1
        return cells
    L, R = place(True), place(False)
    sure = NG.solve_line(tuple(clue), [-1]*n)
    rows = [("Leftmost", L, "#9fc4c0"), ("Rightmost", R, "#9fc4c0"), ("Certain", [1 if v == 1 else 0 for v in sure], "#1d2b36")]
    W = 110 + n*S + 2*pad; H = len(rows)*(S+10) + 2*pad
    o = [f'<svg class="linefig" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{E(title)}">']
    for ri, (lab, cells, col) in enumerate(rows):
        y = pad + ri*(S+10)
        o.append(f'<text x="{pad}" y="{y+S*0.68}" font-size="14" font-family="system-ui,sans-serif" fill="#5b6770">{lab}</text>')
        for k in range(n):
            x = 110 + pad + k*S
            o.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{col if cells[k] else "#fff"}" stroke="#9aa3a8"/>')
    o.append("</svg>")
    return "".join(o)

def art_(name):
    w = name.lower()
    return ('an ' if w[0] in 'aeiou' else 'a ') + w

def build_nonograms():
    data = json.load(open(os.path.join(ROOT, "data", "nonograms.json")))
    howto = C.NONO_HOWTO.replace("{d1}", f"<figure>{line_svg(10, [8], 'Overlap for clue 8 in 10 squares')}</figure>").replace("{d2}", f"<figure>{line_svg(10, [3, 4], 'Overlap for clue 3 4 in 10 squares')}</figure>")
    first = data["easy"][0]
    cards = (f'<a class="card" href="{BASE}/nonograms/easy/"><strong>Easy nonograms</strong><span>{len(data["easy"])} picture puzzles, 10x10</span></a>'
             f'<a class="card" href="{BASE}/nonograms/pictures-15x15/"><strong>15x15 picture nonograms</strong><span>8 bigger pictures</span></a>'
             f'<a class="card" href="{BASE}/nonograms/hard/"><strong>Hard nonograms</strong><span>15x15 and 20x20</span></a>')
    body = (C.NONO_HUB + f'<div class="cards noprint">{cards}</div>'
            + f'<section class="puzzle"><h2>Try one now: a 10x10 picture</h2>{nono_html(first)}<details class="solution"><summary>Show answer</summary>{nono_html(first, True)}<p>It is {art_(first["name"])}.</p></details></section>'
            + howto + sampler())
    page("/nonograms/", "Free Printable Nonograms (Picross) with Answers", "Free printable nonograms, also called picross or griddlers: easy 10x10 picture puzzles and hard 15x15 and 20x20 grids, with answers and a how-to-solve guide.",
         body, h1="Free Printable Nonograms")
    for lv, (title, desc, intro) in (("easy", C.NONO_EASY), ("hard", C.NONO_HARD)):
        secs = ""
        for i, p in enumerate(data[lv]):
            reveal = f'<p>It is {art_(p["name"])}.</p>' if lv == "easy" else ""
            secs += f'<section class="puzzle"><h2>{lv.title()} nonogram #{i+1} <span class="lvl">{p["w"]}x{p["h"]}</span></h2>{nono_html(p)}<details class="solution"><summary>Show answer</summary>{nono_html(p, True)}{reveal}</details></section>'
        other = "hard" if lv == "easy" else "easy"
        page(f"/nonograms/{lv}/", title, desc, intro + secs + f'<p class="noprint">More: <a href="{BASE}/nonograms/{other}/">{other.title()} nonograms</a> · <a href="{BASE}/nonograms/#how-to-solve">How to solve nonograms</a></p>' + sampler(),
             crumbs=[("Nonograms", "/nonograms/")], h1=title.split(":")[0])

def build_nono15():
    pics = json.load(open(os.path.join(ROOT, "data", "nonograms15.json")))
    secs = "".join(f'<section class="puzzle"><h2>Picture nonogram #{i+1} <span class="lvl">15x15</span></h2>{nono_html(p)}'
                   f'<details class="solution"><summary>Show answer</summary>{nono_html(p, True)}<p>It is {art_(p["name"].lower())}.</p></details></section>' for i, p in enumerate(pics))
    body = f"""<p>Ready for a bigger picture? These eight nonograms use a 15 by 15 grid, more than twice the squares of our <a href="{BASE}/nonograms/easy/">10x10 picture puzzles</a>, so the pictures have more detail and the solve takes longer, usually 15 to 30 minutes. Each picture was drawn by hand for this page, and our solver checked that every one can be finished one line at a time with logic alone, so there is never any need to guess.</p>
<p>They are roughly in order of difficulty. The pictures are a surprise until you finish, but each answer names it. Thick lines every five squares help you count; on paper, a ruler and a pencil with a good eraser are your best friends.</p>
<h2>Tips for 15x15 grids</h2>
<ul>
<li><strong>Start with the big numbers.</strong> A clue of 15, or clues that add up to nearly 15 (such as 7 7), fill most of their line straight away.</li>
<li><strong>Mark empty squares with a dot.</strong> On a bigger grid, knowing where shading cannot go is as useful as knowing where it must.</li>
<li><strong>Work in passes.</strong> Go down all the rows, then across all the columns, then repeat. Each pass unlocks the next.</li>
<li><strong>Check the edges.</strong> A shaded square touching the border often fixes a whole run, because the run has to start right there.</li>
</ul>
{secs}
<p class="noprint">More: <a href="{BASE}/nonograms/easy/">10x10 picture nonograms</a> · <a href="{BASE}/nonograms/hard/">hard random nonograms</a> · <a href="{BASE}/nonograms/#how-to-solve">how to solve nonograms</a></p>""" + sampler()
    page("/nonograms/pictures-15x15/", "15x15 Picture Nonograms Printable: Free Picross with Answers",
         "Free printable 15x15 picture nonograms (picross): eight hand-drawn pictures, from a sailing boat to a cat, each solvable by logic alone, with answers.",
         body, crumbs=[("Nonograms", "/nonograms/")], h1="15x15 Picture Nonograms")

def logic_marks(p, known):
    """known: {person: {cat: item}}. Dots where two facts belong to the same person; X where a dot rules a pairing out."""
    k = p["k"]; n = p["n"]
    facts = {}
    for person, d in known.items():
        f = dict(d); f[0] = person
        facts[person] = f
    dots = set()
    for f in facts.values():
        for a in f:
            for b in f:
                if a != b: dots.add((a, f[a], b, f[b]))
    marks = {}
    for a in range(k):
        for b in range(k):
            if a == b: continue
            for i in range(n):
                for j in range(n):
                    if (a, i, b, j) in dots: marks[(a, i, b, j)] = "o"
                    elif any((a, i, b, jj) in dots for jj in range(n)) or any((a, ii, b, j) in dots for ii in range(n)):
                        marks[(a, i, b, j)] = "x"
    return marks

def build_logic_guide(lib):
    p = lib["logic"]["easy"][0]
    nm = {x: i for i, x in enumerate(p["cats"][0]["items"])}
    SC, PIE = 1, 2
    stages = [
      {nm["Dev"]: {PIE: 0}, nm["Mila"]: {PIE: 1}},
      {nm["Dev"]: {PIE: 0, SC: 1}, nm["Mila"]: {PIE: 1, SC: 3}},
      {nm["Dev"]: {PIE: 0, SC: 1}, nm["Mila"]: {PIE: 1, SC: 3}, nm["Priya"]: {SC: 0}, nm["Bruno"]: {SC: 2}},
      {nm["Dev"]: {PIE: 0, SC: 1}, nm["Mila"]: {PIE: 1, SC: 3}, nm["Priya"]: {SC: 0, PIE: 3}, nm["Bruno"]: {SC: 2, PIE: 2}},
    ]
    G = [f'<figure class="lg">{logic_grid_html(p, logic_marks(p, st))}</figure>' for st in stages]
    clues = "".join(f"<li>{E(c)}</li>" for c in p["clues"])
    body = f"""
<p>Logic grid puzzles look intimidating the first time: a block of clues and a staircase of little squares. But the method is simple, and once it clicks you can solve puzzles far harder than the one on this page. This guide walks through a complete easy puzzle step by step, then explains every kind of clue you will meet.</p>
<h2 id="the-grid">How the grid works</h2>
<p>Each person matches exactly one item in every category. The grid has a section for every pair of categories: names against scores, names against pies, and pies against scores. In each section, a <strong>dot</strong> means "these two go together" and an <strong>✕</strong> means "these two do not". Because each match is one to one, a dot instantly rules out the rest of its row and its column inside that section. That single rule does most of the work.</p>
<h2 id="example">A worked example: The Village Pie Contest</h2>
<p>{E(p["intro"])}</p>
<ol class="clues">{clues}</ol>
<h3>Step 1: the direct clues</h3>
<p>Clues 1 and 3 give two matches straight away: Dev baked the blueberry pie and Mila baked the lemon pie. Put a dot in each square, then cross out the rest of their rows and columns in the Name and Pie section. Notice that Bruno and Priya are now left with only pecan and pumpkin between them.</p>
{G[0]}
<h3>Step 2: combine the comparison clues</h3>
<p>Clue 5 says the lemon pie baker, who we now know is Mila, scored 2 points more than Dev. Clue 2 says Dev scored more than Priya, so Dev did not get the lowest score: Dev has 7, 8 or 9. But Mila has 2 more than Dev, and the top score is 9, so Dev can only have 7, and Mila has 9. Two more dots. The Pie and Score section fills in too: the blueberry baker (Dev) has 7 points and the lemon baker (Mila) has 9.</p>
{G[1]}
<h3>Step 3: the last scores</h3>
<p>Dev scored higher than Priya (clue 2), and Dev has 7, so Priya has the only lower score: 6. That leaves 8 for Bruno.</p>
{G[2]}
<h3>Step 4: finish with clue 4</h3>
<p>The pumpkin pie baker scored 6. Priya scored 6, so Priya baked the pumpkin pie, and Bruno, the only person left, baked the pecan pie. Every section is now complete, which is how you know you are done: each row and column of each section has exactly one dot.</p>
{G[3]}
<p><strong>Solution:</strong> Bruno, pecan, 8 points. Dev, blueberry, 7 points. Mila, lemon, 9 points. Priya, pumpkin, 6 points.</p>
<h2 id="clue-types">Every kind of clue, and how to use it</h2>
<h3>Direct clues</h3><p><em>"Mila baked the lemon pie."</em> A dot. Cross out the rest of the row and column.</p>
<h3>Negative clues</h3><p><em>"Oscar did not bring the tartan tin."</em> An ✕. On its own it seems weak, but negatives add up: when three of four squares in a row are crossed out, the fourth must be a dot.</p>
<h3>Comparison clues</h3><p><em>"Dev scored higher than Priya."</em> This says three things. Dev and Priya are different people. Dev is not the lowest score. Priya is not the highest. Mark all three before moving on.</p>
<h3>Exact difference clues</h3><p><em>"The lemon pie baker scored 2 points more than Dev."</em> Besides the comparison facts, the gap limits both people. With scores 6 to 9, Dev can only be 6 or 7, and the lemon baker only 8 or 9. These clues often crack a puzzle open when combined with another clue, as in step 2.</p>
<h3>Either/or clues</h3><p><em>"The friend who brought rummy is either the friend drinking lemonade or the friend whose game lasted 30 minutes."</em> The rummy friend is one of those two, and the lemonade drinker and the 30-minute player must be different people (otherwise the clue would be pointless). Cross out lemonade against 30 minutes.</p>
<h3>"Of these two, one... and the other..." clues</h3><p><em>"Of Oscar and Kira, one is in Ms. Fry's class and the other is in Mr. Cole's class."</em> Oscar and Kira are different people, and the two classes belong to them. So nobody else is in Ms. Fry's or Mr. Cole's class, and Oscar and Kira are in neither of the other classes. That is a lot of crosses from one clue.</p>
<h2 id="tips">Habits that make you faster</h2>
<ul>
<li><strong>Transfer between sections.</strong> When you put a dot in one section, copy what you know into the others. If Dev has blueberry and Dev has 7 points, then blueberry goes with 7 points.</li>
<li><strong>Re-read the clues after each breakthrough.</strong> A clue that was useless at the start often becomes decisive later.</li>
<li><strong>Tick off used clues.</strong> Direct clues are finished once marked. Comparison and either/or clues usually need a second look.</li>
<li><strong>Never guess.</strong> Every puzzle on this site can be solved by reasoning alone. If you are stuck, a mark you could have made is missing.</li>
</ul>
<p>Ready to practise? Start with our <a href="{BASE}/logic-puzzles/easy/">easy logic puzzles</a>, then try <a href="{BASE}/logic-puzzles/medium/">medium</a> and <a href="{BASE}/logic-puzzles/hard/">hard</a>, or the <a href="{BASE}/mystery-logic-puzzles/">mystery whodunits</a>.</p>
""" + promo("logic")
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How to Solve Logic Grid Puzzles: A Step-by-Step Worked Example",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-14"}
    body += f'<p class="noprint">Ready to practise? <a href="{BASE}/downloads/free-logic-grid-puzzles.pdf" download>Download 10 free logic grid puzzles as a PDF</a>, easy to hard, with answers.</p>'
    page("/guides/how-to-solve-logic-grid-puzzles/", "How to Solve Logic Grid Puzzles: Step-by-Step Worked Example",
         "Learn to solve logic grid puzzles with a full worked example, grid diagrams at every step, and an explanation of every type of clue: comparisons, either/or and more.",
         body, crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="How to Solve Logic Grid Puzzles")

def crypto_html(p, show=False):
    words = p["enc"].split(" "); plain = p["plain"].split(" ")
    out = ['<div class="crypto" data-ok="0">']
    for w, pw in zip(words, plain):
        out.append('<span class="cw">')
        for ch, pc in zip(w, pw):
            if ch.isalpha():
                if show: out.append(f'<span class="cl"><b>{ch}</b><em class="ans">{pc}</em></span>')
                elif ch in p["hints"]: out.append(f'<span class="cl hint"><b>{ch}</b><em>{p["hints"][ch]}</em></span>')
                else: out.append(f'<span class="cl"><b>{ch}</b><input maxlength="1" data-c="{ch}" data-p="{pc}" aria-label="coded letter {ch}"></span>')
            else:
                out.append(f'<span class="cp">{E(ch)}</span>')
        out.append("</span>")
    out.append("</div>")
    if not show:
        out.append('<p class="noprint actions"><button onclick="qgCheckCrypto(this)">Check</button> <button onclick="qgClearCrypto(this)">Clear</button> <span class="msg"></span></p>')
    return "".join(out)

def build_cryptograms():
    data = json.load(open(os.path.join(ROOT, "data", "cryptograms.json")))
    first = data["easy"][0]
    cards = "".join(f'<a class="card" href="{BASE}/cryptograms/{lv}/"><strong>{lv.title()} cryptograms</strong><span>{len(data[lv])} puzzles</span></a>' for lv in ("easy", "hard"))
    def sec(p, title):
        return (f'<section class="puzzle"><h2>{title}</h2>{crypto_html(p)}<details class="solution"><summary>Show answer</summary>'
                f'<p class="quote">{E(p["text"])}</p><p class="small">{E(p["source"])}</p></details></section>')
    body = C.CRYPTO_HUB + f'<div class="cards noprint">{cards}</div>' + sec(first, "Try one now: an easy cryptogram") + C.CRYPTO_HOWTO + sampler()
    page("/cryptograms/", "Free Printable Cryptograms with Answers", "Free printable cryptograms: crack the letter code to reveal proverbs and classic quotes. Easy and hard levels, with solving tips and answers. Solve online or print.",
         body, h1="Free Printable Cryptograms")
    for lv, (title, desc, intro) in C.CRYPTO_LEVEL.items():
        secs = "".join(sec(p, f"{lv.title()} cryptogram #{i+1}") for i, p in enumerate(data[lv]))
        other = "hard" if lv == "easy" else "easy"
        page(f"/cryptograms/{lv}/", title, desc, intro + secs + f'<p class="noprint">More: <a href="{BASE}/cryptograms/{other}/">{other.title()} cryptograms</a> · <a href="{BASE}/cryptograms/#how-to-solve">How to solve cryptograms</a></p>' + sampler(),
             crumbs=[("Cryptograms", "/cryptograms/")], h1=title.split(":")[0])

def kakuro_html(p, show=False):
    W, H = p["w"], p["h"]
    o = [f'<table class="kak{" sol" if show else ""}">']
    for r in range(H):
        o.append("<tr>")
        for c in range(W):
            if p["white"][r][c]:
                v = p["sol"][f"{r},{c}"]
                o.append(f'<td class="w">{v}</td>' if show else f'<td class="w"><input inputmode="numeric" maxlength="1" data-p="{v}" aria-label="row {r} column {c}"></td>')
            else:
                cl = p["clues"].get(f"{r},{c}")
                if cl:
                    o.append(f'<td class="k"><span class="ka">{cl.get("a", "")}</span><span class="kd">{cl.get("d", "")}</span></td>')
                else:
                    o.append('<td class="b"></td>')
        o.append("</tr>")
    o.append("</table>")
    if not show: o.append('<p class="noprint actions"><button onclick="qgCheckKak(this)">Check</button> <span class="msg"></span></p>')
    return "".join(o)

def check_kakuro(p):
    for key, cl in p["clues"].items():
        r, c = map(int, key.split(","))
        for t, total in cl.items():
            cells = []; rr, cc = r, c
            while True:
                rr, cc = (rr, cc + 1) if t == "a" else (rr + 1, cc)
                if rr >= p["h"] or cc >= p["w"] or not p["white"][rr][cc]: break
                cells.append(p["sol"][f"{rr},{cc}"])
            assert sum(cells) == total and len(set(cells)) == len(cells), (key, t)

def build_kakuro():
    path = os.path.join(ROOT, "data", "kakuro.json")
    if not os.path.exists(path): return
    data = json.load(open(path))
    for lv in data:
        for p in data[lv]: check_kakuro(p)
    first = data["easy"][0]
    cards = "".join(f'<a class="card" href="{BASE}/kakuro/{lv}/"><strong>{lv.title()} kakuro</strong><span>{len(data[lv])} puzzles</span></a>' for lv in ("easy", "hard"))
    sec = lambda p, t: f'<section class="puzzle"><h2>{t}</h2>{kakuro_html(p)}<details class="solution"><summary>Show answer</summary>{kakuro_html(p, True)}</details></section>'
    page("/kakuro/", "Free Printable Kakuro Puzzles with Answers", "Free printable kakuro (cross sums) puzzles with answers, easy and hard. Learn the magic sums and how to solve kakuro step by step. Print or play online.",
         C.KAKURO_HUB + f'<div class="cards noprint">{cards}</div>' + sec(first, "Try one now: an easy kakuro") + C.KAKURO_HOWTO + promo("numlogic") + sampler(), h1="Free Printable Kakuro")
    for lv, (title, desc, intro) in C.KAKURO_LEVEL.items():
        secs = "".join(sec(p, f"{lv.title()} kakuro #{i+1}") for i, p in enumerate(data[lv]))
        other = "hard" if lv == "easy" else "easy"
        page(f"/kakuro/{lv}/", title, desc, intro.replace("{base}", BASE) + secs + f'<p class="noprint">More: <a href="{BASE}/kakuro/{other}/">{other.title()} kakuro</a> · <a href="{BASE}/kakuro/#how-to-solve">How to solve kakuro</a></p>' + promo("numlogic"),
             crumbs=[("Kakuro", "/kakuro/")], h1=title.split(":")[0])

def build_seniors():
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "Printable Puzzles for Seniors: A Guide for Care Homes, Activity Coordinators and Families",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-17"}
    body = C.SENIORS.replace("{base}", BASE) + promo("ws") + promo("sudoku")
    page("/guides/puzzles-for-seniors/", "Printable Puzzles for Seniors: Activity Guide for Care Homes and Families",
         "Free printable puzzles for seniors and how to use them: choosing the right puzzle, making it easier to see, and running group puzzle sessions in care homes.",
         body, crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="Printable Puzzles for Seniors: An Activity Guide")

def build_classroom():
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "Printable Puzzles for the Classroom: Ideas by Age for Teachers",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-18"}
    page("/guides/puzzles-for-the-classroom/", "Printable Puzzles for the Classroom: Ideas by Age for Teachers",
         "Free printable classroom puzzles by age, from mazes for 5-year-olds to expert sudoku for teens: early finisher boxes, a logic lesson plan, and maths and literacy links.",
         C.CLASSROOM.replace("{base}", BASE) + promo("maze"), crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="Printable Puzzles for the Classroom")

def build_party():
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How to Host a Mystery Puzzle Party with Free Printable Whodunits",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-18"}
    page("/guides/mystery-puzzle-party/", "How to Host a Mystery Puzzle Party (Free Printable Whodunits)",
         "Host a murder-mystery style puzzle party with free printable whodunit logic puzzles: what you need, choosing cases, running rounds, scoring and variations.",
         C.PARTY.replace("{base}", BASE) + promo("logic_mystery"), crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="How to Host a Mystery Puzzle Party")

def build_fut_guide():
    ex = json.load(open(os.path.join(ROOT, "data", "fut_example.json")))
    def state(extra):
        q = dict(ex); q["givens"] = ex["givens"] + [[r, c, ex["sol"][r][c]] for r, c in extra]
        return f'<figure>{fut_html(q, False).split("<p class=")[0]}</figure>'
    s1 = [(2, 1), (2, 2)]
    s2 = s1 + [(0, 1), (1, 1), (3, 1)]
    s3 = s2 + [(2, 0), (3, 0), (2, 3), (0, 0)]
    body = f"""
<p>Futoshiki ("not equal" in Japanese) is a Latin square puzzle: every row and every column must contain each number exactly once, from 1 up to the size of the grid. What makes it special are the inequality signs between some neighbouring squares. The small end of each sign points to the smaller number. Those signs carry most of the information, and learning to read them in chains is the whole trick. This guide explains the core ideas, then solves a complete 4 by 4 puzzle step by step.</p>
<h2 id="ideas">Four ideas that solve most puzzles</h2>
<h3>1. Ends of the range</h3>
<p>A square that is smaller than any neighbour can never hold the largest number. A square that is larger than any neighbour can never hold 1. Cross those options off straight away.</p>
<h3>2. Chains</h3>
<p>Signs can link up across several squares: A &lt; B &lt; C. On a 4 by 4 grid, that means A is at most 2, C is at least 3, and B is 2 or 3. A chain of four squares on a 4 by 4 grid is fully determined: 1, 2, 3, 4. Chains can bend round corners, from a row into a column, and the logic still holds.</p>
<h3>3. Each number once per line</h3>
<p>Once a row or column has only a few numbers left, list them. If a sign says one of the two remaining squares is larger, you know which square gets which number.</p>
<h3>4. Pencil marks</h3>
<p>On 5 by 5 and 6 by 6 grids, write the possible numbers small in each square and erase them as you go, just like in sudoku. Two squares in a row that can only be 2 or 3 between them mean no other square in that row can be 2 or 3.</p>
<h2 id="example">A worked example</h2>
<p>Here is a 4 by 4 puzzle. Only one number is given, the 4 in row 2. Try it yourself first, then follow along.</p>
<figure>{fut_html(ex, False)}</figure>
<h3>Step 1: follow the long chain</h3>
<p>Look at column 2. Row 1 is less than row 2, which is less than row 3 (the signs point down the column). And the square in row 3, column 2 is less than its right-hand neighbour. That is a chain of four different squares, each larger than the one before, and on a 4 by 4 grid the largest square can be at most 4. Row 3, column 2 is therefore at most 3, and since two smaller squares sit below it in the chain, it is at least 3. So it is <strong>3</strong>, and its right-hand neighbour is <strong>4</strong>.</p>
{state(s1)}
<h3>Step 2: finish column 2</h3>
<p>The two squares above the 3 in column 2 are smaller and increasing, so they must be <strong>1</strong> and <strong>2</strong>, in that order. The last square in column 2 gets the remaining number, <strong>4</strong>.</p>
{state(s2)}
<h3>Step 3: row 3 and column 1</h3>
<p>Row 3 now has a 3 and a 4, so its other two squares are 1 and 2. In column 1, the bottom square is less than the square in row 3, so row 3, column 1 cannot be 1: it is <strong>2</strong>, which makes the last square of row 3 a <strong>1</strong>. The bottom of column 1 must be smaller than 2, so it is <strong>1</strong>. Column 1 already has a 4 (the given), a 2 and a 1, so the top square is <strong>3</strong>.</p>
{state(s3)}
<h3>Step 4: the last six squares</h3>
<p>Row 1 has 3 and 1, so it needs 2 and 4. Column 3 already has a 4 (in row 3), so row 1, column 3 is <strong>2</strong> and row 1, column 4 is <strong>4</strong>. Column 3 now needs 1 and 3 in rows 2 and 4. Row 4 already has a 1, so row 4 gets the <strong>3</strong> and row 2 the <strong>1</strong>. The last squares of rows 2 and 4 take whatever their rows still need: <strong>3</strong> and <strong>2</strong>.</p>
<figure>{fut_html(ex, True)}</figure>
<p>Notice how the whole puzzle opened up from one chain of signs. In bigger puzzles, look for the longest chains first.</p>
<h2 id="practice">Practise</h2>
<p>Our <a href="{BASE}/futoshiki/">futoshiki puzzles</a> come in 5 by 5 and 6 by 6, with answers and on-screen checking. If you enjoy futoshiki, try <a href="{BASE}/skyscrapers/">skyscrapers</a> and <a href="{BASE}/kakuro/">kakuro</a> next.</p>
""" + promo("numlogic")
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How to Solve Futoshiki: Rules, Strategies and a Worked Example",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-21"}
    page("/guides/how-to-solve-futoshiki/", "How to Solve Futoshiki: Strategies and a Worked Example",
         "Learn how to solve futoshiki puzzles: reading inequality chains, ends of the range, pencil marks, and a complete 4x4 puzzle solved step by step.",
         body, crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="How to Solve Futoshiki")

def build_sky_guide():
    ex = json.load(open(os.path.join(ROOT, "data", "sky_example.json")))
    def state(cells):
        q = dict(ex); q["givens"] = [[r, c, ex["sol"][r][c]] for r, c in cells]
        return f'<figure>{sky_html(q, False).split("<p class=")[0]}</figure>'
    s1 = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 3)]
    s2 = s1 + [(2, 1), (2, 2), (2, 3)]
    s3 = s2 + [(0, 1), (0, 2)]
    body = f"""
<p>A skyscraper puzzle is a city seen from above. Every square holds a building, and each row and each column contains one building of every height, from 1 up to the size of the grid. The numbers around the edge say how many buildings you can see when you stand at that spot and look along the row or column. A taller building hides every shorter building behind it. That single rule about hiding is what makes the puzzle work, and this guide shows you how to turn it into placements, ending with a complete 4 by 4 puzzle solved step by step.</p>
<h2 id="seeing">How counting works</h2>
<p>Take the row 2, 1, 4, 3 and look from the left. You see the 2. The 1 is shorter, so it hides behind the 2. The 4 is taller than anything before it, so you see it. The 3 hides behind the 4. That is 2 buildings, so the left clue would be 2. From the right you see the 3, then the 4, and the 1 and 2 are hidden: also 2. A building is visible exactly when it is taller than every building between it and you.</p>
<h2 id="ideas">Five ideas that solve most puzzles</h2>
<h3>1. A clue of 1</h3>
<p>If you can see only one building, the tallest one must be standing right in front of you, hiding everything else. Put the tallest height next to every 1.</p>
<h3>2. A clue equal to the grid size</h3>
<p>Seeing every building means each one is taller than the one before it. On a 4 by 4 grid, a clue of 4 fills the whole line: 1, 2, 3, 4, counting from the clue.</p>
<h3>3. How close the tallest building can stand</h3>
<p>A high clue pushes the tallest building away. With a clue of 3 on a 4 by 4 grid, you must see at least two buildings before the 4, so the 4 cannot be in the first two squares. In general, the square right next to a clue of k can hold at most n - k + 1, the next square at most one more, and so on. On a 4 by 4 grid, a 2 means the first square cannot be 4, and a 3 means the first square is at most 2 and the second at most 3.</p>
<h3>4. Each height once per line</h3>
<p>The rows and columns follow the same rule as sudoku without boxes. When a row already has three heights, the fourth is forced. When a height can only go in one square of a row or column, it goes there.</p>
<h3>5. Test the last few options</h3>
<p>Once a line has only two or three empty squares, write out the possible orders and count the visible buildings for each. Usually only one order matches the clue. On 5 by 5 and 6 by 6 grids, small pencil marks in each square keep this tidy.</p>
<h2 id="example">A worked example</h2>
<p>Here is a 4 by 4 puzzle with only four clues and no buildings given. Try it yourself first, then follow along. Rows count from the top, columns from the left.</p>
<figure>{sky_html(ex, False)}</figure>
<h3>Step 1: the 4 and the 1</h3>
<p>The clue above column 1 is 4, so you see every building in that column: from the top down it must be <strong>1, 2, 3, 4</strong>. The clue above column 4 is 1, so the tallest building stands right under it: row 1, column 4 is <strong>4</strong>.</p>
{state(s1)}
<h3>Step 2: row 3</h3>
<p>Row 3 already has a 3 in column 1, so it needs 1, 2 and 4. Its right-hand clue is 3. That clue keeps the 4 out of the last two squares of the row (idea 3), so the <strong>4</strong> goes in column 2. Looking from the right, you now see the square in column 4, maybe the one in column 3, and then the 4, which hides the 3 behind it. To see three buildings, column 3 must be taller than column 4, so column 3 is <strong>2</strong> and column 4 is <strong>1</strong>.</p>
{state(s2)}
<h3>Step 3: row 1</h3>
<p>Row 1 has a 1 and a 4, so the middle squares hold 2 and 3. Column 3 already has a 2 (in row 3), so row 1, column 3 is <strong>3</strong> and row 1, column 2 is <strong>2</strong>. Check the clue above column 3: looking down, you see the 3, and the 4 further down will be the second visible building. That fits the clue of 2.</p>
{state(s3)}
<h3>Step 4: the last four squares</h3>
<p>Column 4 has 4 and 1, so rows 2 and 4 need 2 and 3. Row 2 already has a 2 in column 1, so row 2, column 4 is <strong>3</strong> and row 4, column 4 is <strong>2</strong>. Row 2 now has 2 and 3, so its middle squares are 1 and 4. Column 2 already has a 4 (in row 3), so row 2, column 2 is <strong>1</strong> and row 2, column 3 is <strong>4</strong>. Row 4 has 4 and 2 and needs 1 and 3; column 2 is still missing its 3, so row 4, column 2 is <strong>3</strong> and row 4, column 3 is <strong>1</strong>.</p>
<figure>{sky_html(ex, True)}</figure>
<p>Four clues were enough because each one did a different job: the 4 filled a whole column, the 1 placed a single tall building, the 3 decided the order in a row, and the 2 was the final check. In bigger puzzles, start with the 1s and the highest clues, then work along the lines with the fewest empty squares.</p>
<h2 id="practice">Practise</h2>
<p>Our <a href="{BASE}/skyscrapers/">skyscraper puzzles</a> come in 5 by 5 and 6 by 6, with answers and on-screen checking. If you enjoy them, try <a href="{BASE}/futoshiki/">futoshiki</a> (and its <a href="{BASE}/guides/how-to-solve-futoshiki/">strategy guide</a>) or <a href="{BASE}/kakuro/">kakuro</a> next.</p>
""" + promo("numlogic")
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How to Solve Skyscraper Puzzles: Rules, Strategies and a Worked Example",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-21"}
    page("/guides/how-to-solve-skyscrapers/", "How to Solve Skyscraper Puzzles: Strategies and a Worked Example",
         "Learn how to solve skyscraper puzzles: what the edge clues mean, where the tallest building can stand, and a complete 4x4 puzzle solved step by step.",
         body, crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="How to Solve Skyscraper Puzzles")

def build_column():
    body = f"""<p>We make ready-to-print puzzle pages for local newspapers, community magazines and newsletters. Each page is original work, checked by computer, and delivered as a print-ready PDF with the answers to the previous issue included.</p>
<h2>What a page contains</h2>
<ul>
<li>Two sudokus, one easy and one harder, each with exactly one solution.</li>
<li>A word search themed on your own area: street names, parks, landmarks and local events.</li>
<li>A seasonal word scramble.</li>
<li>The answers to the previous issue, so readers can check their work.</li>
</ul>
<p>Pages come in A4 and other common sizes, as a full page or a smaller panel, weekly or monthly.</p>
<h2>See a sample</h2>
<p><a class="btn" href="{BASE}/column/puzzle-page-sample.pdf">Download the sample puzzle page (PDF, one A4 page)</a></p>
<h2>Get in touch</h2>
<p>For terms, sizes and a free trial issue, email <a href="mailto:quietgridpuzzles@gmail.com">quietgridpuzzles@gmail.com</a>. Tell us the name of your publication, how often it comes out and the space you have.</p>"""
    page("/column/", "Puzzle Pages for Local Papers and Newsletters", "Ready-to-print puzzle pages for local newspapers, community magazines and newsletters: sudoku, a local word search and a scramble, with answers. Free sample PDF.",
         body, printable=False, h1="Puzzle Pages for Local Papers and Newsletters")

def build_guides():
    pool = json.load(open(os.path.join(ROOT, "data", "sudoku_graded.json")))
    allp = [p for v in pool.values() for p in v]
    body = ('<p>Sudoku looks like a numbers game, but it is really a game of elimination. This guide takes you from the very first technique to the X-wing, '
            'one step at a time. Every diagram is a real moment from one of our puzzles, captured by our solver as it worked through the grid the way a person would.</p>'
            '<p>Squares are named by row and column: <strong>R3C7</strong> means row 3, column 7. Rows count from the top, columns from the left.</p>'
            '<nav class="toc noprint"><strong>Contents</strong><ol>' + "".join(f'<li><a href="#{slug(h[3:] if h[0].isdigit() else h)}">{E(h)}</a></li>' for _, h, _, _ in GS.SECTIONS) + '</ol></nav>')
    for tech, head, cands, text in GS.SECTIONS:
        anchor = slug(head[3:] if head[0].isdigit() else head)
        body += f'<h2 id="{anchor}">{E(head)}</h2>{text}'
        if tech:
            srcs = [tech] if tech in pool else None
            ex = GS.find(pool, tech, sources=srcs) if srcs else None
            if ex is None:
                for p in allp:
                    ex = DG.capture(p["grid"], tech)
                    if ex: break
            if ex:
                body += f'<figure>{DG.svg(ex, cands)}<figcaption>{E(GS.caption(ex))}</figcaption></figure>'
    body += GS.OUTRO
    body += (f'<h2>Practice puzzles</h2><p>Put each technique to work: <a href="{BASE}/sudoku/easy/">easy</a> and <a href="{BASE}/sudoku/medium/">medium</a> puzzles need only singles; '
             f'<a href="{BASE}/sudoku/hard/">hard</a> puzzles need pointing pairs or pairs; <a href="{BASE}/sudoku/expert/">expert</a> puzzles need an X-wing, swordfish or triple'
             + (f'; and our <a href="{BASE}/sudoku/x-wing/">X-wing practice set</a> needs exactly that.' if os.path.exists(os.path.join(OUT, "sudoku", "x-wing")) else ".") + "</p>")
    body += promo("sudoku")
    art = {"@context": "https://schema.org", "@type": "Article", "headline": "How to Solve Sudoku: An Illustrated Guide from Beginner to X-Wing",
           "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "datePublished": "2026-12-13"}
    page("/guides/how-to-solve-sudoku/", "How to Solve Sudoku: Illustrated Guide from Beginner to X-Wing",
         "Learn to solve sudoku step by step: hidden singles, pencil marks, pointing pairs, naked pairs, hidden pairs, X-wing and swordfish, each shown on a real puzzle.",
         body, crumbs=[("Guides", "/guides/")], printable=False, jsonld=[art], h1="How to Solve Sudoku: From First Steps to the X-Wing")
    guides = [("How to solve sudoku", "/guides/how-to-solve-sudoku/", "Every technique from hidden singles to the swordfish, with diagrams from real puzzles."),
              ("How to solve logic grid puzzles", "/guides/how-to-solve-logic-grid-puzzles/", "A complete worked example plus every type of clue explained."),
              ("How to solve nonograms", "/nonograms/#how-to-solve", "The overlap method and a line-by-line routine."), ("How to solve cryptograms", "/cryptograms/#how-to-solve", "Six tricks for cracking substitution codes."),
              ("Puzzles for seniors", "/guides/puzzles-for-seniors/", "Choosing puzzles, large print tips and group sessions for care homes and families."),
              ("Puzzles for the classroom", "/guides/puzzles-for-the-classroom/", "Puzzles by age, an early finisher box and a logic lesson plan."),
              ("Host a mystery puzzle party", "/guides/mystery-puzzle-party/", "Run a whodunit evening with printable mystery logic puzzles."),
              ("How to solve futoshiki", "/guides/how-to-solve-futoshiki/", "Inequality chains and a complete worked example."),
              ("How to solve skyscrapers", "/guides/how-to-solve-skyscrapers/", "What the edge clues mean and a full puzzle solved step by step."),
              ("How to solve murder mystery sudoku", "/guides/how-to-solve-murder-mystery-sudoku/", "The rules of floor-plan whodunits and a full case solved with pictures.")]
    page("/guides/", "Puzzle Guides: How to Solve Sudoku, Logic Puzzles and More", "Illustrated, step-by-step guides to solving sudoku, logic grid puzzles and other puzzles, from beginner to expert.",
         "<p>Step-by-step guides written around real puzzles from this site.</p>" + '<div class="cards">' + "".join(f'<a class="card" href="{BASE}{u}"><strong>{E(t)}</strong><span>{E(d)}</span></a>' for t, u, d in guides) + "</div>"
         + f'<p>The <a href="{BASE}/logic-puzzles/">logic grid</a>, <a href="{BASE}/futoshiki/">futoshiki</a> and <a href="{BASE}/skyscrapers/">skyscrapers</a> pages each include rules and tips too.</p>',
         printable=False, h1="Puzzle Guides")

def build_kids_logic():
    ps = json.load(open(os.path.join(ROOT, "data", "kids_logic.json")))
    for p in ps: p["level"] = "ages 7+"
    secs = "".join(logic_html(p, i + 1) for i, p in enumerate(ps))
    body = f"""<p>Logic grid puzzles are wonderful for children: no maths, no spelling tests, just careful reading and thinking. These eight puzzles are made for beginners of about seven and up. Each has <strong>three children and two things to match</strong>, between three and five short clues, and one answer that can be reached by logic alone. Answers are under every puzzle.</p>
<h2>How to use the grid</h2>
<ol>
<li>Read a clue. If it says something is <strong>true</strong> ("Uma had a pet with a green collar"), put a tick in that square.</li>
<li>A tick means nobody else can have that thing, so put a <strong>cross</strong> in the other squares of that row and that column.</li>
<li>If a clue says something is <strong>not</strong> true ("Dev did not bring the rabbit"), put a cross in that square.</li>
<li>When a row has crosses in every square but one, the last square must be a tick.</li>
<li>Clues that link two things ("The child on the red team won the sack race") let you copy ticks and crosses between the parts of the grid. Ask: if I know this about the team, what do I know about the race?</li>
</ol>
<p>Younger children can solve these with a grown-up reading the clues aloud. Older children can race each other, or try our <a href="{BASE}/logic-puzzles/easy/">easy logic puzzles</a> next, which have four people and more clues.</p>
{secs}
<h2>Tips for parents and teachers</h2>
<ul>
<li><strong>Use a pencil</strong> so wrong ticks can be rubbed out. Mistakes are how children learn to check their reasoning.</li>
<li><strong>Ask "how do you know?"</strong> Explaining a step out loud is the real skill these puzzles build.</li>
<li><strong>In class</strong>, solve the first puzzle together on the board, then hand out the rest. Our <a href="{BASE}/guides/puzzles-for-the-classroom/">puzzles for the classroom guide</a> has a full logic lesson plan.</li>
</ul>
<p>More for children: <a href="{BASE}/sudoku/kids/">sudoku for kids</a> · <a href="{BASE}/mazes/easy/">easy mazes</a> · <a href="{BASE}/word-search/pets/">pets word search</a></p>""" + promo("maze")
    page("/logic-puzzles/kids/", "Logic Puzzles for Kids Printable: Free Easy Logic Grids with Answers",
         "Free printable logic puzzles for kids aged 7 and up: eight easy logic grids with three children, short clues, a how-to and answers. Great for class and home.",
         body, crumbs=[("Logic Puzzles", "/logic-puzzles/")], h1="Logic Puzzles for Kids")

FREE_PDF = f"""<aside class="freepdf noprint"><h2>Free PDF: 10 logic grid puzzles with answers</h2>
<p>3 easy, 4 medium and 3 hard puzzles, plus one giant five-category grid from <em>Logic Grid Puzzles for Adults, Volume 3</em>. 15 pages, US Letter (prints fine on A4), a how-to page and all the answers at the back. No sign-up, no email.</p>
<p><a class="btn" href="{BASE}/downloads/free-logic-grid-puzzles.pdf" download>Download the free PDF</a></p></aside>"""

def build_logic(lib):
    cards = "".join(f'<a class="card" href="{BASE}/logic-puzzles/{lv}/"><strong>{lv.title()} logic puzzles</strong><span>{len(lib["logic"][lv])} free puzzles</span></a>' for lv in lib["logic"])
    cards += f'<a class="card" href="{BASE}/mystery-logic-puzzles/"><strong>Mystery whodunits</strong><span>{len(lib["mystery"])} free puzzles</span></a>'
    cards += f'<a class="card" href="{BASE}/murder-mystery-sudoku/"><strong>Murder mystery sudoku</strong><span>Floor-plan whodunits</span></a>'
    cards += f'<a class="card" href="{BASE}/logic-puzzles/kids/"><strong>Logic puzzles for kids</strong><span>8 starter puzzles, ages 7+</span></a>'
    hub = json.load(open(os.path.join(ROOT, "data", "hub_logic.json")))
    secs = "".join(logic_html(p, f"Free logic puzzle {i+1}") for i, p in enumerate(hub))
    body = C.LOGIC_HUB + FREE_PDF + f'<div class="cards noprint">{cards}</div>' + '<h2>Three puzzles to start with</h2><p>One easy, one medium and one hard puzzle. Each prints on its own page with the answer on a separate page.</p>' + secs + C.LOGIC_TIPS + f'<p>Want to see it done? Our <a href="{BASE}/guides/how-to-solve-logic-grid-puzzles/">step-by-step logic puzzle guide</a> solves an easy puzzle with a diagram at every step.</p>' + promo("logic") + sampler()
    page("/logic-puzzles/", "Printable Logic Puzzles for Adults: Free PDF with Answers", "Free printable logic grid puzzles for adults: a free PDF of 10 puzzles with answers, plus easy, medium and hard grids to print. Original puzzles, no sign-up.",
         body, h1="Printable Logic Puzzles for Adults")
    for lv, (title, desc, intro) in C.LOGIC_LEVEL.items():
        secs = "".join(logic_html(p, i+1) for i, p in enumerate(lib["logic"][lv]))
        others = " · ".join(f'<a href="{BASE}/logic-puzzles/{o}/">{o.title()}</a>' for o in lib["logic"] if o != lv)
        pdf = f'<p class="noprint freeline">Want them all in one file? <a href="{BASE}/downloads/free-logic-grid-puzzles.pdf" download>Download 10 free logic grid puzzles as a PDF</a> (with answers, no sign-up).</p>' if lv == "easy" else ""
        page(f"/logic-puzzles/{lv}/", title, desc, intro + pdf + secs + f'<p class="noprint">More logic puzzles: {others} · <a href="{BASE}/mystery-logic-puzzles/">Mystery whodunits</a></p>' + promo({"easy": "logic_easy"}.get(lv, "logic_hard")),
             crumbs=[("Logic Puzzles", "/logic-puzzles/")], h1=title.replace(" with Answers", ""))
    title, desc, intro = C.MYSTERY
    secs = "".join(logic_html(p, i+1, mystery=True) for i, p in enumerate(lib["mystery"]))
    intro += f'<p>Hosting a game night? See <a href="{BASE}/guides/mystery-puzzle-party/">how to run a mystery puzzle party</a> with these cases.</p>'
    page("/mystery-logic-puzzles/", title, desc, intro + secs + C.LOGIC_TIPS + promo("logic_mystery"), crumbs=[("Logic Puzzles", "/logic-puzzles/")], h1="Printable Mystery Logic Puzzles")

def build_lp_hub():
    data = json.load(open(os.path.join(ROOT, "data", "lp_logic.json")))
    secs = "".join(f'<div class="lp">{logic_html(p, f"Large print logic puzzle {i+1}")}</div>' for i, p in enumerate(data))
    cards = "".join(f'<a class="card" href="{BASE}{u}"><strong>{t}</strong><span>{d}</span></a>' for t, u, d in [
        ("Large print sudoku", "/sudoku/large-print/", "One big grid per page, easy and medium"),
        ("Large print word search", "/word-search/large-print/", "Extra-big letters, words only across or down"),
        ("Easy mazes", "/mazes/easy/", "Wide paths, bold lines"),
        ("Word ladders", "/word-ladders/", "Change one letter at a time")])
    body = f"""<p>Puzzles that are kind to the eyes: big type, plenty of white space and nothing crammed into the corners. Everything here is free to print, comes with the answers, and was checked by computer so every puzzle has exactly one solution. Below you will find our large print sudoku and word searches, and a new set of six large print logic puzzles.</p>
<div class="cards noprint">{cards}</div>
<h2>Large print logic puzzles</h2>
<p>Each puzzle has four people and three things to match, with five to seven short clues. The clues and the solving grid are printed in large type, and the grid has big squares for crosses and dots. These are a good first step into logic puzzles: no maths, no tricks, just careful reading. Use the grid to mark an X where a clue rules a match out and a dot where you know a match is true. New to them? Our <a href="{BASE}/guides/how-to-solve-logic-grid-puzzles/">logic grid guide</a> walks through one step by step.</p>
{secs}
<h2>Making puzzles easier to see</h2>
<ul>
<li><strong>Print at 100%.</strong> In the print window choose "actual size" rather than "fit to page", so the type stays big.</li>
<li><strong>Use good light.</strong> A lamp over the shoulder helps more than anything else.</li>
<li><strong>Use a soft pencil or a felt-tip pen.</strong> Dark marks are easier to see than a hard pencil.</li>
<li><strong>One puzzle per page.</strong> Every puzzle here prints on its own sheet, so there is nothing else to distract the eye.</li>
</ul>
<p>Running a group in a care home or a memory café? Our <a href="{BASE}/guides/puzzles-for-seniors/">guide to puzzles for seniors</a> has ideas for choosing puzzles and running a session.</p>
""" + promo("sudoku") + promo("ws")
    page("/large-print-puzzles/", "Large Print Puzzles for Seniors: Free Printable Sudoku, Word Search and Logic Puzzles",
         "Free large print puzzles to print for seniors and anyone who likes big type: large print sudoku, word searches and six new large print logic puzzles, all with answers.",
         body, h1="Large Print Puzzles for Seniors")

def build_ws_large():
    data = json.load(open(os.path.join(ROOT, "data", "ws_large.json")))
    secs = "".join(f'<section class="puzzle"><h2>{E(p["theme"])} <span class="lvl">large print</span></h2>{ws_html(p, lp=True)}'
                   f'<details class="solution"><summary>Show answer</summary>{ws_html(p, True)}</details></section>' for p in data)
    themes = ", ".join(p["theme"].lower() for p in data[:-1]) + " and " + data[-1]["theme"].lower()
    body = f"""<p>These word searches are made to be easy on the eyes. Each one uses a small 12 by 12 grid printed in extra-large bold letters, about twice the size of a normal puzzle book, with wide spacing so the rows do not run together. The word list is printed just as large, right under the grid.</p>
<p>To keep them relaxing, every word reads in only two directions: <strong>left to right</strong> along a row, or <strong>top to bottom</strong> down a column. Nothing is backwards and nothing is diagonal. There are eight themes chosen to spark a conversation: {E(themes)}. Two-word names such as ice cream are written as one word in the grid.</p>
<p class="noprint">Each puzzle prints on its own page. Use the Print button and choose "Print with answers" if you want the answer pages too. Running a group session? Read our <a href="{BASE}/guides/puzzles-for-seniors/">guide to puzzles for seniors</a>.</p>
{secs}
<h2>Tips for low-vision solvers</h2>
<ul>
<li><strong>Print, don't squint.</strong> On paper you can bring the page as close as you like. Print at 100% (not "fit to page") to keep the letters at full size.</li>
<li><strong>Use a ruler or a strip of card.</strong> Slide it down the grid one row at a time so your eye stays on one line.</li>
<li><strong>Hunt for the first letter.</strong> Pick a word, find every copy of its first letter, then check the letter to the right and the letter below.</li>
<li><strong>Use a thick pen or highlighter</strong> to ring each word, and tick it off the list so you can see your progress.</li>
<li><strong>Good light matters</strong> more than anything else: a lamp over your shoulder beats a dim room every time.</li>
</ul>
<p>More large print puzzles: <a href="{BASE}/large-print-puzzles/">all large print puzzles, including easy logic puzzles</a> · <a href="{BASE}/sudoku/large-print/">large print sudoku</a> · <a href="{BASE}/word-search/">all word search themes</a> (these use bigger grids and more directions).</p>""" + promo("ws")
    page("/word-search/large-print/", "Large Print Word Search Printable: Free Puzzles for Seniors",
         "Free large print word search printables: extra-big letters on a 12x12 grid, words only across or down, eight themes for seniors, answers included.",
         body, crumbs=[("Word Search", "/word-search/")], h1="Large Print Word Search Printables")

def ladder_html(p, solved=False):
    path = p["path"]; clues = p.get("clues"); rows = []
    for i, w in enumerate(path):
        end = i in (0, len(path) - 1)
        cells = "".join(f'<td class="{"g" if end else ("s" if solved else "")}">{ch.upper() if end or solved else ""}</td>' for ch in w)
        clue = f'<td class="lc">{E(clues[i-1])}</td>' if clues and not end else ('<td class="lc"></td>' if clues else "")
        rows.append(f"<tr>{cells}{clue}</tr>")
    return f'<table class="ladder{" small" if solved else ""}">' + "".join(rows) + "</table>"

def xw_html(p, solved=False):
    nums = {(e["r"], e["c"]): e["n"] for e in p["entries"]}; rows = []
    for r in range(p["h"]):
        tds = []
        for c in range(p["w"]):
            ch = p["grid"][r][c]
            if not ch: tds.append('<td class="x"></td>'); continue
            n = f'<span class="xn">{nums[(r, c)]}</span>' if (r, c) in nums else ""
            inner = ch if solved else f'<input maxlength="1" data-a="{ch}" aria-label="row {r+1} column {c+1}">'
            tds.append(f"<td>{n}{inner}</td>")
        rows.append("<tr>" + "".join(tds) + "</tr>")
    t = f'<table class="xw{" small" if solved else ""}">' + "".join(rows) + "</table>"
    if solved: return t
    def lst(d): return "".join(f'<li value="{e["n"]}">{E(e["clue"])} <span class="small">({len(e["word"])})</span></li>' for e in p["entries"] if e["dir"] == d)
    return (t + f'<div class="xwclues"><div><h3>Across</h3><ol>{lst("A")}</ol></div><div><h3>Down</h3><ol>{lst("D")}</ol></div></div>'
            '<p class="noprint actions"><button onclick="qgCheckXw(this)">Check</button> <span class="msg"></span></p>')

def build_crosswords():
    d = json.load(open(os.path.join(ROOT, "data", "crosswords.json")))
    secs = "".join(f'<section class="puzzle"><h2>{E(p["theme"])} crossword <span class="lvl">{len(p["entries"])} words</span></h2>{xw_html(p)}'
                   f'<details class="solution"><summary>Show answer</summary>{xw_html(p, True)}</details></section>' for p in d)
    body = f"""<p>Six small crosswords for children of about six to ten, each on a theme they know: animals, food, the weather, school, the body and the seaside. The clues are short and friendly, and the number in brackets tells you how many letters the answer has. Every puzzle comes with its answer.</p>
<p class="noprint">Print the page (each crossword goes on its own sheet), or type the letters straight into the squares and press Check.</p>
<h2>How to do a crossword</h2>
<ul>
<li>Each clue has a number. Find the same number in the grid: that is where the answer starts.</li>
<li><strong>Across</strong> answers go from left to right. <strong>Down</strong> answers go from top to bottom.</li>
<li>Where two answers cross, they share a letter. If you are stuck on one clue, solve the one that crosses it first.</li>
<li>Count the letters: the number in brackets after each clue must match the squares.</li>
</ul>
{secs}
<p>More for children: <a href="{BASE}/word-ladders/#easy">word ladders with clues</a> · <a href="{BASE}/sudoku/kids/">sudoku for kids</a> · <a href="{BASE}/logic-puzzles/kids/">logic puzzles for kids</a> · <a href="{BASE}/word-search/">word searches</a></p>""" + promo("maze")
    page("/crosswords/kids/", "Crosswords for Kids Printable: Free Easy Crossword Puzzles with Answers",
         "Free printable crosswords for kids aged 6 to 10: six easy themed crosswords (animals, food, weather, school, body, seaside) with simple clues and answers.",
         body, h1="Easy Crosswords for Kids")

def build_ladders():
    d = json.load(open(os.path.join(ROOT, "data", "ladders.json")))
    def secs(lst, lv, start):
        return "".join(f'<section class="puzzle"><h2>{E(p["path"][0].upper())} to {E(p["path"][-1].upper())} <span class="lvl">{lv}, {len(p["path"]) - 2} steps</span></h2>'
                       f'{ladder_html(p)}<details class="solution"><summary>Show answer</summary>{ladder_html(p, True)}</details></section>' for p in lst)
    body = f"""<p>A word ladder turns one word into another, one letter at a time. Lewis Carroll invented the game around Christmas 1877 and called it Doublets; his best-known example turns HEAD into TAIL (you will find our own route for that one below). The rules are simple:</p>
<ul>
<li>Change <strong>exactly one letter</strong> on each step. Keep the other letters where they are.</li>
<li>Every step must be a <strong>real word</strong>.</li>
<li>Fill every rung of the ladder to reach the bottom word.</li>
</ul>
<p>Example: COLD, CORD, CARD, WARD, WARM. Each word differs from the one before by a single letter.</p>
<p class="noprint">Jump to: <a href="#easy">easy ladders with clues</a> · <a href="#medium">medium (4 letters)</a> · <a href="#hard">hard (5 letters)</a> · <a href="#tips">tips</a></p>
<h2 id="easy">Easy word ladders with clues (ages 7+)</h2>
<p>Three-letter words, and a clue beside each rung. A good first step into the game for children.</p>
{secs(d["easy"], "easy", 1)}
<h2 id="medium">Medium word ladders</h2>
<p>Four-letter words with no clues. The number of empty rungs tells you how many steps you need. Our answers use common words; if you find another route of the same length with real words, it counts.</p>
{secs(d["medium"], "medium", 1)}
<h2 id="hard">Hard word ladders</h2>
<p>Five-letter words, where fewer words are only one letter apart, so you have to plan ahead. The last one is a long climb.</p>
{secs(d["hard"], "hard", 1)}
<h2 id="tips">Tips for solving word ladders</h2>
<ul>
<li><strong>Compare the two ends.</strong> Letters that are already the same in both words can often stay put all the way down.</li>
<li><strong>Work from both ends.</strong> Write possible words under the top word and above the bottom word, and look for where they meet.</li>
<li><strong>Vowels are the hinges.</strong> Changing a vowel (CAT, CUT) usually opens more doors than changing a consonant.</li>
<li><strong>Allow a detour.</strong> Sometimes you must change a letter that is already right and change it back later.</li>
</ul>
<p>More word puzzles: <a href="{BASE}/word-search/">word searches</a> · <a href="{BASE}/cryptograms/">cryptograms</a> · <a href="{BASE}/holidays/">holiday word scrambles</a></p>""" + sampler()
    page("/word-ladders/", "Word Ladders Printable: Free Word Ladder Puzzles with Answers",
         "Free printable word ladder puzzles with answers: easy 3-letter ladders with clues for kids, 4-letter and 5-letter ladders for adults, plus solving tips.",
         body, h1="Printable Word Ladders")

def build_ws(lib):
    cards = "".join(f'<a class="card" href="{BASE}/word-search/{slug(t)}/"><strong>{E(t.replace("Valentines", "Valentine's").replace("Patricks", "Patrick's").replace("Mothers", "Mother's"))}</strong><span>2 free puzzles</span></a>' for t in lib["wordsearch"])
    page("/word-search/", "Free Printable Word Search Puzzles with Answers", "Free printable word searches by theme: Christmas, winter, Halloween, animals, gardens and more. Large clear letters, two levels, answers included.",
         C.WS_HUB + f'<div class="cards noprint"><a class="card" href="{BASE}/word-search/large-print/"><strong>Large print word search</strong><span>8 extra-big puzzles</span></a>{cards}</div>' + f'<p class="noprint">Like word games? Try our <a href="{BASE}/word-ladders/">word ladders</a>: change one letter at a time.</p>' + promo("ws") + sampler(), h1="Free Printable Word Searches")
    for t, (easy, hard) in lib["wordsearch"].items():
        nice = t.replace("Valentines", "Valentine's").replace("Patricks", "Patrick's").replace("Mothers", "Mother's")
        intro = f"<p>{E(C.WS_THEMES[t])}</p><p>Below are two {E(nice.lower() if t not in ('Christmas','Easter','Halloween','Thanksgiving','New Year','Valentines Day','St Patricks Day','Mothers Day','Books of the Bible','American States') else nice)} word searches: the first has words running only forward, down and diagonally down, the second hides words in all eight directions. Answers are under each puzzle.</p>"
        secs = (f'<section class="puzzle"><h2>{E(nice)} word search (gentle)</h2>{ws_html(easy)}<details class="solution"><summary>Show answer</summary>{ws_html(easy, True)}</details></section>'
                f'<section class="puzzle"><h2>{E(nice)} word search (challenging)</h2>{ws_html(hard)}<details class="solution"><summary>Show answer</summary>{ws_html(hard, True)}</details></section>')
        rel = [x for x in lib["wordsearch"] if x != t]
        i = list(lib["wordsearch"]).index(t)
        more = " · ".join(f'<a href="{BASE}/word-search/{slug(x)}/">{E(x.replace("Valentines", "Valentine's").replace("Patricks", "Patrick's").replace("Mothers", "Mother's"))}</a>' for x in (rel[i:] + rel[:i])[:6])
        page(f"/word-search/{slug(t)}/", f"{nice} Word Search Printable (Free, with Answers)",
             f"Free printable {nice.lower()} word search puzzles with answers: one gentle, one challenging. Large clear letters, one puzzle per page.",
             intro + secs + f'<p class="noprint">More word searches: {more} · <a href="{BASE}/word-search/">All themes</a></p>' + promo("ws"),
             crumbs=[("Word Search", "/word-search/")], h1=f"{nice} Word Search Printable")

def build_mazes(lib):
    cards = "".join(f'<a class="card" href="{BASE}/mazes/{lv}/"><strong>{lv.title()} mazes</strong><span>{len(lib["maze"][lv])} free mazes</span></a>' for lv in lib["maze"])
    m0 = lib["maze"]["easy"][0]
    page("/mazes/", "Free Printable Mazes for Kids with Answers", "Free printable mazes for kids in easy, medium and hard, one per page with answer keys. Bold lines, great for ages 4 to 10.",
         C.MAZE_HUB.replace("{base}", BASE) + f'<div class="cards noprint">{cards}</div><section class="puzzle"><h2>Try one: easy maze</h2>{maze_svg(m0)}<details class="solution"><summary>Show answer</summary>{maze_svg(m0, True, 18)}</details></section>' + promo("maze") + sampler(),
         h1="Free Printable Mazes for Kids")
    for lv, (title, desc, intro) in C.MAZE_LEVEL.items():
        secs = "".join(f'<section class="puzzle"><h2>{lv.title()} maze #{i+1}</h2>{maze_svg(m)}<details class="solution"><summary>Show answer</summary>{maze_svg(m, True, 14)}</details></section>' for i, m in enumerate(lib["maze"][lv]))
        others = " · ".join(f'<a href="{BASE}/mazes/{o}/">{o.title()}</a>' for o in lib["maze"] if o != lv)
        page(f"/mazes/{lv}/", title, desc, intro + secs + f'<p class="noprint">More mazes: {others}</p>' + promo("maze"), crumbs=[("Mazes", "/mazes/")], h1=title.split(":")[0])

def build_numlogic(lib):
    for key, (title, desc, intro), fn in (("futoshiki", C.FUTOSHIKI, fut_html), ("skyscrapers", C.SKYSCRAPERS, sky_html)):
        secs = "".join(f'<section class="puzzle"><h2>{key.title()} #{i+1} <span class="lvl">{p["n"]}x{p["n"]}</span></h2>{fn(p)}<details class="solution"><summary>Show answer</summary>{fn(p, True)}</details></section>'
                       for i, p in enumerate(lib[key]))
        page(f"/{key}/", title, desc, intro.replace("{base}", BASE) + secs + promo("numlogic") + sampler(), h1=title.split(":")[0])

def build_weekly():
    files = sorted(glob.glob(os.path.join(ROOT, "data", "weekly", "*.json")))
    if not files: return
    weeks = [json.load(open(f)) for f in files]
    def nice(w):
        m = datetime.date.fromisoformat(w["monday"]); e = m + datetime.timedelta(days=6)
        return f'{m.strftime("%-d %B")} to {e.strftime("%-d %B %Y")}'
    def sec(title, inner, ans, tag=""):
        return f'<section class="puzzle"><h2>{title}{tag}</h2>{inner}<details class="solution"><summary>Show answer</summary>{ans}</details></section>'
    def body(w):
        o = f'<p class="date">Week of {nice(w)}</p>'
        o += sec("1. Sudoku", sudoku_html(w["sudoku_medium"], pid="wm"), sudoku_sol_html(w["sudoku_medium"]), ' <span class="lvl">medium</span>')
        o += sec("2. Sudoku", sudoku_html(w["sudoku_hard"], pid="wh"), sudoku_sol_html(w["sudoku_hard"]) + techline(w["sudoku_hard"]), ' <span class="lvl">hard</span>')
        o += logic_html(w["logic"], "3. Logic puzzle")
        o += sec(f'4. Word search: {E(w["wordsearch"]["theme"])}', ws_html(w["wordsearch"]), ws_html(w["wordsearch"], True))
        o += sec("5. Futoshiki", '<p class="small">Fill each row and column with 1 to 5. The signs show which neighbour is larger.</p>' + fut_html(w["futoshiki"]), fut_html(w["futoshiki"], True), ' <span class="lvl">5x5</span>')
        o += sec("6. Skyscrapers", '<p class="small">Fill each row and column with heights 1 to 5. Edge numbers say how many buildings you can see from that side.</p>' + sky_html(w["skyscrapers"]), sky_html(w["skyscrapers"], True), ' <span class="lvl">5x5</span>')
        o += sec("7. Nonogram", '<p class="small">Shade squares so each row and column matches its numbers, in order. This one makes an abstract pattern rather than a picture.</p>' + nono_html(w["nonogram"]), nono_html(w["nonogram"], True), ' <span class="lvl">10x10</span>')
        o += sec("8. Maze", maze_svg(w["maze"]), maze_svg(w["maze"], True, 14))
        return o
    cur = weeks[-1]
    arch = "".join(f'<li><a href="{BASE}/weekly/{w["week"]}/">Week of {nice(w)}</a></li>' for w in reversed(weeks[:-1]))
    intro = (f"<p>One printable puzzle pack a week, with eight different kinds of puzzle so there is something for everyone at the table: two sudokus (medium and hard), "
             f"a logic grid, a word search, a futoshiki, a skyscraper puzzle, a nonogram and a maze. All are new, made for this pack, and come with answers.</p>"
             f'<p class="noprint">Press <strong>Print puzzles</strong> to print the whole pack, one puzzle per page (8 pages), or <strong>Print with answers</strong> to add the answers. '
             f'A new pack appears every Monday. Want something every day? See the <a href="{BASE}/daily/">daily puzzles</a>.</p>')
    page("/weekly/", "Weekly Printable Puzzle Pack: 8 Free Puzzles with Answers", "A free printable puzzle pack every week: sudoku, logic grid, word search, futoshiki, skyscrapers, nonogram and maze, one per page, with answers.",
         intro + body(cur) + (f'<h2 class="noprint">Previous packs</h2><ul class="noprint">{arch}</ul>' if arch else "") + promo("sudoku") + sampler(), h1="This Week's Puzzle Pack")
    for w in weeks[:-1]:
        page(f'/weekly/{w["week"]}/', f'Puzzle Pack: Week of {nice(w)}', f'Printable puzzle pack for the week of {nice(w)}: eight puzzles with answers.',
             body(w) + f'<p class="noprint"><a href="{BASE}/weekly/">This week\'s pack</a></p>', crumbs=[("Weekly pack", "/weekly/")], noindex=True)

def build_daily():
    files = sorted(glob.glob(os.path.join(ROOT, "data", "daily", "*.json")))
    if not files: return None
    days = [json.load(open(f)) for f in files]
    def daybody(d):
        dt = datetime.date.fromisoformat(d["date"]); nice = dt.strftime("%A %-d %B %Y")
        s = f'<p class="date">{nice}</p>'
        for lv in ("easy", "medium", "hard"):
            p = d["sudoku"][lv]
            s += f'<section class="puzzle"><h2>Daily sudoku: {lv}</h2>{sudoku_html(p, pid="d"+lv)}<details class="solution"><summary>Show answer</summary>{sudoku_sol_html(p)}{techline(p)}</details></section>'
        w = d["wordsearch"]
        s += f'<section class="puzzle"><h2>Daily word search: {E(w["theme"])}</h2>{ws_html(w)}<details class="solution"><summary>Show answer</summary>{ws_html(w, True)}</details></section>'
        m = d["maze"]
        s += f'<section class="puzzle"><h2>Daily maze</h2>{maze_svg(m)}<details class="solution"><summary>Show answer</summary>{maze_svg(m, True, 14)}</details></section>'
        if d.get("logic"): s += logic_html(d["logic"], "Daily logic puzzle")
        return s
    today = days[-1]
    recent = list(reversed(days[-31:-1]))
    arch = "".join(f'<li><a href="{BASE}/daily/{d["date"]}/">{datetime.date.fromisoformat(d["date"]).strftime("%A %-d %B %Y")}</a></li>' for d in recent)
    intro = ("<p>Fresh puzzles every day: three daily sudoku puzzles (easy, medium and hard), a themed word search, a maze and a logic puzzle. "
             "New puzzles appear each morning (European time). Print them, or solve the sudoku right on screen.</p>"
             f'<p class="noprint">Prefer one bigger batch? Print the <a href="{BASE}/weekly/">weekly puzzle pack</a>: eight different puzzles, new every Monday.</p>')
    page("/daily/", "Daily Sudoku, Word Search and Logic Puzzle (Free, Printable)", "Free daily sudoku in three levels, plus a daily word search, maze and logic grid puzzle. New every morning, printable, with answers.",
         intro + daybody(today) + (f'<h2 class="noprint">Previous days</h2><ul class="noprint">{arch}</ul>' if arch else "") + promo("sudoku"), h1="Today's Daily Puzzles")
    for i, d in enumerate(days[:-1]):
        nice = datetime.date.fromisoformat(d["date"]).strftime("%-d %B %Y")
        page(f"/daily/{d['date']}/", f"Daily Puzzles for {nice}", f"Daily sudoku, word search, maze and logic puzzle for {nice}, with answers.",
             daybody(d) + f'<p class="noprint"><a href="{BASE}/daily/">Today\'s puzzles</a></p>', crumbs=[("Daily", "/daily/")], noindex=True)
    return today

def build_books():
    items = [
      ("Logic Grid Puzzles for Adults", "100 original logic grid puzzles from easy to hard, with a solving grid on every page, hints and full answers.", [("Printable PDF, $4.99", PAY["logic1"]), ("Paperback, $9.99", AMZ["logic1"])]),
      ("Logic Grid Puzzles for Adults, Volume 2", "50 hard and 50 expert logic grid puzzles, all with five people and four categories, with hints and full answers.", [("Printable PDF, $4.99", PAY["logic2"]), ("Paperback, $9.99", AMZ["logic2"])]),
      ("Logic Grid Puzzles for Adults, Volume 3", "60 giant logic grids from hard to master level, each with its own story: clues on the left page, grid on the right, with hints and full answers.", [("Paperback, $12.99", AMZ["logic3"])]),
      ("Cozy Mystery Logic Puzzles", "100 different village whodunits, from easy to hard. Every one ends with a culprit to name.", [("Paperback, $13.99", AMZ["cozy"])]),
      ("Murder in Crumb Harbor", "30 printable murder mystery sudoku cases set in a small Maine town, easy to hard, with a solved practice case and every solution.", [("Printable PDF, $3.99", "https://payhip.com/b/N0RmW")]),
      ("Moord achter de Dijk (in Dutch)", "50 murder mystery floor-plan puzzles in Dutch, set in the village of Stilwoude, with a worked practice case and all solutions.", [("Paperback on Amazon.nl, €14.99", "https://www.amazon.nl/dp/B0HXXP6DYX")]),
      ("Large Print Sudoku for Adults", "100 easy and medium sudoku, one extra-large grid per page.", [("Printable PDF, $3.99", PAY["sudoku"]), ("Paperback, $11.99", AMZ["sudoku"])]),
      ("Large Print Word Search for Adults", "100 themed word searches in big, bold letters, one per page.", [("Paperback, $12.99", AMZ["ws"])]),
      ("Number Logic Puzzles: Futoshiki and Skyscrapers", "50 futoshiki and 50 skyscraper puzzles with rules, tips and answers.", [("Printable PDF, $3.99", PAY["numlogic"]), ("Paperback, $10.99", AMZ["numlogic"])]),
      ("Mazes for Kids Ages 6 to 9", "100 mazes from easy to challenge, one per page, with answers.", [("Printable PDF, $3.99", PAY["mazes"])]),
      ("The Complete Printable Bundle", "Every printable pack in one download, at a discount.", [("Get the bundle, $14.99", PAY["bundle"])]),
    ]
    body = ("<p>Every puzzle in our books is original and checked by computer for exactly one solution. Paperbacks ship from Amazon. "
            "Printable PDFs come in US Letter and A4 sizes, so you can print as many copies as you need for your family or classroom.</p>")
    body += '<div class="books">' + "".join(f'<div class="book"><h2>{E(t)}</h2><p>{E(d)}</p><p>' + "".join(f'<a class="btn" href="{u}">{E(l)}</a>' for l, u in ls) + "</p></div>" for t, d, ls in items) + "</div>"
    body += sampler() + f'<p>Run a newspaper, newsletter or community magazine? <a href="{PAY["column"]}">Download a free sample of our weekly puzzle column</a>.</p>'
    page("/books/", "Puzzle Books and Printable Puzzle Packs", "Puzzle books and printable PDF packs from Quiet Grid Puzzles: logic grids, murder mystery sudoku, large print sudoku, word search, mazes for kids and number logic.", body, printable=False)

def build_kids_hub():
    def card(t, u, d): return f'<a class="card" href="{BASE}{u}"><strong>{E(t)}</strong><span>{E(d)}</span></a>'
    body = f"""<p>Every puzzle on this site is free to print, comes with its answer and was checked by computer, and many of them were made with children in mind. This page gathers the ones that suit young solvers, sorted by age. Ages are only a guide: a keen six-year-old may race ahead, and there is no shame in an easier puzzle on a tired day.</p>
<h2 id="5-7">Ages 5 to 7: first puzzles</h2>
<p>Short tasks with a clear goal. Read the instructions together, then let them take the pencil.</p>
<div class="cards">{card("Easy mazes", "/mazes/easy/", "Big, bold mazes with an answer path")}{card("4x4 sudoku", "/sudoku/kids/#four", "Numbers 1 to 4 on a tiny grid")}{card("Easy word ladders", "/word-ladders/#easy", "Three-letter words with a clue on every rung")}{card("Large print word search", "/word-search/large-print/", "Big letters, words only across or down")}</div>
<h2 id="7-10">Ages 7 to 10: puzzles that make you think</h2>
<p>Children this age enjoy the feeling of working something out. These puzzles reward careful reading and checking.</p>
<div class="cards">{card("Crosswords for kids", "/crosswords/kids/", "Six themed crosswords with simple clues")}{card("Logic puzzles for kids", "/logic-puzzles/kids/", "Three children, two things to match")}{card("6x6 sudoku", "/sudoku/kids/#six", "The step between 4x4 and full sudoku")}{card("Medium mazes", "/mazes/medium/", "Longer paths and more dead ends")}{card("Picture nonograms", "/nonograms/easy/", "Shade the squares to reveal a picture")}{card("Themed word searches", "/word-search/", "Dinosaurs, pets, space, fairy tales and more")}</div>
<h2 id="10-plus">Ages 10 and up: ready for the real thing</h2>
<p>Most children of ten or eleven can tackle the same puzzles adults do, starting at the easy level.</p>
<div class="cards">{card("Easy sudoku", "/sudoku/easy/", "Full 9x9 puzzles that need no guessing")}{card("Easy logic grids", "/logic-puzzles/easy/", "Four people, three categories")}{card("Futoshiki", "/futoshiki/", "Number logic with greater-than signs")}{card("Proverb cryptograms", "/cryptograms/easy/", "Crack a code to read a saying")}{card("Hard mazes", "/mazes/hard/", "Big mazes for patient explorers")}{card("Mystery whodunits", "/mystery-logic-puzzles/", "Logic puzzles with a culprit to name")}</div>
<h2>Seasonal packs</h2>
<p>Word scrambles, logic puzzles and word searches for <a href="{BASE}/holidays/valentines-puzzles/">Valentine's Day</a>, <a href="{BASE}/holidays/mothers-day-puzzles/">Mother's Day</a>, <a href="{BASE}/holidays/st-patricks-puzzles/">St Patrick's Day</a>, <a href="{BASE}/holidays/easter-puzzles/">Easter</a> and more, on our <a href="{BASE}/holidays/">holiday puzzles</a> page.</p>
<h2>For teachers and parents</h2>
<ul>
<li><strong>Print one puzzle per page.</strong> Every puzzle page has a Print button that puts each puzzle on its own sheet, with answers on separate pages if you want them.</li>
<li><strong>Solve on screen.</strong> The sudoku, logic, crossword, futoshiki and word search puzzles can be filled in right in the browser, with a Check button.</li>
<li><strong>Running a class?</strong> Our <a href="{BASE}/guides/puzzles-for-the-classroom/">puzzles for the classroom</a> guide has an early-finisher box, a logic lesson plan and puzzles matched to skills.</li>
</ul>""" + promo("maze")
    page("/kids/", "Printable Puzzles for Kids: Free Sudoku, Logic, Crosswords and Mazes by Age",
         "Free printable puzzles for kids sorted by age: mazes, 4x4 and 6x6 sudoku, easy crosswords, word ladders, logic puzzles and word searches, all with answers.",
         body, printable=False, h1="Printable Puzzles for Kids")

def build_home(lib, today):
    tiles = [("Sudoku", "/sudoku/", "Easy, medium, hard and large print"), ("Large Print Puzzles", "/large-print-puzzles/", "Big type for seniors: sudoku, word search, logic"), ("Logic Grid Puzzles", "/logic-puzzles/", "Classic deduction puzzles with grids"),
             ("Mystery Whodunits", "/mystery-logic-puzzles/", "Logic puzzles with a culprit to name"), ("Word Search", "/word-search/", f'{len(lib["wordsearch"])} themes, plus large print'),
             ("Mazes for Kids", "/mazes/", "Easy to hard, with answer keys"), ("Futoshiki", "/futoshiki/", "Number logic with greater-than signs"),
             ("Murder Mystery Sudoku", "/murder-mystery-sudoku/", "Place the suspects, find the killer"), ("Daily Puzzles", "/daily/", "New sudoku, word search and maze every day"), ("Holiday Puzzles", "/holidays/", "Valentine's, Mother's Day, Easter and more"), ("Weekly Puzzle Pack", "/weekly/", "Eight mixed puzzles, new every Monday"), ("Puzzles for Kids", "/kids/", "Sudoku, logic, crosswords and mazes by age"), ("Word Ladders", "/word-ladders/", "Change one letter at a time"), ("Expert Sudoku", "/sudoku/expert/", "X-wings, swordfish and triples"), ("Nonograms", "/nonograms/", "Picture logic puzzles (picross)"), ("Cryptograms", "/cryptograms/", "Crack the code to reveal a quote"), ("Kakuro", "/kakuro/", "Number crosswords with sums")]
    cards = "".join(f'<a class="card" href="{BASE}{u}"><strong>{E(t)}</strong><span>{E(s)}</span></a>' for t, u, s in tiles)
    teaser = ""
    if today:
        p = today["sudoku"]["easy"]
        teaser = f'<section class="puzzle"><h2>Today\'s easy sudoku</h2>{sudoku_html(p, pid="home")}<details class="solution"><summary>Show answer</summary>{sudoku_sol_html(p)}</details><p class="noprint"><a href="{BASE}/daily/">See all of today\'s puzzles</a></p></section>'
    body = ("<p class=lead>Free printable puzzles for adults and kids: sudoku, logic grid puzzles, word searches, mazes and number logic. "
            "Every puzzle is original, prints on its own page, comes with the answer, and was checked by computer to have exactly one solution. No sign-up, no clutter.</p>"
            f'<div class="cards">{cards}</div>'
            f'<p lang="nl">Nederlands: <a href="{BASE}/nl/moordpuzzels/" hreflang="nl">gratis moordpuzzels om te printen</a>, met plattegrond en oplossing.</p>' + teaser + sampler())
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/"}]
    page("/", f"Free Printable Puzzles with Answers | {NAME}", "Free printable sudoku, logic grid puzzles, word searches, mazes and futoshiki, with answers. Original puzzles, one per page, plus new daily puzzles.",
         body, printable=False, jsonld=ld, h1="Free Printable Puzzles")

def main():
    lib = json.load(open(os.path.join(ROOT, "data", "library.json")))
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    shutil.copytree(os.path.join(ROOT, "static"), OUT, dirs_exist_ok=True)
    PAGES.clear()
    build_sudoku(lib); build_kids_sudoku(); build_logic(lib); build_kids_logic(); build_ws(lib); build_ws_large(); build_ladders(); build_crosswords(); build_mazes(lib); build_numlogic(lib)
    today = build_daily(); build_weekly(); build_books(); build_home(lib, today); build_kids_hub(); build_logic_guide(lib); build_seniors(); build_classroom(); build_party(); build_fut_guide(); build_sky_guide(); build_column(); build_guides(); build_holidays(lib); build_nonograms(); build_nono15(); build_cryptograms(); build_kakuro(); build_lp_hub()
    import murder_page; murder_page.build(page, ROOT, BASE)
    page("/about/", "About Quiet Grid Puzzles", "Who makes these free printable puzzles and how every puzzle is checked.", C.ABOUT.replace("{base}", BASE), printable=False)
    page("/privacy/", "Privacy Policy", "Privacy policy for Quiet Grid Puzzles: no cookies, no tracking.", C.PRIVACY, printable=False)
    write("404.html", open(os.path.join(OUT, "about", "index.html")).read().replace("About Quiet Grid Puzzles</h1>", "Page not found</h1><p>That page does not exist. Try the <a href=\"" + BASE + "/\">home page</a>.</p>"))
    # no <lastmod>: every build would stamp every page with today, and Google ignores dates it cannot trust
    sm = "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in PAGES)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(f"built {len(PAGES)} indexable pages")

if __name__ == "__main__":
    main()
