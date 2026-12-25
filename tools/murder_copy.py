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
  h1="Murder Mystery Sudoku: Free Printable Cases", crumb="Logic Puzzles", crumb_url="/logic-puzzles/",
  intro='<p class="lead">A body, a floor plan and a handful of suspects. Use the clues to work out where everyone was standing. '
        'When every suspect is placed, the victim lies in the one square left over, and the only other person in that room is the murderer. '
        'These six cases are original, free to print, and each one has exactly one solution that you can reach without guessing.</p>',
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
  h1="Moordpuzzels: gratis moord-sudoku om te printen", crumb=None,
  intro='<p class="lead">Een slachtoffer, een plattegrond en een handvol verdachten. Zoek met de aanwijzingen uit waar iedereen was. '
        'Staan alle verdachten op hun plek, dan ligt het slachtoffer op het ene vakje dat overblijft, en de enige andere persoon in die ruimte is de dader. '
        'Deze zes zaken zijn nieuw, gratis te printen, en elke zaak heeft precies één oplossing die u vindt zonder te gokken.</p>',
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
