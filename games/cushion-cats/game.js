/* Cushion Cats - game shell: rendering, drag input, audio, saves, CrazyGames SDK. */
(function () {
  'use strict';
  var C = window.CatCore, A = window.CatArt, ROOMS = window.CAT_ROOMS, N = C.N;
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('c'), cx = cv.getContext('2d');
  var Q = new URLSearchParams(location.search);

  /* ---------- SDK wrapper ---------- */
  var SDK = {
    env: 'none',
    init: function () {
      var self = this;
      try {
        if (window.CrazyGames && window.CrazyGames.SDK) {
          return window.CrazyGames.SDK.init().then(function () { self.env = window.CrazyGames.SDK.environment; })
            .catch(function () { self.env = 'none'; });
        }
      } catch (e) { }
      return Promise.resolve();
    },
    on: function () { return this.env === 'crazygames' || this.env === 'local'; },
    g: function () { return window.CrazyGames.SDK; },
    call: function (fn) { if (!this.on()) return; try { fn(this.g()); } catch (e) { } },
    playing: false,
    start: function () { if (!this.playing) { this.playing = true; this.call(function (s) { s.game.gameplayStart(); }); } },
    stop: function () { if (this.playing) { this.playing = false; this.call(function (s) { s.game.gameplayStop(); }); } },
    happy: function () { this.call(function (s) { s.game.happytime(); }); },
    lastAd: 0,
    ad: function (type, done) {
      if (!this.on()) { done(false); return; }
      var finished = false, fin = function (ok) { if (finished) return; finished = true; busy(false); Snd.adMute(false); done(ok); };
      busy(true);
      try {
        this.g().ad.requestAd(type, {
          adStarted: function () { Snd.adMute(true); },
          adFinished: function () { fin(true); },
          adError: function () { fin(false); }
        });
      } catch (e) { fin(false); }
    },
    // Midgame ad at a natural break, at most every 3 minutes.
    breakAd: function (then) {
      var now = Date.now();
      if (!this.on() || now - this.lastAd < 180000 || G.played < 3) { then(); return; }
      this.lastAd = now; this.ad('midgame', function () { then(); });
    }
  };
  function busy(on) { $('busy').classList.toggle('on', on); }

  /* ---------- Storage (SDK data module + localStorage) ---------- */
  var KEY = 'cushion-cats-v1';
  var store = {
    sdkData: function () { try { var d = SDK.on() && SDK.g().data; return d && typeof d.getItem === 'function' ? d : null; } catch (e) { return null; } },
    read: function (fn) { try { var raw = fn(); return raw ? JSON.parse(raw) : null; } catch (e) { return null; } },
    get: function () {
      var d = this.sdkData();
      var a = d ? this.read(function () { return d.getItem(KEY); }) : null;
      var b = this.read(function () { return localStorage.getItem(KEY); });
      var sc = function (o) { if (!o) return -1; var n = (o.best || 0) / 1000; for (var k in (o.stars || {})) n += o.stars[k]; return n; };
      return sc(a) >= sc(b) ? (a || b) : b;
    },
    set: function (o) {
      var raw = JSON.stringify(o), d = this.sdkData();
      try { if (d) d.setItem(KEY, raw); } catch (e) { }
      try { localStorage.setItem(KEY, raw); } catch (e) { }
    }
  };
  var save = { stars: {}, best: 0, muted: false, cur: [0, 0], classic: null, tips: {}, woken: 0 };
  function persist() { store.set(save); }

  /* ---------- Audio ---------- */
  var Snd = {
    ctx: null, master: null, sdkMute: false, adMuted: false, buf: {},
    names: ['place1', 'place2', 'place3', 'pick', 'clear', 'cat1', 'cat2', 'win', 'room', 'fail', 'click', 'back'],
    ensure: function () {
      if (!this.ctx) {
        var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
        this.ctx = new AC(); this.master = this.ctx.createGain(); this.master.connect(this.ctx.destination); this.apply();
        var self = this;
        this.names.forEach(function (n) {
          var src = (window.CAT_SFX && window.CAT_SFX[n]) || ('sfx/' + n + '.mp3');
          var got = function (ab) { try { self.ctx.decodeAudioData(ab, function (b) { self.buf[n] = b; }, function () { }); } catch (e) { } };
          if (src.indexOf('data:') === 0) { var bin = atob(src.split(',')[1]), u = new Uint8Array(bin.length); for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); got(u.buffer); }
          else { try { fetch(src).then(function (r) { return r.arrayBuffer(); }).then(got).catch(function () { }); } catch (e) { } }
        });
      }
      if (this.ctx.state === 'suspended') this.ctx.resume();
    },
    play: function (n, vol, rate) {
      var b = this.buf[n]; if (!b || !this.ctx || this.muted()) return;
      var s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.playbackRate.value = rate || 1; g.gain.value = vol == null ? 0.8 : vol;
      s.connect(g); g.connect(this.master); s.start();
    },
    muted: function () { return save.muted || this.sdkMute || this.adMuted; },
    apply: function () { if (this.master) this.master.gain.value = this.muted() ? 0 : 0.6; },
    adMute: function (m) { this.adMuted = m; this.apply(); },
    place: function () { this.play(['place1', 'place2', 'place3'][Math.random() * 3 | 0], 0.9, 0.95 + Math.random() * 0.1); },
    clear: function (combo) { this.play('clear', 0.7, Math.min(1.6, 1 + combo * 0.08)); },
    cat: function (k) { this.play(k % 2 ? 'cat2' : 'cat1', 0.8, Math.min(1.8, 1 + k * 0.12)); }
  };

  /* ---------- State ---------- */
  var G = {
    mode: 'adv', ri: 0, li: 0, lv: null, b: null, tray: [], dealer: null, pieces: 0, score: 0, combo: 0,
    kinds: {}, over: false, drag: null, parts: [], pops: [], flyers: [], clearing: [], wake: {}, shake: 0,
    t: 0, played: 0, continued: false, tipT: 0, enter: 0
  };
  var Lay = { W: 0, H: 0, dpr: 1, cs: 40, bx: 0, by: 0, B: 320, slots: [], ts: 20 };

  function totalIndex(ri, li) { return ri * 20 + li; }
  function key(ri, li) { return ri + '-' + li; }
  function unlocked(ri, li) {
    if (ri === 0 && li === 0) return true;
    if (li === 0) return save.stars[key(ri - 1, 19)] > 0;
    return save.stars[key(ri, li - 1)] > 0;
  }

  function decode(s) { return s.split('').map(function (ch) { return ch === '.' ? 0 : ch === 'x' ? C.BOX : ch === 'c' ? C.CAT : +ch; }); }
  function setKinds(seed) {
    G.kinds = {};
    for (var i = 0; i < G.b.length; i++) if (G.b[i] === C.CAT) G.kinds[i] = (i * 7 + seed) % 5;
  }
  function catsLeft() { return C.count(G.b, C.CAT); }

  function loadLevel(ri, li) {
    G.mode = 'adv'; G.ri = ri; G.li = li; G.lv = ROOMS[ri].levels[li];
    G.b = decode(G.lv.b); G.dealer = new C.Dealer(G.lv.seed, G.lv.first); G.tray = G.dealer.tray(G.b);
    G.pieces = 0; G.score = 0; G.combo = 0; G.over = false; G.parts = []; G.pops = []; G.flyers = []; G.clearing = []; G.wake = {};
    G.total = catsLeft(); G.enter = G.t; setKinds(G.lv.seed);
    save.cur = [ri, li]; persist();
    hidePanels(); hud(); SDK.start();
    if (ri === 0 && li === 0) tip('Drag a cushion onto the board. Fill the bottom row to wake the cat!', 6);
    else if (ri === 0 && li === 1) tip('Columns count too! Wake every cat to win.', 5);
    else if (ri === 0 && li === 2) tip('Use as few pieces as you can for 3 stars.', 4);
  }

  function startClassic(fresh) {
    G.mode = 'classic'; G.over = false; G.parts = []; G.pops = []; G.flyers = []; G.clearing = []; G.wake = {}; G.enter = G.t;
    var s = save.classic;
    if (!fresh && s && s.b) {
      G.b = s.b.slice(); G.score = s.score; G.combo = s.combo || 0; G.pieces = s.pieces || 0; G.kinds = s.kinds || {};
      G.dealer = new C.Dealer((Math.random() * 1e9) | 0);
      G.tray = s.tray.map(function (t) { return t ? { sh: C.SHAPES[t[0]], col: t[1] } : null; });
      G.continued = !!s.cont;
    } else {
      G.b = new Array(N * N).fill(0); G.score = 0; G.combo = 0; G.pieces = 0; G.kinds = {}; G.continued = false;
      G.dealer = new C.Dealer((Math.random() * 1e9) | 0); G.tray = G.dealer.tray(G.b);
    }
    hidePanels(); hud(); SDK.start(); saveClassic();
    if (!save.tips.classic) { save.tips.classic = 1; persist(); tip('Endless: clear lines for points. Sleepy cats give big bonuses!', 5); }
  }
  function saveClassic() {
    if (G.mode !== 'classic') return;
    save.classic = G.over ? null : { b: G.b, score: G.score, combo: G.combo, pieces: G.pieces, kinds: G.kinds, cont: G.continued,
      tray: G.tray.map(function (t) { return t ? [t.sh.id, t.col] : null; }) };
    persist();
  }

  /* ---------- HUD + panels ---------- */
  function hud() {
    if (G.mode === 'adv') {
      $('lvl').textContent = ROOMS[G.ri].name + ' ' + (G.li + 1);
      var left = catsLeft();
      $('lvlsub').textContent = 'Cats ' + (G.total - left) + '/' + G.total + ' awake \u00b7 Pieces ' + G.pieces + ' (par ' + G.lv.par + ')';
    } else {
      $('lvl').textContent = 'Score ' + G.score;
      $('lvlsub').textContent = 'Best ' + Math.max(save.best, G.score) + (G.combo > 1 ? ' \u00b7 Combo x' + G.combo : '');
    }
    $('bSound').innerHTML = save.muted ? '&#128263;' : '&#128266;';
  }
  var tipTimer = null;
  function tip(text, secs) {
    var el = $('tip'); el.textContent = text; el.style.opacity = 1;
    clearTimeout(tipTimer); tipTimer = setTimeout(function () { el.style.opacity = 0; }, (secs || 3) * 1000);
  }
  function hidePanels() { $('menu').classList.remove('on'); $('dlg').classList.remove('on'); }
  function dialog(title, starsN, text, buttons) {
    $('dlgT').textContent = title; $('dlgP').textContent = text || '';
    var st = $('dlgStars');
    if (starsN == null) st.style.display = 'none';
    else { st.style.display = ''; st.innerHTML = [1, 2, 3].map(function (i) { return '<span class="' + (i <= starsN ? 'on' : '') + '">\u2605</span>'; }).join(''); }
    var row = $('dlgRow'); row.innerHTML = '';
    buttons.forEach(function (b) {
      var el = document.createElement('button'); el.className = 'btn big ' + (b.cls || ''); el.textContent = b.t; el.id = b.id || '';
      el.onclick = function () { Snd.play('click', 0.5); b.fn(); }; row.appendChild(el);
    });
    $('dlg').classList.add('on');
  }

  var menuRoom = 0;
  function openMenu() {
    SDK.stop(); hidePanels(); G.drag = null;
    menuRoom = Math.min(menuRoom, ROOMS.length - 1);
    renderMenu(); $('menu').classList.add('on');
  }
  function renderMenu() {
    $('bestTxt').textContent = save.best ? 'Best score: ' + save.best + (save.classic ? ' \u00b7 game in progress' : '') : '';
    var tabs = $('tabs'); tabs.innerHTML = '';
    ROOMS.forEach(function (r, ri) {
      var el = document.createElement('button'), stars = 0;
      for (var li = 0; li < 20; li++) stars += save.stars[key(ri, li)] || 0;
      el.className = 'tab' + (ri === menuRoom ? ' sel' : '') + (unlocked(ri, 0) ? '' : ' locked');
      el.textContent = r.name + ' \u2605' + stars + '/60';
      el.onclick = function () { if (!unlocked(ri, 0)) { tip('Finish the ' + ROOMS[ri - 1].name + ' first!', 2); return; } menuRoom = ri; Snd.play('click', 0.5); renderMenu(); };
      tabs.appendChild(el);
    });
    var grid = $('grid'); grid.innerHTML = '';
    for (var li = 0; li < 20; li++) (function (li) {
      var el = document.createElement('button'), ok = unlocked(menuRoom, li), s = save.stars[key(menuRoom, li)] || 0;
      el.className = 'lv' + (ok ? '' : ' locked');
      el.innerHTML = (li + 1) + '<small>' + (s ? '\u2605\u2605\u2605'.slice(0, s) : '&nbsp;') + '</small>';
      el.onclick = function () { if (!ok) return; Snd.play('click', 0.5); loadLevel(menuRoom, li); };
      grid.appendChild(el);
    })(li);
  }
  function nextOpen() {
    for (var ri = 0; ri < ROOMS.length; ri++) for (var li = 0; li < 20; li++) if (!save.stars[key(ri, li)] && unlocked(ri, li)) return [ri, li];
    return save.cur;
  }

  /* ---------- Layout ---------- */
  function layout() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2.5), W = window.innerWidth, H = window.innerHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    Lay.W = W; Lay.H = H; Lay.dpr = dpr;
    var top = 66, bottom = 14, portrait = H > W * 1.05;
    if (portrait) {
      var avail = H - top - bottom;
      var B = Math.min(W * 0.94, avail / 1.42);
      var trayH = B * 0.36, gap = B * 0.05;
      Lay.B = B; Lay.cs = B / N; Lay.bx = (W - B) / 2; Lay.by = top + Math.max(0, (avail - B - trayH - gap) / 2);
      var sw = B / 3;
      Lay.slots = [0, 1, 2].map(function (i) { return { x: Lay.bx + i * sw, y: Lay.by + B + gap, w: sw, h: trayH }; });
    } else {
      var availH = H - top - bottom, B2 = Math.min(availH, W * 0.58), trayW = B2 * 0.36, gap2 = B2 * 0.06;
      Lay.B = B2; Lay.cs = B2 / N; Lay.by = top + (availH - B2) / 2; Lay.bx = (W - B2 - gap2 - trayW) / 2;
      var sh = B2 / 3;
      Lay.slots = [0, 1, 2].map(function (i) { return { x: Lay.bx + B2 + gap2, y: Lay.by + i * sh, w: trayW, h: sh }; });
    }
    Lay.ts = Math.min(Lay.cs * 0.62, Lay.slots[0].w / 5.4, Lay.slots[0].h / 5.4);
    bgCache = null;
  }
  var bgCache = null, bgRoom = -1;
  function background() {
    var ri = G.mode === 'classic' ? 0 : G.ri;
    if (!bgCache || bgRoom !== ri) {
      bgCache = document.createElement('canvas'); bgCache.width = cv.width; bgCache.height = cv.height; bgRoom = ri;
      var c = bgCache.getContext('2d'); c.scale(Lay.dpr, Lay.dpr); A.room(c, Lay.W, Lay.H, ri, 0);
    }
    cx.drawImage(bgCache, 0, 0, Lay.W, Lay.H);
  }

  /* ---------- Placement ---------- */
  function slotPiecePos(i) {
    var s = Lay.slots[i], t = G.tray[i]; if (!t) return null;
    var w = t.sh.wd * Lay.ts, h = t.sh.h * Lay.ts;
    return { x: s.x + (s.w - w) / 2, y: s.y + (s.h - h) / 2, cs: Lay.ts };
  }
  function dragCell(d) {
    var t = G.tray[d.ti]; if (!t) return null;
    var x = d.x - t.sh.wd * Lay.cs / 2, y = d.y - d.off - t.sh.h * Lay.cs / 2;
    return { r: Math.round((y - Lay.by) / Lay.cs), c: Math.round((x - Lay.bx) / Lay.cs), x: x, y: y };
  }

  function doPlace(ti, r, c) {
    var t = G.tray[ti]; if (!t || G.over || !C.fits(G.b, t.sh, r, c)) return false;
    var res = C.place(G.b, t.sh, r, c, t.col, G.combo);
    G.combo = res.lines ? G.combo + 1 : 0;
    // remember what was cleared for the pop animation
    res.cells.forEach(function (k) {
      var v = res.cells.length ? (k in G.kinds ? C.CAT : null) : null;
      var was = t.sh.c.some(function (p) { return (r + p[0]) * N + c + p[1] === k; }) ? t.col : G.b[k];
      if (was !== C.CAT) G.clearing.push({ k: k, v: was, t0: G.t, d: ((k / N | 0) + (k % N)) * 0.012 });
      if (was !== C.CAT) burst(k, was);
    });
    res.cats.forEach(function (k, i) {
      G.flyers.push({ k: k, kind: G.kinds[k] || 0, t0: G.t + i * 0.12 });
      delete G.kinds[k]; save.woken = (save.woken || 0) + 1;
      setTimeout(function () { Snd.cat(i); }, i * 120);
    });
    t.sh.c.forEach(function (p) { G.pops.push({ k: (r + p[0]) * N + c + p[1], t0: G.t }); });
    G.b = res.b; G.tray[ti] = null; G.pieces++;
    var gain = res.gain * (G.mode === 'classic' && res.cats.length ? 2 : 1);
    G.score += gain;
    Snd.place();
    if (res.lines) {
      Snd.clear(G.combo);
      var cr = Lay.by + (r + t.sh.h / 2) * Lay.cs, cc = Lay.bx + (c + t.sh.wd / 2) * Lay.cs;
      var words = res.lines >= 3 ? 'Purrfect!' : res.lines === 2 ? 'Double!' : G.combo >= 3 ? 'Combo x' + G.combo : '';
      textPop(cc, cr - Lay.cs * 0.6, '+' + gain, '#ff6f8e');
      if (words) textPop(cc, cr - Lay.cs * 1.4, words, '#4489c7', 1.4);
      if (res.lines >= 2) G.shake = 0.25;
    }
    if (G.mode === 'classic') {
      if (res.lines && C.count(G.b, C.CAT) < 2 && Math.random() < 0.45) spawnCat();
      if (G.score > save.best) { if (save.best > 0 && !G.newBest) { G.newBest = true; SDK.happy(); tip('New best score!', 2); } }
    }
    if (!G.tray.some(Boolean)) G.tray = G.dealer.tray(G.b);
    hud();
    checkEnd();
    saveClassic();
    return true;
  }
  function spawnCat() {
    var empty = [];
    for (var i = 0; i < G.b.length; i++) if (!G.b[i]) empty.push(i);
    if (empty.length < 12) return;
    var k = empty[Math.random() * empty.length | 0];
    G.b[k] = C.CAT; G.kinds[k] = Math.random() * 5 | 0; G.pops.push({ k: k, t0: G.t });
  }

  function checkEnd() {
    if (G.mode === 'adv' && catsLeft() === 0) {
      G.over = true; SDK.stop();
      var par = G.lv.par, st = G.pieces <= par ? 3 : G.pieces <= Math.ceil(par * 1.5) + 2 ? 2 : 1;
      var k = key(G.ri, G.li), prev = save.stars[k] || 0;
      if (st > prev) save.stars[k] = st;
      G.played++; persist();
      var roomDone = G.li === 19;
      if (st === 3) SDK.happy();
      setTimeout(function () {
        Snd.play(roomDone ? 'room' : 'win', 0.7);
        var last = G.ri === ROOMS.length - 1 && G.li === 19;
        dialog(roomDone ? ROOMS[G.ri].name + ' done!' : 'All cats awake!', st,
          'Used ' + G.pieces + ' pieces (par ' + par + ')' + (st < 3 ? '. Match par for 3 stars.' : '. Purrfect!'),
          [{ t: 'Replay', fn: function () { SDK.breakAd(function () { loadLevel(G.ri, G.li); }); } },
           last ? { t: 'Endless', cls: 'go', id: 'bNext', fn: function () { startClassic(false); } } :
             { t: 'Next', cls: 'go', id: 'bNext', fn: function () { var n = G.li === 19 ? [G.ri + 1, 0] : [G.ri, G.li + 1]; SDK.breakAd(function () { loadLevel(n[0], n[1]); }); } }]);
      }, 900);
      return;
    }
    var canMove = G.tray.some(function (t) { return t && C.anyFit(G.b, t.sh); });
    if (canMove) return;
    G.over = true; SDK.stop();
    setTimeout(function () {
      Snd.play('fail', 0.6);
      var reward = SDK.on();
      if (G.mode === 'adv') {
        var btns = [{ t: 'Try again', cls: reward ? '' : 'go', fn: function () { G.played++; SDK.breakAd(function () { loadLevel(G.ri, G.li); }); } }];
        if (reward) btns.push({ t: '\u25B6 New pieces', cls: 'go', id: 'bReward', fn: rewardPieces });
        dialog('No room left!', null, catsLeft() + (catsLeft() === 1 ? ' cat is' : ' cats are') + ' still asleep.', btns);
      } else {
        var best = G.score > save.best;
        if (best) save.best = G.score;
        var btns2 = [{ t: 'Play again', cls: reward && !G.continued ? '' : 'go', fn: function () { save.classic = null; G.played++; persist(); SDK.breakAd(function () { startClassic(true); }); } }];
        if (reward && !G.continued) btns2.push({ t: '\u25B6 Continue', cls: 'go', id: 'bReward', fn: rewardPieces });
        if (!(reward && !G.continued)) { save.classic = null; }
        persist();
        dialog(best ? 'New best!' : 'Out of room!', null, 'Score ' + G.score + (best ? '' : ' \u00b7 Best ' + save.best), btns2);
      }
    }, 600);
  }
  function rewardPieces() {
    SDK.ad('rewarded', function (ok) {
      if (!ok) { tip('No ad available right now.', 2); return; }
      var d = new C.Dealer((Math.random() * 1e9) | 0), t;
      for (var i = 0; i < 30; i++) { t = d.tray(G.b); if (t.every(function (x) { return C.anyFit(G.b, x.sh); })) break; }
      G.tray = t; G.over = false; G.continued = true; hidePanels(); SDK.start(); hud(); saveClassic(); checkEnd();
    });
  }

  /* ---------- Effects ---------- */
  function cellXY(k) { return [Lay.bx + (k % N) * Lay.cs, Lay.by + (k / N | 0) * Lay.cs]; }
  function burst(k, col) {
    var p = cellXY(k), cc = (A.COL[col] || A.COL[1])[0];
    for (var i = 0; i < 5; i++) G.parts.push({ x: p[0] + Lay.cs / 2, y: p[1] + Lay.cs / 2, vx: (Math.random() - 0.5) * 240, vy: -Math.random() * 260 - 40, t0: G.t, life: 0.7, col: i % 2 ? '#fff' : cc, r: Lay.cs * (0.06 + Math.random() * 0.06) });
  }
  function textPop(x, y, s, col, sc) { G.pops.push({ text: s, x: x, y: y, col: col, t0: G.t, sc: sc || 1 }); }

  /* ---------- Drawing ---------- */
  function drawBoard() {
    var B = Lay.B, x0 = Lay.bx, y0 = Lay.by, cs = Lay.cs, pad = cs * 0.22;
    cx.fillStyle = 'rgba(120,60,80,.18)'; A.rr(cx, x0 - pad, y0 - pad + cs * 0.12, B + pad * 2, B + pad * 2, cs * 0.5); cx.fill();
    cx.fillStyle = '#f7c9b0'; A.rr(cx, x0 - pad, y0 - pad, B + pad * 2, B + pad * 2, cs * 0.5); cx.fill();
    cx.strokeStyle = '#fff'; cx.lineWidth = Math.max(2, cs * 0.06); cx.setLineDash([cs * 0.18, cs * 0.12]);
    A.rr(cx, x0 - pad * 0.55, y0 - pad * 0.55, B + pad * 1.1, B + pad * 1.1, cs * 0.4); cx.stroke(); cx.setLineDash([]);
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
      cx.fillStyle = (r + c) % 2 ? '#fff2ea' : '#ffe9de';
      A.rr(cx, x0 + c * cs + cs * 0.04, y0 + r * cs + cs * 0.04, cs * 0.92, cs * 0.92, cs * 0.18); cx.fill();
    }
  }
  function popScale(k) {
    for (var i = G.pops.length - 1; i >= 0; i--) {
      var p = G.pops[i]; if (p.k !== k || p.text) continue;
      var a = (G.t - p.t0) / 0.25; if (a < 1) return 1 + Math.sin(a * Math.PI) * 0.12;
    }
    return 1;
  }
  function drawCell(k, v, sc) {
    var p = cellXY(k), cs = Lay.cs;
    if (sc !== 1) { cx.save(); cx.translate(p[0] + cs / 2, p[1] + cs / 2); cx.scale(sc, sc); cx.translate(-p[0] - cs / 2, -p[1] - cs / 2); }
    if (v === C.BOX) A.box(cx, p[0], p[1], cs);
    else if (v === C.CAT) A.cat(cx, p[0], p[1], cs, G.kinds[k] || 0, G.t, 0);
    else A.cushion(cx, p[0], p[1], cs, v);
    if (sc !== 1) cx.restore();
  }
  function drawPiece(sh, col, x, y, cs, alpha) {
    sh.c.forEach(function (p) { A.cushion(cx, x + p[1] * cs, y + p[0] * cs, cs, col, alpha); });
  }
  function frame(ts) {
    var now = ts / 1000, dt = Math.min(0.05, now - (G.last || now)); G.last = now; G.t += dt;
    cx.setTransform(Lay.dpr, 0, 0, Lay.dpr, 0, 0);
    background();
    var sh = 0;
    if (G.shake > 0) { G.shake -= dt; sh = Math.sin(G.t * 60) * G.shake * Lay.cs * 0.25; }
    cx.save(); cx.translate(sh, 0);
    drawBoard();
    // ghost + line preview
    var ghost = null, preview = {};
    if (G.drag) {
      var dc = dragCell(G.drag), t = G.tray[G.drag.ti];
      if (dc && t && C.fits(G.b, t.sh, dc.r, dc.c)) {
        ghost = { r: dc.r, c: dc.c, t: t };
        var res = C.place(G.b, t.sh, dc.r, dc.c, t.col, 0);
        res.cells.forEach(function (k) { preview[k] = 1; });
      }
    }
    if (ghost) {
      ghost.t.sh.c.forEach(function (p) {
        var k = (ghost.r + p[0]) * N + ghost.c + p[1], q = cellXY(k);
        A.cushion(cx, q[0], q[1], Lay.cs, ghost.t.col, 0.38);
      });
    }
    for (var k = 0; k < N * N; k++) {
      var v = G.b[k]; if (!v) continue;
      var sc = popScale(k);
      if (preview[k]) sc *= 1 + Math.sin(G.t * 10) * 0.04;
      drawCell(k, v, sc);
      if (preview[k]) { var q = cellXY(k); cx.fillStyle = 'rgba(255,255,255,.28)'; A.rr(cx, q[0] + 2, q[1] + 2, Lay.cs - 4, Lay.cs - 4, Lay.cs * 0.2); cx.fill(); }
    }
    // clearing cushions shrink away
    G.clearing = G.clearing.filter(function (c) {
      var a = (G.t - c.t0 - c.d) / 0.28; if (a >= 1) return false;
      if (a < 0) { drawCell(c.k, c.v, 1); return true; }
      drawCell(c.k, c.v, 1 - a); return true;
    });
    cx.restore();
    // tray
    for (var i = 0; i < 3; i++) {
      var s = Lay.slots[i];
      cx.fillStyle = 'rgba(255,255,255,.45)'; A.rr(cx, s.x + 4, s.y + 4, s.w - 8, s.h - 8, Lay.cs * 0.35); cx.fill();
      var tt = G.tray[i]; if (!tt || (G.drag && G.drag.ti === i)) continue;
      var pp = slotPiecePos(i), fitsAny = C.anyFit(G.b, tt.sh);
      drawPiece(tt.sh, tt.col, pp.x, pp.y, pp.cs, fitsAny ? 1 : 0.35);
    }
    // dragged piece
    if (G.drag && G.tray[G.drag.ti]) {
      var d = dragCell(G.drag), dt2 = G.tray[G.drag.ti];
      cx.save(); cx.shadowColor = 'rgba(90,40,60,.3)'; cx.shadowBlur = 12; cx.shadowOffsetY = 8;
      drawPiece(dt2.sh, dt2.col, d.x, d.y, Lay.cs, ghost ? 0.95 : 0.85); cx.restore();
    }
    // flyers (woken cats float up and out)
    G.flyers = G.flyers.filter(function (f) {
      var a = (G.t - f.t0) / 1.1; if (a > 1) return false; if (a < 0) a = 0;
      var p = cellXY(f.k), x = p[0] + Math.sin(a * 6) * Lay.cs * 0.2, y = p[1] - a * a * Lay.cs * 3.5 - Math.sin(a * Math.PI) * Lay.cs * 0.6;
      cx.save(); cx.globalAlpha = 1 - Math.max(0, a - 0.7) / 0.3;
      A.cat(cx, x, y, Lay.cs * (1 + a * 0.3), f.kind, G.t, 1);
      cx.fillStyle = '#ff6f8e'; cx.font = 'bold ' + Lay.cs * 0.36 + 'px "Trebuchet MS",sans-serif'; cx.textAlign = 'center';
      cx.fillText('Meow!', x + Lay.cs * 0.5, y - Lay.cs * 0.1); cx.restore();
      return true;
    });
    // particles
    G.parts = G.parts.filter(function (p) {
      var a = (G.t - p.t0) / p.life; if (a >= 1) return false;
      p.vy += 600 * dt; p.x += p.vx * dt; p.y += p.vy * dt;
      cx.globalAlpha = 1 - a; cx.fillStyle = p.col; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 7); cx.fill(); cx.globalAlpha = 1;
      return true;
    });
    // text pops
    G.pops = G.pops.filter(function (p) {
      var a = (G.t - p.t0) / (p.text ? 1.0 : 0.25); if (a >= 1) return false;
      if (!p.text) return true;
      cx.save(); cx.globalAlpha = 1 - Math.max(0, a - 0.6) / 0.4;
      cx.font = '900 ' + Lay.cs * 0.55 * p.sc + 'px "Trebuchet MS",sans-serif'; cx.textAlign = 'center';
      cx.lineWidth = Lay.cs * 0.12; cx.strokeStyle = '#fff'; cx.strokeText(p.text, p.x, p.y - a * Lay.cs * 0.8);
      cx.fillStyle = p.col; cx.fillText(p.text, p.x, p.y - a * Lay.cs * 0.8); cx.restore();
      return true;
    });
    requestAnimationFrame(frame);
  }

  /* ---------- Input ---------- */
  function slotAt(x, y) {
    for (var i = 0; i < 3; i++) { var s = Lay.slots[i]; if (x >= s.x && x <= s.x + s.w && y >= s.y && y <= s.y + s.h && G.tray[i]) return i; }
    return -1;
  }
  cv.addEventListener('pointerdown', function (e) {
    Snd.ensure();
    if (G.over || $('menu').classList.contains('on') || $('dlg').classList.contains('on')) return;
    var i = slotAt(e.clientX, e.clientY); if (i < 0) return;
    var touch = e.pointerType !== 'mouse';
    G.drag = { ti: i, x: e.clientX, y: e.clientY, off: touch ? Lay.cs * (G.tray[i].sh.h / 2 + 1.2) : 0, id: e.pointerId };
    try { cv.setPointerCapture(e.pointerId); } catch (er) { }
    Snd.play('pick', 0.5);
    $('tip').style.opacity = 0;
  });
  cv.addEventListener('pointermove', function (e) { if (G.drag && e.pointerId === G.drag.id) { G.drag.x = e.clientX; G.drag.y = e.clientY; } });
  function endDrag(e) {
    if (!G.drag || e.pointerId !== G.drag.id) return;
    var d = G.drag, dc = dragCell(d); G.drag = null;
    if (!(dc && doPlace(d.ti, dc.r, dc.c))) Snd.play('back', 0.35);
  }
  cv.addEventListener('pointerup', endDrag);
  cv.addEventListener('pointercancel', function () { G.drag = null; });
  window.addEventListener('keydown', function (e) {
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].indexOf(e.key) >= 0) e.preventDefault();
  });

  function bind(id, fn) { $(id).addEventListener('click', function (e) { Snd.ensure(); Snd.play('click', 0.5); fn(e); }); }
  bind('bMenu', function () { openMenu(); });
  bind('bRestart', function () {
    if (G.mode === 'adv') SDK.breakAd(function () { loadLevel(G.ri, G.li); });
    else dialog('Start over?', null, 'Your current score will be lost.', [
      { t: 'Keep playing', fn: function () { hidePanels(); } },
      { t: 'Restart', cls: 'go', fn: function () { save.classic = null; persist(); SDK.breakAd(function () { startClassic(true); }); } }]);
  });
  bind('bSound', function () { save.muted = !save.muted; Snd.apply(); persist(); hud(); });
  bind('bClassic', function () { startClassic(false); });
  bind('bPlay', function () { var n = nextOpen(); if (menuRoom !== n[0] && unlocked(menuRoom, 0)) { for (var li = 0; li < 20; li++) if (!save.stars[key(menuRoom, li)] && unlocked(menuRoom, li)) { n = [menuRoom, li]; break; } } loadLevel(n[0], n[1]); });
  window.addEventListener('resize', layout);
  document.addEventListener('visibilitychange', function () { if (document.hidden) saveClassic(); });

  /* ---------- Test hooks ---------- */
  window.__cc = {
    state: function () { return { mode: G.mode, ri: G.ri, li: G.li, b: G.b.slice(), tray: G.tray.map(function (t) { return t ? { id: t.sh.id, col: t.col } : null; }), over: G.over, pieces: G.pieces, score: G.score, cats: catsLeft(), stars: save.stars, best: save.best, dlg: $('dlg').classList.contains('on') ? $('dlgT').textContent : '' }; },
    load: loadLevel, classic: startClassic, place: doPlace, menu: openMenu,
    snd: function () { return Object.keys(Snd.buf).length; },
    slot: function (i) { var p = slotPiecePos(i); return p && { x: p.x + G.tray[i].sh.wd * p.cs / 2, y: p.y + G.tray[i].sh.h * p.cs / 2 }; },
    cell: function (r, c) { return { x: Lay.bx + (c + 0.5) * Lay.cs, y: Lay.by + (r + 0.5) * Lay.cs, cs: Lay.cs }; },
    bot: function () { return C.bestMove(G.b, G.tray); }
  };

  /* ---------- Boot ---------- */
  layout();
  SDK.init().then(function () {
    SDK.call(function (s) { s.game.loadingStart(); });
    var st = store.get(); if (st) for (var k in st) save[k] = st[k];
    SDK.call(function (s) {
      Snd.sdkMute = !!(s.game.settings && s.game.settings.muteAudio);
      s.game.addSettingsChangeListener(function (x) { Snd.sdkMute = !!x.muteAudio; Snd.apply(); });
    });
    var n = nextOpen();
    if (Q.has('cover')) { document.body.classList.add('cover'); }
    if (!Object.keys(save.stars).length && !save.best) loadLevel(0, 0);
    else { menuRoom = n[0]; loadLevel(n[0], n[1]); openMenu(); }
    SDK.call(function (s) { s.game.loadingStop(); });
    requestAnimationFrame(frame);
  });
})();
