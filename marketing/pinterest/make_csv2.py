"""Batch 2 Pinterest CSVs (fresh variant images from tools/pins_manifest2.json).

Usage: python3 marketing/pinterest/make_csv2.py 2027-01-13 > out.csv
Writes all rows from the start date at 2 per day. Split with --from N --to M to make files that
stay inside Pinterest's scheduling window (pins can be scheduled up to about 30 days ahead).
"""
import csv, datetime, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_csv import SITE, BOARDS, DESC, KW

def kind_of(path):
    s = path.strip("/")
    if "valentines" in s or "st-patricks" in s or "easter" in s or s.startswith("holidays"): return "holiday"
    if s.startswith("sudoku/large-print"): return "large"
    if s.startswith("sudoku") or s == "guides/how-to-solve-sudoku": return "sudoku"
    if s.startswith(("logic", "mystery")) or s == "guides/how-to-solve-logic-grid-puzzles": return "logic"
    if s.startswith("mazes"): return "mazes"
    if s.startswith("word-search"): return "ws"
    return "brain"

FIRST = ["val-heart-maze-v2", "val-crypto-v2", "val-nonogram-v2", "val-logic-v2", "val-heart-maze-hard-v2", "val-scramble-v2"]
LATE = ["stpat-v2", "ws-stpat-v2", "easter-v2", "ws-easter-v2", "ws-spring-v2"]

def rows():
    m = json.load(open(os.path.join(HERE, "..", "..", "tools", "pins_manifest2.json")))
    out = []
    for x in m:
        k = kind_of(x["path"])
        board = BOARDS["ws"] if x["path"].startswith("/word-search/") else BOARDS[k]
        guide = x["path"].startswith("/guides/")
        title = f'{x["headline"]}: {x["sub"]}' + ("" if guide else " | Free Printable")
        desc = DESC[k]
        if guide: desc = f'{x["headline"]}: a free illustrated guide with a complete puzzle solved step by step, then printable practice puzzles with answers. ' + desc
        out.append(dict(Title=title[:100], **{"Media URL": f'{SITE}/assets/pins/{x["slug"]}.png', "Pinterest board": board}, Thumbnail="",
                        Description=desc[:500], Link=SITE + x["path"], Keywords=KW[k], slug=x["slug"]))
    by = {r["slug"]: r for r in out}
    first = [by[s] for s in FIRST]; late = [by[s] for s in LATE]
    mid = [r for r in out if r["slug"] not in FIRST + LATE]
    # Valentine pins spread over the first 3 weeks, St Patrick's/Easter in the second half, the rest round-robin by board
    groups = {}
    for r in mid: groups.setdefault(r["Pinterest board"], []).append(r)
    rr = []
    while any(groups.values()):
        for g in groups.values():
            if g: rr.append(g.pop(0))
    seq = []
    for i, r in enumerate(rr):
        if i % 6 == 0 and first: seq.append(first.pop(0))
        if i >= len(rr) // 2 and i % 3 == 0 and late: seq.append(late.pop(0))
        seq.append(r)
    return seq + first + late

def main():
    start = datetime.date.fromisoformat(sys.argv[1])
    a = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0
    b = int(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else 10**6
    times = ["01:30:00", "19:00:00"]
    cols = ["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"]
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n"); w.writeheader()
    for i, r in enumerate(rows()):
        if not (a <= i < b): continue
        d = start + datetime.timedelta(days=i // 2)
        r["Publish date"] = f"{d.isoformat()}T{times[i % 2]}"
        w.writerow(r)
    sys.stdout.write(buf.getvalue())

if __name__ == "__main__":
    main()
