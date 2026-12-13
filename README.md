# Quiet Grid Puzzles website

Free printable puzzles (sudoku, logic grids, word search, mazes, futoshiki, skyscrapers) with answers.
Live at https://quietgridpuzzles.github.io/quietgrid/

- `gen/` puzzle generators (each puzzle is checked for exactly one solution)
- `tools/make_puzzles.py` builds the fixed puzzle library (`data/library.json`)
- `tools/daily.py [YYYY-MM-DD ...]` adds daily puzzles to `data/daily/` (seeded by date)
- `tools/content.py` hand-written page text
- `tools/build.py` renders the static site into `_site/`

GitHub Actions rebuilds and deploys on every push and adds new daily puzzles every morning.
Local preview: `python tools/build.py && cd _site && python -m http.server` (set `SITE_URL=http://localhost:8000` for local paths).
