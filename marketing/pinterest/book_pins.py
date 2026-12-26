"""Pinterest pins (1000x1500) for the books, from real covers and pages. Usage: python3 book_pins.py <outdir>"""
import sys, os
from PIL import Image, ImageDraw
from aplus import render, put, wrap, F, SB, SR, SI, CB, B, inside
OUT = sys.argv[1]
def cover(pdf, h):
    im = render(pdf, 1, 200); tw, bl = int(8.5 * 200), int(.125 * 200); im = im.crop((im.width - bl - tw, bl, im.width - bl, im.height - bl)); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def pin(name, bg, ac, head, sub, foot, small, pic):
    im = Image.new("RGB", (1000, 1500), "#FBF8F2"); d = ImageDraw.Draw(im); size = 74
    while len(wrap(d, head, F(SB, size), 900)) > 2: size -= 2
    hl = wrap(d, head, F(SB, size), 900); sl = wrap(d, sub, F(CB, 36), 900); top = 44 + len(hl) * (size + 10) + 12 + len(sl) * 44 + 34
    d.rectangle([0, 0, 1000, top], fill=bg); y = 40
    for l in hl: d.text((500 - d.textlength(l, font=F(SB, size)) / 2, y), l, font=F(SB, size), fill="white"); y += size + 10
    y += 12
    for l in sl: d.text((500 - d.textlength(l, font=F(CB, 36)) / 2, y), l, font=F(CB, 36), fill=ac); y += 44
    d.rectangle([0, 1360, 1000, 1500], fill=bg)
    for t, f, c, yy in ((foot, F(CB, 40), "white", 1384), (small, F(SR, 27), ac, 1442)): d.text((500 - d.textlength(t, font=f) / 2, yy), t, font=f, fill=c)
    s = min(820 / pic.width, (1360 - top - 80) / pic.height); pic = pic.resize((round(pic.width * s), round(pic.height * s)), Image.LANCZOS)
    put(im, pic, 500 - pic.width // 2, top + (1360 - top - pic.height) // 2); im.save(f"{OUT}/{name}.png")
def crop(book, pg, box): return render(inside(book), pg, 200).crop([int(v * 200) for v in box])
C = lambda p: cover(f"{B}/{p}", 1100)
AZ, BY = "Paperback on Amazon", "by Elsie Gridwell"
pin("book-cozy-cover", "#16324A", "#F2B94B", "A Puzzle Book for Cozy Mystery Fans", "100 cases, one culprit in each", AZ, BY, C("book7/v2/cover.pdf"))
pin("book-cozy-page", "#16324A", "#F2B94B", "Solve the Grid. Name the Culprit.", "100 gentle whodunits, no violence", AZ, "Cozy Mystery Logic Puzzles", render(inside(7), 41, 200))
pin("book-logic1-cover", "#1F2A44", "#EDB54A", "Logic Grid Puzzles, Easy to Hard", "100 puzzles, a hint for every one", AZ, BY, C("book1/v2/cover.pdf"))
pin("book-logic2-page", "#5A1F2B", "#EDB54A", "Hard Logic Puzzles for Adults", "100 puzzles: 50 hard, 50 expert", AZ, "Logic Grid Puzzles, Volume 2", render(inside(2), 20, 200))
pin("book-number-cover", "#2D1F3D", "#7FDCC0", "Love Sudoku? Try These Next", "50 futoshiki and 50 skyscrapers", AZ, BY, C("book4/v3/cover.pdf"))
M, MB = "../murder-sudoku/moord-achter-de-dijk-omslag.pdf", "Paperback op Amazon"
pin("book-moord-cover", "#7A1220", "#FFD98A", "In Stilwoude gebeurt nooit iets", "Behalve elke week een moord", MB, "van Elsie Gridwell", C(M))
pin("book-moord-zaak", "#7A1220", "#FFD98A", "Wie sloeg de voorzitter van de VvE neer?", "50 moordpuzzels met plattegrond", MB, "Moord achter de Dijk", render(inside("moord"), 7, 200))
pin("book-moord-plan", "#1F3557", "#F3D27A", "Vind de dader met logica", "Zaak 7: de huisartsenpraktijk", MB, "Moord achter de Dijk", crop("moord", 13, (.5, .5, 8.0, 10.1)))
pin("book-moord-cadeau", "#24575F", "#F3D27A", "Cadeau voor een puzzelliefhebber", "50 moordzaken om zelf op te lossen", MB, "Moord achter de Dijk", C(M))
pin("book-logic3-cover", "#1E4436", "#EDB54A", "Giant Logic Grids for Adults", "60 longer puzzles with five categories", AZ, BY, C("book8/cover.pdf"))
pin("book-logic3-clues", "#1E4436", "#EDB54A", "Logic Puzzles with Big, Easy-to-Read Clues", "60 giant grids, each with its own story", AZ, "Logic Grid Puzzles, Volume 3", render(inside(8), 6, 200))
pin("pack-crumb-sample", "#17414B", "#E3A93B", "Printable Murder Mystery Puzzles", "30 cases, each with one murderer", "Instant PDF, US Letter and A4", "Murder in Crumb Harbor", render(f"{B}/../printables/v2/murder-in-crumb-harbor-letter.pdf", 7, 200))
