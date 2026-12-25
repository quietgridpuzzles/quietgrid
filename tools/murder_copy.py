"""Hand-written copy for the murder floor-plan puzzle pages (English and Dutch)."""

def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

def faq_html(h, qa):
    return f'<section class="prose"><h2>{h}</h2>' + "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in qa) + "</section>"

EN_QA = [
 ("What is a murder mystery sudoku?", "It is a logic puzzle on a floor plan. Like sudoku, each row and each column holds exactly one thing, in this case one person. The clues tell you where the suspects were. When everyone is placed, the victim is in the last free square, and the one person in the same room is the murderer."),
 ("Do I need to know sudoku?", "No. You only need the one rule that each row and each column has exactly one person. There are no numbers to add up."),
 ("Is there always one answer?", "Yes. A computer checked every case: there is exactly one way to place everyone, and you can find it by reasoning alone, without guessing."),
 ("Are these puzzles free?", "Yes, free to print for yourself, your family, a puzzle club or a classroom. Every case has its solution under a button, and the print button can include the solutions."),
 ("Is there a Dutch version?", "Yes. The <a href=\"{base}/nl/moordpuzzels/\">Dutch page (moordpuzzels)</a> has six different cases in Dutch."),
]
NL_QA = [
 ("Wat is een moord-sudoku?", "Een logische puzzel op een plattegrond. Net als bij sudoku staat in elke rij en elke kolom precies één ding, hier één persoon. De aanwijzingen vertellen waar de verdachten waren. Staat iedereen op zijn plek, dan ligt het slachtoffer op het laatste vrije vakje, en de enige persoon in dezelfde ruimte is de dader."),
 ("Moet ik sudoku kunnen?", "Nee. U hoeft maar één regel te kennen: in elke rij en in elke kolom staat precies één persoon. Er hoeft niets opgeteld te worden."),
 ("Is er altijd één oplossing?", "Ja. Een computer heeft elke zaak gecontroleerd: er is precies één manier om iedereen te plaatsen, en u vindt die door logisch na te denken, zonder te gokken."),
 ("Zijn deze puzzels gratis?", "Ja, gratis om te printen voor uzelf, uw familie, een puzzelclub of de klas. Bij elke zaak staat de oplossing achter een knop, en de printknop kan de oplossingen meeprinten."),
 ("Is er ook een Engelse versie?", "Ja. Op de <a href=\"{base}/murder-mystery-sudoku/\">Engelse pagina</a> staan zes andere zaken in het Engels."),
]

TEXT = {
 "EN": dict(
  title="Murder Mystery Sudoku: Free Printable Floor-Plan Murder Puzzles",
  desc="Free printable murder mystery sudoku puzzles: place every suspect on the floor plan, find the victim's room and name the murderer. 6 original cases with solutions.",
  h1="Murder Mystery Sudoku: Free Printable Cases", crumbs=[("Logic Puzzles", "/logic-puzzles/")],
  intro='<p class="lead">A body, a floor plan and a handful of suspects. Use the clues to work out where everyone was standing. '
        'When every suspect is placed, the victim lies in the one square left over, and the only other person in that room is the murderer. '
        'These six cases are original, free to print, and each one has exactly one solution that you can reach without guessing. '
        'New to them? Read <a href="{base}/guides/how-to-solve-murder-mystery-sudoku/">how to solve a murder mystery sudoku</a>, with a case solved step by step. '
        'Finished these? There are <a href="{base}/murder-mystery-sudoku/harder/">six harder cases</a> too.</p>',
  rules='<section class="prose"><h2>How to play</h2><ol>'
        '<li><strong>One person per row and per column.</strong> Every row of the floor plan has exactly one person in it, and so does every column. The victim counts as a person.</li>'
        '<li><strong>Grey squares are blocked.</strong> A grey square holds a table, a cupboard or other large furniture, and nobody can stand there. '
        'Squares with a dotted outline hold a chair, a stool, a bed, a rug, a bicycle or a lounger. Someone may be sitting, lying or standing on those.</li>'
        '<li><strong>Read the clues.</strong> Each suspect has one or two clues. "Right next to" means the square beside it, above it or below it, in the same room, never across a wall and never diagonal. '
        '"Above" means nearer the top of the plan; "somewhere above" can be any number of rows higher, while "directly above" means exactly one row higher. '
        'A corner of a room is a square that touches two walls of that room that meet. "Alone in a room" means nobody else at all was in that room.</li>'
        '<li><strong>Find the murderer.</strong> When everyone is placed, the victim takes the last free square. Exactly one suspect is in the same room as the victim. That is your murderer.</li>'
        '</ol><p>Rows are numbered from the top and columns from the left, as printed around each plan. A pencil helps: put a small cross in squares where someone cannot be.</p></section>',
  tips='<section class="prose"><h2>Tips for solving</h2><ul>'
       '<li>Start with the suspect who has the fewest possible squares. A clue like "was sitting on a stool" often leaves only one or two squares.</li>'
       '<li>Once you place someone, cross out the rest of their row and column for everybody else.</li>'
       '<li>If only one person can still fit in a row or a column, they must go there.</li>'
       '<li>Clues that link two people ("in the row directly above Ruth") are easier once one of the two is placed.</li>'
       '<li>Stuck? Count the free squares in each row. A row with just one usable square left decides itself.</li>'
       '</ul><p>Enjoy deduction? Try our <a href="{base}/mystery-logic-puzzles/">mystery whodunit logic grids</a>, the classic <a href="{base}/logic-puzzles/">logic grid puzzles</a>, '
       'or plan an evening with friends using the <a href="{base}/guides/mystery-puzzle-party/">mystery puzzle party guide</a>.</p></section>',
  faq=faq_html("Questions", EN_QA), faqld=faq_ld(EN_QA)),
 "NL": dict(
  title="Moordpuzzels: gratis moord-sudoku met plattegrond om te printen",
  desc="Gratis moordpuzzels om te printen: zet elke verdachte op de plattegrond, vind de ruimte van het slachtoffer en ontmasker de dader. 6 nieuwe zaken met oplossing.",
  h1="Moordpuzzels: gratis moord-sudoku om te printen",
  intro='<p class="lead">Een slachtoffer, een plattegrond en een handvol verdachten. Zoek met de aanwijzingen uit waar iedereen was. '
        'Staan alle verdachten op hun plek, dan ligt het slachtoffer op het ene vakje dat overblijft, en de enige andere persoon in die ruimte is de dader. '
        'Deze zes zaken zijn nieuw, gratis te printen, en elke zaak heeft precies één oplossing die u vindt zonder te gokken. '
        'Voor het eerst? Lees <a href="{base}/nl/moordpuzzels/zo-los-je-ze-op/">zo los je een moordpuzzel op</a>, met een zaak die stap voor stap wordt opgelost. '
        'Alles opgelost? Er zijn ook <a href="{base}/nl/moordpuzzels/moeilijk/">zes moeilijkere zaken</a>.</p>',
  rules='<section class="prose"><h2>Zo werkt het</h2><ol>'
        '<li><strong>Eén persoon per rij en per kolom.</strong> In elke rij van de plattegrond staat precies één persoon, en in elke kolom ook. Het slachtoffer telt mee.</li>'
        '<li><strong>Grijze vakjes zijn bezet.</strong> Op een grijs vakje staat een tafel, een kast of een ander groot meubel, en daar kan niemand staan. '
        'Vakjes met een stippellijn hebben een stoel, een kruk, een bed, een kleed, een fiets of een ligstoel. Daar kan wel iemand op zitten, liggen of staan.</li>'
        '<li><strong>Lees de aanwijzingen.</strong> Elke verdachte heeft een of twee aanwijzingen. "Direct naast" betekent het vakje ernaast, erboven of eronder, in dezelfde ruimte, nooit door een muur heen en nooit schuin. '
        '"Boven" betekent dichter bij de bovenkant van de plattegrond; "ergens in een rij boven" kan elk aantal rijen hoger zijn, en "in de rij direct boven" betekent precies één rij hoger. '
        'Een hoek van een ruimte is een vakje dat twee muren van die ruimte raakt die op elkaar aansluiten. "Alleen in een ruimte" betekent dat er verder niemand in die ruimte was.</li>'
        '<li><strong>Vind de dader.</strong> Staat iedereen op zijn plek, dan krijgt het slachtoffer het laatste vrije vakje. Precies één verdachte is in dezelfde ruimte als het slachtoffer. Dat is de dader.</li>'
        '</ol><p>De rijen zijn genummerd vanaf de bovenkant en de kolommen vanaf links, zoals rond elke plattegrond staat. Neem een potlood: zet een klein kruisje in vakjes waar iemand niet kan zijn.</p></section>',
  tips='<section class="prose"><h2>Tips</h2><ul>'
       '<li>Begin met de verdachte die de minste mogelijke vakjes heeft. Een aanwijzing als "zat op een kruk" laat vaak maar een of twee vakjes over.</li>'
       '<li>Hebt u iemand geplaatst? Streep dan de rest van zijn rij en kolom weg voor alle anderen.</li>'
       '<li>Past er in een rij of kolom nog maar één persoon, dan moet die daar staan.</li>'
       '<li>Aanwijzingen over twee personen ("in de rij direct boven Gerda") worden makkelijker zodra een van de twee geplaatst is.</li>'
       '<li>Vast? Tel de vrije vakjes per rij. Een rij met nog maar één bruikbaar vakje beslist zichzelf.</li>'
       '</ul><p>Op de rest van deze site staan nog veel meer gratis puzzels om te printen, zoals <a href="{base}/sudoku/">sudoku</a> en <a href="{base}/mystery-logic-puzzles/">detectivepuzzels</a> (in het Engels).</p></section>',
  faq=faq_html("Vragen", NL_QA), faqld=faq_ld(NL_QA)),
}

SHORT_RULES_EN = ('<section class="prose"><h2>The rules in short</h2><ul>'
  '<li>Exactly one person in every row and every column. The victim counts.</li>'
  '<li>Grey squares hold large furniture: nobody can stand there. Dotted squares (chairs, stools, beds, rugs, bicycles, loungers) can be used.</li>'
  '<li>"Right next to" means the square beside, above or below, in the same room. "Somewhere above" is any higher row; "directly above" is exactly one row higher.</li>'
  '<li>The victim takes the last free square. The only other person in the victim\'s room is the murderer.</li>'
  '</ul><p>The full rules are on the <a href="{base}/murder-mystery-sudoku/">first page of cases</a>, and the <a href="{base}/guides/how-to-solve-murder-mystery-sudoku/">solving guide</a> works through a case step by step.</p></section>')
SHORT_RULES_NL = ('<section class="prose"><h2>De regels in het kort</h2><ul>'
  '<li>In elke rij en elke kolom staat precies één persoon. Het slachtoffer telt mee.</li>'
  '<li>Op grijze vakjes staat een groot meubel: daar kan niemand staan. Vakjes met een stippellijn (stoel, kruk, bed, kleed, fiets, ligstoel) kunnen wel.</li>'
  '<li>"Direct naast" is het vakje ernaast, erboven of eronder, in dezelfde ruimte. "Ergens in een rij boven" is elke hogere rij; "in de rij direct boven" is precies één rij hoger.</li>'
  '<li>Het slachtoffer krijgt het laatste vrije vakje. De enige andere persoon in die ruimte is de dader.</li>'
  '</ul><p>De volledige uitleg staat op de <a href="{base}/nl/moordpuzzels/">eerste pagina met zaken</a>, en in <a href="{base}/nl/moordpuzzels/zo-los-je-ze-op/">zo los je ze op</a> wordt een zaak stap voor stap opgelost.</p></section>')

TEXT["EN2"] = dict(
  title="Harder Murder Mystery Sudoku: 6 More Free Printable Cases",
  desc="Six harder murder mystery sudoku puzzles to print free: seven suspects, four rooms and longer chains of reasoning. Original floor-plan whodunits with full solutions.",
  h1="Harder Murder Mystery Sudoku: 6 More Cases", crumbs=[("Logic Puzzles", "/logic-puzzles/"), ("Murder Mystery Sudoku", "/murder-mystery-sudoku/")],
  intro='<p class="lead">Six more floor-plan whodunits, all with seven suspects and four rooms. These cases have fewer clues that pin a person to one square, '
        'so you will need to combine clues about two people and keep track of rows and columns as you go. Every case still has exactly one solution and never needs a guess.</p>',
  rules=SHORT_RULES_EN,
  tips='<section class="prose"><h2>When you get stuck</h2><ul>'
       '<li>Look for a chain: if A is directly left of B and B is directly left of C, those three take three columns side by side. Count where that block can still fit.</li>'
       '<li>A person who must be in one of two squares in the same row still claims that row. Cross it out for everyone else.</li>'
       '<li>Leave the victim to last. Every square except one will be filled by the suspects.</li>'
       '</ul><p>Want more? Try the <a href="{base}/mystery-logic-puzzles/">mystery whodunit logic grids</a> or the <a href="{base}/logic-puzzles/hard/">hard logic puzzles</a>.</p></section>')
TEXT["NL2"] = dict(
  title="Moeilijke moordpuzzels: 6 nieuwe zaken om gratis te printen",
  desc="Zes moeilijkere moordpuzzels om gratis te printen: zeven verdachten, vier ruimtes en langere redeneringen. Nieuwe moord-sudoku's met plattegrond en volledige oplossing.",
  h1="Moeilijke moordpuzzels: 6 nieuwe zaken", crumbs=[("Moordpuzzels", "/nl/moordpuzzels/")],
  intro='<p class="lead">Zes nieuwe zaken met een plattegrond, allemaal met zeven verdachten en vier ruimtes. Hier staan minder aanwijzingen die iemand meteen op één vakje zetten. '
        'U moet aanwijzingen over twee personen combineren en goed bijhouden welke rijen en kolommen al bezet zijn. Elke zaak heeft nog steeds precies één oplossing, zonder gokken.</p>',
  rules=SHORT_RULES_NL,
  tips='<section class="prose"><h2>Kom je er niet uit?</h2><ul>'
       '<li>Zoek een ketting: staat A in de kolom direct links van B, en B direct links van C, dan nemen die drie drie kolommen naast elkaar in. Tel waar dat blok nog past.</li>'
       '<li>Moet iemand in een van twee vakjes in dezelfde rij staan, dan is die rij toch al van hem of haar. Streep de rij weg voor alle anderen.</li>'
       '<li>Bewaar het slachtoffer voor het laatst. Op één vakje na vullen de verdachten alles.</li>'
       '</ul></section>')

GUIDE = {
 "EN": dict(
  title="How to Solve a Murder Mystery Sudoku (Step by Step, with Pictures)",
  desc="How to solve murder mystery sudoku floor-plan puzzles: the rules in plain words, then a full case solved step by step with pictures, plus tips for harder cases.",
  h1="How to Solve a Murder Mystery Sudoku", crumbs=[("Guides", "/guides/")],
  stages={"plan2": ["Kenneth", "Roy"], "plan3": ["Bernard", "Kenneth", "Roy", "Joyce", "Ama"]},
  steps=["Read the clues and mark squares that are blocked by furniture.", "Use clues that limit a person to a few squares, such as sitting on a chair.",
         "Combine clues that link people into a block of rows or columns, and see where the block fits.", "Place everyone, then put the victim in the last free square.",
         "The only suspect in the victim's room is the murderer."],
  body="""<p class="lead">A murder mystery sudoku is a floor plan with a handful of suspects. Each row and each column holds exactly one person. When everyone is placed, the victim lies in the one square left over, and the only other person in that room is the murderer. This guide solves a complete case with you, one step at a time. You can try it yourself first and read along when you get stuck.</p>
<section class="prose"><h2>The case: The Missing Trophy</h2>
<p><em>Puddlecombe Bowls Club, finals day.</em> {story}</p>
{plan0}
<p>The plan has three rooms side by side: the kitchen (columns 1 and 2), the locker room (columns 3 and 4) and the clubhouse (columns 5 and 6). Grey squares hold furniture nobody can stand on. Dotted squares hold chairs, stools and rugs, which people can use. The clues:</p>
{clues}
<h2>Step 1: Bernard was sitting on a chair</h2>
<p>There are only two chairs, at row 4 and row 5 of column 5. We don't know which one yet, but both are in column 5, so <strong>column 5 belongs to Bernard</strong>. Nobody else can be in column 5.</p>
<h2>Step 2: Joyce, Ama and Roy stand side by side</h2>
<p>Ama is in the column directly to the right of Joyce, and Roy is in the column directly to the right of Ama. So these three fill <strong>three columns in a row</strong>: Joyce, then Ama, then Roy. Column 5 is Bernard's, so the block cannot use it. It fits in columns 1 to 3 or in columns 2 to 4.</p>
<h2>Step 3: Kenneth and the victim</h2>
<p>That leaves two people, Kenneth and Clara the victim, for the two columns that are still free: column 6, and one column next to the block. Kenneth sits on a stool, and the stools are in columns 1, 2 and 3, so Kenneth cannot be in column 6. <strong>Clara is in column 6.</strong></p>
<p>Now Kenneth must take the free column beside the block. If the block were columns 1 to 3, Kenneth would be in column 4, but column 4 has no stool. So the block is columns 2 to 4, and <strong>Kenneth is in column 1</strong>, on the stool in row 4.</p>
<p>Roy is in the row directly above Kenneth, so Roy is in row 3, and he is in column 4, the right end of the block.</p>
{plan2}
<h2>Step 4: Joyce and Ama</h2>
<p>Joyce is in column 2 and right next to a stool. In column 2, the squares next to a stool in the same room are row 2 (beside the stool in row 3) and row 4 (beside the stool in row 4, column 1). Row 4 is Kenneth's, so <strong>Joyce is in row 2</strong>.</p>
<p>Bernard's two chairs were in rows 4 and 5. Row 4 is Kenneth's, so <strong>Bernard is in row 5</strong>.</p>
<p>Ama is in column 3. Rows 2, 3, 4 and 5 are taken, so she is in row 1 or row 6. Clara, in column 6, also needs row 1 or row 6, but row 1 of column 6 is a table. So <strong>Clara is in row 6 and Ama is in row 1</strong>.</p>
{plan3}
<h2>Step 5: Name the murderer</h2>
<p>Clara lies in row 6, column 6, in the clubhouse. Who else was in the clubhouse? Only Bernard, on his chair in row 5. <strong>Bernard did it.</strong> Clara had told everyone that Bernard's lucky bowls were really his wife's.</p>
{planall}
<h2>Tips for every case</h2>
<ul>
<li><strong>Start with the tightest clue.</strong> "Sitting on a chair" or "in a corner" often leaves only two or three squares. Even if you can't place the person yet, they may all share one row or column, like Bernard's chairs.</li>
<li><strong>Turn chains into blocks.</strong> Clues with "directly" link people into a fixed shape. Ask where that shape still fits.</li>
<li><strong>Count what is left.</strong> When only two people and two columns remain, check which person can stand in which column.</li>
<li><strong>Leave the victim for last.</strong> The victim has no clues, but takes the last free square, and that square must be free of furniture.</li>
<li><strong>Use a pencil.</strong> Put a small cross in any square that someone cannot use, and write initials lightly until you are sure.</li>
</ul>
<p>Ready? Print the <a href="{base}/murder-mystery-sudoku/">six free cases</a>, then try the <a href="{base}/murder-mystery-sudoku/harder/">six harder ones</a>. For classic deduction grids, see <a href="{base}/guides/how-to-solve-logic-grid-puzzles/">how to solve logic grid puzzles</a>.</p></section>"""),
 "NL": dict(
  title="Zo los je een moordpuzzel op (stap voor stap, met plaatjes)",
  desc="Zo los je een moord-sudoku met plattegrond op: de regels in gewone woorden, een hele zaak stap voor stap opgelost met plaatjes, en tips voor moeilijkere zaken.",
  h1="Zo los je een moordpuzzel op", crumbs=[("Moordpuzzels", "/nl/moordpuzzels/")],
  stages={"plan2": ["Marja", "Freek", "Ellen"], "plan3": ["Karim", "Marja", "Freek", "Ellen", "Ruud"]},
  steps=["Lees de aanwijzingen en kijk welke vakjes bezet zijn door meubels.", "Begin met aanwijzingen die iemand meteen op een rij of kolom zetten.",
         "Combineer aanwijzingen over twee personen.", "Zet iedereen neer en geef het slachtoffer het laatste vrije vakje.", "De enige verdachte in de ruimte van het slachtoffer is de dader."],
  body="""<p class="lead">Een moordpuzzel is een plattegrond met een handvol verdachten. In elke rij en elke kolom staat precies één persoon. Staat iedereen op zijn plek, dan ligt het slachtoffer op het ene vakje dat overblijft, en de enige andere persoon in die ruimte is de dader. Op deze pagina lossen we samen een hele zaak op, stap voor stap. Probeer het gerust eerst zelf en lees mee als u vastzit.</p>
<section class="prose"><h2>De zaak: De verdwenen beker</h2>
<p><em>Schaakclub De Loper, clubavond.</em> {story}</p>
{plan0}
<p>De plattegrond heeft drie ruimtes: de speelzaal (rij 1 en 2), de keuken (rij 3 tot 6, kolom 1 tot 3) en de berging (rij 3 tot 6, kolom 4 tot 6). Op grijze vakjes staat een meubel waar niemand op kan staan. Vakjes met een stippellijn hebben een stoel, een kruk of een kleed; daar kan wel iemand zijn. De aanwijzingen:</p>
{clues}
<h2>Stap 1: Karim en Marja</h2>
<p>Karim was in kolom 1. Marja was in de kolom direct rechts van Karim, dus <strong>Marja is in kolom 2</strong>. Zo zijn twee kolommen meteen bezet.</p>
<h2>Stap 2: Freek</h2>
<p>Ellen was direct naast een kleed. Er liggen alleen kleden in de berging, in rij 3. Ellen staat dus in de berging, in rij 3 of 4, in kolom 4, 5 of 6.</p>
<p>Freek was ergens rechts van Ellen, dus in kolom 5 of 6. En Freek was direct naast een stoel. Alle stoelen staan in de speelzaal. In kolom 5 en 6 van de speelzaal is er maar één vakje naast een stoel: rij 2, kolom 6, naast de stoel in rij 2, kolom 5. <strong>Freek staat in rij 2, kolom 6.</strong></p>
<h2>Stap 3: Ellen en Marja</h2>
<p>Marja was in de rij direct boven Ellen. Ellen staat in rij 3 of 4, dus Marja in rij 2 of 3. Rij 2 is van Freek, dus <strong>Marja staat in rij 3</strong> en <strong>Ellen in rij 4</strong>. Ellen staat links van Freek, dus niet in kolom 6. In rij 4 is alleen kolom 5 direct naast een kleed. <strong>Ellen staat in rij 4, kolom 5.</strong></p>
{plan2}
<h2>Stap 4: Karim en Ruud</h2>
<p>Nog vrij zijn rij 1, 5 en 6, en kolom 1, 3 en 4. Ruud was in dezelfde ruimte als Karim. Zou Karim in rij 1 staan, in de speelzaal, dan moest Ruud ook in de speelzaal staan, maar beide rijen daarvan zijn dan al bezet. Dus staat Karim in de keuken, in rij 5 of 6, en Ruud ook. De keuken loopt tot kolom 3, dus <strong>Ruud staat in kolom 3</strong>.</p>
<p>In kolom 3 staat in rij 5 een koelkast. Dus <strong>Ruud staat in rij 6</strong> en <strong>Karim in rij 5</strong>.</p>
{plan3}
<h2>Stap 5: Wie heeft het gedaan?</h2>
<p>Er is nog één vakje vrij: rij 1, kolom 4, op een stoel in de speelzaal. Daar ligt Hanneke. Wie was er nog meer in de speelzaal? Alleen Freek. <strong>Freek heeft het gedaan.</strong> Hanneke had iedereen verteld dat Freek zijn openingen uit een boekje van de bibliotheek haalde.</p>
{planall}
<h2>Tips voor elke zaak</h2>
<ul>
<li><strong>Begin met de strengste aanwijzing.</strong> "Was in kolom 1" of "zat op een stoel" laat vaak maar een paar vakjes over.</li>
<li><strong>Maak van kettingen een blok.</strong> Aanwijzingen met "direct" koppelen mensen aan elkaar. Kijk waar dat blok nog past.</li>
<li><strong>Tel wat er overblijft.</strong> Als er nog maar twee personen en twee kolommen over zijn, kijk dan wie waar kan staan.</li>
<li><strong>Bewaar het slachtoffer voor het laatst.</strong> Het slachtoffer heeft geen aanwijzingen, maar krijgt het laatste vrije vakje.</li>
<li><strong>Gebruik een potlood.</strong> Zet een klein kruisje in vakjes die niet kunnen, en schrijf voorletters zacht tot u het zeker weet.</li>
</ul>
<p>Klaar voor het echte werk? Print de <a href="{base}/nl/moordpuzzels/">zes gratis zaken</a> en daarna de <a href="{base}/nl/moordpuzzels/moeilijk/">zes moeilijkere</a>.</p></section>"""),
}
