"""Hand-written page copy. Keep every page useful on its own: real tips, not filler."""

SUDOKU_HUB = """
<p>Sudoku is a 9 by 9 grid split into nine 3 by 3 boxes. Fill every empty square with a digit from 1 to 9 so that each row, each column and each box contains every digit exactly once. You never need arithmetic: the numbers are only symbols, and every puzzle here can be finished by logic alone, without guessing.</p>
<p>All of our free sudoku puzzles are made and checked by computer to have exactly one solution. You can print them (one puzzle per sheet, answers on a separate page) or fill them in right here on screen and press <em>Check</em> when you are done.</p>
"""

SUDOKU_TIPS = """
<h2>How to solve sudoku: three techniques that crack most puzzles</h2>
<ol>
<li><strong>Scan for a missing digit.</strong> Pick a digit, say 5, and look at one box. If 5s in neighbouring rows and columns block every square but one, that last square must be the 5. Work through 1 to 9 box by box.</li>
<li><strong>Find the only candidate.</strong> Look at a single empty square and rule out every digit already in its row, column and box. If only one digit is left, write it in.</li>
<li><strong>Use pencil marks.</strong> On harder puzzles, write the possible digits small in the corner of each square. As the grid fills up, the marks disappear one by one until a square has a single option.</li>
</ol>
<p>If you get stuck, step away for a minute. A fresh look nearly always reveals a square you missed. And if you made a mistake, the answers below every puzzle let you check your work.</p>
"""

SUDOKU_LEVEL = {
 "easy": ("Easy Sudoku Printable: Free Puzzles with Answers",
          "Free printable easy sudoku puzzles with answers. 36 to 40 starting numbers, one puzzle per page, solvable without guessing. Print or play online.",
          """<p>These easy sudoku puzzles start with 36 to 40 numbers already filled in, so you can solve them using just the two basic techniques: scanning a box for a missing digit and finding a square with only one possible number. They are ideal for beginners, children learning logic, or a relaxed coffee break.</p>
<p>Each puzzle prints on its own sheet in large, clear squares with room for pencil marks. Answers come on a separate page so nobody peeks by accident.</p>"""),
 "medium": ("Medium Sudoku Printable: Free Puzzles with Answers",
          "Free printable medium sudoku puzzles with answers. 28 to 31 starting numbers, one per page, logic only. Print them or solve online.",
          """<p>Medium sudoku puzzles start with 28 to 31 numbers. You will need to look across the whole grid more often, and pencil marks start to pay off. Every puzzle still yields to pure logic: if you are stuck, there is always a square somewhere that has only one possible digit.</p>
<p>A good habit at this level is to finish the most crowded box or row first. Each digit you add there opens up the rows and columns around it.</p>"""),
 "hard": ("Hard Sudoku Printable: Free Puzzles with Answers",
          "Free printable hard sudoku with answers. Each one needs pencil marks and at least one real technique such as pointing pairs or naked pairs. No guessing.",
          """<p>Our hard sudoku puzzles are graded by the techniques they need, not just by how few numbers they start with. Every puzzle on this page gets stuck if you only use singles: at some point you must write in candidates and use a technique such as a <strong>pointing pair</strong>, <strong>box/line reduction</strong>, or a <strong>naked or hidden pair</strong>. Our solver checked each one step by step, the way a person solves, so you never need to guess.</p>
<p>New to these techniques? Our <a href="{base}/guides/how-to-solve-sudoku/">illustrated guide to solving sudoku</a> explains each one with a diagram.</p>"""),
 "expert": ("Expert Sudoku Printable: Very Hard Puzzles with Answers",
          "Free printable expert sudoku with answers. Each puzzle needs an advanced technique such as an X-wing, swordfish or hidden triple. Logic only, no guessing.",
          """<p>These are the hardest puzzles on the site. Each expert sudoku was chosen because our step-by-step solver could not finish it without an advanced technique: an <strong>X-wing</strong>, a <strong>swordfish</strong>, or a <strong>naked or hidden triple</strong>. Easier techniques get you a long way, then the grid locks up until you find the pattern.</p>
<p>They still need no guessing. If you are stuck, make sure your pencil marks are complete, then work through the routine in our <a href="{base}/guides/how-to-solve-sudoku/">sudoku solving guide</a>.</p>"""),
 "x-wing": ("X-Wing Sudoku Puzzles: Practice the X-Wing Technique",
          "Printable sudoku puzzles that can only be solved with an X-wing. Practice the technique on real puzzles, with answers and a step-by-step explanation.",
          """<p>Most sudoku collections never tell you which technique a puzzle needs. These do. Every puzzle here was checked by our solver: it can be solved with singles, pointing pairs and pairs up to a point, and then <strong>requires an X-wing</strong> to continue. That makes them ideal practice once you have learned the pattern.</p>
<p>Quick reminder: find a digit that has exactly two possible squares in each of two rows, lined up in the same two columns. The digit must take one diagonal of that rectangle, so it can be removed from the rest of both columns. (Rows and columns can be swapped.) See the <a href="{base}/guides/how-to-solve-sudoku/#x-wing">X-wing section of our guide</a> for a worked diagram.</p>"""),
 "large-print": ("Large Print Sudoku Printable: Free Easy Puzzles",
          "Free large print sudoku: one big 9x9 grid per page with extra-large bold numbers. Easy puzzles for seniors and anyone who wants to skip the squinting.",
          """<p>These large print sudoku puzzles fill a whole sheet of paper with one grid, using big bold digits and wide squares that leave plenty of room for notes. They are easy-level puzzles, which makes them a calm, enjoyable daily habit for seniors, for people with low vision, or for anyone who simply prefers a bigger page.</p>
<p>Print on Letter or A4 paper. Answers are on a separate page in the same large type. Running an activity session? See our <a href=\"{base}/guides/puzzles-for-seniors/\">guide to puzzles for seniors</a>, and try our <a href=\"{base}/word-search/large-print/\">large print word searches</a> too. All our large print puzzles, including easy logic puzzles, are on one page: <a href=\"{base}/large-print-puzzles/\">large print puzzles for seniors</a>.</p>"""),
}

LOGIC_HUB = """
<p>A logic grid puzzle tells a short story with a few people and their choices: who baked which pie, who caught which train, who scored how many points. A list of clues gives you just enough information to work out every match. The grid helps you keep track: mark an <strong>X</strong> when a clue rules a pairing out, and a <strong>dot</strong> when you know a pairing is true.</p>
<p>Our free logic grid puzzles are original, printable and come with full answers. Each one was checked by computer to have exactly one solution that can be reached by reasoning alone. On screen you can click the grid squares to cycle between blank, X and dot.</p>
"""

LOGIC_TIPS = """
<h2>How to solve logic grid puzzles</h2>
<ol>
<li><strong>Start with the direct clues.</strong> "Zoe scored 70" gives you a dot straight away. Put X marks in the rest of that row and column, because each person matches exactly one item in each category.</li>
<li><strong>Turn "not" clues into X marks.</strong> "The cherry pie baker did not use the lattice crust" is an X in the Pie by Crust section.</li>
<li><strong>Read comparison clues twice.</strong> "Priya scored 15 more than the rocket student" tells you three things: Priya did not study rockets, Priya did not get the lowest score, and the rocket student did not get the highest.</li>
<li><strong>Share what you know across sections.</strong> If Priya has the cherry pie, and Priya has 8 points, then cherry pie and 8 points belong together too. Copying dots and X marks between sections is where most puzzles open up.</li>
</ol>
"""

LOGIC_LEVEL = {
 "easy": ("Easy Logic Grid Puzzles Printable with Answers",
          "Free printable easy logic grid puzzles with answers. Four people, three categories and short clue lists. Great for beginners and classrooms.",
          """<p>Easy logic grid puzzles have four people and three categories, with up to nine clues each. They are perfect for learning how the grid works, for older kids and teens, or for a quick warm-up. Most of the reasoning is direct: a clue tells you a match or rules one out, and you follow the consequences.</p>"""),
 "medium": ("Medium Logic Grid Puzzles Printable with Answers",
          "Free printable medium logic grid puzzles with answers. Four people, four categories and trickier comparison clues. Print or solve online.",
          """<p>Medium logic puzzles add a fourth category, so you are juggling three grids of facts at once. Expect more comparison clues ("two days later than", "scored more than") and "either/or" clues where one of two people matches. The key skill at this level is carrying a dot from one section into the others.</p>"""),
 "hard": ("Hard Logic Grid Puzzles Printable with Answers",
          "Free printable hard logic grid puzzles for adults, with answers. Five people, four categories and tightly trimmed clue lists. No guessing needed.",
          """<p>Hard logic grid puzzles have five people and four categories, and the clue lists were trimmed so that no clue is wasted. Several chains of reasoning are needed before the first dot appears. If you enjoy the classic Einstein puzzle, these are for you. Take your time and keep your grid tidy.</p>"""),
}

MYSTERY = ("Printable Mystery Logic Puzzles: Free Whodunits with Answers",
           "Free printable whodunit logic puzzles for adults. Fill the logic grid, then use the evidence to name the culprit. Cozy, no violence, answers included.",
           """<p>Each of these mystery logic puzzles is a small, cozy whodunit: a missing brooch at a country house, salt in the sugar tin at a village bake-off, a scarecrow prank at the allotments. Solve it like a normal logic grid puzzle, then read the evidence line. It points to one detail, and only one suspect fits it.</p>
<p>They make a fun activity for a book club, a party or a family evening. Print one per person and see who names the culprit first. Every puzzle has exactly one solution, and the answer at the bottom reveals the full grid and the guilty party.</p>""")

WS_HUB = """
<p>Find every word in the list hidden in the grid of letters. Words run in straight lines: forward, down or diagonally on the easier puzzles, and in any of the eight directions, including backwards, on the harder ones. Circle each word as you find it and cross it off the list.</p>
<p>Every themed page below has two free printable word searches: a gentle one with words only running forward, down and diagonally down, and a challenging one where words can run in all directions. Each word appears exactly once, which our computer checks for every grid. Answers are included. The grids use large, clear letters, so they work well as large print word searches for seniors too.</p>
"""

WS_THEMES = {
 "Christmas": "Stockings, tinsel, reindeer and gingerbread: this Christmas word search is a cosy activity for the holidays. Print a stack for the kids' table at Christmas dinner, tuck one into a card, or bring them along for a quiet hour with grandparents.",
 "Winter Weather": "Snowflakes, icicles, mittens and a blizzard outside the window. This winter word search suits a snow day at home, a classroom in January, or a warm drink by the radiator.",
 "New Year": "Countdowns, confetti, resolutions and a fresh calendar. Use this New Year word search at a New Year's Eve party for kids, as a January morning work sheet in class, or for yourself while you plan the year ahead.",
 "Dinosaurs": "Tyrannosaurus, triceratops, stegosaurus and a fossil or two. Fifteen prehistoric words for young dinosaur fans, including the pterodactyl, which flew in the age of the dinosaurs but was not a dinosaur itself. A good quiz question for afterwards!",
 "Books of the Bible": "Fifteen books of the Bible, from Genesis and Exodus through the Psalms and the prophets to Matthew and Mark. A gentle activity for Sunday school, a church bulletin, a Bible study group or a quiet afternoon.",
 "Fruit Bowl": "Apples, bananas, mangoes and kiwis. A fruity word search for children learning their fruit names, and for anyone planning a healthy snack.",
 "Vegetables": "Carrots, parsnips, broccoli and leeks. A vegetable word search for kitchen gardeners, school healthy-eating weeks and picky eaters alike.",
 "Music": "Pianos, violins, trumpets and the words of the concert hall: melody, rhythm, tempo and sonata. A music word search for music lessons and choir members.",
 "Safari": "Lions, zebras, giraffes, meerkats and warthogs. A safari animals word search for young explorers, zoo trips and animal-themed classrooms.",
 "Sports": "Tennis, cricket, rugby, archery and fencing: fourteen sports from the park to the Olympic arena. A sports word search for fans and players of every age.",
 "American States": "Texas, Ohio, Alaska and Vermont: fourteen of the fifty US states hidden in the grid. A handy geography warm-up for students, and a fun one for road-trip planners.",
 "Fairy Tales": "Castles, dragons, wizards, goblins and a magic wand. A fairy tale word search for story time, book week and young readers who love once upon a time.",
 "Birthday Party": "Balloons, candles, presents, streamers and wishes. A birthday party word search for a party activity table, a goody bag or a birthday card surprise.",
 "School Days": "Pencils sharpened, a new satchel and a lunchbox ready by the door. This school word search suits the first week back in September, a classroom early-finisher box, or a quiet half hour at home the evening before term starts.",
 "Road Trip": "Suitcases packed, snacks within reach and the satnav on. This road trip word search is made for the back seat: print a few copies before a long summer drive, or use it as a holiday activity at a campsite or caravan.",
 "Fathers Day": "Barbecues, fishing trips, terrible jokes and the annual pair of socks. This Father's Day word search is ready for 20 June 2027, the date in the US, UK, Canada, Ireland and the Netherlands: a puzzle for children to do with Dad or Grandad, or for Dad to do over his morning coffee.",
 "Mothers Day": "Flowers, breakfast in bed, hugs and a handmade card. This Mother's Day word search works for Mothering Sunday in March and Mother's Day in May: a gentle activity for children to do with Mum, Grandma or a class.",
 "Valentines Day": "Roses, chocolate, Cupid and lockets. This Valentine's Day word search makes a sweet classroom activity, a party table filler, or a little puzzle to slip into a card.",
 "Easter": "Bunnies, baskets, chicks and daffodils. Add this Easter word search to the egg hunt afternoon, a Sunday school class, or a spring break rainy day.",
 "Spring": "Blossom, seedlings and longer days. This spring word search is a light, cheerful puzzle for March and April.",
 "Summer": "Sunshine, ice cream and holidays. Take this summer word search on a road trip, to the beach, or into the last week of the school year.",
 "Autumn": "Falling leaves, conkers, harvest and woolly jumpers. A calm autumn (fall) word search for September to November.",
 "Halloween": "Pumpkins, cauldrons, cobwebs and a witch on a broomstick. This Halloween word search is spooky but friendly, good for a class party or a quiet break between trick-or-treat rounds.",
 "Thanksgiving": "Turkey, cranberries, pie and gratitude. Set this Thanksgiving word search at the kids' table or hand it out while the turkey rests.",
 "Garden Birds": "Robins, wrens, finches and thrushes. A bird-themed word search for birdwatchers, garden lovers and anyone who keeps a feeder full.",
 "In the Garden": "Trowels, compost, seedlings and a wheelbarrow. A gardening word search for green-fingered puzzlers and for days when the weather keeps you indoors.",
 "Baking Day": "Flour, whisks, sponges and scones. A baking word search for anyone who loves a kitchen full of good smells.",
 "By the Sea": "Waves, shells, lighthouses and sandcastles. A seaside word search to bring the beach home.",
 "Ocean Life": "Dolphins, octopus, coral and whales. An ocean animals word search that is popular with kids and makes a good companion to a science lesson.",
 "Woodland Animals": "Foxes, badgers, owls and hedgehogs. A woodland animals word search for nature lovers of every age.",
 "Space": "Planets, comets, astronauts and galaxies. A space word search for curious kids and stargazers.",
 "Camping": "Tents, campfires, lanterns and marshmallows. A camping word search for the trip itself or for dreaming about the next one.",
 "Tea Time": "Teapots, scones, saucers and biscuits. A gentle, British-flavoured word search to enjoy with a cup.",
 "Board Games": "Chess, dominoes, dice and pawns. A word search for game night fans.",
 "On the Farm": "Tractors, barns, piglets and hay bales. A farm word search that young kids love.",
 "Pets": "Puppies, kittens, hamsters and goldfish. A pet word search for animal lovers of every age.",
 "St Patricks Day": "Shamrocks, rainbows, fiddles and a leprechaun or two. This St Patrick's Day word search suits a March classroom, a parade-day morning or a green-themed party.",
}

MAZE_HUB = """
<p>Our free printable mazes for kids start at the green arrow in the top left and finish at the red arrow in the bottom right. Every maze has exactly one path through, and the answer is shown in a separate picture underneath.</p>
<p>Teachers: see our <a href="{base}/guides/puzzles-for-the-classroom/">classroom puzzle guide</a> for ideas by age. Mazes build planning, patience and pencil control. Easy mazes suit ages 4 to 6, medium mazes ages 6 to 8, and hard mazes ages 8 and up (and plenty of grown-ups). They print in bold, clean lines on one page each.</p>
"""
MAZE_LEVEL = {
 "easy": ("Easy Mazes for Kids: Free Printable with Answers", "Free printable easy mazes for kids ages 4 to 6. Bold lines, one maze per page, answers included.",
          "<p>Easy mazes use a small 8 by 10 grid with wide corridors, so young children can trace the path with a crayon or a finger. A great first step into puzzles, and a quiet five minutes for the grown-ups.</p>"),
 "medium": ("Medium Mazes for Kids: Free Printable with Answers", "Free printable medium mazes for kids ages 6 to 8. One maze per page, clear lines, answers included.",
          "<p>Medium mazes use a 12 by 15 grid with more dead ends. Encourage kids to look ahead before they draw: following a corridor with their eyes first is the skill that makes mazes easier.</p>"),
 "hard": ("Hard Mazes for Kids: Free Printable with Answers", "Free printable hard mazes for kids ages 8 and up. Big 18 by 22 grids, one per page, answers included.",
          "<p>Hard mazes use an 18 by 22 grid with long, winding corridors. A useful trick: solve from both ends. Trace a little from the start, then a little backwards from the finish, and see where the two meet.</p>"),
}

FUTOSHIKI = ("Futoshiki Puzzles Printable: Free with Answers",
             "Free printable futoshiki puzzles (5x5 and 6x6) with answers. Sudoku-like number logic with greater-than and less-than signs. Rules and tips included.",
             """<p>Futoshiki is a Japanese number puzzle on a small square grid. Fill every row and every column with the numbers 1 to 5 (or 1 to 6 on the bigger grids), each exactly once. The greater-than and less-than signs between squares must be obeyed: the open side of the sign faces the larger number. A few starting numbers may be given.</p>
<h2>Futoshiki tips</h2>
<ul>
<li>A square that is smaller than a neighbour can never hold the largest number, and a square that is larger than a neighbour can never hold a 1.</li>
<li>Chains matter: if A &lt; B &lt; C, then A is at most 3 on a 5 by 5 grid, and C is at least 3.</li>
<li>Look for the 1 and the largest number first. They are the most restricted values.</li>
</ul>
<p>Every puzzle here has exactly one solution and was checked by computer. If you like futoshiki, try our <a href="{base}/skyscrapers/">skyscraper puzzles</a> next. New to it? Follow our <a href="{base}/guides/how-to-solve-futoshiki/">step-by-step futoshiki guide</a>.</p>""")

SKYSCRAPERS = ("Skyscraper Puzzles Printable: Free with Answers",
               "Free printable skyscraper puzzles (5x5 and 6x6) with answers. Place buildings so the edge clues show how many you can see. Rules and tips included.",
               """<p>In a skyscraper puzzle every square holds a building of height 1 to 5 (or 1 to 6 on bigger grids). Each row and each column contains every height exactly once. The numbers around the edge tell you how many buildings you can see from that side, looking along the row or column. Taller buildings hide shorter ones behind them.</p>
<h2>Skyscraper tips</h2>
<ul>
<li>A clue of 1 means the tallest building stands right next to that clue.</li>
<li>A clue equal to the grid size (5 on a 5 by 5) means the buildings rise in order: 1, 2, 3, 4, 5.</li>
<li>A high clue pushes tall buildings away from its edge; a low clue pulls them close.</li>
</ul>
<p>Every puzzle has exactly one solution and was checked by computer. New to skyscrapers? Our <a href="{base}/guides/how-to-solve-skyscrapers/">skyscraper strategy guide</a> solves a full puzzle step by step. Enjoyed these? Try our <a href="{base}/futoshiki/">futoshiki puzzles</a>.</p>""")

ABOUT = """
<p>Quiet Grid Puzzles makes calm, carefully checked puzzles: sudoku, logic grid puzzles, word searches, mazes and number logic. Every puzzle on this site is original and generated by our own software, which also checks that each one has exactly one solution that can be reached without guessing. That matters to us. Nothing is more frustrating than a puzzle that turns out to be broken.</p>
<p>The puzzles on this site are free for personal, family and classroom use. Print as many as you like. If you would like a whole book of them, take a look at <a href="{base}/books/">our puzzle books and printable packs</a>. Buying one is the best way to keep this site going.</p>
<p>Want a weekly puzzle feature for your newspaper, newsletter or community magazine? We offer a ready-to-print weekly puzzle column. <a href="https://payhip.com/b/g3PEp">Download a free sample</a>.</p>
"""

PRIVACY = """
<p>This website does not use cookies, does not run analytics or advertising trackers, and does not collect any personal information. Puzzle progress you enter on screen stays in your own browser and is not sent anywhere.</p>
<p>The site is hosted by GitHub Pages. GitHub may log technical information such as IP addresses for security purposes; see the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p>
<p>Links to our shop go to Payhip, and links to our books go to Amazon. Those sites have their own privacy policies. If this policy changes (for example if we add analytics or advertising), we will update this page first.</p>
"""

HOLIDAYS = {
 "christmas": dict(
   name="Christmas", ws=["christmas", "winter-weather"],
   title="Free Printable Christmas Puzzles: Word Scramble and Logic Puzzles",
   desc="Free printable Christmas puzzles with answers: a Christmas word scramble and four festive logic grid puzzles (cookie swap, carol singers). Great for family games and classrooms.",
   intro="""<p>A small pack of Christmas puzzles to print for the holidays: a Christmas word scramble with sixteen festive words, and four Christmas logic puzzles, an easy and a medium version of two stories. At a cookie swap, neighbours compare their tins; on Christmas Eve, a group of carol singers goes from door to door. Everything here is free, original and comes with answers.</p>""",
   ideas="""<h2>Ways to use these Christmas puzzles</h2>
<ul>
<li><strong>Scramble race at the table.</strong> Hand out the word scramble while the turkey rests. The first person to unscramble ten words picks the first cracker.</li>
<li><strong>Logic puzzle in pairs.</strong> The easy cookie swap puzzle is a good first logic puzzle for kids from about age 9, especially with a grown-up reading the clues aloud.</li>
<li><strong>Classroom countdown.</strong> Use one puzzle a day in the last week of term, then finish with the <a href="{base}/word-search/christmas/">Christmas word search</a>.</li>
</ul>"""),
 "new-year": dict(
   name="New Year", ws=["new-year", "winter-weather"],
   title="Free Printable New Year Puzzles: Word Scramble and Logic Puzzles",
   desc="Free printable New Year puzzles with answers: a New Year's Eve word scramble and a New Year's resolutions logic puzzle in two levels. For parties, families and classrooms.",
   intro="""<p>Puzzles for the turn of the year: a New Year word scramble with sixteen words from <em>countdown</em> to <em>confetti</em>, and a logic puzzle about five friends and their New Year's resolutions, in an easy and a medium version. Print a few for a New Year's Eve party, or use them as a calm first-day-back activity in January.</p>""",
   ideas="""<h2>Ideas for New Year's Eve and January</h2>
<ul>
<li><strong>Countdown challenge.</strong> Start the word scramble at 11:45 pm. Whoever has the most words at midnight wins the first toast.</li>
<li><strong>Back to school.</strong> The resolutions puzzle works well as a January morning task and leads nicely into pupils writing their own resolutions.</li>
<li>Pair it with the <a href="{base}/word-search/new-year/">New Year word search</a> for a three-puzzle set.</li>
</ul>"""),
 "valentines": dict(
   name="Valentine's Day", ws=["valentines-day"],
   title="Free Printable Valentine's Day Puzzle Pack: Heart Mazes, Word Scramble, Logic and Cryptograms",
   desc="Free printable Valentine's Day puzzle pack with answers: heart-shaped mazes, a word scramble, logic puzzles, a hidden picture nonogram and love-quote cryptograms.",
   intro="""<p>A whole Valentine's Day puzzle pack on one page, every puzzle original and printable with its answer: a word scramble with sixteen words from <em>Cupid</em> to <em>sweetheart</em>, a logic puzzle about a class making Valentine's cards (easy and medium), two heart-shaped mazes, a hidden picture to shade in, and six love-letter cryptograms that decode into famous lines from Shakespeare, Browning and Bronte. Children will enjoy the scramble, the gentle maze and the easy logic puzzle; the tricky maze, the picture puzzle and the cryptograms are for teens and adults.</p>
<p class="noprint">Jump to: <a href="#mazes">heart mazes</a> · <a href="#picture">hidden picture</a> · <a href="#cryptograms">love-letter cryptograms</a></p>""",
   ideas="""<h2>Valentine's Day puzzle ideas</h2>
<ul>
<li><strong>Class party station.</strong> Put the scramble on one table and the <a href="{base}/word-search/valentines-day/">Valentine's word search</a> on another, and let children rotate.</li>
<li><strong>Puzzle in a card.</strong> Fold the easy logic puzzle into a card with the answer in a sealed envelope.</li>
<li><strong>For couples.</strong> Solve the medium logic puzzle together over breakfast. It takes about fifteen minutes.</li>
<li><strong>A coded love note.</strong> Copy one of the cryptograms into a card and let your Valentine decode it. The answer is the message.</li>
<li><strong>Heart maze placemats.</strong> Print the gentle heart maze for each child at a party table, with a red crayon.</li>
</ul>"""),
 "st-patricks": dict(
   name="St Patrick's Day", ws=["st-patricks-day"],
   title="Free Printable St Patrick's Day Puzzles: Word Scramble and Logic Puzzle",
   desc="Free printable St Patrick's Day puzzles with answers: a word scramble with 16 Irish-themed words and a parade-float logic puzzle in two levels. For classrooms and parties.",
   intro="""<p>Puzzles for 17 March: a St Patrick's Day word scramble with sixteen words from <em>shamrock</em> to <em>leprechaun</em>, and a logic puzzle about friends building floats for the parade, in an easy and a medium version. Print them for a March classroom, a green-themed party or a quiet half hour after the parade.</p>""",
   ideas="""<h2>St Patrick's Day puzzle ideas</h2>
<ul>
<li><strong>Pot of gold race.</strong> Hide a chocolate coin for every five words someone unscrambles.</li>
<li><strong>Classroom morning work.</strong> The easy float puzzle is a gentle introduction to logic grids for pupils aged about 9 and up.</li>
<li>Add the <a href="{base}/word-search/st-patricks-day/">St Patrick's Day word search</a> for a three-puzzle set.</li>
</ul>"""),
 "easter": dict(
   name="Easter", ws=["easter", "spring"],
   title="Free Printable Easter Puzzles: Word Scramble and Logic Puzzle",
   desc="Free printable Easter puzzles with answers: an Easter word scramble and an egg-hunt logic puzzle in two levels. Great for Easter weekend, Sunday school and classrooms.",
   intro="""<p>Puzzles for Easter weekend: an Easter word scramble with sixteen words from <em>bunny</em> to <em>blossom</em>, and a logic puzzle about a village egg hunt, in an easy and a medium version. They fill a rainy afternoon, keep the table busy before Easter lunch, and work well in a Sunday school or classroom.</p>""",
   ideas="""<h2>Easter puzzle ideas</h2>
<ul>
<li><strong>Clue for the hunt.</strong> Tape the unscrambled answers to the spots where eggs are hidden, and give children the scramble as their treasure map.</li>
<li><strong>Family challenge.</strong> Solve the medium egg-hunt puzzle in teams while the hot cross buns are in the oven.</li>
<li>Pair it with the <a href="{base}/word-search/easter/">Easter word search</a> and <a href="{base}/mazes/easy/">easy mazes</a> for younger children.</li>
</ul>"""),
 "mothers-day": dict(
   name="Mother's Day", ws=["mothers-day", "spring"],
   title="Free Printable Mother's Day Puzzles: Word Scramble and Logic Puzzle",
   desc="Free printable Mother's Day puzzles with answers: a Mother's Day word scramble, a breakfast-in-bed logic puzzle in two levels and a word search. For Mothering Sunday and May.",
   intro="""<p>Puzzles to make on Mother's Day, or to do together: a word scramble with sixteen words from <em>mum</em> to <em>bouquet</em>, and a logic puzzle about five children making breakfast in bed, in an easy and a medium version. They work for Mothering Sunday in the UK and Ireland (14 March 2027) and for Mother's Day in the US, Canada and Australia (9 May 2027).</p>""",
   ideas="""<h2>Mother's Day puzzle ideas</h2>
<ul>
<li><strong>A puzzle card.</strong> Children can copy the unscrambled words into a homemade card, or write a secret message as a scramble for Mum to solve.</li>
<li><strong>Breakfast-tray puzzle.</strong> Put the easy logic puzzle on the breakfast tray with a pencil. It takes about ten minutes over a cup of tea.</li>
<li><strong>For grandmothers.</strong> Print the <a href="{base}/word-search/mothers-day/">Mother's Day word search</a> in large type for Grandma, or bring our <a href="{base}/word-search/large-print/">large print word searches</a> on a visit.</li>
<li><strong>In class.</strong> The scramble and word search make a calm Friday activity in the week before Mothering Sunday.</li>
</ul>"""),
 "fathers-day": dict(
   name="Father's Day", ws=["fathers-day", "summer"],
   title="Free Printable Father's Day Puzzles: Word Scramble and Logic Puzzle",
   desc="Free printable Father's Day puzzles with answers: a Father's Day word scramble, a barbecue logic puzzle in two levels and a word search. For 20 June 2027.",
   intro="""<p>Puzzles for Father's Day, to give or to do together: a word scramble with sixteen words from <em>father</em> to <em>picnic</em>, and a logic puzzle about four dads at a park barbecue, in an easy and a medium version. Father's Day 2027 falls on Sunday 20 June in the US, the UK, Canada, Ireland and the Netherlands. In Australia and New Zealand it is on 5 September.</p>""",
   ideas="""<h2>Father's Day puzzle ideas</h2>
<ul>
<li><strong>A card with a puzzle in it.</strong> Children can write a secret message as a word scramble inside a homemade card and let Dad work it out.</li>
<li><strong>Breakfast puzzle.</strong> Put the easy barbecue puzzle next to his coffee with a pencil. It takes about ten minutes, and the medium one about twenty.</li>
<li><strong>For grandads.</strong> Print the <a href="{base}/word-search/fathers-day/">Father's Day word search</a>, or bring a few <a href="{base}/sudoku/large-print/">large print sudoku</a> on a visit.</li>
<li><strong>In class.</strong> The scramble and word search make a calm activity in the week before Father's Day.</li>
</ul>"""),
 "summer": dict(
   name="Summer Holiday", ws=["road-trip", "summer", "by-the-sea", "camping"],
   title="Free Printable Summer Holiday Puzzles: Road Trip Logic Puzzle and Word Scramble",
   desc="Free printable summer holiday puzzles with answers: a road trip logic puzzle in two levels, a summer word scramble and a road trip word search. Pack them for the car, the beach or the campsite.",
   intro="""<p>Puzzles to pack for the summer holidays: a logic puzzle about four friends on a road trip, in an easy and a medium version, and a word scramble with sixteen holiday words from <em>suitcase</em> to <em>sunhat</em>. Print them before you leave. They need only a pencil, no screen and no signal, which makes them good company in the car, on a train, at the beach or on a rainy afternoon at the campsite.</p>""",
   ideas="""<h2>Summer holiday puzzle ideas</h2>
<ul>
<li><strong>A back-seat pack.</strong> Staple the scramble, the easy logic puzzle and the <a href="{base}/word-search/road-trip/">road trip word search</a> together with a pencil for each child, and keep the answers in the front.</li>
<li><strong>Grown-ups too.</strong> The medium logic puzzle is a good one for a passenger who is tired of the view. Add a few <a href="{base}/sudoku/medium/">medium sudoku</a> for the ferry.</li>
<li><strong>Rainy day at the campsite.</strong> Print the <a href="{base}/word-search/camping/">camping word search</a> and a couple of <a href="{base}/mazes/easy/">easy mazes</a> before you go, in case the weather turns.</li>
<li><strong>Last week of school.</strong> The scramble and the <a href="{base}/word-search/summer/">summer word search</a> make a calm end-of-term activity.</li>
</ul>"""),
 "back-to-school": dict(
   name="Back to School", ws=["school-days", "autumn"],
   title="Free Printable Back to School Puzzles: Logic Puzzle and Word Scramble",
   desc="Free printable back to school puzzles with answers: a first-day logic puzzle in two levels, a school word scramble and a school word search. For the first week of term at home or in class.",
   intro="""<p>Puzzles for the first week back: a logic puzzle about four children on their first day of the new school year, in an easy and a medium version, and a word scramble with sixteen school words from <em>teacher</em> to <em>lunchbox</em>. They make a calm start to a lesson, a good early-finisher sheet, or a way to get back into the habit of thinking before term begins.</p>""",
   ideas="""<h2>Back to school puzzle ideas</h2>
<ul>
<li><strong>First lesson warm-up.</strong> Hand out the scramble while the register is taken. It needs no explanation and settles a new class quickly.</li>
<li><strong>Logic in pairs.</strong> The easy logic puzzle works well for pairs from about age 8; the medium one suits older children. Our <a href="{base}/guides/how-to-solve-logic-grid-puzzles/">logic grid guide</a> shows how to use the grid.</li>
<li><strong>Early finishers.</strong> Keep copies of the <a href="{base}/word-search/school-days/">school word search</a>, <a href="{base}/sudoku/kids/">sudoku for kids</a> and <a href="{base}/word-ladders/">word ladders</a> in a box at the front of the room.</li>
<li><strong>At home.</strong> A puzzle the evening before term starts takes the mind off first-day nerves. More ideas by age are in our <a href="{base}/guides/puzzles-for-the-classroom/">classroom guide</a>.</li>
</ul>"""),
 "halloween": dict(
   name="Halloween", ws=["halloween", "autumn"],
   title="Free Printable Halloween Puzzles: Trick or Treat Logic Puzzle and Word Scramble",
   desc="Free printable Halloween puzzles with answers: a trick-or-treat logic puzzle in two levels, a spooky word scramble and a Halloween word search. For parties, classrooms and the evening of 31 October.",
   intro="""<p>Puzzles for Halloween that are more fun than frightening: a logic puzzle about four children trick-or-treating on Maple Street, in an easy and a medium version, and a word scramble with sixteen spooky words from <em>pumpkin</em> to <em>vampire</em>. Halloween 2027 falls on a Sunday, so there is a whole weekend to fill. The puzzles suit a class party, a quiet table at a Halloween get-together, or the wait for the doorbell.</p>""",
   ideas="""<h2>Halloween puzzle ideas</h2>
<ul>
<li><strong>Party station.</strong> Put the scramble and the <a href="{base}/word-search/halloween/">Halloween word search</a> on a table with orange pencils. The first to finish picks a sweet from the bowl.</li>
<li><strong>Who ate the most?</strong> The easy logic puzzle works for children from about age 8. Older children and adults can race each other on the medium one.</li>
<li><strong>In class.</strong> Both puzzles are calm enough for the last lesson before a school disco. Add <a href="{base}/mazes/easy/">easy mazes</a> for younger pupils.</li>
<li><strong>A bigger mystery.</strong> For a grown-up Halloween party, try our <a href="{base}/murder-mystery-sudoku/">murder mystery sudoku</a> cases or plan a full evening with the <a href="{base}/guides/mystery-puzzle-party/">mystery puzzle party guide</a>.</li>
</ul>"""),
 "thanksgiving": dict(
   name="Thanksgiving", ws=["thanksgiving", "autumn"],
   title="Free Printable Thanksgiving Puzzles: Logic Puzzle and Word Scramble with Answers",
   desc="Free printable Thanksgiving puzzles with answers: a Thanksgiving dinner logic puzzle in two levels, a word scramble from turkey to gratitude, and a Thanksgiving word search. For the kids' table and family time.",
   intro="""<p>Puzzles for the long Thanksgiving weekend: a logic puzzle about four relatives driving to Aunt Ruth's house with side dishes and pies, in an easy and a medium version, and a word scramble with sixteen Thanksgiving words from <em>turkey</em> to <em>gratitude</em>. Thanksgiving 2027 is on Thursday 25 November. Print a stack before the guests arrive and hand them out while the turkey rests.</p>""",
   ideas="""<h2>Thanksgiving puzzle ideas</h2>
<ul>
<li><strong>The kids' table.</strong> Put the scramble and the <a href="{base}/word-search/thanksgiving/">Thanksgiving word search</a> at each place with a pencil. It keeps younger guests busy between courses.</li>
<li><strong>Who brought the pie?</strong> The easy logic puzzle works for children from about age 8. Grandparents and teens can race each other on the medium one after dinner.</li>
<li><strong>The quiet hour.</strong> While the football is on, older relatives often enjoy <a href="{base}/large-print-puzzles/">large print puzzles</a> or a <a href="{base}/sudoku/large-print/">large print sudoku</a>.</li>
<li><strong>In class.</strong> Both puzzles are a calm activity for the last day before the break. Our <a href="{base}/guides/puzzles-for-the-classroom/">classroom guide</a> has more ideas by age.</li>
</ul>"""),
}

NONO_HUB = """
<p>A nonogram (also called picross, griddler or paint by numbers) is a grid that hides a picture. The numbers beside each row and above each column tell you the lengths of the runs of filled squares in that line, in order. <strong>3 1</strong> means a run of three filled squares, then at least one empty square, then a single filled square. Use the clues to work out which squares to fill, and the picture appears.</p>
<p>Every nonogram on this site can be solved one line at a time, using logic only. Our solver checks this for every puzzle, which also proves it has exactly one solution. On screen, click a square once to fill it, again to mark it with a dot (known empty), and a third time to clear it.</p>
"""

NONO_HOWTO = """
<h2 id="how-to-solve">How to solve a nonogram</h2>
<h3>1. Start with the overlap</h3>
<p>Take a line with a big clue. Slide the run as far left as it can go, then as far right as it can go. Any square covered in <em>both</em> positions must be filled, whatever the real position is. In a row of 10 squares with the clue <strong>8</strong>, the run covers squares 1 to 8 at the far left and 3 to 10 at the far right, so squares 3 to 8 are certainly filled:</p>
{d1}
<p>The same works with several runs. Push all of them left, then all of them right, and compare each run with itself. With the clue <strong>3 4</strong> in a row of 10, square 3 belongs to the first run in both positions, and squares 7 and 8 belong to the second:</p>
{d2}
<h3>2. Use what you know</h3>
<p>Once a few squares are filled, the crossing lines become easier. A filled square near an edge tells you where a run must start. A finished line can have all its remaining squares marked empty: put a dot in them so you do not have to think about them again.</p>
<h3>3. Work row, column, row, column</h3>
<p>Go through all the rows, then all the columns, then the rows again. Each pass unlocks more squares. Our easy picture puzzles need three or four passes; the hard ones need five to seven.</p>
"""

NONO_EASY = ("Easy Nonograms Printable: 10x10 Picture Puzzles with Answers",
             "Free printable easy nonograms (picross) on a 10x10 grid. Each one hides a picture: a heart, a cat, a teacup and more. Answers included, play online too.",
             """<p>Twenty picture nonograms on a 10 by 10 grid, each hiding a simple picture: a heart, a cat, an owl, a rocket, a butterfly and more. They are a great introduction to nonograms for children from about age 8 and for adults who are new to the puzzle. The answer below each one shows the picture and its name, so try not to peek.</p>""")
NONO_HARD = ("Hard Nonograms Printable: 15x15 and 20x20 with Answers",
             "Free printable hard nonograms on 15x15 and 20x20 grids. Logic-only, one solution each, with answers. Print or play online.",
             """<p>Bigger grids for experienced solvers: six 15 by 15 puzzles and two 20 by 20 puzzles. These are abstract patterns rather than pictures, which means you cannot guess from the shape and must work purely from the clues. Each needs five to seven full passes of line logic. Every one has exactly one solution and never needs guessing.</p>""")

CRYPTO_HUB = """
<p>A cryptogram is a quotation written in a simple code: every letter has been swapped for a different letter, and the same swap is used all the way through. If <strong>K</strong> stands for <strong>E</strong> once, it stands for E everywhere in that puzzle. Your job is to crack the code and reveal the message. Spaces and punctuation are left as they are, which gives you your first clues.</p>
<p>On screen, type a letter under any coded letter and it fills in everywhere that coded letter appears. Press <em>Check</em> when you think you have it. To print, use the buttons above: every puzzle prints with space to write under each letter, and the answers come on separate pages.</p>
"""

CRYPTO_HOWTO = """
<h2 id="how-to-solve">How to solve cryptograms</h2>
<ol>
<li><strong>Start with one-letter words.</strong> In English a single letter on its own is almost always <strong>A</strong> or <strong>I</strong>.</li>
<li><strong>Look for apostrophes.</strong> A letter after an apostrophe is usually <strong>S</strong>, <strong>T</strong> (as in <em>don't</em>), <strong>D</strong>, <strong>M</strong> or <strong>LL</strong>/<strong>RE</strong>/<strong>VE</strong> in two-letter endings.</li>
<li><strong>Find THE and AND.</strong> The most common three-letter words are THE and AND. A three-letter coded word that appears more than once is very likely THE.</li>
<li><strong>Count letters.</strong> The most frequent letters in English are E, T, A, O, I, N, S, H and R. The coded letter that appears most often is a good candidate for E or T.</li>
<li><strong>Use word patterns.</strong> A coded word like <em>XYZZX</em> has a repeated pattern that only a few words fit. Double letters are often LL, EE, SS, OO, TT or FF.</li>
<li><strong>Remember the rule.</strong> No letter ever stands for itself in our puzzles, and two different coded letters never stand for the same real letter. That rules out a lot.</li>
</ol>
<p>Easy cryptograms are familiar proverbs and come with two letters given. Hard cryptograms are longer quotations from classic literature with just one letter given.</p>
"""

CRYPTO_LEVEL = {
 "easy": ("Easy Cryptograms Printable: Proverb Puzzles with Answers",
          "Free printable easy cryptograms with answers: familiar proverbs in a letter-substitution code, with two letters given. Solve online or print.",
          "<p>Twelve easy cryptograms, each a well-known proverb. Two letters are given to get you started (shown in green). Because you probably know the saying, these are a great way to learn the tricks before moving on to the hard ones.</p>"),
 "hard": ("Hard Cryptograms Printable: Classic Quotes with Answers",
          "Free printable hard cryptograms with answers: longer quotations from Austen, Shakespeare, Dickens and more, with one letter given. Solve online or print.",
          "<p>Ten harder cryptograms, each a longer quotation from classic, public-domain literature: Jane Austen, Shakespeare, Dickens, Tolstoy and others. Only one letter is given. Look for THE, AND and apostrophes first.</p>"),
}

KAKURO_HUB = """
<p>Kakuro is a crossword made of numbers. Fill each white square with a digit from 1 to 9. The clue in a shaded square gives the total of the run of white squares next to it: the number in the top right is the sum of the squares to its right (across), and the number in the bottom left is the sum of the squares below it (down). Within a single run, no digit may be used twice.</p>
<p>All our kakuro puzzles have exactly one solution, and each was checked to be solvable by logic alone, without trial and error. Type digits straight into the grid on screen, or print the page.</p>
"""

KAKURO_HOWTO = """
<h2 id="how-to-solve">How to solve kakuro</h2>
<h3>Learn the "magic" sums</h3>
<p>Some totals can be made in only one way, and they are the key to every puzzle:</p>
<ul>
<li>Two squares: <strong>3 = 1+2</strong>, <strong>4 = 1+3</strong>, <strong>16 = 7+9</strong>, <strong>17 = 8+9</strong>.</li>
<li>Three squares: <strong>6 = 1+2+3</strong>, <strong>7 = 1+2+4</strong>, <strong>23 = 6+8+9</strong>, <strong>24 = 7+8+9</strong>.</li>
<li>Four squares: <strong>10 = 1+2+3+4</strong>, <strong>11 = 1+2+3+5</strong>, <strong>29 = 5+7+8+9</strong>, <strong>30 = 6+7+8+9</strong>.</li>
</ul>
<h3>Cross the runs</h3>
<p>Every white square sits in one across run and one down run, and its digit must fit both. Often only one digit does. If a square's across run totals 3 in two squares (so 1 or 2) and its down run totals 4 in two squares (so 1 or 3), the only digit in both lists is 1. Write it in, and the other square of each run follows at once: 2 across, 3 down.</p>
<h3>Use what is left</h3>
<p>Once some squares in a run are filled, subtract them from the total. A run of 3 squares totalling 15 with a 9 already in place needs two different digits adding to 6: 1+5 or 2+4 (not 3+3).</p>
<h3>Work from the corners</h3>
<p>Short runs near the edges have the fewest options. Start there, and the crossing runs open up the middle of the grid.</p>
"""

KAKURO_LEVEL = {
 "easy": ("Easy Kakuro Printable: 6x6 Puzzles with Answers",
          "Free printable easy kakuro puzzles on a 6x6 grid, with answers. Logic-only number crosswords, one solution each. Print or solve online.",
          "<p>Small 6 by 6 kakuro grids with short runs, ideal if you are new to kakuro. Most of them can be opened up with the magic sums listed on our <a href=\"{base}/kakuro/#how-to-solve\">kakuro guide</a>.</p>"),
 "hard": ("Hard Kakuro Printable: 7x7 Puzzles with Answers",
          "Free printable hard kakuro puzzles on a 7x7 grid, with answers. Longer runs, logic only, one solution each.",
          "<p>Bigger 7 by 7 kakuro grids with longer runs and fewer giveaway sums. Every puzzle still has one solution and can be solved without guessing, but you will need to combine across and down runs carefully.</p>"),
}

SENIORS = """
<p>Printable puzzles are one of the easiest activities to run for older adults, whether you are an activity coordinator in a care home, a volunteer at a day centre, or a family member looking for something to share on a visit. They cost nothing, need only a pencil, and can be done alone or together. This guide covers which puzzles suit which people, how to make them easier to see and handle, and how to turn a stack of puzzle sheets into a group session people look forward to.</p>
<p>Want everything in one place? Our <a href="{base}/large-print-puzzles/">large print puzzles page</a> collects large print sudoku, word searches, easy mazes and six large print logic puzzles.</p>
<p>A note on honesty: you will read many claims online that puzzles "prevent dementia" or "keep the brain young". The research is mixed, and we do not make that claim. What we can say is simpler and well established by anyone who has run an activity session: puzzles are absorbing, they give a sense of achievement, and they are a natural way to start a conversation.</p>

<h2 id="choosing">Choosing the right puzzle</h2>
<table class="answer">
<tr><th>Puzzle</th><th>Good for</th><th>Start with</th></tr>
<tr><td>Word search</td><td>Almost everyone. No wrong answers, easy to pick up and put down, and the themes spark memories.</td><td><a href="{base}/word-search/large-print/">Large print word searches</a> (words only across or down), or the <a href="{base}/word-search/">themed word searches</a> for confident solvers</td></tr>
<tr><td>Word scramble</td><td>People who enjoy words and a little challenge. Works well read aloud in a group.</td><td><a href="{base}/holidays/">Holiday word scrambles</a></td></tr>
<tr><td>Sudoku</td><td>People who already like number or logic games. No arithmetic needed.</td><td><a href="{base}/sudoku/large-print/">Large print sudoku</a></td></tr>
<tr><td>Mazes</td><td>A relaxed, visual activity that needs no reading at all.</td><td><a href="{base}/mazes/easy/">Easy mazes</a></td></tr>
<tr><td>Logic grid puzzles</td><td>Former teachers, accountants, crossword fans: people who like to reason things through.</td><td><a href="{base}/logic-puzzles/easy/">Easy logic puzzles</a>, solved as a group</td></tr>
<tr><td>Cryptograms</td><td>Word lovers. Familiar proverbs make the first ones satisfying.</td><td><a href="{base}/cryptograms/easy/">Easy proverb cryptograms</a></td></tr>
</table>
<p>When in doubt, start one level easier than you think. Finishing a puzzle feels good; getting stuck on the first one can put someone off for good.</p>

<h2 id="easier-to-see">Making puzzles easier to see and handle</h2>
<ul>
<li><strong>Print one puzzle per page.</strong> Every puzzle on this site already prints on its own page. Use the <em>Print puzzles</em> button rather than your browser's menu, so the menus and buttons are left off.</li>
<li><strong>Enlarge if needed.</strong> In the print dialog, set the scale to 110 to 130 percent, or print A4 pages onto A3 paper if your printer allows it. Our <a href="{base}/sudoku/large-print/">large print sudoku</a> is designed with extra-large digits from the start.</li>
<li><strong>Use thick pencils or felt-tip pens</strong> and a clipboard or board to lean on. A highlighter is often easier than a pencil for word searches.</li>
<li><strong>Good light matters</strong> more than font size. Sit people near a window or a bright lamp, and avoid glossy paper that reflects.</li>
<li><strong>Answers on a separate page.</strong> Print with answers, then keep the answer pages with the session leader, so people can check one word or one row when they want to, without seeing the whole solution.</li>
</ul>

<h2 id="group-session">Running a group puzzle session</h2>
<ol>
<li><strong>Pick a theme.</strong> Seasons, holidays, gardens and seaside towns work well because everyone has stories about them. Our word searches come in over twenty themes.</li>
<li><strong>Warm up together.</strong> Read the word list aloud and ask a question or two about it. "Who used to go to the seaside as a child?" A five-minute chat makes the puzzle part of a shared experience, not a test.</li>
<li><strong>Work in pairs.</strong> Pairing a stronger reader or solver with someone who finds it harder keeps everyone involved and takes the pressure off.</li>
<li><strong>Solve a logic puzzle as a group.</strong> Read one clue at a time and let the group decide what it means, while you fill in a large copy of the grid. The easy logic puzzles have four people and short clue lists, which is just right for this.</li>
<li><strong>Finish with a quick round.</strong> A word scramble read aloud, with people calling out answers, ends the session on a lively note.</li>
</ol>
<p>Forty-five minutes is usually plenty. It is fine if people do not finish: they can take the sheet back to their room.</p>

<h2 id="one-to-one">On a one-to-one visit</h2>
<p>A puzzle can make a visit easier, especially when conversation is hard to start. Bring two copies of the same word search and race each other, or sit side by side with one sudoku and take turns placing a number. Let the other person lead. If they would rather talk about the theme than finish the puzzle, that is a good visit.</p>

<h2 id="copying">Can I photocopy these for my care home or group?</h2>
<p>Yes. Everything on this site is free to print and copy for personal, family, classroom and activity-group use, including care homes and day centres, as long as you do not sell the puzzles. If you would like ready-made packs of 100 puzzles, our <a href="{base}/books/">large print puzzle books and printable packs</a> are designed for exactly this.</p>
"""

CLASSROOM = """
<p>Printable puzzles earn their place in a classroom because they do three jobs at once: they keep early finishers busy, they give a calm start to the day, and many of them quietly practise skills you are teaching anyway, such as spelling, logical reasoning and careful reading. This guide suggests puzzles by age, explains how to use them well, and lists ready-made sets you can print free from this site.</p>

<h2 id="by-age">Puzzles by age</h2>
<table class="answer">
<tr><th>Age</th><th>Puzzles that work</th><th>What they practise</th></tr>
<tr><td>5 to 7</td><td><a href="{base}/mazes/easy/">Easy mazes</a>, <a href="{base}/sudoku/kids/">4x4 sudoku for kids</a>, <a href="{base}/nonograms/easy/">picture nonograms</a> (with help), themed <a href="{base}/word-search/">word searches</a> with short words</td><td>Pencil control, planning ahead, letter recognition</td></tr>
<tr><td>7 to 9</td><td><a href="{base}/mazes/medium/">Medium mazes</a>, gentle word searches, <a href="{base}/logic-puzzles/kids/">logic puzzles for kids</a>, <a href="{base}/sudoku/kids/">6x6 sudoku</a>, <a href="{base}/sudoku/easy/">easy sudoku</a>, <a href="{base}/holidays/">holiday word scrambles</a>, <a href="{base}/word-ladders/#easy">word ladders with clues</a></td><td>Spelling, systematic checking, persistence</td></tr>
<tr><td>9 to 11</td><td><a href="{base}/logic-puzzles/easy/">Easy logic grid puzzles</a>, <a href="{base}/futoshiki/">futoshiki</a>, <a href="{base}/cryptograms/easy/">proverb cryptograms</a>, <a href="{base}/nonograms/easy/">nonograms</a></td><td>Deductive reasoning, reading for precise meaning, inequalities</td></tr>
<tr><td>11 to 14</td><td><a href="{base}/logic-puzzles/medium/">Medium logic puzzles</a>, <a href="{base}/mystery-logic-puzzles/">mystery whodunits</a>, <a href="{base}/kakuro/easy/">kakuro</a>, <a href="{base}/skyscrapers/">skyscrapers</a>, <a href="{base}/sudoku/medium/">medium sudoku</a></td><td>Multi-step reasoning, mental addition, explaining a proof</td></tr>
<tr><td>14 and up</td><td><a href="{base}/sudoku/expert/">Expert sudoku</a>, <a href="{base}/logic-puzzles/hard/">hard logic puzzles</a>, <a href="{base}/cryptograms/hard/">classic-quote cryptograms</a>, <a href="{base}/nonograms/hard/">hard nonograms</a></td><td>Abstract strategy, letter-frequency analysis, stamina</td></tr>
</table>

<h2 id="early-finishers">An early finisher box</h2>
<p>Print a few copies of six or eight different puzzles at two levels and keep them in a labelled box or folder. Pupils who finish early take one, write their name on it and put it in a "done" tray. Keep the answers in a separate folder they can use to check their own work. Rotate the puzzles every few weeks so there is always something new. Because every puzzle on this site prints on its own page with the answer on a separate page, you can build the box in ten minutes.</p>

<h2 id="logic-lesson">Teaching reasoning with a logic grid puzzle</h2>
<p>Logic grid puzzles are a natural way to teach deductive reasoning, because every step can be justified. A lesson that works well with ages 9 and up:</p>
<ol>
<li>Project an <a href="{base}/logic-puzzles/easy/">easy logic puzzle</a> and its empty grid on the board.</li>
<li>Read the clues aloud and ask which ones give a definite fact. Fill those in together, explaining why each dot rules out its row and column.</li>
<li>Ask pupils, in pairs, to find the next step and write one sentence explaining it: "Priya must have 6 points because Dev has 7 and scored higher than her."</li>
<li>Share sentences, then let pairs finish the puzzle on their own.</li>
</ol>
<p>Our <a href="{base}/guides/how-to-solve-logic-grid-puzzles/">step-by-step logic puzzle guide</a> walks through a complete example you can use as a model, with the grid shown at every stage.</p>

<h2 id="maths">Puzzles that support maths</h2>
<ul>
<li><strong>Futoshiki</strong> uses greater-than and less-than signs, a friendly way to practise inequality notation.</li>
<li><strong>Kakuro</strong> is all about number bonds and partitioning: which three different digits make 23?</li>
<li><strong>Sudoku</strong> needs no arithmetic, but it builds systematic checking, the same habit pupils need to check working.</li>
<li><strong>Skyscrapers</strong> are a gentle introduction to reasoning about order and visibility.</li>
</ul>

<h2 id="literacy">Puzzles that support literacy</h2>
<ul>
<li><strong>Word searches</strong> on a topic you are teaching reinforce spelling of key vocabulary. Pick a themed set such as <a href="{base}/word-search/ocean-life/">ocean life</a>, <a href="{base}/word-search/space/">space</a> or <a href="{base}/word-search/woodland-animals/">woodland animals</a>.</li>
<li><strong>Word scrambles</strong> make pupils think about letter patterns and spelling, not just recognition.</li>
<li><strong>Cryptograms</strong> introduce letter frequency (E, T and A are the most common letters in English) and make a good link to a history lesson about codes.</li>
</ul>

<h2 id="seasonal">Seasonal and end-of-term sets</h2>
<p>For the last day before a holiday, our <a href="{base}/holidays/">holiday puzzle packs</a> combine a word scramble with themed logic puzzles, and every season has matching word searches. Daily puzzles also make a quick morning starter: the <a href="{base}/daily/">daily page</a> has a new sudoku, word search, maze and logic puzzle every day.</p>

<h2 id="copying">Can I copy these for my class?</h2>
<p>Yes. All puzzles on this site are free to print and photocopy for classroom and homeschool use, as many copies as you need. Please do not sell them or upload them to other sites. For a larger supply, our <a href="{base}/books/">printable packs</a> contain 100 puzzles each and can be printed for a whole class.</p>
"""

PARTY = """
<p>A mystery puzzle party is a murder-mystery evening without the actors, scripts or costumes. Every guest, or every team, gets the same printed whodunit. They read the story, work through the clues on a logic grid, and race to name the culprit. It takes about half an hour of planning and works for four people round a kitchen table or thirty at a club night. This guide uses the free <a href="{base}/mystery-logic-puzzles/">mystery logic puzzles</a> on this site, which are cozy (a stolen trophy, salt in the sugar tin, a vanished violin), with no violence, so they suit families, book clubs and work socials alike.</p>

<h2 id="what-you-need">What you need</h2>
<ul>
<li>One printed copy of each puzzle per team, plus spares. Use the <em>Print puzzles</em> button on the <a href="{base}/mystery-logic-puzzles/">mystery puzzles page</a>: each case prints on its own page.</li>
<li>One copy of the answers for the host, printed with <em>Print with answers</em> and kept out of sight.</li>
<li>Pencils with erasers. Logic grids involve a lot of rubbing out.</li>
<li>A timer, and a small prize for the winning team. Chocolate coins are traditional.</li>
<li>Optional: an envelope per case labelled <em>CASE FILE</em> with the puzzle inside, and a sealed <em>VERDICT</em> envelope with the answer.</li>
</ul>

<h2 id="choosing-cases">Choosing the cases</h2>
<p>Plan on three cases for a two-hour evening, rising in difficulty. Easy cases have four suspects and three categories and take a confident group ten to fifteen minutes. Medium cases add a fourth category. Hard cases have five suspects and need careful, patient reasoning: give them twenty-five minutes or more.</p>
<table class="answer">
<tr><th>Round</th><th>Level</th><th>Time to allow</th><th>Good for</th></tr>
<tr><td>1. Warm-up</td><td>Easy</td><td>15 minutes</td><td>Learning how the grid works</td></tr>
<tr><td>2. Main case</td><td>Medium</td><td>20 to 25 minutes</td><td>Teams finding their rhythm</td></tr>
<tr><td>3. Finale</td><td>Hard</td><td>25 to 35 minutes</td><td>A big finish, double points</td></tr>
</table>
<p>If your group has never done a logic puzzle, spend five minutes before round one walking through our <a href="{base}/guides/how-to-solve-logic-grid-puzzles/">step-by-step logic puzzle guide</a> on a screen. It makes the first case far more fun.</p>

<h2 id="running-it">Running the evening</h2>
<ol>
<li><strong>Form teams of two to four.</strong> Mix people who love puzzles with people who do not: the best teams have one careful note-taker and one person who reads every clue twice.</li>
<li><strong>Set the scene.</strong> Read the case's opening paragraph aloud in your best detective voice, then hand out the case files.</li>
<li><strong>Start the clock.</strong> Teams fill in the grid from the clues, then read the evidence line at the bottom, which points to a single detail that only the culprit matches.</li>
<li><strong>Collect verdicts.</strong> A team writes the culprit's name on a slip and hands it in with the time. No changing answers.</li>
<li><strong>The reveal.</strong> When the time is up, read out the solution and the culprit, and explain one key deduction. Award three points for a correct verdict, plus one for the fastest correct team.</li>
<li><strong>Repeat</strong> for the next case, and finish with the hard case worth double points.</li>
</ol>

<h2 id="variations">Variations</h2>
<ul>
<li><strong>Clue auction.</strong> Hold back two clues from each case. Teams may "buy" a hidden clue for one point at any time.</li>
<li><strong>Solo detective.</strong> For a small group of keen solvers, everyone works alone and the first correct verdict wins each round.</li>
<li><strong>Classroom version.</strong> Use one easy case as a lesson on reasoning: pupils must write a one-sentence justification for every dot they place. See our <a href="{base}/guides/puzzles-for-the-classroom/">classroom guide</a>.</li>
<li><strong>Remote party.</strong> Email everyone the page link, start a video call, and have each team share their verdict in the chat at the same moment.</li>
</ul>

<h2 id="tips">Host tips</h2>
<ul>
<li>Solve one case yourself before the party, so you can give gentle hints without giving the game away.</li>
<li>A good hint points to a clue, not to an answer: "Have another look at clue 4 and what it says about the morning arrivals."</li>
<li>Keep the mood light. If a team is stuck and unhappy, let them open the verdict envelope early and join you in watching the others squirm.</li>
</ul>
<p>Want more cases? Our printable mystery and logic puzzle collections contain 100 puzzles each: see <a href="{base}/books/">our books and printable packs</a>.</p>
"""
