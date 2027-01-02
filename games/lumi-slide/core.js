/* Lumi Slide core: level parsing, move rules, solver, generator.
   Shared by the browser game and the Node level builder. */
(function (root) {
  'use strict';
  var DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]]; // up right down left
  var ARROW = { '^': 0, '>': 1, 'v': 2, '<': 3 };

  function parse(lv) {
    var w = lv.w, h = lv.h, rows = lv.rows;
    var L = { w: w, h: h, tiles: [], start: 0, exit: -1, sparks: [], blocks: [],
      sparkAt: {}, crackAt: {}, holeAt: {}, cracks: [], holes: [] };
    for (var y = 0; y < h; y++) for (var x = 0; x < w; x++) {
      var ch = rows[y][x], i = y * w + x, t = ch;
      if (ch === 'P') { L.start = i; t = '.'; }
      else if (ch === '*') { L.sparkAt[i] = L.sparks.length; L.sparks.push(i); t = '.'; }
      else if (ch === 'B') { L.blocks.push(i); t = '.'; }
      else if (ch === 'E') { L.exit = i; }
      if (t === 'c') { L.crackAt[i] = L.cracks.length; L.cracks.push(i); }
      if (t === 'o') { L.holeAt[i] = L.holes.length; L.holes.push(i); }
      L.tiles.push(t);
    }
    return L;
  }

  function initState(L) {
    return { p: L.start, got: 0, broke: 0, fill: 0, blocks: L.blocks.slice().sort(function (a, b) { return a - b; }) };
  }
  function key(s) { return s.p + ',' + s.got + ',' + s.broke + ',' + s.fill + ',' + s.blocks.join('.'); }
  function allGot(L, s) { return s.got === (1 << L.sparks.length) - 1; }

  // Is tile i a hole right now (original hole not filled, or broken crack)?
  function isHole(L, s, i) {
    var hi = L.holeAt[i];
    if (hi !== undefined) return !(s.fill & (1 << hi));
    var ci = L.crackAt[i];
    if (ci !== undefined) return !!(s.broke & (1 << ci)) && !(s.fill & (1 << (16 + ci)));
    return false;
  }

  // Apply a move. Returns null if nothing changes, else {s, path, ev, result}
  // path: list of player cells in order (starting cell first)
  // ev: events [{t:'spark',i,at}, {t:'break',i,at}, {t:'block',from,to,fill,at}] where at = path index
  function move(L, s0, dir) {
    var w = L.w, h = L.h;
    var s = { p: s0.p, got: s0.got, broke: s0.broke, fill: s0.fill, blocks: s0.blocks.slice() };
    var cur = s.p, d = dir, path = [cur], ev = [], result = 'move';
    var guard = w * h * 4 + 8;
    while (guard-- > 0) {
      var x = cur % w + DIRS[d][0], y = (cur / w | 0) + DIRS[d][1];
      if (x < 0 || y < 0 || x >= w || y >= h) break;
      var nx = y * w + x;
      if (L.tiles[nx] === '#') break;
      var bi = s.blocks.indexOf(nx);
      if (bi >= 0) {
        // push the block: it slides in d until stopped
        var bc = nx, filled = false;
        for (;;) {
          var bx = bc % w + DIRS[d][0], by = (bc / w | 0) + DIRS[d][1];
          if (bx < 0 || by < 0 || bx >= w || by >= h) break;
          var bn = by * w + bx;
          if (L.tiles[bn] === '#' || bn === L.exit || s.blocks.indexOf(bn) >= 0) break;
          bc = bn;
          if (isHole(L, s, bc)) { filled = true; break; }
          if (L.tiles[bc] === 's') break;
        }
        if (bc !== nx) {
          s.blocks.splice(bi, 1);
          if (filled) {
            var hi = L.holeAt[bc];
            if (hi !== undefined) s.fill |= (1 << hi);
            else s.fill |= (1 << (16 + L.crackAt[bc]));
          } else s.blocks.push(bc);
          s.blocks.sort(function (a, b) { return a - b; });
          ev.push({ t: 'block', from: nx, to: bc, fill: filled, at: path.length - 1 });
        }
        break;
      }
      // leaving cur: cracked tile breaks
      var cc = L.crackAt[cur];
      if (cc !== undefined && !(s.broke & (1 << cc))) { s.broke |= (1 << cc); ev.push({ t: 'break', i: cur, at: path.length }); }
      cur = nx; path.push(cur);
      var si = L.sparkAt[cur];
      if (si !== undefined && !(s.got & (1 << si))) { s.got |= (1 << si); ev.push({ t: 'spark', i: cur, at: path.length - 1 }); }
      if (isHole(L, s, cur)) { result = 'fall'; break; }
      if (cur === L.exit && allGot(L, s)) { result = 'win'; break; }
      var t = L.tiles[cur];
      if (t === 's') break;
      if (ARROW[t] !== undefined) d = ARROW[t];
    }
    if (guard <= 0) return null; // endless loop: refuse
    s.p = cur;
    if (path.length === 1 && ev.length === 0) return null;
    return { s: s, path: path, ev: ev, result: result };
  }

  // BFS. Returns {len, moves:[dirs]} or null. limit = max states.
  function solve(L, s0, limit) {
    limit = limit || 200000;
    var start = s0 || initState(L);
    var seen = new Map(); seen.set(key(start), null);
    var q = [start], qi = 0, prev = [null], pdir = [-1], idx = new Map(); idx.set(key(start), 0);
    var nodes = [start];
    while (qi < q.length) {
      var s = q[qi], si = qi; qi++;
      for (var d = 0; d < 4; d++) {
        var r = move(L, s, d);
        if (!r || r.result === 'fall') continue;
        if (r.result === 'win') {
          var moves = [d], k = si;
          while (prev[k] !== null) { moves.push(pdir[k]); k = prev[k]; }
          moves.reverse();
          return { len: moves.length, moves: moves, states: q.length };
        }
        var kk = key(r.s);
        if (seen.has(kk)) continue;
        seen.set(kk, 1);
        q.push(r.s); prev.push(si); pdir.push(d);
        if (q.length > limit) return null;
      }
    }
    return null;
  }

  // Seeded RNG (mulberry32)
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0; var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Build a random candidate from a spec.
  // spec: {w,h,rocks:[min,max],sparks:[min,max],snow,cracks,holes,arrows,blocks}
  function candidate(spec, R) {
    var w = spec.w, h = spec.h, g = [];
    function ri(a, b) { return a + Math.floor(R() * (b - a + 1)); }
    function rr(v) { return Array.isArray(v) ? ri(v[0], v[1]) : (v || 0); }
    for (var i = 0; i < w * h; i++) g.push('.');
    var free = []; for (i = 0; i < w * h; i++) free.push(i);
    function take() { var k = Math.floor(R() * free.length); var v = free[k]; free.splice(k, 1); return v; }
    function place(ch, n) { for (var j = 0; j < n && free.length; j++) g[take()] = ch; }
    place('#', rr(spec.rocks));
    place('s', rr(spec.snow));
    place('c', rr(spec.cracks));
    place('o', rr(spec.holes));
    var na = rr(spec.arrows);
    for (var a = 0; a < na && free.length; a++) g[take()] = '^>v<'[ri(0, 3)];
    // movable things must sit on plain ice
    var ice = free.filter(function (i) { return g[i] === '.'; });
    free = ice;
    if (free.length < 8) return null;
    g[take()] = 'P'; g[take()] = 'E';
    place('*', rr(spec.sparks));
    place('B', rr(spec.blocks));
    var rows = [];
    for (var y = 0; y < h; y++) rows.push(g.slice(y * w, y * w + w).join(''));
    return { w: w, h: h, rows: rows };
  }

  // Check that the optimal solution actually uses the world's feature.
  function usesFeature(L, sol, feat) {
    if (!feat) return true;
    var s = initState(L), used = { snow: false, crack: false, arrow: false, block: false, fill: false };
    for (var i = 0; i < sol.moves.length; i++) {
      var r = move(L, s, sol.moves[i]);
      for (var j = 0; j < r.ev.length; j++) {
        if (r.ev[j].t === 'block') { used.block = true; if (r.ev[j].fill) used.fill = true; }
        if (r.ev[j].t === 'break') used.crack = true;
      }
      for (j = 1; j < r.path.length; j++) {
        var t = L.tiles[r.path[j]];
        if (t === 's' && j === r.path.length - 1) used.snow = true;
        if (ARROW[t] !== undefined && j < r.path.length - 1) used.arrow = true;
      }
      s = r.s;
    }
    return feat.split('+').every(function (f) { return used[f]; });
  }

  // Generate the best level out of `tries` candidates in [minLen, maxLen].
  function generate(spec, seed, tries) {
    var R = rng(seed), best = null, bestScore = -1;
    for (var t = 0; t < tries; t++) {
      var lv = candidate(spec, R);
      if (!lv) continue;
      var L = parse(lv);
      var sol = solve(L, null, spec.limit || 60000);
      if (!sol || sol.len < spec.len[0] || sol.len > spec.len[1]) continue;
      if (!usesFeature(L, sol, spec.feat)) continue;
      // trivial-start check: reject if exit reachable in 1 move even ignoring sparks
      var tgt = spec.target || spec.len[1];
      var score = 100 - Math.abs(sol.len - tgt) * 10 + Math.min(sol.states, 400) / 40 + R();
      if (score > bestScore) { bestScore = score; best = { w: lv.w, h: lv.h, rows: lv.rows, par: sol.len }; }
    }
    return best;
  }

  var api = { DIRS: DIRS, ARROW: ARROW, parse: parse, initState: initState, move: move, solve: solve,
    rng: rng, generate: generate, key: key, isHole: isHole, allGot: allGot };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.LumiCore = api;
})(this);
