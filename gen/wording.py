"""Clean-up of printed clue wording. Template text joined with item names can produce slips such as
"sat in car car 3", "works plot An" or "the potatoes grower". post() fixes them; it is applied to every
generated clue (gen.py) and was run once over the stored puzzle data. Same fixes as the logic books."""
import re
FIX = {"brakes": "new brakes", "chain": "a new chain", "flat tire": "a flat tire fixed", "flat tyre": "a flat tyre fixed",
       "gears": "new gears", "lights": "new lights", "wheel": "a new wheel"}
SING = {"potatoes": "potato", "carrots": "carrot", "onions": "onion", "leeks": "leek", "beetroot": "beetroot", "beets": "beet", "kale": "kale"}

def post(s):
    s = s.replace("car car", "car")
    s = re.sub(r"\bplot An\b", "plot A", s)
    s = re.sub(r"\bneeded (brakes|chain|flat tyre|flat tire|gears|lights|wheel)( fixed)?", lambda m: "needed " + FIX[m[1]], s)
    s = re.sub(r"\bneed (brakes|chain|flat tyre|flat tire|gears|lights|wheel) fixed", lambda m: "need " + FIX[m[1]], s)
    s = re.sub(r"\b([Tt]he) (potatoes|carrots|onions|leeks|beets) grower", lambda m: f"{m[1]} {SING[m[2]]} grower", s)
    s = re.sub(r"\bplaced (\d+ places?) lower than", r"finished \1 behind", s).replace("placed lower than", "finished behind")
    s = re.sub(r"\bfinished (\d+ minutes?) slower than", r"took \1 longer than", s).replace("finished slower than", "took longer than")
    s = re.sub(r"\b(noodle|crepe|burger|dumpling|taco)s seller", r"\1 seller", s)
    s = re.sub(r"\b(drinking|ordered|order) smoothie", r"\1 a smoothie", s)
    s = re.sub(r"whose game lasted (\d+) minutes", r"who played for \1 minutes", s)
    s = re.sub(r"whose team scored", "who scored", s).replace("whose best round was", "who did best in")
    s = re.sub(r"grower whose plant reached (\d+) cm", r"grower of the \1 cm plant", s)
    s = re.sub(r"\bgr(ew|ow) a plant of (\d+) cm", r"gr\1 a \2 cm plant", s)
    return s

def fix_tree(o):
    if isinstance(o, str): return post(o)
    if isinstance(o, list): return [fix_tree(x) for x in o]
    if isinstance(o, dict): return {k: fix_tree(v) for k, v in o.items()}
    return o

# Category names in the intro line ("Use the clues to match each person to their ...") read badly when the
# label is a bare word such as "balls" or "built". These say what the category is.
NOUNS = {"arrival": "arrival time", "balls": "number of yarn balls", "yarn": "yarn colour", "cookies": "number of cookies",
         "eggs": "number of eggs", "hearts": "number of hearts", "height": "plant height", "nights": "number of nights",
         "round": "best round", "years": "years served", "harvest": "harvest weight", "minutes": "singing time",
         "built": "sand creation", "found": "beach find", "carried": "prop", "spot": "hiding spot"}
BY_TITLE = {("Board Game Café", "length"): "playing time", ("The Parade Floats", "length"): "float length",
            ("Garden Bugs", "final place"): "hunting spot", ("Charity Fun Run", "time"): "finishing time", ("Breakfast in Bed", "time"): "serving time"}

def fix_intro(title, intro):
    def rep(m):
        words = re.split(r", | and ", m.group(2))
        words = [BY_TITLE.get((title, w)) or NOUNS.get(w, w) for w in words]
        return f"to {m.group(1)} " + (", ".join(words[:-1]) + " and " + words[-1] if len(words) > 1 else words[0]) + "."
    return re.sub(r"to (their|his) ([^.]*)\.$", rep, intro)

def fix_intros(o):
    if isinstance(o, list): return [fix_intros(x) for x in o]
    if isinstance(o, dict):
        o = {k: fix_intros(v) for k, v in o.items()}
        if isinstance(o.get("intro"), str) and isinstance(o.get("title"), str): o["intro"] = fix_intro(o["title"], o["intro"])
        return o
    return o
