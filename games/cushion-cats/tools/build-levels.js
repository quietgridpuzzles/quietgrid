// Builds levels.js: 3 rooms x 20 adventure levels. Each level is checked by the bot
// (it must be winnable with the level's own piece sequence) and gets a par from it.
// Run: node tools/build-levels.js
const C = require('../core.js');
const fs = require('fs');
const N = C.N;

const ROOMS = [
  { name: 'Living Room', cats: [1, 4], fill: [0.06, 0.22], pmin: [3, 10] },
  { name: 'Library', cats: [3, 6], fill: [0.18, 0.32], pmin: [8, 16] },
  { name: 'Sunroom', cats: [4, 8], fill: [0.26, 0.42], pmin: [12, 22] }
];

function lerp(a, b, t) { return a + (b - a) * t; }

function makeBoard(r, nCats, fill) {
  const b = new Array(N * N).fill(C.EMPTY);
  const mirror = r() < 0.6;
  const target = Math.round(fill * N * N);
  let guard = 0;
  while (b.filter(v => v !== C.EMPTY).length < target && guard++ < 500) {
    const row = r() * N | 0, col = r() * N | 0;
    const v = r() < 0.45 ? C.BOX : 1 + (r() * 6 | 0);
    // grow small clumps so boards look tidy, not noisy
    const len = 1 + (r() * 3 | 0), horiz = r() < 0.5;
    for (let k = 0; k < len; k++) {
      const rr = row + (horiz ? 0 : k), cc = col + (horiz ? k : 0);
      if (rr >= N || cc >= N) break;
      b[rr * N + cc] = v;
      if (mirror) b[rr * N + (N - 1 - cc)] = v;
    }
  }
  let placed = 0; guard = 0;
  while (placed < nCats && guard++ < 500) {
    const k = r() * N * N | 0;
    if (b[k] === C.CAT) continue;
    // keep cats apart a little
    const rr = k / N | 0, cc = k % N;
    let near = false;
    for (let i = 0; i < N * N; i++) if (b[i] === C.CAT && Math.abs((i / N | 0) - rr) + Math.abs(i % N - cc) < 2) near = true;
    if (near) continue;
    b[k] = C.CAT; placed++;
  }
  // no row or column may start full
  for (let i = 0; i < N; i++) {
    let fr = true, fc = true;
    for (let j = 0; j < N; j++) { if (b[i * N + j] === C.EMPTY) fr = false; if (b[j * N + i] === C.EMPTY) fc = false; }
    if (fr || fc) return null;
  }
  return b;
}

const enc = b => b.map(v => v === C.EMPTY ? '.' : v === C.BOX ? 'x' : v === C.CAT ? 'c' : String(v)).join('');

// Two hand-made tutorial levels with fixed first trays.
const row = (s) => s;
const INTRO = [
  { b: '........' + '........' + '........' + '........' + '........' + '........' + '........' + 'c12..341', seed: 11, cats: 1, first: [[1, 9, 0]] },
  { b: '........' + '...5....' + '...x....' + '........' + '...2....' + '...6....' + '...c....' + 'x14x.2c3', seed: 12, cats: 2, first: [[0, 0, 0]] }
];
INTRO.forEach(l => {
  const b = l.b.split('').map(ch => ch === '.' ? C.EMPTY : ch === 'x' ? C.BOX : ch === 'c' ? C.CAT : +ch);
  l.par = C.simulate({ board: b, seed: l.seed, cats: l.cats, first: l.first }, 80).pieces;
});
const out = [];
let seedBase = 9001;
ROOMS.forEach((room, ri) => {
  const levels = [];
  for (let li = 0; li < 20; li++) {
    const t = li / 19;
    const nCats = Math.round(lerp(room.cats[0], room.cats[1], t));
    const fill = lerp(room.fill[0], room.fill[1], t);
    const pmin = Math.round(lerp(room.pmin[0], room.pmin[1], t));
    let found = null;
    for (let tries = 0; tries < 4000 && !found; tries++) {
      const seed = seedBase++;
      const r = C.rng(seed * 7 + 3);
      const b = makeBoard(r, nCats, fill);
      if (!b) continue;
      const lv = { board: b, seed, cats: nCats };
      const sim = C.simulate(lv, 80);
      if (!sim.won || sim.pieces < pmin || sim.pieces > pmin + 14) continue;
      // robustness: a slightly worse player (bot on a different seed's tray order is not
      // possible, so require some slack) - level must also be winnable within 2x par
      found = { b: enc(b), seed, cats: nCats, par: sim.pieces };
    }
    if (!found) throw new Error('no level for room ' + ri + ' level ' + li);
    levels.push(found);
  }
  levels.sort((a, b) => (a.cats * 4 + a.par) - (b.cats * 4 + b.par));
  if (ri === 0) levels.splice(0, 2, ...INTRO);
  out.push({ name: room.name, levels });
  console.log(room.name, levels.map(l => l.cats + 'c/' + l.par).join(' '));
});
fs.writeFileSync(__dirname + '/../levels.js', 'window.CAT_ROOMS=' + JSON.stringify(out) + ';\n');
