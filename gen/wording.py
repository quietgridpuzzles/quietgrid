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
