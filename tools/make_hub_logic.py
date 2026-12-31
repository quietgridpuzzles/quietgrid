"""Three logic grids for the /logic-puzzles/ hub (easy, medium, hard): new seeds, two themes used nowhere else."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "gen"), os.path.join(ROOT, "tools")]
import make_puzzles as M
from themes import THEMES, cat, num, _fix_special
from wording import fix_intro

BOOKCLUB = dict(title="The Book Club", who="friend", nouns={"Genre": "genre", "Month": "hosting month", "Pages": "book length"},
  intro="{N} friends each chose one month's book for their book club. Work out the genre each friend picked, the month they hosted and how many pages the book had.",
  cats=[cat("Genre", ["crime", "romance", "history", "travel", "poetry", "science"],
            "the friend who picked the {x} book", "picked a {x} book", "did not pick a {x} book"),
        cat("Month", ["January", "February", "March", "April", "May"],
            "the {x} host", "hosted in {x}", "did not host in {x}"),
        num("Pages", [200, 250, 300, 350, 400], "{v} pp", "the friend whose book had {v} pages", "chose a book with {v} pages", "did not choose a book with {v} pages",
            "chose a book {d} longer than", "chose a longer book than", "{d} pages")])
BAKESALE = dict(title="The Charity Bake Sale", who="volunteer", nouns={"Bake": "bake", "Charity": "charity", "Takings": "takings"},
  intro="{N} volunteers ran stalls at the church bake sale. Work out what each volunteer baked, the charity they raised money for and how much they took.",
  cats=[cat("Bake", ["flapjacks", "scones", "brownies", "lemon cake", "shortbread", "carrot cake"],
            "the volunteer who baked the {x}", "baked the {x}", "did not bake the {x}"),
        cat("Charity", ["the hospice", "the food bank", "the animal shelter", "the lifeboats", "the library"],
            "the volunteer raising money for {x}", "raised money for {x}", "did not raise money for {x}"),
        num("Takings", [20, 30, 40, 50, 60], "£{v}", "the volunteer who took £{v}", "took £{v}", "did not take £{v}",
            "took {d} more than", "took more than", "£{d}")])
for t in (BOOKCLUB, BAKESALE): _fix_special(t)
by = {t["title"]: t for t in THEMES}
by["Allotment Harvest"] = dict(by["Allotment Harvest"], who="neighbour")
out = [M.make_logic("easy", BOOKCLUB, 9300000), M.make_logic("medium", BAKESALE, 9301000), M.make_logic("hard", by["Allotment Harvest"], 9302000)]
for p in out: p["intro"] = fix_intro(p["title"], p["intro"]); print(p["level"], p["title"], p["intro"]); [print("  ", c) for c in p["clues"]]
json.dump(out, open(os.path.join(ROOT, "data", "hub_logic.json"), "w"), indent=0)
