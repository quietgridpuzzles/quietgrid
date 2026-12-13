// node tools/build-levels.js  -> levels.js (verified, solvable levels)
const C = require('../core.js');
const fs = require('fs'), path = require('path');
const WORLDS = [
  { name: 'Frozen Pond', color: '#7fd3ff', intro: [
      ['#####', '#P..E', '#####'],
      ['P...#', '###.#', '#E..#'],
      ['#*###', '#.#E#', '#P..#'] ], specs: [
    { n: 2, w: 5, h: 5, rocks: [3, 5], sparks: [0, 1], len: [2, 4], tries: 150 },
    { n: 8, w: 6, h: 6, rocks: [4, 7], sparks: [1, 2], len: [4, 6], tries: 200 },
    { n: 7, w: 6, h: 7, rocks: [5, 8], sparks: [2, 3], len: [5, 8], tries: 250 } ] },
  { name: 'Snowdrift Hollow', color: '#e8f4ff', specs: [
    { n: 6, w: 6, h: 7, rocks: [3, 6], snow: [2, 3], sparks: [1, 2], len: [4, 7], feat: 'snow', tries: 250 },
    { n: 8, w: 7, h: 7, rocks: [4, 7], snow: [2, 4], sparks: [2, 3], len: [6, 9], feat: 'snow', tries: 300 },
    { n: 6, w: 7, h: 8, rocks: [5, 8], snow: [3, 4], sparks: [2, 4], len: [8, 12], feat: 'snow', tries: 300 } ] },
  { name: 'Thin Ice', color: '#a9c8ff', specs: [
    { n: 6, w: 6, h: 7, rocks: [3, 6], cracks: [2, 3], holes: [0, 1], sparks: [1, 2], len: [4, 7], feat: 'crack', tries: 300 },
    { n: 8, w: 7, h: 7, rocks: [4, 7], cracks: [3, 4], holes: [1, 2], snow: [0, 2], sparks: [2, 3], len: [6, 10], feat: 'crack', tries: 300 },
    { n: 6, w: 7, h: 8, rocks: [5, 8], cracks: [3, 5], holes: [1, 2], snow: [1, 2], sparks: [2, 4], len: [8, 13], feat: 'crack', tries: 300 } ] },
  { name: 'Windy Ridge', color: '#9fffd6', specs: [
    { n: 6, w: 6, h: 7, rocks: [3, 6], arrows: [2, 3], sparks: [1, 2], len: [3, 7], feat: 'arrow', tries: 300 },
    { n: 8, w: 7, h: 8, rocks: [4, 7], arrows: [3, 5], snow: [0, 2], sparks: [2, 3], len: [6, 10], feat: 'arrow', tries: 300 },
    { n: 6, w: 7, h: 8, rocks: [5, 8], arrows: [3, 6], cracks: [0, 2], sparks: [2, 4], len: [8, 13], feat: 'arrow', tries: 300 } ] },
  { name: 'Stone Garden', color: '#ffd59f', specs: [
    { n: 6, w: 6, h: 7, rocks: [2, 5], blocks: [1, 1], holes: [0, 1], sparks: [1, 2], len: [4, 8], feat: 'block', tries: 300 },
    { n: 8, w: 7, h: 7, rocks: [3, 6], blocks: [1, 2], holes: [1, 2], sparks: [2, 3], len: [6, 11], feat: 'block', tries: 300 },
    { n: 6, w: 7, h: 8, rocks: [4, 7], blocks: [2, 2], holes: [1, 3], snow: [0, 2], sparks: [2, 3], len: [8, 14], feat: 'fill', tries: 300 } ] },
  { name: 'Aurora Peak', color: '#d6a9ff', specs: [
    { n: 7, w: 7, h: 8, rocks: [4, 7], snow: [1, 2], cracks: [1, 3], arrows: [1, 3], blocks: [0, 1], holes: [0, 2], sparks: [2, 3], len: [8, 12], tries: 300 },
    { n: 7, w: 8, h: 9, rocks: [5, 9], snow: [1, 3], cracks: [2, 3], arrows: [2, 3], blocks: [1, 1], holes: [1, 2], sparks: [2, 4], len: [10, 15], tries: 300 },
    { n: 6, w: 8, h: 9, rocks: [6, 10], snow: [1, 3], cracks: [2, 4], arrows: [2, 4], blocks: [1, 2], holes: [1, 2], sparks: [3, 4], len: [12, 18], tries: 300 } ] },
];
const out = [];
let seed = 1000;
for (const W of WORLDS) {
  const levels = [];
  for (const sp of W.specs) {
    for (let k = 0; k < sp.n; k++) {
      let lv = null, tries = 0;
      const tgt = Math.round(sp.len[0] + (sp.len[1] - sp.len[0]) * (sp.n > 1 ? k / (sp.n - 1) : 1));
      while (!lv && tries < 12) { lv = C.generate(Object.assign({}, sp, { target: tgt }), seed++ * 7919, sp.tries); tries++; }
      if (!lv) { console.error('FAILED', W.name, JSON.stringify(sp)); process.exit(1); }
      levels.push(lv);
    }
  }
  if (W.intro) levels.unshift(...W.intro.map(rows => { const lv = { w: rows[0].length, h: rows.length, rows }; lv.par = C.solve(C.parse(lv)).len; return lv; }));
  levels.sort((a, b) => a.par - b.par);
  out.push({ name: W.name, color: W.color, levels });
  console.log(W.name, levels.map(l => l.par).join(' '));
}
fs.writeFileSync(path.join(__dirname, '..', 'levels.js'), 'window.LUMI_WORLDS=' + JSON.stringify(out) + ';\n');
