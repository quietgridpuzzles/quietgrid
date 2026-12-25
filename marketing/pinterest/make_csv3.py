"""Batch 3 Pinterest CSV (pins for the pages added 22-24 Dec, from tools/pins_manifest3.json).

Usage: python3 marketing/pinterest/make_csv3.py 2027-02-05 > out.csv
Two pins a day (01:30 and 19:00 UTC). Mother's Day pins go last so they land nearer
UK Mothering Sunday (7 Mar 2027). Upload on or after ~6 Jan so every date is inside
Pinterest's ~30-day scheduling window.
"""
import csv, datetime, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_csv import SITE, BOARDS, DESC, KW
from make_csv2 import kind_of

def kind3(path):
    if "mothers-day" in path: return "holiday"
    if path.startswith("/murder-"): return "logic"
    if path.startswith(("/crosswords/", "/word-ladders/", "/weekly/", "/nonograms/")): return "brain"
    return kind_of(path)

KIDS_DESC = ("Free printable puzzles for kids, each with its answer on the next page: easy 4x4 sudoku, starter logic grids, "
             "crosswords with simple clues and word ladders. Original puzzles, checked by computer, great for classrooms, "
             "rainy days and quiet time.")
MURDER_DESC = ("Free printable murder mystery sudoku: place every suspect on the floor plan, one per row and column, then find who was "
               "alone with the victim. Six original cases with solutions, easy to harder, each with exactly one answer.")
MURDER_KW = "murder mystery puzzle, murder sudoku, whodunit puzzle, logic puzzles for adults, printable brain games"
KIDS_KW = "puzzles for kids, printable kids activities, kids worksheets, easy puzzles, classroom activities"

def rows():
    m = json.load(open(os.path.join(HERE, "..", "..", "tools", "pins_manifest3.json")))
    out = []
    for x in m:
        k = kind3(x["path"])
        mur = x["path"].startswith("/murder-")
        kid = "kids" in x["slug"] or "ladders-kids" in x["slug"] or x["path"] == "/crosswords/kids/"
        board = BOARDS["ws"] if x["path"].startswith("/word-search/") else BOARDS[k]
        title = f'{x["headline"]}: {x["sub"]} | Free Printable'
        out.append(dict(Title=title[:100], **{"Media URL": f'{SITE}/assets/pins/{x["slug"]}.png', "Pinterest board": board},
                        Thumbnail="", Description=(MURDER_DESC if mur else KIDS_DESC if kid else DESC[k])[:500], Link=SITE + x["path"], Keywords=MURDER_KW if mur else KIDS_KW if kid else KW[k], slug=x["slug"]))
    late = [r for r in out if "mothers" in r["slug"]]
    rest = [r for r in out if r not in late]
    groups = {}
    for r in rest: groups.setdefault(r["Pinterest board"], []).append(r)
    seq = []
    while any(groups.values()):
        for g in groups.values():
            if g: seq.append(g.pop(0))
    return seq + late

def main():
    start = datetime.date.fromisoformat(sys.argv[1])
    cols = ["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"]
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore"); w.writeheader()
    for i, r in enumerate(rows()):
        d = start + datetime.timedelta(days=i // 2)
        r["Publish date"] = f'{d}T{"01:30:00" if i % 2 == 0 else "19:00:00"}'
        w.writerow(r)
    sys.stdout.write(buf.getvalue())

if __name__ == "__main__":
    main()
