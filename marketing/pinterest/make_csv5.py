"""Pinterest batch E: murder and mystery pins plus book pins, one extra pin a day next to batches A to D.

Pinterest refuses a row when its link already appears in the SAME file (seen 25 Dec 2026), but accepts a link used in an
earlier file. So every file written here holds each link once, and repeats go to the next file.

Usage: python3 marketing/pinterest/make_csv5.py now                     -> E-1.csv, E-2.csv, E-3.csv
       python3 marketing/pinterest/make_csv5.py launch 2027-01-02       -> L-1.csv ... (fill LIVE first)
       python3 marketing/pinterest/make_csv5.py split in.csv name       -> name-1.csv, name-2.csv
"""
import csv, datetime, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_csv import SITE, BOARDS, KW
IMG = "https://raw.githubusercontent.com/quietgridpuzzles/quietgrid/70b065edcc7f2089cc249e1010c7646537db87b2/assets/pins/"
COLS = ["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"]
# Product links. Leave empty until the product is on sale: rows without a link are left out.
LIVE = {"moord_nl": "", "moord_be": "", "crumb": "https://payhip.com/b/N0RmW", "logic3_us": "", "logic3_uk": ""}
DP = "https://www.amazon.com/dp/"
L, B, NL = BOARDS["logic"], BOARDS["brain"], "Moordpuzzels en breinbrekers"
MK = "murder mystery puzzle, murder sudoku, whodunit puzzle, logic puzzles for adults, printable brain games"
NK = "moordpuzzel, puzzelboek volwassenen, denkpuzzels, logische puzzels, breinbrekers"
M = "Free printable murder mystery sudoku. Everyone stands in a different row and column of the floor plan. Work out where each person was, then see who was alone with the victim. Each case has exactly one answer, and solutions are included."
MH = "Harder murder mystery sudoku to print free: seven people, four rooms and longer chains of logic. Find out who was alone with the victim. Each case has exactly one answer, and solutions are included."
G = "New to murder mystery sudoku? This free guide solves one complete case step by step, from the first clue to the name of the killer. Then try the free printable cases."
Y = "Free printable whodunit logic puzzles. Read the clues, mark the grid and find out who did it. No guessing needed, and the answers are included."
N = "Gratis moordpuzzels om te printen. Iedereen staat in een andere rij en een andere kolom op de plattegrond. Zoek uit waar iedereen was en wie als enige bij het slachtoffer was. Elke zaak heeft precies één oplossing."
NG = "Nog nooit een moordpuzzel gemaakt? Deze gratis uitleg lost één zaak stap voor stap op, van de eerste aanwijzing tot de dader. Daarna kun je zelf aan de slag met gratis zaken."
CZ = "Cozy Mystery Logic Puzzles by Elsie Gridwell: 100 gentle whodunits to solve with a logic grid, from easy to hard. Every case has a verdict line where you name the culprit, a hint and a full solution. Paperback, 8.5 x 11 inches."
DK = "Moord achter de Dijk van Elsie Gridwell: een Nederlands puzzelboek met 50 moordzaken in het dorp Stilwoude. Zoek met logica uit waar iedereen op de plattegrond was en wie het gedaan heeft. Van makkelijk tot pittig, met oefenzaak, tips en oplossingen."
CR = "Murder in Crumb Harbor: 30 printable murder mystery puzzles with short, funny stories set in a small town in Maine. Work out who was alone with the victim. Easy to hard, with tips and solutions. PDF download in US Letter and A4."
V3 = "Logic Grid Puzzles for Adults, Volume 3 by Elsie Gridwell: 60 giant logic grids with five categories. Clues on the left page, grid on the right page, so there is no page turning. Big, easy-to-read clues, hints and full solutions. Paperback."
FREE = " | Free Printable"
# image, title, description, link, board, keywords
NOW = [
 ("murder-regatta-v5", "Murder at the Sailing Club: Murder Mystery Sudoku" + FREE, M, SITE + "/murder-mystery-sudoku/", L, MK),
 ("moord-ronde-v5", "Gratis moordpuzzels: zes zaken om te printen", N, SITE + "/nl/moordpuzzels/", NL, NK),
 ("book-cozy-cover", "Cozy Mystery Logic Puzzles: 100 Whodunits for Adults (Puzzle Book)", CZ, DP + "B0HXS6TWTH", L, "cozy mystery gifts, puzzle book for adults, logic puzzles, whodunit, mystery lovers"),
 ("murder-train-v5", "Murder on the 6.15: Hard Murder Mystery Sudoku" + FREE, MH, SITE + "/murder-mystery-sudoku/harder/", L, MK),
 ("moord-uitleg-v5", "Zo los je een moordpuzzel op: uitleg met voorbeeldzaak", NG, SITE + "/nl/moordpuzzels/zo-los-je-ze-op/", NL, NK),
 ("murder-how-v5", "How to Solve a Murder Mystery Sudoku in Five Steps", G, SITE + "/guides/how-to-solve-murder-mystery-sudoku/", L, MK),
 ("moord-pakjes-v5", "Moeilijke moordpuzzels: zeven personen, één dader", N, SITE + "/nl/moordpuzzels/moeilijk/", NL, NK),
 ("mystery-violin-v5", "The Vanishing Violin: Whodunit Logic Puzzle" + FREE, Y, SITE + "/mystery-logic-puzzles/", L, KW["logic"]),
 ("murder-theatre-v5", "Like Sudoku, but with Suspects: Murder Puzzles" + FREE, M, SITE + "/murder-mystery-sudoku/", L, MK),
 ("book-number-cover", "Futoshiki and Skyscrapers Puzzle Book for Sudoku Fans", "Number Logic Puzzles by Elsie Gridwell: 50 futoshiki and 50 skyscrapers for people who love sudoku and want something different. 5x5 and 6x6 grids, one puzzle per page, with rules and all solutions. Paperback, 8.5 x 11 inches.", DP + "B0HXSV9CDW", B, KW["brain"]),
 ("moord-kerst-v5", "Wie heeft het gedaan? Gratis moordpuzzels met plattegrond", N, SITE + "/nl/moordpuzzels/", NL, NK),
 ("book-cozy-page", "Solve the Grid, Name the Culprit: Cozy Mystery Puzzle Book", CZ, "https://www.amazon.co.uk/dp/B0HXS6TWTH", L, "cozy mystery gifts, puzzle book for adults, logic puzzles, whodunit, mystery lovers"),
 ("murder-ferry-v5", "Rough Crossing: Murder Mystery Sudoku at Sea" + FREE, MH, SITE + "/murder-mystery-sudoku/harder/", L, MK),
 ("book-logic1-cover", "Logic Grid Puzzles for Adults: 100 Puzzles, Easy to Hard (Book)", "Logic Grid Puzzles for Adults by Elsie Gridwell: 100 puzzles from easy to hard, one per page, with a solving grid, a hint for every puzzle, a worked example and full solutions. A good place to start. Paperback, 8.5 x 11 inches.", DP + "B0HWFR3LLM", L, KW["logic"]),
 ("moord-rondvaart-v5", "Moord op de rondvaart: pittige moordpuzzel om te printen", N, SITE + "/nl/moordpuzzels/moeilijk/", NL, NK),
 ("mystery-lighthouse-v5", "The Lighthouse Lantern: Mystery Logic Puzzle" + FREE, Y, SITE + "/mystery-logic-puzzles/", L, KW["logic"]),
 ("murder-croquet-v5", "Murder on the Croquet Lawn: Floor-Plan Murder Puzzle" + FREE, M, SITE + "/murder-mystery-sudoku/", L, MK),
 ("book-logic2-page", "Hard Logic Puzzles for Adults: 100 Hard and Expert Grids (Book)", "Logic Grid Puzzles for Adults, Volume 2 by Elsie Gridwell: 50 hard and 50 expert puzzles with five people and four categories each. Hints for when you are stuck and full solutions at the back. Paperback, 8.5 x 11 inches.", DP + "B0HWFQGS1P", L, KW["logic"]),
 ("moord-verhuis-v5", "Sudoku met verdachten: gratis moordpuzzels om te printen", N, SITE + "/nl/moordpuzzels/", NL, NK),
]
LAUNCH = [
 ("book-moord-cover", "Moord achter de Dijk: puzzelboek met 50 moordzaken", DK, "moord_nl", NL, NK),
 ("pack-crumb-cover", "Murder in Crumb Harbor: 30 Printable Murder Mystery Puzzles", CR, "crumb", L, MK),
 ("book-moord-zaak", "Wie sloeg de voorzitter van de VvE neer? Moordpuzzelboek", DK, "moord_be", NL, NK),
 ("book-logic3-cover", "Giant Logic Grid Puzzles for Adults: 60 Longer Puzzles (Book)", V3, "logic3_us", L, KW["logic"]),
 ("book-moord-plan", "Vind de dader met logica: Nederlands moordpuzzelboek", DK, "moord_nl", NL, NK),
 ("pack-crumb-sample", "Printable Murder Mystery Puzzles with Solutions (PDF, 30 Cases)", CR, "crumb", L, MK),
 ("book-logic3-clues", "Logic Puzzle Book with Big, Easy-to-Read Clues", V3, "logic3_uk", L, KW["logic"]),
 ("book-moord-cadeau", "Cadeau voor een puzzelliefhebber: Moord achter de Dijk", DK, "moord_nl", NL, NK),
]
VAL = ["val-crypto-v2", "val-nonogram-v2", "val-logic-v2"]   # refused on 25 Dec, their slots (16, 20, 23 Jan) are still empty

def write(rows, name):
    files = []
    for r in rows:
        f = next((f for f in files if all(x["Link"] != r["Link"] for x in f)), None)
        if f is None: files.append([r])
        else: f.append(r)
    for i, f in enumerate(files, 1):
        assert len({r["Link"] for r in f}) == len(f) and all(len(r["Title"]) <= 100 and len(r["Description"]) <= 500 for r in f)
        p = os.path.join(HERE, f"{name}-{i}.csv")
        with open(p, "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, COLS); w.writeheader(); w.writerows(f)
        print(p, len(f), min(r["Publish date"] for r in f), max(r["Publish date"] for r in f))

def row(x, link, day):
    return {"Title": x[0 + 1], "Media URL": IMG + x[0] + ".png", "Pinterest board": x[4], "Thumbnail": "", "Description": x[2], "Link": link,
            "Publish date": f"{day}T{'17:30:00' if x[4] == NL else '13:00:00'}", "Keywords": x[5]}

RES = [datetime.date(2027, 1, d) for d in range(2, 17, 2)]   # days kept free for the launch pins
if sys.argv[1] == "now":
    days, d = [], datetime.date(2026, 12, 28)
    while len(days) < len(NOW):
        if d not in RES: days.append(d)
        d += datetime.timedelta(1)
    rows = [row(x, x[3], d) for x, d in zip(NOW, days)]
    old = {r["Media URL"].split("/")[-1][:-4]: r for r in csv.DictReader(open(os.path.join(HERE, "schedule-2027-01-13-A.csv"), encoding="utf-8"))}
    write(rows + [old[v] for v in VAL], "schedule-E")
elif sys.argv[1] == "launch":
    d = datetime.date.fromisoformat(sys.argv[2]); free = [x for x in RES if x >= d]; x = max(d, datetime.date(2027, 1, 24)); rows = []
    for p in LAUNCH:
        if not LIVE[p[3]]: print("left out, no link yet:", p[1]); continue
        if free: day = free.pop(0)
        else: day = x; x += datetime.timedelta(1)
        rows.append(row(p, LIVE[p[3]], day))
    write(rows, "schedule-L")
else:
    write(list(csv.DictReader(open(sys.argv[2], encoding="utf-8"))), sys.argv[3])
