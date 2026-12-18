# Lumi Slide

Original HTML5 ice-sliding puzzle for web game portals (CrazyGames first).
Plain JS + canvas, no assets, no build step. ~60 KB.

- `core.js` rules, BFS solver, seeded level generator (shared by game and builder)
- `tools/build-levels.js` regenerates `levels.js` (120 solver-verified levels, 6 worlds)
- `game.js` rendering, input (keys/WASD/swipe), synth audio, saves, CrazyGames SDK v3
- `index.html?cover` renders store cover art

SDK use: gameplayStart/Stop, loadingStart/Stop, happytime, midgame ad every 3+ levels
between levels (from level 6), rewarded ad for +2 hints (only when out of hints), muteAudio
setting honoured, progress saved via SDK data module (localStorage elsewhere).

Upload zip: index.html, core.js, art.js, levels.js, game.js, bg.jpg, sprites/ (background and sprites: AI images supplied by Jay, 13 Dec; sources in project files games/lumi-slide/art-src).

Audio: sound effects from Kenney's Impact Sounds, Interface Sounds and Music Jingles (CC0, kenney.nl);
music "winter gaming beat" by osynthw from Pixabay (Pixabay Content License).
