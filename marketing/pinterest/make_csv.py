"""Build a Pinterest bulk-upload CSV that schedules pins ahead of time.

Pinterest: Settings > Import content > Upload .csv. Columns per Pinterest help
(bulk-upload): Title, Media URL, Pinterest board, Thumbnail, Description, Link,
Publish date (UTC yyyy-mm-ddThh:mm:ss), Keywords. Max 200 rows per file.

Usage: python3 marketing/pinterest/make_csv.py START_DATE [PER_DAY] > out.csv
Rows already posted are listed in posted.txt (one Media URL per line) and skipped.
"""
import csv, datetime, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://quietgridpuzzles.github.io/quietgrid"
RAW = "https://raw.githubusercontent.com/quietgridpuzzles/quietgrid/claude/project-thread-4riasr/assets/pins/products/"
PAY = "https://payhip.com/b/"

BOARDS = {
    "sudoku": "Free Printable Sudoku Puzzles",
    "large": "Large Print Sudoku Printables",
    "logic": "Printable Logic Puzzles for Adults",
    "mazes": "Printable Mazes for Kids",
    "brain": "Printable Brain Games for Adults",
    "ws": "Printable Word Search Puzzles",
    "holiday": "Holiday Puzzles Printable",
}

DESC = {
    "sudoku": "Free printable sudoku puzzles you can print at home, each with one unique solution and answers included. Graded by the techniques you need, so the difficulty is honest. Great with a morning coffee, for brain training or a quiet break from screens.",
    "large": "Free large print sudoku: one big, bold grid per page that is easy on the eyes. Ideal for seniors, grandparents, care home activities and anyone tired of tiny puzzle books. Print at home, answers included.",
    "logic": "Free printable logic grid puzzles for adults. Read the clues, mark the grid and deduce who did what. Every puzzle has exactly one answer you can reach by logic alone, no guessing. Answers included. A great brain teaser for puzzle lovers.",
    "mazes": "Free printable mazes for kids. Clear, bold mazes that get trickier as you go, with answers. Perfect for quiet time, rainy days, road trips, classrooms and homeschool activity sheets.",
    "brain": "Free printable brain games for adults: number logic and picture puzzles that make a fresh change from sudoku. Rules, tips and answers included. Print at home for a calm, screen-free challenge.",
    "ws": "Free printable word search with big, easy-to-read letters and an answer key. Two puzzles per theme, great for seniors, kids, classrooms, parties and a relaxing coffee break.",
    "holiday": "Free printable holiday puzzles: word scrambles, word searches and logic puzzles with answers. Easy to print for family gatherings, parties, classrooms and kids' activity tables.",
}

KW = {
    "sudoku": "sudoku printable, free sudoku, sudoku puzzles, brain games for adults, puzzle printables",
    "large": "large print sudoku, sudoku for seniors, large print puzzles, activities for seniors, printable sudoku",
    "logic": "logic puzzles for adults, logic grid puzzles, brain teasers, printable puzzles, deduction puzzles",
    "mazes": "mazes for kids, printable mazes, kids activity sheets, maze worksheets, quiet time activities",
    "brain": "brain games for adults, printable puzzles, number puzzles, logic puzzles, puzzles for adults",
    "ws": "word search printable, free word search, large print word search, word find, puzzles for seniors",
    "holiday": "holiday puzzles, printable games, christmas activities, party games printable, kids activities",
}


# Out of season for a Dec/Jan schedule; pin these from Aug/Sep.
SKIP = ("halloween", "thanksgiving", "autumn", "summer")


def site_rows():
    rows = []
    src = os.path.join(HERE, "site_pins.tsv")
    for line in open(src, encoding="utf-8"):
        page, img, title = line.rstrip("\n").split("\t")
        slug = page.replace(SITE, "").strip("/")
        if slug.startswith("sudoku/large-print"):
            kind = "large"
        elif slug.startswith(("sudoku", "guides")):
            kind = "sudoku"
        elif slug.startswith(("logic", "mystery")):
            kind = "logic"
        elif slug.startswith("mazes"):
            kind = "mazes"
        elif slug.startswith("word-search"):
            kind = "holiday" if any(h in slug for h in ("christmas", "new-year", "valentines", "easter", "st-patricks", "halloween", "thanksgiving")) else "ws"
        elif slug.startswith("holidays"):
            kind = "holiday"
        else:
            kind = "brain"
        board = BOARDS["ws"] if slug.startswith("word-search") else BOARDS[kind]
        if any(x in slug for x in SKIP):
            continue
        # Pinterest rejects rows whose image 404s (17 Dec: the sudoku-guide pin had no image file).
        if not os.path.exists(os.path.join(HERE, "..", "..", img.replace(SITE + "/", ""))):
            continue
        name, _, extra = title.partition(": free printable, ")
        extra = extra.replace("two printable puzzles", "2 puzzles with answers").replace("8 free printable puzzles", "8 puzzles with answers")
        title = f"{name} Free Printable | {extra[:1].upper() + extra[1:]}" if extra else title
        rows.append(dict(Title=title[:100], **{"Media URL": img, "Pinterest board": board}, Thumbnail="",
                         Description=DESC[kind][:500], Link=page, Keywords=KW[kind], slug=slug))
    return rows


PRODUCTS = [
    ("logic-grid-vol1-pin.png", "100 Printable Logic Grid Puzzles for Adults (PDF, Easy to Hard)", "logic", "XwvQP",
     "100 original logic grid puzzles to print at home, from easy warm-ups to hard 5-person puzzles. Full solving grid on every page, how-to-play guide and all answers. Every puzzle computer-checked for exactly one solution. Instant PDF download, US Letter and A4."),
    ("large-print-sudoku-pin.png", "Large Print Sudoku Printable: 100 Puzzles, One Big Grid per Page", "large", "Iov5w",
     "100 large print sudoku to print at home, one extra-big grid per page with bold numbers and room for notes. 50 easy and 50 medium, answers included. A thoughtful activity for seniors, grandparents and care homes. Instant PDF download, US Letter and A4."),
    ("mazes-kids-6-9-pin.png", "100 Printable Mazes for Kids Ages 6 to 9 (PDF Activity Pack)", "mazes", "yJ4w0",
     "100 printable mazes for kids ages 6 to 9, from easy to challenge level, one bold maze per page with an answer path. Print as many copies as you need for road trips, rainy days and classroom quiet time. Instant PDF download, US Letter and A4."),
    ("logic-grid-vol2-pin.png", "Hard Logic Puzzles for Adults: 100 Printable Expert Logic Grids", "logic", "oDJb6",
     "100 hard and expert logic grid puzzles to print, five people and four categories each. For solvers who want a real challenge: no guessing, one unique answer, full solutions. Instant PDF download, US Letter and A4."),
    ("number-logic-pin.png", "Futoshiki and Skyscraper Puzzles Printable: 100 Number Logic Puzzles", "brain", "Oy6s5",
     "Love sudoku and want something new? 50 futoshiki and 50 skyscraper puzzles to print at home, 5x5 and 6x6, with rules, starter tips and all answers. Each puzzle has exactly one solution. Instant PDF download, US Letter and A4."),
]


def product_rows():
    out = []
    for img, title, kind, pid, desc in PRODUCTS:
        out.append(dict(Title=title[:100], **{"Media URL": RAW + img, "Pinterest board": BOARDS[kind]}, Thumbnail="",
                        Description=desc[:500], Link=PAY + pid, Keywords=KW[kind] + ", printable pdf", slug="product:" + pid))
    return out


# Seasonal pages go first while they are in season.
PRIORITY = ["holidays/christmas-puzzles", "word-search/christmas", "word-search/winter-weather", "holidays/new-year-puzzles",
            "word-search/new-year"]


def order(site, prods):
    first = sorted([r for r in site if r["slug"] in PRIORITY], key=lambda r: PRIORITY.index(r["slug"]))
    groups = {}
    for r in site:
        if r["slug"] not in PRIORITY:
            groups.setdefault(r["Pinterest board"], []).append(r)
    rest = []
    while any(groups.values()):  # round-robin across boards so one topic never floods the feed
        for g in groups.values():
            if g:
                rest.append(g.pop(0))
    site = first + rest
    out, p = [], list(prods)
    for i, r in enumerate(site):
        out.append(r)
        if i % 9 == 4 and p:  # a product pin roughly every 4-5 days
            out.append(p.pop(0))
    return out + p


def main():
    start = datetime.date.fromisoformat(sys.argv[1])
    per_day = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    times = ["01:30:00", "19:00:00", "13:00:00"][:per_day]  # UTC: US evening, US afternoon, EU afternoon
    posted = set()
    pf = os.path.join(HERE, "posted.txt")
    if os.path.exists(pf):
        posted = {l.strip() for l in open(pf) if l.strip()}
    rows = [r for r in order(site_rows(), product_rows()) if r["Media URL"] not in posted]
    cols = ["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for i, r in enumerate(rows[:200]):
        d = start + datetime.timedelta(days=i // per_day)
        r["Publish date"] = f"{d.isoformat()}T{times[i % per_day]}"
        w.writerow(r)
    sys.stdout.write(buf.getvalue())


if __name__ == "__main__":
    main()
