"""Batch 4 Pinterest CSV (pins for the pages added 25-26 Dec, from tools/pins_manifest4.json).

Usage: python3 marketing/pinterest/make_csv4.py 2027-02-17 > out.csv
Two pins a day (01:30 and 19:00 UTC), right after batch 3 (which ends 16 Feb).
"""
import csv, datetime, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_csv import SITE, BOARDS, DESC, KW
from make_csv3 import MURDER_DESC, MURDER_KW

LP_DESC = ("Free large print puzzles for seniors: big, clear sudoku, word searches, easy mazes and easy logic puzzles, "
           "one puzzle per page with answers. Original puzzles, made for care homes, memory cafes and family visits.")
LP_KW = "large print puzzles, puzzles for seniors, activities for elderly, printable brain games, care home activities"
MURDER_DESC2 = ("Free printable murder mystery sudoku: place every suspect on the floor plan, one per row and column, then find who was "
                "alone with the victim. Harder seven-suspect cases and a step-by-step guide, each case with exactly one answer.")

def rows():
    m = json.load(open(os.path.join(HERE, "..", "..", "tools", "pins_manifest4.json")))
    out = []
    for x in m:
        p = x["path"]
        if p.startswith("/large-print"): board, desc, kw = BOARDS["large"], LP_DESC, LP_KW
        elif "murder" in p: board, desc, kw = BOARDS["logic"], MURDER_DESC2, MURDER_KW
        else: board, desc, kw = BOARDS["logic"], DESC["logic"], KW["logic"]
        title = f'{x["headline"]}: {x["sub"]} | Free Printable'
        out.append({"Title": title[:100], "Media URL": f'{SITE}/assets/pins/{x["slug"]}.png', "Pinterest board": board,
                    "Thumbnail": "", "Description": desc[:500], "Link": SITE + p, "Keywords": kw})
    return out

def main():
    start = datetime.date.fromisoformat(sys.argv[1])
    cols = ["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"]
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=cols); w.writeheader()
    for i, r in enumerate(rows()):
        d = start + datetime.timedelta(days=i // 2)
        r["Publish date"] = f'{d}T{"01:30:00" if i % 2 == 0 else "19:00:00"}'
        w.writerow(r)
    sys.stdout.write(buf.getvalue())

if __name__ == "__main__":
    main()
