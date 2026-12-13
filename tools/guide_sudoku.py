"""'How to solve sudoku' guide: text + diagrams captured from real solver steps."""
import json, os
import diagrams as D

def rc(i): return f"row {i//9+1}, column {i%9+1}"
def boxno(i): return (i//27)*3 + (i%9)//3 + 1
def ul(cells): return ", ".join(D.cellname(i) for i in cells)

def find(pool, tech, want=lambda ex: True, sources=None):
    for key in (sources or [tech]):
        for p in pool.get(key, []):
            for skip in range(4):
                ex = D.capture(p["grid"], tech, skip)
                if ex is None: break
                if want(ex): return ex
    return None

def caption(ex):
    t, info = ex["t"], ex["info"]; d = info.get("digits", [])
    el = sorted(set(i for i, _ in info.get("elim", [])))
    if t == "hidden single":
        i, dd = info["place"]
        return f"Look at the highlighted unit. The digit {dd} has only one possible square left in it, {D.cellname(i)} (green), because every other empty square in the unit already sees a {dd} in its row, column or box."
    if t == "naked single":
        i, dd = info["place"]
        return f"Square {D.cellname(i)} ({rc(i)}) can only be {dd}: every other digit already appears in its row, column or box."
    if t == "pointing pair":
        p = info["pattern"]; line = "row" if len({i//9 for i in p}) == 1 else "column"; n = p[0]//9+1 if line == "row" else p[0]%9+1
        return f"In box {boxno(p[0])} (blue), the digit {d[0]} can only go in {ul(p)} (yellow). Both are in {line} {n}, so the {d[0]} for that {line} must be inside this box. That means {d[0]} can be removed from the rest of {line} {n}: the red candidates in {ul(el)}."
    if t == "box/line reduction":
        p = info["pattern"]; line = "row" if len({i//9 for i in p}) == 1 else "column"; n = p[0]//9+1 if line == "row" else p[0]%9+1
        return f"In {line} {n} (blue), the digit {d[0]} can only go in {ul(p)} (yellow), which are all in box {boxno(p[0])}. So the {d[0]} of box {boxno(p[0])} has to be one of them, and {d[0]} can be removed from the other squares of the box: {ul(el)}."
    if t in ("naked pair", "naked triple"):
        p = info["pattern"]; k = "two" if t == "naked pair" else "three"
        return f"The yellow squares {ul(p)} only contain the candidates {', '.join(map(str, d))} between them. {k.title()} squares, {k} digits: those digits must go in those squares, so they can be removed from every other square in the blue unit ({ul(el)})."
    if t in ("hidden pair", "hidden triple"):
        p = info["pattern"]; k = "two" if t == "hidden pair" else "three"
        return f"In the blue unit, the digits {', '.join(map(str, d))} can only go in the {k} yellow squares {ul(p)}. Those squares must hold exactly those digits, so every other candidate in them can be erased (the red ones)."
    if t in ("x-wing", "swordfish"):
        p = info["pattern"]; k = "two" if t == "x-wing" else "three"
        prow = sorted({i//9+1 for i in p}); pcol = sorted({i%9+1 for i in p})
        if not ({i//9+1 for i in el} & set(prow)):
            base, cover, bl, cl = "rows", "columns", prow, pcol
        else:
            base, cover, bl, cl = "columns", "rows", pcol, prow
        j = lambda xs: ", ".join(map(str, xs[:-1])) + " and " + str(xs[-1])
        return (f"Follow the digit {d[0]}. In {base} {j(bl)}, the {d[0]} can only go in the yellow squares ({ul(p)}), and those all sit in {cover} {j(cl)}. "
                f"Each of those {base} needs its own {d[0]}, so the {k} {d[0]}s will fill {cover} {j(cl)} between them. "
                f"That means {d[0]} can be removed from every other square in {cover} {j(cl)} (blue): {ul(el)}.")
    return ""

SECTIONS = [
 ("hidden single", "1. Scan for hidden singles", False,
  "<p>This is the technique you will use most. Pick a digit and a box, row or column. Look at every empty square in it and ask: can the digit go here, or does it already appear in this square's row, column or box? Often only one square is left. That is a <strong>hidden single</strong>, hidden because the square may have other possible digits too, but it is the only home for this digit in this unit.</p><p>A fast routine: take the digit 1 and check all nine boxes, then do 2, and so on. Easy puzzles can be solved with this alone.</p>"),
 ("naked single", "2. Spot naked singles", False,
  "<p>Now flip it round: look at one empty square and rule out every digit that already appears in its row, column and box. If eight digits are ruled out, the ninth must go there. This is a <strong>naked single</strong>. It shows up most when a row or box is nearly full.</p>"),
 (None, "3. Pencil marks: write down the candidates", None,
  "<p>From medium puzzles on, it helps to write the possible digits (the <em>candidates</em>) small in each empty square. Do it carefully: one missing candidate will lead you to a wrong conclusion later. Each time you place a digit, erase it from the candidates in its row, column and box. All the techniques below work on candidates. In the diagrams, small grey digits are candidates, yellow squares form the pattern, and red circles show candidates you can erase.</p>"),
 ("pointing pair", "4. Pointing pairs", True,
  "<p>When a digit's candidates inside a box all lie in one row (or one column), the digit for that row has to be in this box. So you can cross it off everywhere else in that row. This is a <strong>pointing pair</strong> (or pointing triple if three squares are involved).</p>"),
 ("box/line reduction", "5. Box/line reduction", True,
  "<p>The mirror image of a pointing pair. If a digit's candidates in a row (or column) all lie inside one box, then that box's copy of the digit must be in that row. Remove the digit from the box's other squares.</p>"),
 ("naked pair", "6. Naked pairs and triples", True,
  "<p>If two squares in the same unit both have exactly the same two candidates, say 4 and 7, then those two squares will take the 4 and the 7 between them. No other square in that unit can be 4 or 7. The same works with three squares that share three candidates between them (a <strong>naked triple</strong>), even if each square shows only two of the three.</p>"),
 ("hidden pair", "7. Hidden pairs", True,
  "<p>Sometimes two digits can only go in the same two squares of a unit, but those squares have other candidates as well, which hides the pattern. Since those two squares must hold the two digits, all their other candidates can be erased.</p>"),
 ("x-wing", "8. The X-wing", True,
  "<p>The X-wing is the first technique that looks at the whole grid. Find a digit that has exactly two possible squares in one row, and exactly two in another row, in the same two columns. The four squares form a rectangle. The digit must sit on one diagonal of the rectangle or the other, and either way it fills both columns. So you can remove it from every other square in those two columns. The same works with columns and rows swapped.</p>"),
 ("swordfish", "9. The swordfish", True,
  "<p>A swordfish is an X-wing stretched over three rows and three columns. If, in three rows, a digit can only go in squares belonging to the same three columns, then the three copies of the digit will occupy those three columns, and it can be removed from the rest of them.</p>"),
]

OUTRO = """
<h2>A solving routine that works</h2>
<ol>
<li>Scan for hidden singles digit by digit, then look for naked singles. Repeat until nothing new appears.</li>
<li>Fill in pencil marks for every empty square.</li>
<li>Look for pointing pairs and box/line reductions, then naked and hidden pairs. After each find, go back to step 1: one elimination often unlocks a single.</li>
<li>Only when all of that fails, look for an X-wing or swordfish.</li>
</ol>
<p>Every technique here is pure logic, so you never need to guess. If you find yourself guessing, a candidate is usually missing or wrong: check your pencil marks.</p>
<h2>Sudoku FAQ</h2>
<h3>Do you need to be good at maths?</h3><p>No. Sudoku uses digits only as symbols. You could play it with nine colours or nine letters.</p>
<h3>What is the minimum number of clues?</h3><p>17. In 2012 a computer search by Gary McGuire's team showed that no sudoku with only 16 clues has a single solution. Our puzzles use more clues than that, from about 22 for expert puzzles to 40 for easy ones.</p>
<h3>Is it OK to guess?</h3><p>Guessing works, but it is slow and teaches you nothing. Every puzzle on this site was checked to be solvable with the techniques on this page, without guessing.</p>
"""
