"""Kids' crosswords: 6 themed sets with hand-written clues -> data/crosswords.json"""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import crossword as X
SETS = {
 "Animals": {"LION": "The king of the jungle", "ZEBRA": "A horse-like animal with black and white stripes", "OWL": "A bird that hoots at night",
             "FROG": "It hops and says ribbit", "SNAKE": "A long animal with no legs", "TIGER": "A big striped cat", "MONKEY": "It swings from trees and loves bananas", "DUCK": "It quacks and swims on ponds"},
 "Food": {"APPLE": "A crunchy red or green fruit", "BREAD": "You make toast from it", "CHEESE": "Mice love it", "PIZZA": "A round dish with tomato and cheese on top",
          "EGG": "A hen lays it", "CARROT": "An orange vegetable rabbits like", "SOUP": "You eat it hot from a bowl with a spoon", "BANANA": "A long yellow fruit"},
 "Weather": {"RAIN": "Water falling from the clouds", "SNOW": "Cold white flakes", "SUN": "It shines in the sky by day", "WIND": "It blows kites up high",
             "CLOUD": "A white fluffy shape in the sky", "RAINBOW": "Seven colours in an arch", "STORM": "Thunder and lightning", "FOG": "A thick mist that is hard to see through"},
 "At School": {"BOOK": "You read it", "PENCIL": "You write with it and can rub it out", "TEACHER": "The grown-up who runs the class", "DESK": "A table you sit at in class",
               "RULER": "It helps you draw straight lines", "BAG": "You carry your things in it", "LUNCH": "A meal in the middle of the day", "BELL": "It rings at the end of break"},
 "Body": {"HAND": "It has five fingers", "NOSE": "You smell with it", "EAR": "You hear with it", "KNEE": "The middle of your leg bends here",
          "MOUTH": "You eat and talk with it", "FOOT": "You put a shoe on it", "EYE": "You see with it", "HAIR": "It grows on your head"},
 "Seaside": {"SAND": "You build castles with it", "SHELL": "You may find one on the beach", "WAVE": "Water rolling onto the shore", "CRAB": "It walks sideways",
             "BOAT": "It floats on the water", "FISH": "It swims and has fins", "BUCKET": "You carry sand or water in it", "SPADE": "You dig with it"},
}
rng = random.Random(1225)
out = []
for name, clues in SETS.items():
    p = X.build(list(clues), rng, min_words=6)
    assert p, name
    for e in p["entries"]: e["clue"] = clues[e["word"]]
    p["theme"] = name; out.append(p)
    print(name, p["w"], p["h"], len(p["entries"]))
    print("\n".join("".join(ch or "." for ch in row) for row in p["grid"]))
json.dump(out, open(os.path.join(ROOT, "data", "crosswords.json"), "w"), separators=(",", ":"))
