"""Free PDF: 10 new logic grid puzzles + puzzle 1 from Volume 3 as a sample. Usage: make_pack.py BOOK8_PUZZLES_JSON
Rerun is deterministic (fixed seeds). Writes pack.json and pack.html; render.js turns the HTML into the PDF."""
import sys, json, os, itertools
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [R + "/gen", R + "/tools"]
import gen as G
from wording import post
from themes import THEMES
from html import escape as E
T = {t["title"]: t for t in THEMES}
PLAN = [("easy", "Pottery Class"), ("easy", "Dog Show"), ("easy", "Morning Train"),
        ("medium", "Knitting Circle"), ("medium", "Weekend Hikers"), ("medium", "Food Truck Festival"), ("medium", "Book Club Picks"),
        ("hard", "Quiz Night"), ("hard", "Music Lessons"), ("hard", "Lighthouse Keepers")]
ps = []
for i, (lv, t) in enumerate(PLAN):
    L = G.LEVELS[lv]
    p = G.build(T[t], L["n"], L["k"], 770100 + i, L["weights"], True, L["max_clues"]); p["level"] = lv; ps.append(p)
INTRO = ["Four students each finished a piece in pottery class. Match each student to the hours spent on the piece and the glaze.",
 "Four owners showed their dogs at the county fair. Match each owner to the breed of the dog and its final place.",
 "Four commuters caught the same morning train. Match each commuter to their stop and their train car. Car 1 is at the front of the train.",
 "Four knitters each finished a project this month. Match each knitter to the project, the yarn color and the number of balls of yarn.",
 "Four hikers each walked a different trail last weekend. Match each hiker to the animal they saw, the trail and the distance.",
 "Four food trucks lined up at the summer festival. Match each owner to the truck color, the dish and the number of meals sold.",
 "Four friends each chose one book for their book club this year. Match each friend to the month they hosted, the kind of book and the snack they brought.",
 "Five team captains played at quiz night. Match each captain to their score, their best round and their team.",
 "Five adults signed up for music lessons, each on a different weekday. Match each student to their lesson day, instrument and teacher.",
 "Five keepers once looked after lighthouses along the coast. Match each keeper to the color of the tower, the years served and the lighthouse."]
import re
def us(x):
    for a, c in [("grey", "gray"), ("Brainstorm", "Brainstormers"), ("captains the", "is the captain of the"), ("further", "farther"), (" km", " miles"),
                 ("did not place #2", "did not finish 2nd"), ("#1", "1st"), ("#2", "2nd"), ("#3", "3rd"), ("#4", "4th"), ("sport", "sports"), ("all white", "all-white")]: x = x.replace(a, c)
    x = re.sub(r"scored (\d+) points more than", r"scored \1 more points than", x); x = re.sub(r"sold (\d+) more meals", r"sold \1 more meals", x)
    x = re.sub(r"^(\d) h$", r"\1 hours", x)
    return re.sub(r"used (\d+) balls? more than", lambda m: f"used {m[1]} more ball{'s' if m[1] != '1' else ''} than", x)
def tree(o): return us(o) if isinstance(o, str) else [tree(v) for v in o] if isinstance(o, list) else {k: tree(v) for k, v in o.items()} if isinstance(o, dict) else o
LAB = {"Hours": "Hours", "Colour": "Color"}
ps = [tree(p) for p in ps]
for p, t in zip(ps, INTRO):
    p["intro"] = t
    for c in p["cats"]: c["label"] = LAB.get(c["label"], c["label"])
b = json.load(open(sys.argv[1]))[0]
b = dict(b, intro=b["intro"].replace("{N}", "Five") + " Match each person to their dance, dance partner, shoe color and number of lessons.")
ps.append(b)
json.dump(ps, open(H + "/pack.json", "w"), indent=1)

def grid(p):
    c, k, n = p["cats"], p["k"], p["n"]; cols = c[1:]; rc = [c[0]] + c[:0:-1][:-1]
    h = ['<table class="g"><tr><th colspan="2" class="v0"></th>'] + [f'<th colspan="{n}" class="cat">{E(x["label"])}</th>' for x in cols] + ['</tr><tr><th colspan="2" class="v0"></th>']
    h += [f'<th class="v{" s" if j == 0 else ""}"><span>{E(it)}</span></th>' for x in cols for j, it in enumerate(x["items"])] + ["</tr>"]
    for r, x in enumerate(rc):
        nc = len(cols) if r == 0 else k - 1 - r
        for j, it in enumerate(x["items"]):
            h.append(f'<tr class="{"t" if j == 0 else ""}{" b" if j == n-1 else ""}">' + (f'<th class="rc" rowspan="{n}"><span>{E(x["label"])}</span></th>' if j == 0 else "") + f'<th class="h">{E(it)}</th>')
            h += [f'<td class="{"s" if q % n == 0 else ""}{" e" if q == nc*n-1 else ""}"></td>' for q in range(nc * n)]; h.append("</tr>")
    return "".join(h) + "</table>"
def answer(p, blank=False):
    return '<table class="a"><tr>' + "".join(f"<th>{E(c['label'])}</th>" for c in p["cats"]) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{'' if blank and ci else E(c['items'][p['sol'][ci][i]])}</td>" for ci, c in enumerate(p["cats"])) + "</tr>" for i in range(p["n"])) + "</table>"
def head(i, p): return f'<h2>{i}. {E(p["title"])}<em>{p["level"].lower()}</em></h2><p class="i">{E(p["intro"])}</p><ol>' + "".join(f"<li>{E(x)}</li>" for x in p["clues"]) + "</ol>"
SITE = "quietgridpuzzles.github.io/quietgrid"
pg = [f'''<section><h1>10 Free Logic Grid Puzzles</h1><p class="sub">With answers, plus one giant grid from <i>Logic Grid Puzzles for Adults, Volume 3</i></p>
<h3>What is inside</h3><p>Puzzles 1 to 3 are easy, 4 to 7 are medium and 8 to 10 are hard. Puzzle 11 is a giant grid with five categories. The answers are at the back.</p>
<h3>How to solve a logic grid</h3><p>Every puzzle has a few people and a few facts about each of them. Each fact belongs to exactly one person.</p>
<ul><li>When a clue says that two things go together, put a dot in the square where they meet.</li><li>Put an X in the other squares of that row and that column, inside the same box.</li><li>When a clue says that two things do not go together, put an X in that square.</li><li>When a row or a column inside a box has only one empty square left, that square gets a dot.</li><li>Carry facts across. If Anna has the red hat, everything you know about the red hat is also true of Anna.</li></ul>
<p>Every puzzle has exactly one solution, and you never need to guess.</p>
<h3>Share it</h3><p>You may print this file for yourself, a class, a club or a care home. Please don't sell it. More free puzzles: {SITE}</p></section>''']
for i, p in enumerate(ps[:10], 1): pg.append(f'<section class="{p["level"]}">{head(i, p)}{grid(p)}</section>')
g = ps[10]
pg.append(f'<section class="big"><p class="tag">A sample from Logic Grid Puzzles for Adults, Volume 3</p>{head(11, g)}<p class="i">The grid is on the next page.</p></section>')
pg.append(f'<section class="big"><h2>11. {E(g["title"])}</h2>{grid(g)}<br>{answer(g, True)}</section>')
al = [f'<div><h4>{i}. {E(p["title"])}</h4>{answer(p)}</div>' for i, p in enumerate(ps, 1)]
pg.append('<section><h2>Answers</h2><div class="ans">' + "".join(al) + "</div></section>")
pg.append(f'''<section><h2>Want more?</h2><h3>Logic Grid Puzzles for Adults</h3><p>100 puzzles that build up from easy to hard, one on each page, with a hint for every puzzle and full solutions. A good place to start if you are new to logic grids. By Elsie Gridwell. Paperback on Amazon.</p><p class="u"><a href="https://www.amazon.com/dp/B0HWFR3LLM">amazon.com/dp/B0HWFR3LLM</a></p>
<h3>Logic Grid Puzzles for Adults, Volume 3</h3><p>60 giant grids like puzzle 11, from hard to master level. The clues are on the left page and the grid is on the right page, so you never have to turn the page. Every puzzle has its own story, with hints and full solutions. By Elsie Gridwell. Paperback on Amazon.</p><p class="u"><a href="https://www.amazon.com/dp/B0HY4YKKD6">amazon.com/dp/B0HY4YKKD6</a></p>
<h3>Free puzzles to print</h3><p>Sudoku, word searches, logic puzzles, mazes and more, with answers and no sign-up.</p><p class="u"><a href="https://{SITE}/">{SITE}</a></p><p class="small">Published by Quiet Grid Puzzles. The puzzles were made with the help of computer programs and AI tools, and a program checked that each one has exactly one solution.</p></section>''')
css = '''a{color:inherit}@page{size:Letter;margin:.55in .6in .6in}*{box-sizing:border-box}body{font-family:"DejaVu Serif",Georgia,serif;font-size:12.5pt;line-height:1.38;margin:0;color:#111}section{break-after:page;break-inside:avoid}section:last-child{break-after:auto}
h1{font-size:30pt;margin:.3in 0 6pt}h2{font-size:19pt;margin:0 0 6pt}h2 em{float:right;font-size:11pt;font-weight:400;text-transform:uppercase;margin-top:8pt}h3{font-size:15pt;margin:18pt 0 4pt}h4{margin:0 0 3pt;font-size:10.5pt}.sub{font-size:14pt}.i{font-style:italic;margin:0 0 6pt}
ol{margin:0 0 10pt;padding-left:26pt}li{margin:2.5pt 0}.big li{margin:7pt 0}.big{font-size:14pt}.tag{font-size:11pt;border:1px solid #111;padding:3pt 8pt;display:inline-block;margin:0 0 10pt}table{border-collapse:collapse}
.g{margin:0 auto}.g td{width:21pt;height:21pt;border:.6px solid #888}.big .g td{width:20pt;height:20pt}.g th{font-weight:400;font-size:10.5pt}.g .cat{font-weight:700;border:1.6px solid #111}.g .v{border:.6px solid #888;border-bottom:1.6px solid #111;height:88pt;vertical-align:bottom;padding:3pt 0}.g .v span{writing-mode:vertical-rl;transform:rotate(180deg);white-space:nowrap}
.easy{font-size:14pt}.easy .g td{width:28pt;height:28pt}.easy .g th{font-size:12pt}.medium .g td{width:23pt;height:23pt}.hard{font-size:12pt}.hard .g td{width:19pt;height:18pt}.hard .g .v{height:78pt}.g .h{text-align:right;padding:0 5pt;border:.6px solid #888;white-space:nowrap}.g .rc{border:1.6px solid #111;width:20pt}.g .rc span{writing-mode:vertical-rl;transform:rotate(180deg);font-weight:700}.g .s{border-left:1.6px solid #111}.g .e{border-right:1.6px solid #111}.g .v:last-child{border-right:1.6px solid #111}.g .t th,.g .t td{border-top:1.6px solid #111}.g .b td,.g .b .h{border-bottom:1.6px solid #111}
.a td,.a th{border:.6px solid #888;padding:1.5pt 5pt;font-size:9pt;text-align:left}.big .a{margin:0 auto}.big .a td,.big .a th{font-size:12pt;min-width:78pt;padding:4pt 6pt;height:22pt}.ans{columns:2;column-gap:20pt}.ans div{break-inside:avoid;margin-bottom:11pt}.u{font-weight:700}.small{font-size:10pt;margin-top:30pt}'''
open(H + "/pack.html", "w").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>10 Free Logic Grid Puzzles for Adults (Printable PDF with Answers)</title><style>{css}</style>' + "".join(pg))
