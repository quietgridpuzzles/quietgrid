# Cushion Cats

Original cosy block puzzle for CrazyGames. Drag cushion pieces onto an 8x8 board;
filling a row or column clears it and wakes any sleeping cat in it.

- Adventure: 3 rooms x 20 levels (wake every cat; stars by pieces used vs par).
- Endless: high-score mode, sleepy cats appear for bonus points; game resumes after reload.
- CrazyGames SDK v3: gameplayStart/Stop, loading events, happytime, mute setting,
  midgame ads at natural breaks (max every 3 min), rewarded "new pieces", data module saves (+ localStorage).

Build levels: `node tools/build-levels.js` (each level is verified winnable by a bot; par = bot's piece count).
Covers: `tools/cover/cover.html?w=1920&h=1080`.

Credits: sound effects and jingles by Kenney (kenney.nl), CC0. Code and art drawn in code.
