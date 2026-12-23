"""Logic grid puzzles for kids: 3 children, 2 categories, simple yes/no clues only."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen")); sys.path.insert(0, os.path.join(ROOT, "tools"))
from themes import cat, num, _fix_special
import make_puzzles as M

def T(title, intro, a, b):
    # the engine needs one "numeric" category; with gt/diff weights at 0 it behaves like a plain one
    b = num(b["label"], b["items"][:3], "{v}", b["ref"].replace("{x}", "{v}"), b["fact"].replace("{x}", "{v}"), b["neg"].replace("{x}", "{v}"), "", "", "")
    t = dict(title=title, intro=intro, cats=[a, b]); _fix_special(t); return t
THEMES = [
 T("Pet Show", "Three children brought a pet to the school pet show. Find out which pet each child brought and what colour its collar was.",
   cat("Pet", ["puppy", "kitten", "rabbit", "hamster"], "the child with the {x}", "brought the {x}", "did not bring the {x}"),
   cat("Collar", ["red", "blue", "green", "yellow"], "the pet with the {x} collar", "had a pet with a {x} collar", "did not have a pet with a {x} collar")),
 T("Ice Cream Van", "Three friends bought ice creams from the van. Work out which flavour each friend chose and which topping they added.",
   cat("Flavour", ["strawberry", "chocolate", "vanilla", "mint"], "the friend who chose {x}", "chose {x}", "did not choose {x}"),
   cat("Topping", ["sprinkles", "a flake", "sauce", "a wafer"], "the friend who added {x}", "added {x}", "did not add {x}")),
 T("Sports Day", "Three classmates each won a race on sports day. Find out which race each one won and what colour team they were on.",
   cat("Race", ["sack race", "egg and spoon", "relay", "sprint"], "the winner of the {x}", "won the {x}", "did not win the {x}"),
   cat("Team", ["red", "blue", "green", "yellow"], "the child on the {x} team", "was on the {x} team", "was not on the {x} team")),
 T("Dressing Up", "Three children went to a dressing-up party. Work out each child's costume and what they carried.",
   cat("Costume", ["pirate", "astronaut", "dragon", "wizard"], "the {x}", "dressed as a {x}", "did not dress as a {x}"),
   cat("Carried", ["a wand", "a torch", "a map", "a basket"], "the child carrying {x}", "carried {x}", "did not carry {x}")),
 T("Library Day", "Three friends each borrowed a book from the library. Find out which kind of book each friend chose and which day they will return it.",
   cat("Book", ["dinosaurs", "space", "fairy tales", "jokes"], "the friend who borrowed the {x} book", "borrowed the {x} book", "did not borrow the {x} book"),
   cat("Day", ["Monday", "Tuesday", "Wednesday", "Thursday"], "the friend returning it on {x}", "will return it on {x}", "will not return it on {x}")),
 T("Fruit Snack", "Three children each had a fruit snack and a drink at break time. Work out what each child ate and drank.",
   cat("Fruit", ["apple", "banana", "grapes", "orange"], "the child who ate the {x}", "ate the {x}", "did not eat the {x}"),
   cat("Drink", ["milk", "water", "juice", "smoothie"], "the child who drank {x}", "drank {x}", "did not drink {x}")),
 T("Seaside Trip", "Three cousins spent a day at the seaside. Find out what each cousin found on the beach and what they built.",
   cat("Found", ["a shell", "a crab", "a starfish", "a pebble"], "the cousin who found {x}", "found {x}", "did not find {x}"),
   cat("Built", ["a sandcastle", "a moat", "a tunnel", "a boat"], "the cousin who built {x}", "built {x}", "did not build {x}")),
 T("Garden Bugs", "Three friends went on a bug hunt in the garden. Work out which bug each friend spotted and where they spotted it.",
   cat("Bug", ["ladybird", "snail", "beetle", "butterfly"], "the friend who spotted the {x}", "spotted the {x}", "did not spot the {x}"),
   cat("Place", ["the hedge", "a log", "the pond", "a flower pot"], "the friend who looked by {x}", "looked by {x}", "did not look by {x}")),
]
L = dict(n=3, k=3, weights=dict(pos=3, neg=4, gt=0, diff=0, either=0, pair=0), minimize=True, max_clues=6)
M.LOGIC_LEVELS["kids"] = L
out = [M.make_logic("kids", t, 91000 + i * 37) for i, t in enumerate(THEMES)]
json.dump(out, open(os.path.join(ROOT, "data", "kids_logic.json"), "w"), separators=(",", ":"))
for p in out: print(p["title"] if "title" in p else "", len(p["clues"]), p["cats"][0]["items"], p["clues"][:2])
