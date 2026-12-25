"""Build data/seasonal.json: holiday packs (word scramble + themed logic puzzles)."""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_puzzles as M, scramble, ws
from seasonal_themes import SEASONAL

EXTRA = {  # extra scramble words beyond the word-search lists
 "christmas": "SNOWMAN CRACKER TURKEY CHIMNEY ELVES PUDDING STAR BAUBLE ADVENT NATIVITY",
 "new-year": "SPARKLER CELEBRATE PARTY BALLOON TOAST NEWYEAR MIDNIGHT FEAST",
 "valentines": "VALENTINE ADMIRER TEDDY BOUQUET ARROW LOVEBIRDS POSY",
 "st-patricks": "LUCK HORSESHOE TREASURE CLADDAGH COUNTY BLARNEY",
 "easter": "BONNET HATCH CARROT FEATHERS DUCKLING SIMNEL",
 "mothers-day": "MOTHERING DAFFODILS GRANDMA PRESENT POEM SURPRISE",
 "fathers-day": "GRILL PICNIC HERO SHED BICYCLE PRESENT",
 "summer": "HOLIDAY SUNHAT SANDCASTLE ICECREAM SUNSHINE ADVENTURE",
 "back-to-school": "BACKPACK LUNCHBOX UNIFORM CLASSMATE CRAYONS SCISSORS",
 "halloween": "MONSTER VAMPIRE MUMMY GOBLIN SPOOKY POTION",
 "thanksgiving": "PILGRIM MAYFLOWER ACORN BLESSING LEFTOVERS DRUMSTICK",
}
WS = {"christmas": "Christmas", "new-year": "New Year", "valentines": "Valentines Day", "st-patricks": "St Patricks Day", "easter": "Easter", "mothers-day": "Mothers Day", "fathers-day": "Fathers Day", "summer": "Road Trip", "back-to-school": "School Days", "halloween": "Halloween", "thanksgiving": "Thanksgiving"}

if __name__ == "__main__":
    themes = ws.load_themes(os.path.join(ROOT, "gen", "ws_themes.txt"))
    out = {}
    for key, wsname in WS.items():
        rng = random.Random("seasonal-" + key)
        words = list(dict.fromkeys(themes[wsname] + EXTRA[key].split()))
        words = [w for w in words if w != "NEWYEAR"]
        sc = scramble.make(words, rng, n=16)
        logic = []
        seed = abs(hash(key)) % 1000 + 50000
        seed = sum(map(ord, key)) * 1000
        for i, t in enumerate(SEASONAL[key]):
            logic.append(M.make_logic("easy", t, seed + i * 100))
            logic.append(M.make_logic("medium", t, seed + i * 100 + 50))
        out[key] = dict(scramble=sc, logic=logic)
        print(key, len(sc), len(logic), file=sys.stderr)
    json.dump(out, open(os.path.join(ROOT, "data", "seasonal.json"), "w"), indent=0)
