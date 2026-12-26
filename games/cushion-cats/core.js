/* Cushion Cats - pure game logic (no DOM). Shared by the game, level builder and tests. */
(function (root) {
  'use strict';
  var N = 8;
  var EMPTY = 0, BOX = 7, CAT = 8; // 1..6 = cushion colours

  // Shapes as [row, col] cells. Weight = how often the dealer picks it.
  var SHAPES = [
    { c: [[0, 0]], w: 3 },
    { c: [[0, 0], [0, 1]], w: 5 }, { c: [[0, 0], [1, 0]], w: 5 },
    { c: [[0, 0], [0, 1], [0, 2]], w: 5 }, { c: [[0, 0], [1, 0], [2, 0]], w: 5 },
    { c: [[0, 0], [0, 1], [0, 2], [0, 3]], w: 3 }, { c: [[0, 0], [1, 0], [2, 0], [3, 0]], w: 3 },
    { c: [[0, 0], [0, 1], [0, 2], [0, 3], [0, 4]], w: 1.5 }, { c: [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]], w: 1.5 },
    { c: [[0, 0], [0, 1], [1, 0], [1, 1]], w: 6 },
    { c: [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2], [2, 0], [2, 1], [2, 2]], w: 1.5 },
    { c: [[0, 0], [1, 0], [1, 1]], w: 3 }, { c: [[0, 1], [1, 0], [1, 1]], w: 3 },
    { c: [[0, 0], [0, 1], [1, 0]], w: 3 }, { c: [[0, 0], [0, 1], [1, 1]], w: 3 },
    { c: [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2]], w: 1.5 }, { c: [[0, 2], [1, 2], [2, 0], [2, 1], [2, 2]], w: 1.5 },
    { c: [[0, 0], [0, 1], [0, 2], [1, 0], [2, 0]], w: 1.5 }, { c: [[0, 0], [0, 1], [0, 2], [1, 2], [2, 2]], w: 1.5 },
    { c: [[0, 0], [0, 1], [0, 2], [1, 1]], w: 2.5 }, { c: [[1, 0], [1, 1], [1, 2], [0, 1]], w: 2.5 },
    { c: [[0, 0], [1, 0], [2, 0], [1, 1]], w: 2.5 }, { c: [[0, 1], [1, 1], [2, 1], [1, 0]], w: 2.5 },
    { c: [[0, 1], [0, 2], [1, 0], [1, 1]], w: 2 }, { c: [[0, 0], [0, 1], [1, 1], [1, 2]], w: 2 },
    { c: [[0, 0], [1, 0], [1, 1], [2, 1]], w: 2 }, { c: [[0, 1], [1, 1], [1, 0], [2, 0]], w: 2 },
    { c: [[0, 0], [1, 0], [2, 0], [2, 1]], w: 2 }, { c: [[0, 1], [1, 1], [2, 1], [2, 0]], w: 2 },
    { c: [[0, 0], [0, 1], [1, 0], [2, 0]], w: 2 }, { c: [[0, 0], [0, 1], [1, 1], [2, 1]], w: 2 }
  ];
  SHAPES.forEach(function (s, i) {
    s.id = i; s.h = 0; s.wd = 0;
    s.c.forEach(function (p) { s.h = Math.max(s.h, p[0] + 1); s.wd = Math.max(s.wd, p[1] + 1); });
  });
  var TOTALW = SHAPES.reduce(function (a, s) { return a + s.w; }, 0);

  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0; var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function fits(b, sh, r, c) {
    if (r < 0 || c < 0 || r + sh.h > N || c + sh.wd > N) return false;
    for (var i = 0; i < sh.c.length; i++) if (b[(r + sh.c[i][0]) * N + c + sh.c[i][1]] !== EMPTY) return false;
    return true;
  }
  function anyFit(b, sh) {
    for (var r = 0; r <= N - sh.h; r++) for (var c = 0; c <= N - sh.wd; c++) if (fits(b, sh, r, c)) return true;
    return false;
  }

  // Place and resolve clears. Returns { b, rows, cols, cells (cleared idx), cats (freed idx), placed, gain }
  function place(b0, sh, r, c, colour, combo) {
    var b = b0.slice();
    sh.c.forEach(function (p) { b[(r + p[0]) * N + c + p[1]] = colour; });
    var rows = [], cols = [], i, j;
    for (i = 0; i < N; i++) {
      var fr = true, fc = true;
      for (j = 0; j < N; j++) { if (b[i * N + j] === EMPTY) fr = false; if (b[j * N + i] === EMPTY) fc = false; }
      if (fr) rows.push(i); if (fc) cols.push(i);
    }
    var hit = {};
    rows.forEach(function (r2) { for (j = 0; j < N; j++) hit[r2 * N + j] = 1; });
    cols.forEach(function (c2) { for (j = 0; j < N; j++) hit[j * N + c2] = 1; });
    var cells = [], cats = [];
    for (var k in hit) { k = +k; if (b[k] === CAT) cats.push(k); cells.push(k); }
    cells.forEach(function (k2) { b[k2] = EMPTY; });
    var lines = rows.length + cols.length;
    var gain = sh.c.length;
    if (lines) gain += lines * 10 * lines + (combo || 0) * 10;
    gain += cats.length * 25;
    return { b: b, rows: rows, cols: cols, cells: cells, cats: cats, lines: lines, gain: gain };
  }

  // Deterministic dealer. Each tray has 3 pieces; it rerolls (a few times) so that
  // at least one piece of a new tray fits the current board.
  function Dealer(seed, first) { this.r = rng(seed); this.first = (first || []).slice(); }
  Dealer.prototype.one = function () {
    var x = this.r() * TOTALW;
    for (var i = 0; i < SHAPES.length; i++) { x -= SHAPES[i].w; if (x <= 0) return SHAPES[i]; }
    return SHAPES[0];
  };
  Dealer.prototype.tray = function (b) {
    var t, self = this;
    if (this.first.length) {
      var ids = this.first.shift();
      return ids.map(function (id, i) { return { sh: SHAPES[id], col: 1 + (i * 2 + self.first.length) % 6 }; });
    }
    // Friendly dealer: prefer a tray that can be placed completely (in some order).
    var fallback = null;
    for (var tries = 0; tries < 14; tries++) {
      t = [this.one(), this.one(), this.one()];
      if (!b) break;
      if (!fallback && t.some(function (s) { return anyFit(b, s); })) fallback = t;
      if (allPlaceable(b, t)) { fallback = null; break; }
      t = null;
    }
    if (!t) t = fallback || [this.one(), this.one(), this.one()];
    return t.map(function (s) { return { sh: s, col: 1 + (self.r() * 6 | 0) }; });
  };

  // Can all shapes be placed one after another (with line clears) in some order?
  function allPlaceable(b, shapes) {
    var budget = { n: 4000 };
    function rec(bd, left) {
      if (!left.length) return true;
      for (var i = 0; i < left.length; i++) {
        var sh = left[i], rest = left.slice(0, i).concat(left.slice(i + 1));
        for (var r = 0; r <= N - sh.h; r++) for (var c = 0; c <= N - sh.wd; c++) {
          if (!fits(bd, sh, r, c)) continue;
          if (--budget.n < 0) return true; // give up searching: assume fine
          if (rec(place(bd, sh, r, c, 1, 0).b, rest)) return true;
        }
      }
      return false;
    }
    return rec(b, shapes);
  }

  function count(b, v) { var n = 0; for (var i = 0; i < b.length; i++) if (b[i] === v) n++; return n; }

  // Board quality for the bot: fewer isolated holes and more open space is better.
  function evalBoard(b) {
    var empty = 0, iso = 0, lineFill = 0;
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
      var k = r * N + c; if (b[k] !== EMPTY) continue; empty++;
      var nb = 0;
      if (r > 0 && b[k - N] === EMPTY) nb++; if (r < N - 1 && b[k + N] === EMPTY) nb++;
      if (c > 0 && b[k - 1] === EMPTY) nb++; if (c < N - 1 && b[k + 1] === EMPTY) nb++;
      if (nb === 0) iso += 3; else if (nb === 1) iso += 1;
    }
    for (var i = 0; i < N; i++) {
      var fr = 0, fc = 0;
      for (var j = 0; j < N; j++) { if (b[i * N + j] !== EMPTY) fr++; if (b[j * N + i] !== EMPTY) fc++; }
      lineFill += fr * fr + fc * fc;
    }
    return empty * 2 - iso * 4 + lineFill * 0.08;
  }

  // Greedy bot: for each piece left in the tray, try every spot; take the best move.
  function bestMove(b, tray) {
    var best = null;
    tray.forEach(function (t, ti) {
      if (!t) return;
      for (var r = 0; r <= N - t.sh.h; r++) for (var c = 0; c <= N - t.sh.wd; c++) {
        if (!fits(b, t.sh, r, c)) continue;
        var res = place(b, t.sh, r, c, t.col, 0);
        var sc = res.cats.length * 1000 + res.lines * 60 + evalBoard(res.b);
        // look ahead: can the remaining pieces still go somewhere?
        var stuck = tray.some(function (o, oi) { return o && oi !== ti && !anyFit(res.b, o.sh); });
        if (stuck) sc -= 400;
        if (!best || sc > best.sc) best = { ti: ti, r: r, c: c, sc: sc, res: res };
      }
    });
    return best;
  }

  // Simulate a level with the bot. Returns { won, pieces, score }.
  function simulate(level, maxPieces) {
    var b = level.board.slice(), d = new Dealer(level.seed, level.first), tray = d.tray(b), pieces = 0, score = 0, combo = 0;
    maxPieces = maxPieces || 400;
    while (pieces < maxPieces) {
      if (level.cats && count(b, CAT) === 0) return { won: true, pieces: pieces, score: score };
      var m = bestMove(b, tray);
      if (!m) return { won: false, pieces: pieces, score: score };
      var res = place(b, tray[m.ti].sh, m.r, m.c, tray[m.ti].col, combo);
      combo = res.lines ? combo + 1 : 0;
      b = res.b; score += res.gain; pieces++; tray[m.ti] = null;
      if (!tray.some(Boolean)) tray = d.tray(b);
    }
    return { won: !level.cats, pieces: pieces, score: score };
  }

  var API = { N: N, EMPTY: EMPTY, BOX: BOX, CAT: CAT, SHAPES: SHAPES, rng: rng, fits: fits, anyFit: anyFit, place: place,
    Dealer: Dealer, allPlaceable: allPlaceable, count: count, bestMove: bestMove, simulate: simulate, evalBoard: evalBoard };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.CatCore = API;
})(this);
