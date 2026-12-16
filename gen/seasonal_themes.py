"""Holiday logic-puzzle themes for the seasonal puzzle packs (same format as themes.py)."""
from themes import cat, num, _fix_special

SEASONAL = {}
def add(key, **t):
    _fix_special(t); SEASONAL.setdefault(key, []).append(t)

add("christmas", title="The Cookie Swap",
    intro="{N} neighbours met for the annual Christmas cookie swap. Work out who baked which cookies, which tin they brought and how many cookies were in it.",
    cats=[cat("Cookie", ["gingerbread", "shortbread", "snickerdoodles", "macaroons", "biscotti", "florentines"],
              "the {x} baker", "baked {x}", "did not bake {x}"),
          cat("Tin", ["red", "green", "gold", "silver", "tartan", "blue"],
              "the neighbour with the {x} tin", "brought the {x} tin", "did not bring the {x} tin"),
          cat("Ribbon", ["velvet", "striped", "satin", "lace", "twine", "glitter"],
              "the neighbour who tied a {x} ribbon", "tied a {x} ribbon", "did not tie a {x} ribbon"),
          num("Cookies", [12, 18, 24, 30, 36], "{v}", "the neighbour who brought {v} cookies", "brought {v} cookies", "did not bring {v} cookies",
              "brought {d} more cookies than", "brought more cookies than", "{d}")])
add("christmas", title="Carol Singers",
    intro="{N} carol singers went door to door on Christmas Eve. Match each singer to their favourite carol, their instrument and how long they sang at the last house.",
    cats=[cat("Carol", ["Silent Night", "Jingle Bells", "Deck the Halls", "O Holy Night", "Joy to the World", "Away in a Manger"],
              "the singer who chose {x}", "chose {x}", "did not choose {x}"),
          cat("Instrument", ["bells", "flute", "guitar", "tambourine", "violin", "recorder"],
              "the singer with the {x}", "played the {x}", "did not play the {x}"),
          cat("Scarf", ["red", "green", "white", "striped", "spotted", "golden"],
              "the singer in the {x} scarf", "wore the {x} scarf", "did not wear the {x} scarf"),
          num("Minutes", [5, 10, 15, 20, 25], "{v} min", "the singer who sang for {v} minutes", "sang for {v} minutes", "did not sing for {v} minutes",
              "sang {d} longer than", "sang longer than", "{d} minutes")])
add("new-year", title="New Year's Resolutions",
    intro="{N} friends each made a New Year's resolution at midnight. Work out each friend's resolution, the snack they brought to the party and the month they finally started.",
    cats=[cat("Resolution", ["running", "Spanish", "reading", "baking bread", "cycling", "guitar"],
              "the friend who resolved to take up {x}", "resolved to take up {x}", "did not resolve to take up {x}"),
          cat("Snack", ["cheese straws", "mince pies", "olives", "sausage rolls", "popcorn", "chocolate"],
              "the friend who brought {x}", "brought {x}", "did not bring {x}"),
          cat("Drink", ["cider", "cocoa", "punch", "lemonade", "tea", "fizz"],
              "the friend drinking {x}", "drank {x} at midnight", "did not drink {x}"),
          num("Month", [1, 2, 3, 4, 5], "{m}", "the friend who started in {m}", "started in {m}", "did not start in {m}",
              "started {d} later than", "started later than", "{d} months")])
add("valentines", title="Valentine's Cards",
    intro="{N} classmates each made a Valentine's card. Find out which flower each one drew, what colour envelope they used and how many hearts they stuck on.",
    cats=[cat("Flower", ["roses", "tulips", "daisies", "violets", "sunflowers", "lilies"],
              "the classmate who drew {x}", "drew {x}", "did not draw {x}"),
          cat("Envelope", ["pink", "red", "white", "purple", "gold", "silver"],
              "the classmate with the {x} envelope", "used a {x} envelope", "did not use a {x} envelope"),
          cat("Sweet", ["fudge", "toffee", "candy hearts", "truffles", "marshmallows", "jelly beans"],
              "the classmate who added {x}", "added {x}", "did not add {x}"),
          num("Hearts", [3, 4, 5, 6, 7], "{v} hearts", "the classmate who stuck on {v} hearts", "stuck on {v} hearts", "did not stick on {v} hearts",
              "stuck on {d} more than", "stuck on more hearts than", "{d} hearts")])
add("st-patricks", title="The Parade Floats",
    intro="{N} friends each built a float for the St Patrick's Day parade. Work out each friend's float, the music they played and how long their float was.",
    cats=[cat("Float", ["shamrock", "harp", "rainbow", "pot of gold", "Celtic knot", "castle"],
              "the friend with the {x} float", "built the {x} float", "did not build the {x} float"),
          cat("Music", ["fiddle", "tin whistle", "bodhran", "accordion", "uilleann pipes", "banjo"],
              "the friend playing the {x}", "played the {x}", "did not play the {x}"),
          cat("Hat", ["green bowler", "top hat", "flat cap", "beanie", "straw boater", "shamrock headband"],
              "the friend in the {x}", "wore the {x}", "did not wear the {x}"),
          num("Length", [4, 5, 6, 7, 8], "{v} m", "the friend whose float was {v} metres long", "had a {v}-metre float", "did not have a {v}-metre float",
              "had a float {d} longer than", "had a longer float than", "{d} metres")])
add("easter", title="The Egg Hunt",
    intro="{N} children joined the Easter egg hunt in the village garden. Find out where each child searched, the colour of their basket and how many eggs they found.",
    cats=[cat("Spot", ["hedge", "shed", "pond", "bench", "apple tree", "flower bed"],
              "the child who searched by the {x}", "searched by the {x}", "did not search by the {x}"),
          cat("Basket", ["yellow", "pink", "blue", "green", "purple", "orange"],
              "the child with the {x} basket", "carried the {x} basket", "did not carry the {x} basket"),
          cat("Treat", ["chocolate bunny", "jelly beans", "hot cross bun", "marshmallow chick", "caramel egg", "lollipop"],
              "the child who saved the {x}", "saved the {x} for last", "did not save the {x}"),
          num("Eggs", [3, 4, 5, 6, 7], "{v} eggs", "the child who found {v} eggs", "found {v} eggs", "did not find {v} eggs",
              "found {d} more than", "found more eggs than", "{d} eggs")])
