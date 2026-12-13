# Each theme: intro (uses {n} and {N} for number word), people pool, categories.
# Category: label, items, ref (noun phrase for the person), fact, neg (verb phrases).
# Numeric category adds: values, show (display), more ("{d}" placeholder), gt.

NUMWORD = {3: "Three", 4: "Four", 5: "Five"}

def cat(label, items, ref, fact, neg):
    return dict(label=label, items=items, ref=ref, fact=fact, neg=neg, numeric=False)

def num(label, values, show, ref, fact, neg, more, gt, diff):
    return dict(label=label, items=[show.replace("{v}", str(v)) for v in values], values=values,
                ref=ref, fact=fact, neg=neg, more=more, gt=gt, diff=diff, numeric=True)

NAMES_A = ["Alice", "Bruno", "Clara", "Dev", "Elena", "Felix", "Greta", "Hugo", "Iris", "Jonas", "Kira", "Leo", "Mila", "Nadia", "Oscar", "Priya", "Quinn", "Rosa", "Sam", "Tara", "Uma", "Victor", "Wren", "Yusuf", "Zoe"]

THEMES = [
 dict(title="The Village Pie Contest",
      intro="{N} bakers entered the village pie contest. Work out who baked which pie, and how each one placed with the judges.",
      cats=[
        cat("Pie", ["apple", "cherry", "pecan", "pumpkin", "lemon", "blueberry", "peach"],
            "the {x} pie baker", "baked the {x} pie", "did not bake the {x} pie"),
        num("Score", [6, 7, 8, 9, 10], "{v} pts", "the baker who scored {v} points", "scored {v} points", "did not score {v} points",
            "scored {d} more than", "scored higher than", "{d} points"),
        cat("Crust", ["lattice", "crumble", "double", "open", "braided"],
            "the baker with the {x} crust", "used a {x} crust", "did not use a {x} crust"),
      ]),
 dict(title="Morning Train",
      intro="{N} commuters caught the same morning train. Match each commuter to their stop, their coffee and their seat car.",
      cats=[
        cat("Stop", ["Ashford", "Brook Lane", "Cedar Hill", "Dunmore", "Elm Park", "Fairview"],
            "the commuter going to {x}", "gets off at {x}", "does not get off at {x}"),
        cat("Coffee", ["latte", "espresso", "flat white", "cappuccino", "mocha", "americano"],
            "the {x} drinker", "ordered a {x}", "did not order a {x}"),
        num("Car", [1, 2, 3, 4, 5], "car {v}", "the commuter in car {v}", "sat in car {v}", "did not sit in car {v}",
            "sat {d} further back than", "sat further back than", "{d} cars"),
      ]),
 dict(title="Garden Club",
      intro="{N} members of the garden club each grew a prize plant this year. Find each grower's plant, its height and the fertiliser they swear by.",
      cats=[
        cat("Plant", ["sunflower", "tomato", "dahlia", "runner bean", "foxglove", "hollyhock"],
            "the {x} grower", "grew the {x}", "did not grow the {x}"),
        num("Height", [120, 130, 140, 150, 160], "{v} cm", "the grower whose plant reached {v} cm", "grew a plant of {v} cm", "did not grow a plant of {v} cm",
            "grew a plant {d} taller than", "grew a taller plant than", "{d} cm"),
        cat("Fertiliser", ["compost", "seaweed", "bone meal", "manure", "nettle tea"],
            "the person who used {x}", "used {x}", "did not use {x}"),
      ]),
 dict(title="Book Club Picks",
      intro="{N} friends each chose a book for the club this year. Match each reader to their book's genre, the month they hosted, and their snack.",
      cats=[
        cat("Genre", ["mystery", "sci-fi", "romance", "history", "fantasy", "travel"],
            "the {x} fan", "picked a {x} book", "did not pick a {x} book"),
        num("Month", [1, 2, 3, 4, 5], "{m}", "the host in {m}", "hosted in {m}", "did not host in {m}",
            "hosted {d} later than", "hosted later than", "{d} months"),
        cat("Snack", ["scones", "olives", "brownies", "cheese", "popcorn", "fruit"],
            "the reader who brought {x}", "brought {x}", "did not bring {x}"),
      ]),
 dict(title="Dog Show",
      intro="{N} owners showed their dogs at the county fair. Find each owner's breed, the dog's name and its place in the final ring.",
      cats=[
        cat("Breed", ["beagle", "collie", "poodle", "boxer", "dachshund", "terrier"],
            "the {x} owner", "owns the {x}", "does not own the {x}"),
        cat("Dog", ["Biscuit", "Pepper", "Max", "Luna", "Rocket", "Daisy"],
            "the owner of {x}", "brought {x}", "did not bring {x}"),
        num("Place", [1, 2, 3, 4, 5], "#{v}", "the owner who placed #{v}", "placed #{v}", "did not place #{v}",
            "placed {d} lower than", "placed lower than", "{d} places"),
      ]),
 dict(title="Bike Repair Shop",
      intro="{N} customers dropped off bikes for repair on Saturday. Match each customer to their bike colour, the repair, and the price they paid.",
      cats=[
        cat("Colour", ["red", "blue", "green", "black", "yellow", "silver"],
            "the owner of the {x} bike", "brought a {x} bike", "did not bring a {x} bike"),
        cat("Repair", ["brakes", "chain", "flat tyre", "gears", "lights", "wheel"],
            "the customer who needed {x}", "needed {x} fixed", "did not need {x} fixed"),
        num("Price", [15, 20, 25, 30, 35], "${v}", "the customer who paid ${v}", "paid ${v}", "did not pay ${v}",
            "paid {d} more than", "paid more than", "${d}"),
      ]),
 dict(title="Weekend Hikers",
      intro="{N} hikers each walked a different trail last weekend. Find each hiker's trail, its length and what wildlife they spotted.",
      cats=[
        cat("Trail", ["Ridge Path", "Lakeshore", "Old Mill", "Pine Loop", "Falls Walk", "Heath Way"],
            "the hiker on {x}", "walked {x}", "did not walk {x}"),
        num("Distance", [6, 8, 10, 12, 14], "{v} km", "the hiker who walked {v} km", "walked {v} km", "did not walk {v} km",
            "walked {d} further than", "walked further than", "{d} km"),
        cat("Spotted", ["a deer", "a hawk", "a fox", "an owl", "a heron", "a hare"],
            "the hiker who saw {x}", "saw {x}", "did not see {x}"),
      ]),
 dict(title="Music Lessons",
      intro="{N} adults signed up for music lessons this autumn. Match each learner to their instrument, their teacher and their weekly lesson day.",
      cats=[
        cat("Instrument", ["piano", "cello", "guitar", "flute", "drums", "violin"],
            "the {x} student", "learns the {x}", "does not learn the {x}"),
        cat("Teacher", ["Ms. Park", "Mr. Holt", "Ms. Reyes", "Mr. Ivanov", "Ms. Okafor"],
            "the student taught by {x}", "is taught by {x}", "is not taught by {x}"),
        num("Day", [1, 2, 3, 4, 5], "{wd}", "the {wd} student", "has lessons on {wd}", "does not have lessons on {wd}",
            "has lessons {d} later in the week than", "has lessons later in the week than", "{d} days"),
      ]),
 dict(title="Food Truck Festival",
      intro="{N} food trucks lined up at the summer festival. Work out each owner's dish, the truck colour and how many meals they sold.",
      cats=[
        cat("Dish", ["tacos", "noodles", "falafel", "burgers", "dumplings", "crepes"],
            "the {x} seller", "sold {x}", "did not sell {x}"),
        cat("Truck", ["orange", "teal", "white", "purple", "red", "lime"],
            "the owner of the {x} truck", "runs the {x} truck", "does not run the {x} truck"),
        num("Meals", [80, 90, 100, 110, 120], "{v}", "the owner who sold {v} meals", "sold {v} meals", "did not sell {v} meals",
            "sold {d} more meals than", "sold more meals than", "{d}"),
      ]),
 dict(title="Pottery Class",
      intro="{N} students finished a piece in pottery class. Match each student to the piece they made, its glaze and how many hours it took.",
      cats=[
        cat("Piece", ["vase", "mug", "bowl", "plate", "teapot", "jug"],
            "the student who made the {x}", "made the {x}", "did not make the {x}"),
        cat("Glaze", ["celadon", "cobalt", "ash", "rust", "cream", "black"],
            "the student who used {x} glaze", "used {x} glaze", "did not use {x} glaze"),
        num("Hours", [3, 4, 5, 6, 7], "{v} h", "the student who spent {v} hours", "spent {v} hours", "did not spend {v} hours",
            "spent {d} longer than", "spent longer than", "{d} hours"),
      ]),
 dict(title="Chess Club Ladder",
      intro="{N} players met at the chess club. Find each player's favourite opening, their age and their home town.",
      cats=[
        cat("Opening", ["Sicilian", "French", "London", "Caro-Kann", "Italian", "English"],
            "the {x} player", "plays the {x}", "does not play the {x}"),
        num("Age", [25, 30, 35, 40, 45], "{v}", "the {v}-year-old", "is {v} years old", "is not {v} years old",
            "is {d} older than", "is older than", "{d} years"),
        cat("Town", ["Bramley", "Hollow", "Kesby", "Marsh End", "Wexford", "Oakham"],
            "the player from {x}", "lives in {x}", "does not live in {x}"),
      ]),
 dict(title="Holiday Postcards",
      intro="{N} friends each sent a postcard from a different holiday. Work out where each one went, how they travelled and how many nights they stayed.",
      cats=[
        cat("Place", ["Lisbon", "Oslo", "Kyoto", "Lima", "Cairo", "Quebec"],
            "the friend who visited {x}", "went to {x}", "did not go to {x}"),
        cat("Travel", ["train", "ferry", "plane", "coach", "car", "bike"],
            "the friend who went by {x}", "travelled by {x}", "did not travel by {x}"),
        num("Nights", [3, 4, 5, 6, 7], "{v} nights", "the friend who stayed {v} nights", "stayed {v} nights", "did not stay {v} nights",
            "stayed {d} longer than", "stayed longer than", "{d} nights"),
      ]),
]

MONTHS = ["January", "February", "March", "April", "May"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

def _fix_special(t):
    for c in t["cats"]:
        if c.get("numeric") and "{m}" in c["ref"]:
            c["items"] = MONTHS[:]
            for k in ("ref", "fact", "neg"):
                c[k] = c[k].replace("{m}", "{x}")
        elif c.get("numeric") and "{wd}" in c["ref"]:
            c["items"] = WEEKDAYS[:]
            for k in ("ref", "fact", "neg"):
                c[k] = c[k].replace("{wd}", "{x}")
        elif c.get("numeric"):
            for k in ("ref", "fact", "neg"):
                c[k] = c[k].replace("{v}", "{x}")
for _t in THEMES:
    _fix_special(_t)

THEMES += [
 dict(title="Charity Fun Run",
      intro="{N} runners took part in the charity fun run. Match each runner to their costume, their charity and their finishing time.",
      cats=[
        cat("Costume", ["pirate", "banana", "superhero", "dinosaur", "chef", "astronaut"],
            "the runner dressed as a {x}", "dressed as a {x}", "did not dress as a {x}"),
        cat("Charity", ["the shelter", "the library", "the hospice", "the food bank", "the zoo"],
            "the runner raising money for {x}", "ran for {x}", "did not run for {x}"),
        num("Time", [24, 26, 28, 30, 32], "{v} min", "the runner who finished in {v} minutes", "finished in {v} minutes", "did not finish in {v} minutes",
            "finished {d} slower than", "finished slower than", "{d} minutes"),
      ]),
 dict(title="Quiz Night",
      intro="{N} teams played at the pub quiz. Find each captain's team name, their best round and their final score.",
      cats=[
        cat("Team", ["Brainstorm", "Quizzards", "Know-Alls", "Smarties", "Owls", "Pundits"],
            "the captain of the {x}", "captains the {x}", "does not captain the {x}"),
        cat("Round", ["music", "sport", "geography", "film", "science", "history"],
            "the captain whose best round was {x}", "did best in {x}", "did not do best in {x}"),
        num("Score", [40, 42, 44, 46, 48], "{v}", "the captain whose team scored {v}", "scored {v}", "did not score {v}",
            "scored {d} more than", "scored more than", "{d} points"),
      ]),
 dict(title="Allotment Harvest",
      intro="{N} neighbours share an allotment. Work out each one's best crop, their plot number and how much they harvested.",
      cats=[
        cat("Crop", ["potatoes", "carrots", "onions", "leeks", "beetroot", "kale"],
            "the {x} grower", "grew the best {x}", "did not grow the best {x}"),
        cat("Plot", ["plot A", "plot B", "plot C", "plot D", "plot E"],
            "the neighbour on {x}", "works {x}", "does not work {x}"),
        num("Harvest", [4, 6, 8, 10, 12], "{v} kg", "the neighbour who harvested {v} kg", "harvested {v} kg", "did not harvest {v} kg",
            "harvested {d} more than", "harvested more than", "{d} kg"),
      ]),
 dict(title="Birdwatching Morning",
      intro="{N} birdwatchers met at dawn by the lake. Match each watcher to the bird they spotted first, their binoculars and when they arrived.",
      cats=[
        cat("Bird", ["kingfisher", "heron", "woodpecker", "egret", "osprey", "wren"],
            "the watcher who saw the {x}", "saw the {x} first", "did not see the {x} first"),
        cat("Binoculars", ["8x32", "8x42", "10x42", "10x50", "12x50"],
            "the watcher with {x} binoculars", "used {x} binoculars", "did not use {x} binoculars"),
        num("Arrival", [5, 10, 15, 20, 25], "6:{v}", "the watcher who arrived at {x}", "arrived at {x}", "did not arrive at {x}",
            "arrived {d} later than", "arrived later than", "{d} minutes"),
      ]),
 dict(title="Board Game Café",
      intro="{N} friends each brought a favourite game to the café. Find each friend's game, their drink and how long their game lasted.",
      cats=[
        cat("Game", ["Scrabble", "dominoes", "backgammon", "mahjong", "checkers", "rummy"],
            "the friend who brought {x}", "brought {x}", "did not bring {x}"),
        cat("Drink", ["chai", "lemonade", "cocoa", "iced tea", "cider", "smoothie"],
            "the friend drinking {x}", "ordered {x}", "did not order {x}"),
        num("Length", [30, 40, 50, 60, 70], "{v} min", "the friend whose game lasted {v} minutes", "played for {v} minutes", "did not play for {v} minutes",
            "played {d} longer than", "played longer than", "{d} minutes"),
      ]),
 dict(title="Knitting Circle",
      intro="{N} knitters finished a project at this month's circle. Match each knitter to their project, the yarn colour and how many balls of yarn they used.",
      cats=[
        cat("Project", ["scarf", "hat", "jumper", "blanket", "mittens", "socks"],
            "the knitter who made the {x}", "made the {x}", "did not make the {x}"),
        cat("Yarn", ["mustard", "navy", "forest", "rose", "grey", "plum"],
            "the knitter using {x} yarn", "used {x} yarn", "did not use {x} yarn"),
        num("Balls", [2, 3, 4, 5, 6], "{v} balls", "the knitter who used {v} balls", "used {v} balls", "did not use {v} balls",
            "used {d} more than", "used more yarn than", "{d} balls"),
      ]),
 dict(title="Science Fair",
      intro="{N} students entered the school science fair. Work out each student's project topic, their teacher and the score the judges gave.",
      cats=[
        cat("Topic", ["volcanoes", "magnets", "plants", "rockets", "weather", "crystals"],
            "the student who studied {x}", "studied {x}", "did not study {x}"),
        cat("Teacher", ["Mrs. Lund", "Mr. Bose", "Ms. Hart", "Mr. Cole", "Ms. Fry"],
            "the student in {x}'s class", "is in {x}'s class", "is not in {x}'s class"),
        num("Score", [70, 75, 80, 85, 90], "{v}", "the student who scored {v}", "scored {v}", "did not score {v}",
            "scored {d} more than", "scored higher than", "{d} points"),
      ]),
 dict(title="Lighthouse Keepers",
      intro="{N} keepers once looked after lighthouses along the coast. Match each keeper to their lighthouse, its colour and how many years they served.",
      cats=[
        cat("Lighthouse", ["Gull Point", "Black Rock", "North Spit", "Seal Bay", "Storm Head"],
            "the keeper of {x}", "kept {x}", "did not keep {x}"),
        cat("Colour", ["red and white", "all white", "black and white", "yellow", "green"],
            "the keeper of the {x} tower", "kept a {x} tower", "did not keep a {x} tower"),
        num("Years", [8, 10, 12, 14, 16], "{v} years", "the keeper who served {v} years", "served {v} years", "did not serve {v} years",
            "served {d} longer than", "served longer than", "{d} years"),
      ]),
]
for _t in THEMES[-8:]:
    _fix_special(_t)

for _t in THEMES:
    if _t["title"] == "Birdwatching Morning":
        for _c in _t["cats"]:
            if _c["numeric"]:
                _c["items"] = ["6:05", "6:10", "6:15", "6:20", "6:25"]; _c["use_item"] = True
