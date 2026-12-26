# Site roadmap (work queue for the website sessions)

Goal: search traffic that buys our books and Payhip packs. Rule: fewer, better pages. Every new page must
be useful on its own (original puzzles, real explanation, worked examples). No templated filler, no
mass-produced near-duplicate pages, no medical or invented claims.

**PAGE FREEZE (26 Dec 2026):** Google has indexed only the homepage. Make NO new pages until Search Console shows
most pages indexed. Allowed: fixes, the Dutch book link (BOOK in tools/murder_page.py), the "Murder in Crumb Harbor"
pack link (PACK["EN"], only once the coordinator sends the URL), sample PDF swaps. Otherwise a session checks the
deploy, fixes problems and stops early.

Pick the top unfinished item, do it properly, tick it, log it in WORKLOG.md.

## Seasonal (publish 4-6 weeks before demand peaks)
- [x] Holiday packs (/holidays/): Christmas, New Year, Valentine's = word scramble + themed logic puzzles (gen/seasonal_themes.py, tools/make_seasonal.py)
- [x] Valentine's Day pack (21 Dec): heart mazes, Cupid's arrow 15x15 nonogram, 6 love-quote cryptograms added to /holidays/valentines-puzzles/
- [x] St Patrick's Day pack + word search page
- [x] Easter pack (scramble + egg-hunt logic)
- [ ] (Mother's + Father's Day done) (summer, back to school, Halloween, Thanksgiving done 26 Dec) Christmas 2027

## Guides (/guides/, 1-3 per week, 1,000+ words, diagrams drawn by our own engine)
- [x] How to solve sudoku: beginner to advanced (singles, pairs, pointing, X-wing) with diagrams
- [x] How to solve logic grid puzzles: full worked example, step by step
- [x] Futoshiki strategy guide (21 Dec)
- [x] Skyscrapers strategy guide (21 Dec)
- [x] Puzzles for seniors guide (/guides/puzzles-for-seniors/)
- [x] Puzzles for the classroom guide
- [x] Mystery puzzle party guide

## Engine work (unique content competitors can't copy)
- [x] Technique-graded sudoku solver (naked/hidden pairs, pointing, box-line, X-wing); real "expert" level
      and technique-practice pages ("X-wing sudoku puzzles")
- [x] Nonograms / picross: line solver (gen/nonogram.py, verified vs brute force), 10 hand-drawn 10x10 pictures (gen/nonogram_art.py), random 15x15/20x20, /nonograms/ with how-to. TODO: more pictures, 15x15 picture set, nonogram book
- [x] Cryptograms: gen/cryptogram.py (12 proverbs easy, 10 PD quotes hard), /cryptograms/ with type-to-fill + check, how-to tips
- [x] Kakuro: gen/kakuro.py (repair loop for uniqueness + logic-only check; tools/make_kakuro.py size bf n seed out). 8 easy 6x6, 5 hard 7x7. 8x8 too slow (0 in 15 min). TODO: more hard puzzles in background runs
- [x] Word ladders (24 Dec, /word-ladders/, data/ladders.json from wordfreq-weighted search, hand clues). [x] kids crosswords (24 Dec, /crosswords/kids/, gen/crossword.py backtracking layout)
- [ ] Each new type -> also a KDP book + Payhip pack (hand to the book sessions)

## Site quality
- [x] Murder sudoku set 2: /murder-mystery-sudoku/harder/ + /nl/moordpuzzels/moeilijk/ (6+6 cases), guides /guides/how-to-solve-murder-mystery-sudoku/ + /nl/moordpuzzels/zo-los-je-ze-op/ (worked examples), PACK slot for Payhip pack (26 Dec)
- [x] Murder mystery sudoku (floor-plan whodunits): 6 EN cases + 6 NL cases (/nl/moordpuzzels/), independent checker tools/check_murder.py, book slot BOOK in tools/murder_page.py (25 Dec)
- [x] Pinterest batch 3: 22 pins for the 22-24 Dec pages, CSV C 5-15 Feb (24 Dec)
- [x] /kids/ hub by age + Kids in nav + home tiles refreshed (24 Dec)
- [x] Play online: word search drag/click-select with found tracking; futoshiki + skyscrapers inputs with Check (progress saving still TODO)
- [x] Pin/OG images: tools/pins.js renders assets/pins/*.png from built pages (manifest tools/pins_manifest.json); og:image on those pages; list for Pinterest work in /mnt/project-files/website/pins.md. Re-run after adding sections.
- [x] Amazon links: all 4 books use /dp/ASIN links (checked 24 Dec)
- [ ] Bing Webmaster Tools (Jay, project Gmail)
- [ ] Weekly: read Search Console (Jay's Chrome) -> double down on pages getting impressions

## Double-usage push (21 Dec - 4 Jan, 4 sessions/day)
- [x] Pinterest batch 2 (22 Dec): 46 new variant images (tools/pins_manifest2.json, pins.js sel/nth/theme), CSVs marketing/pinterest/schedule-2027-01-13-A.csv (28 pins, 13-26 Jan) + -27-B.csv (18 pins, 27 Jan-4 Feb). Upload needs Jay PC.
- [x] Large print word search page (22 Dec, /word-search/large-print/, 8 themes, across/down only) -> LP Word Search book
- [x] Sudoku for kids 4x4/6x6 (22 Dec, /sudoku/kids/, gen/minisudoku.py, singles-only + unique) -> kids mazes pack
- [x] Logic puzzles for kids (23 Dec, /logic-puzzles/kids/, 8 themes 3x3, tools/make_kids_logic.py)
- [ ] Pages aimed at searches that lead to the books/packs (rest): large print sudoku for seniors, logic puzzles for adults (printable book page), word search large print, mystery logic — 26 Dec: /large-print-puzzles/ hub done
- [x] Mother's Day pack + word search (22 Dec)

## Next queue (added 18 Dec)
- [x] Futoshiki + skyscrapers strategy guides (21 Dec)
- [x] 10 more 10x10 picture nonograms (20 total). [x] 15x15 picture set (23 Dec, /nonograms/pictures-15x15/, gen/nonogram_art15.py)
- [x] Progress saving (localStorage) for word search, kakuro, futoshiki, skyscrapers, cryptograms
- [x] Father's Day pack (25 Dec): barbecue logic puzzle easy+medium, scramble, word search; pins for it go in a May batch
- [x] Summer holiday / road-trip pack (25 Dec)
- [x] Back to school pack (25 Dec)
- [x] Halloween pack (25 Dec)
- [ ] Thanksgiving pack (by Sept)
- [x] 10 more word search themes (23 Dec): dinosaurs, books of the Bible, fruit, vegetables, music, safari, sports, US states, fairy tales, birthday party
- [x] Weekly puzzle pack /weekly/ (23 Dec): 8 mixed puzzles, new every Monday via Actions (tools/weekly.py), archive noindex
- [ ] Search Console review once indexed: rewrite titles of pages with impressions but low CTR
