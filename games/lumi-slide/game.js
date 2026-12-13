/* Lumi Slide - game shell: rendering, input, audio, saves, CrazyGames SDK. */
(function () {
  'use strict';
  var C = window.LumiCore, WORLDS = window.LUMI_WORLDS;
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('c'), cx = cv.getContext('2d');

  /* ---------- SDK wrapper (safe everywhere) ---------- */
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
    ad: function (type, done) {
      if (!this.on()) { done(false); return; }
      var finished = false, fin = function (ok) { if (finished) return; finished = true; Audio.adMute(false); done(ok); };
      try {
        this.g().ad.requestAd(type, {
          adStarted: function () { Audio.adMute(true); },
          adFinished: function () { fin(true); },
          adError: function () { fin(false); }
        });
      } catch (e) { fin(false); }
    }
  };

  /* ---------- Storage ---------- */
  var SAVE_KEY = 'lumi-slide-v1';
  var store = {
    get: function () {
      try {
        var raw = SDK.on() && SDK.g().data ? SDK.g().data.getItem(SAVE_KEY) : localStorage.getItem(SAVE_KEY);
        return raw ? JSON.parse(raw) : null;
      } catch (e) { return null; }
    },
    set: function (o) {
      var raw = JSON.stringify(o);
      try { if (SDK.on() && SDK.g().data) SDK.g().data.setItem(SAVE_KEY, raw); else localStorage.setItem(SAVE_KEY, raw); } catch (e) { }
    }
  };
  var save = { stars: {}, hints: 3, muted: false, daily: {}, streak: 0, lastDaily: '', seenTips: {}, worldsDone: {}, cur: [0, 0] };
  function persist() { store.set(save); }

  /* ---------- Audio (synthesised, no files) ---------- */
  var Audio = {
    ctx: null, master: null, sdkMute: false, adMuted: false,
    ensure: function () {
      if (!this.ctx) {
        var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
        this.ctx = new AC(); this.master = this.ctx.createGain(); this.master.connect(this.ctx.destination); this.apply();
      }
      if (this.ctx.state === 'suspended') this.ctx.resume();
    },
    muted: function () { return save.muted || this.sdkMute || this.adMuted; },
    apply: function () { if (this.master) this.master.gain.value = this.muted() ? 0 : 0.5; },
    adMute: function (m) { this.adMuted = m; this.apply(); },
    tone: function (f, d, type, vol, slide, delay) {
      if (!this.ctx || this.muted()) return;
      var t = this.ctx.currentTime + (delay || 0), o = this.ctx.createOscillator(), g = this.ctx.createGain();
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t);
      if (slide) o.frequency.exponentialRampToValueAtTime(slide, t + d);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.3, t + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      o.connect(g); g.connect(this.master); o.start(t); o.stop(t + d + 0.02);
    },
    noise: function (d, f, vol) {
      if (!this.ctx || this.muted()) return;
      var n = Math.floor(this.ctx.sampleRate * d), b = this.ctx.createBuffer(1, n, this.ctx.sampleRate), a = b.getChannelData(0);
      for (var i = 0; i < n; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / n);
      var s = this.ctx.createBufferSource(), fl = this.ctx.createBiquadFilter(), g = this.ctx.createGain();
      s.buffer = b; fl.type = 'bandpass'; fl.frequency.value = f; g.gain.value = vol;
      s.connect(fl); fl.connect(g); g.connect(this.master); s.start();
    },
    slide: function (d) { this.noise(Math.min(0.5, d), 2400, 0.35); },
    bump: function () { this.tone(140, 0.12, 'triangle', 0.35, 70); },
    spark: function (k) { this.tone(880 * Math.pow(1.122, k || 0), 0.18, 'sine', 0.25); this.tone(1760 * Math.pow(1.122, k || 0), 0.12, 'sine', 0.1, null, 0.03); },
    crack: function () { this.noise(0.12, 900, 0.5); },
    push: function () { this.tone(110, 0.25, 'sawtooth', 0.12, 60); },
    splash: function () { this.noise(0.35, 500, 0.6); this.tone(300, 0.3, 'sine', 0.2, 80); },
    win: function () { var n = [523, 659, 784, 1047]; for (var i = 0; i < 4; i++) this.tone(n[i], 0.3, 'triangle', 0.25, null, i * 0.09); },
    open: function () { this.tone(660, 0.4, 'sine', 0.2, 1320); }
  };

  /* ---------- Game state ---------- */
  var G = {
    mode: 'level', wi: 0, li: 0, lv: null, L: null, s: null, hist: [], moves: 0,
    anim: null, queue: [], hintDir: -1, over: false, dailyKey: '', parts: [], shake: 0, lumiFace: 2, squash: 0, levelsSinceAd: 0, idleT: 0
  };
  var tipTimer = null;
  function tip(text, ms) {
    var t = $('tip'); t.textContent = text; t.style.opacity = text ? 1 : 0;
    clearTimeout(tipTimer); if (text && ms) tipTimer = setTimeout(function () { t.style.opacity = 0; }, ms);
  }
  var WORLD_TIPS = [
    'Swipe or use the arrow keys. Lumi slides until something stops it.',
    'Snow stops you in your tracks.',
    'Cracked ice breaks once you leave it. Don\'t fall in!',
    'Wind arrows send you a new way.',
    'Bump a stone to slide it. Stones can fill holes.',
    'Everything at once. Good luck!'
  ];

  function totalStars() { var n = 0; for (var k in save.stars) n += save.stars[k]; return n; }
  function unlocked(wi, li) {
    if (wi === 0 && li === 0) return true;
    if (li > 0) return save.stars[wi + '-' + (li - 1)] > 0;
    return save.stars[(wi - 1) + '-' + (WORLDS[wi - 1].levels.length - 1)] > 0;
  }
  function starsFor(moves, par) {
    if (moves <= par) return 3;
    if (moves <= par + Math.max(2, Math.ceil(par * 0.25))) return 2;
    return 1;
  }
  function todayKey() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  function dailyLevel(k) {
    var seed = 0; for (var i = 0; i < k.length; i++) seed = (seed * 31 + k.charCodeAt(i)) >>> 0;
    var spec = { w: 7, h: 8, rocks: [4, 8], snow: [1, 2], cracks: [1, 3], arrows: [1, 3], blocks: [0, 1], holes: [0, 2], sparks: [2, 3], len: [9, 14], target: 12, limit: 40000 };
    for (var t = 0; t < 6; t++) { var lv = C.generate(spec, seed + t * 101, 60); if (lv) return lv; }
    return WORLDS[5].levels[seed % 20];
  }

  function loadLevel(wi, li, daily) {
    G.mode = daily ? 'daily' : 'level';
    if (daily) { G.dailyKey = todayKey(); G.lv = dailyLevel(G.dailyKey); G.wi = 5; }
    else if (COVER) { G.wi = 3; G.lv = W > H * 1.3 ? { w: 7, h: 4, par: 1, rows: ['.#..*.s', '.......', 'P....*E', '^.#..v.'] } : { w: 5, h: 5, par: 1, rows: ['.#.*.', '.....', 'P..*E', '..#..', 's.^.#'] }; }
    else { G.wi = wi; G.li = li; G.lv = WORLDS[wi].levels[li]; save.cur = [wi, li]; persist(); }
    G.L = C.parse(G.lv); G.s = C.initState(G.L); G.hist = []; G.moves = 0; G.anim = null; G.queue = [];
    G.hintDir = -1; G.over = false; G.parts = []; G.lumiFace = 2; G.idleT = 0;
    hud(); layout(); hidePanels(); SDK.start();
    if (!daily && li === 0 && !save.seenTips[wi]) { tip(WORLD_TIPS[wi], 0); }
    else if (!daily && wi === 0 && li === 2 && !save.seenTips.spark) tip('Collect every spark to open the lantern gate.', 0);
    else tip('');
  }
  function hud() {
    if (G.mode === 'daily') $('lvl').textContent = 'Daily Challenge';
    else $('lvl').textContent = (G.wi + 1) + '-' + (G.li + 1) + ' ' + WORLDS[G.wi].name;
    $('lvlsub').textContent = 'Moves ' + G.moves + ' · Par ' + G.lv.par + (G.mode === 'daily' && save.streak ? ' · Streak ' + save.streak : '');
    $('hintN').textContent = save.hints;
    $('bUndo').disabled = !G.hist.length;
    $('bSound').innerHTML = save.muted ? '&#128263;' : '&#128266;';
  }

  /* ---------- Moves ---------- */
  function tryMove(d) {
    if (G.over || anyPanel()) return;
    Audio.ensure();
    if (G.anim) { if (G.queue.length < 1) G.queue.push(d); return; }
    var r = C.move(G.L, G.s, d);
    G.lumiFace = d;
    if (!r) { Audio.bump(); G.squash = 1; G.shakeDir = d; return; }
    if (tipTextSeen()) { }
    G.hintDir = -1;
    G.anim = { r: r, t: 0, prev: G.s, dur: Math.max(0.12, (r.path.length - 1) / 16), phase: 0, bt: 0, sparksSeen: 0, breaksSeen: 0 };
    if (r.path.length > 1) Audio.slide(G.anim.dur);
  }
  function tipTextSeen() {
    if (G.mode === 'level' && $('tip').style.opacity != '0' && $('tip').textContent) {
      if (G.li === 0) save.seenTips[G.wi] = 1; if (G.wi === 0 && G.li === 2) save.seenTips.spark = 1;
      persist(); tip('', 0);
    }
  }
  function finishMove() {
    var a = G.anim, r = a.r;
    G.anim = null;
    if (r.result === 'fall') {
      Audio.splash(); G.shake = 0.3;
      burst(r.path[r.path.length - 1], '#5aa8ff', 14);
      G.fallT = { cell: r.path[r.path.length - 1], t: 0 };
      tip('Splash! Lumi fell in. Try another way.', 1800);
      return; // state stays at prev
    }
    G.hist.push(G.s); G.s = r.s; G.moves++;
    G.squash = 1;
    if (r.result === 'win') { winLevel(); return; }
    if (r.path.length > 1) Audio.bump();
    hud();
    if (G.queue.length) tryMove(G.queue.shift());
  }
  function undo() {
    if (G.anim || G.over || !G.hist.length) return;
    G.s = G.hist.pop(); G.moves = Math.max(0, G.moves - 1); G.hintDir = -1; hud();
  }
  function restart() {
    if (G.anim || G.over) return;
    if (G.mode === 'daily') { G.s = C.initState(G.L); G.hist = []; G.moves = 0; G.hintDir = -1; hud(); }
    else loadLevel(G.wi, G.li);
  }
  function hint() {
    if (G.anim || G.over) return;
    Audio.ensure();
    if (G.hintDir >= 0) return;
    if (save.hints <= 0) { noHints(); return; }
    var sol = C.solve(G.L, G.s, 120000);
    if (!sol) { tip('No way out from here. Undo or restart first.', 2200); return; }
    save.hints--; persist(); G.hintDir = sol.moves[0]; hud();
  }
  function noHints() {
    var row = [];
    if (SDK.on()) row.push({ t: 'Watch video: +2 hints', cls: 'gold', f: function () {
      busy(true); SDK.stop();
      SDK.ad('rewarded', function (ok) {
        busy(false); SDK.start();
        if (ok) { save.hints += 2; persist(); hud(); tip('+2 hints!', 1500); }
        else tip('No video available right now. Try again later.', 2200);
      });
    } });
    row.push({ t: 'OK', f: function () { } });
    dialog('Out of hints', 'You earn a free hint for each world you finish and each Daily Challenge.' + (SDK.on() ? ' Or watch a short video for 2 more.' : ''), row);
  }

  function winLevel() {
    G.over = true; SDK.stop(); Audio.win(); SDK.happy();
    var st = starsFor(G.moves, G.lv.par), exitC = G.L.exit;
    burst(exitC, '#ffd75e', 40); burst(exitC, '#9fffd6', 24);
    var extra = '';
    if (G.mode === 'daily') {
      var k = G.dailyKey;
      if (!save.daily[k]) {
        var y = new Date(); y.setDate(y.getDate() - 1);
        var yk = y.getFullYear() + '-' + (y.getMonth() + 1) + '-' + y.getDate();
        save.streak = save.lastDaily === yk ? save.streak + 1 : 1; save.lastDaily = k;
        save.hints++; extra = ' +1 hint! Streak: ' + save.streak + (save.streak > 1 ? ' days' : ' day') + '.';
      }
      save.daily[k] = Math.max(save.daily[k] || 0, st);
    } else {
      var key = G.wi + '-' + G.li;
      save.stars[key] = Math.max(save.stars[key] || 0, st);
      if (G.li === WORLDS[G.wi].levels.length - 1 && !save.worldsDone[G.wi]) {
        save.worldsDone[G.wi] = 1; save.hints++; extra = ' World complete! +1 hint.';
      }
      G.levelsSinceAd++;
    }
    persist();
    setTimeout(function () {
      $('winStars').innerHTML = [1, 2, 3].map(function (i) { return '<span class="' + (i <= st ? 'on' : '') + '">★</span>'; }).join('');
      $('winT').textContent = G.mode === 'daily' ? 'Daily solved!' : (st === 3 ? 'Perfect!' : 'Level complete!');
      $('winP').textContent = G.moves + ' moves (par ' + G.lv.par + ').' + (st < 3 ? ' Match par for 3 stars.' : '') + extra;
      $('bNext').textContent = G.mode === 'daily' ? 'Continue' : (isLast() ? 'Menu' : 'Next');
      $('win').classList.add('on');
    }, 650);
  }
  function isLast() { return G.wi === WORLDS.length - 1 && G.li === WORLDS[G.wi].levels.length - 1; }
  function next() {
    if (G.mode === 'daily') { var c = save.cur; loadLevel(c[0], c[1]); return; }
    if (isLast()) { openMenu(); return; }
    var wi = G.wi, li = G.li + 1;
    if (li >= WORLDS[wi].levels.length) { wi++; li = 0; }
    var go = function () { loadLevel(wi, li); };
    var gidx = 0; for (var w = 0; w < G.wi; w++) gidx += WORLDS[w].levels.length; gidx += G.li;
    if (G.levelsSinceAd >= 3 && gidx >= 5 && SDK.on()) {
      G.levelsSinceAd = 0; busy(true);
      SDK.ad('midgame', function () { busy(false); go(); });
    } else go();
  }

  /* ---------- Panels ---------- */
  function anyPanel() { return document.querySelector('.panel.on') || $('busy').classList.contains('on'); }
  function hidePanels() { var p = document.querySelectorAll('.panel'); for (var i = 0; i < p.length; i++) p[i].classList.remove('on'); }
  function busy(on) { $('busy').classList.toggle('on', on); }
  function dialog(t, p, buttons) {
    $('dlgT').textContent = t; $('dlgP').textContent = p; var row = $('dlgRow'); row.innerHTML = '';
    buttons.forEach(function (b) {
      var el = document.createElement('button'); el.className = 'btn big ' + (b.cls || ''); el.textContent = b.t;
      el.onclick = function () { $('dlg').classList.remove('on'); b.f(); }; row.appendChild(el);
    });
    $('dlg').classList.add('on');
  }
  var menuWorld = 0;
  function openMenu() {
    SDK.stop(); hidePanels(); menuWorld = G.mode === 'daily' ? save.cur[0] : G.wi; renderMenu(); $('menu').classList.add('on');
  }
  function renderMenu() {
    var done = save.daily[todayKey()];
    $('bDaily').textContent = done ? 'Daily Challenge ✓' : 'Daily Challenge';
    $('menuP').textContent = 'Stars: ' + totalStars() + ' / ' + (WORLDS.length * 60) + (save.streak ? '  ·  Daily streak: ' + save.streak : '');
    var ws = $('worlds'); ws.innerHTML = '';
    WORLDS.forEach(function (W, wi) {
      var b = document.createElement('button'), lock = !unlocked(wi, 0);
      b.className = 'wtab' + (wi === menuWorld ? ' sel' : '') + (lock ? ' locked' : '');
      b.textContent = (lock ? '🔒 ' : '') + (wi + 1) + '. ' + W.name; b.style.color = W.color;
      b.onclick = function () { menuWorld = wi; renderMenu(); };
      ws.appendChild(b);
    });
    var g = $('grid'); g.innerHTML = '';
    WORLDS[menuWorld].levels.forEach(function (lv, li) {
      var b = document.createElement('button'), ok = unlocked(menuWorld, li), st = save.stars[menuWorld + '-' + li] || 0;
      b.className = 'lv' + (ok ? '' : ' locked');
      b.innerHTML = (li + 1) + '<small>' + (ok ? '★★★'.slice(0, st) : '') + '&nbsp;</small>';
      if (ok) b.onclick = function () { loadLevel(menuWorld, li); };
      g.appendChild(b);
    });
  }

  /* ---------- Layout & rendering ---------- */
  var COVER = /cover/.test(location.search);
  var W = 0, H = 0, DPR = 1, TS = 40, OX = 0, OY = 0;
  function layout() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
    if (!G.L) return;
    var top = 64, bot = 52, pad = 12;
    if (COVER) { top = H * 0.3; bot = -H * 0.06; pad = -TS * 0.3; }
    TS = Math.floor(Math.min((W - pad * 2) / G.L.w, (H - top - bot) / G.L.h));
    TS = Math.max(16, Math.min(TS, COVER ? 200 : 128));
    OX = Math.round((W - TS * G.L.w) / 2); OY = Math.round(top + (H - top - bot - TS * G.L.h) / 2);
  }
  window.addEventListener('resize', layout);

  var stars = []; for (var i = 0; i < 90; i++) stars.push([Math.random(), Math.random() * 0.7, Math.random() * 1.5 + 0.3, Math.random() * 6]);
  function cxy(i) { return [OX + (i % G.L.w) * TS + TS / 2, OY + Math.floor(i / G.L.w) * TS + TS / 2]; }
  function rr(x, y, w, h, r) { cx.beginPath(); cx.moveTo(x + r, y); cx.arcTo(x + w, y, x + w, y + h, r); cx.arcTo(x + w, y + h, x, y + h, r); cx.arcTo(x, y + h, x, y, r); cx.arcTo(x, y, x + w, y, r); cx.closePath(); }
  function burst(cell, col, n) {
    if (!G.L) return; var p = cxy(cell);
    for (var i = 0; i < n; i++) { var a = Math.random() * 6.283, v = 60 + Math.random() * 220; G.parts.push({ x: p[0], y: p[1], vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 0.6 + Math.random() * 0.6, t: 0, c: col, r: 2 + Math.random() * 3 }); }
  }

  function drawBg(t) {
    var g = cx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0b1026'); g.addColorStop(1, '#1a2a5c');
    cx.fillStyle = g; cx.fillRect(0, 0, W, H);
    var wc = WORLDS[G.wi] ? WORLDS[G.wi].color : '#7fd3ff';
    cx.globalAlpha = 0.16;
    for (var k = 0; k < 3; k++) {
      cx.beginPath(); cx.moveTo(0, H * 0.25);
      for (var x = 0; x <= W; x += 20) cx.lineTo(x, H * (0.18 + 0.06 * k) + Math.sin(x / 140 + t * 0.4 + k * 2) * 26);
      cx.lineTo(W, 0); cx.lineTo(0, 0); cx.closePath();
      cx.fillStyle = k === 1 ? wc : (k ? '#d6a9ff' : '#9fffd6'); cx.fill();
    }
    cx.globalAlpha = 1;
    for (var i = 0; i < stars.length; i++) { var s = stars[i]; cx.globalAlpha = 0.4 + 0.4 * Math.sin(t * 1.5 + s[3]); cx.fillStyle = '#fff'; cx.fillRect(s[0] * W, s[1] * H, s[2], s[2]); }
    cx.globalAlpha = 1;
  }

  function drawStar(x, y, r, rot) {
    cx.beginPath();
    for (var i = 0; i < 10; i++) { var a = rot + i * Math.PI / 5, rad = i % 2 ? r * 0.45 : r; cx.lineTo(x + Math.cos(a) * rad, y + Math.sin(a) * rad); }
    cx.closePath();
  }

  function drawBoard(t) {
    var L = G.L, a = G.anim, s = a ? a.prev : G.s;
    // dynamic view of state during animation
    var prog = a ? a.t / a.dur * (a.r.path.length - 1) : 0;
    var broke = s.broke, got = s.got, fill = s.fill, blocks = s.blocks.slice(), movingBlock = null;
    if (a) {
      a.r.ev.forEach(function (e) {
        if (e.t === 'spark' && prog >= e.at - 0.5) got |= (1 << L.sparkAt[e.i]);
        if (e.t === 'break' && prog >= e.at - 0.2) broke |= (1 << L.crackAt[e.i]);
        if (e.t === 'block') { blocks.splice(blocks.indexOf(e.from), 1); movingBlock = e; }
      });
    }
    var view = { broke: broke, fill: fill, got: got };
    var allGot = got === (1 << L.sparks.length) - 1;
    var pad = TS * 0.1;
    // slab
    cx.fillStyle = 'rgba(0,0,0,.35)'; rr(OX - pad, OY - pad + 6, L.w * TS + pad * 2, L.h * TS + pad * 2, TS * 0.3); cx.fill();
    cx.fillStyle = '#2d4b86'; rr(OX - pad, OY - pad, L.w * TS + pad * 2, L.h * TS + pad * 2, TS * 0.3); cx.fill();
    for (var i = 0; i < L.tiles.length; i++) {
      var x = OX + (i % L.w) * TS, y = OY + Math.floor(i / L.w) * TS, tt = L.tiles[i], m = 1.5;
      var hole = C.isHole(L, view, i);
      if (hole) {
        cx.fillStyle = '#0a1c3d'; rr(x + m, y + m, TS - m * 2, TS - m * 2, TS * 0.18); cx.fill();
        cx.strokeStyle = 'rgba(120,180,255,.35)'; cx.lineWidth = 2; cx.beginPath();
        cx.ellipse(x + TS / 2, y + TS / 2, TS * 0.28 + Math.sin(t * 2 + i) * 2, TS * 0.12, 0, 0, 6.283); cx.stroke();
        continue;
      }
      var filled = (L.holeAt[i] !== undefined) || (L.crackAt[i] !== undefined && (fill & (1 << (16 + L.crackAt[i]))));
      cx.fillStyle = tt === 's' ? '#f3f8ff' : (filled ? '#8a96ad' : '#bfe8ff');
      if (tt !== '#') { rr(x + m, y + m, TS - m * 2, TS - m * 2, TS * 0.18); cx.fill(); }
      if (tt === '.' || tt === 'E' || tt === 'c' || C.ARROW[tt] !== undefined) {
        cx.fillStyle = 'rgba(255,255,255,.45)'; cx.beginPath(); cx.moveTo(x + TS * 0.2, y + TS * 0.62); cx.lineTo(x + TS * 0.55, y + TS * 0.22); cx.lineTo(x + TS * 0.66, y + TS * 0.22); cx.lineTo(x + TS * 0.31, y + TS * 0.62); cx.fill();
      }
      if (tt === '#') {
        cx.fillStyle = 'rgba(0,0,0,.25)'; cx.beginPath(); cx.ellipse(x + TS * 0.5, y + TS * 0.78, TS * 0.36, TS * 0.12, 0, 0, 6.283); cx.fill();
        var R = [[0.14, 0.72], [0.2, 0.36], [0.42, 0.16], [0.7, 0.22], [0.86, 0.5], [0.82, 0.76]];
        cx.fillStyle = '#6f7d96'; cx.beginPath(); R.forEach(function (q) { cx.lineTo(x + TS * q[0], y + TS * q[1]); }); cx.closePath(); cx.fill();
        cx.fillStyle = '#93a2bb'; cx.beginPath(); cx.moveTo(x + TS * 0.2, y + TS * 0.4); cx.lineTo(x + TS * 0.42, y + TS * 0.2); cx.lineTo(x + TS * 0.68, y + TS * 0.26); cx.lineTo(x + TS * 0.5, y + TS * 0.48); cx.closePath(); cx.fill();
        cx.fillStyle = '#f3f8ff'; cx.beginPath(); cx.moveTo(x + TS * 0.3, y + TS * 0.3); cx.lineTo(x + TS * 0.42, y + TS * 0.17); cx.lineTo(x + TS * 0.69, y + TS * 0.23); cx.lineTo(x + TS * 0.6, y + TS * 0.3); cx.lineTo(x + TS * 0.45, y + TS * 0.27); cx.closePath(); cx.fill();
      } else if (tt === 's') {
        cx.fillStyle = '#ffffff';
        [[0.3, 0.35, 0.16], [0.6, 0.3, 0.14], [0.45, 0.6, 0.18], [0.72, 0.62, 0.12]].forEach(function (b) { cx.beginPath(); cx.arc(x + TS * b[0], y + TS * b[1], TS * b[2], 0, 6.283); cx.fill(); });
        cx.fillStyle = 'rgba(150,180,220,.35)'; cx.beginPath(); cx.arc(x + TS * 0.45, y + TS * 0.66, TS * 0.12, 0, 6.283); cx.fill();
      } else if (tt === 'c') {
        cx.strokeStyle = '#4f7fb8'; cx.lineWidth = Math.max(1.5, TS * 0.04); cx.beginPath();
        cx.moveTo(x + TS * 0.2, y + TS * 0.25); cx.lineTo(x + TS * 0.45, y + TS * 0.5); cx.lineTo(x + TS * 0.4, y + TS * 0.8);
        cx.moveTo(x + TS * 0.45, y + TS * 0.5); cx.lineTo(x + TS * 0.8, y + TS * 0.42); cx.moveTo(x + TS * 0.62, y + TS * 0.46); cx.lineTo(x + TS * 0.7, y + TS * 0.75); cx.stroke();
      } else if (C.ARROW[tt] !== undefined) {
        var d = C.ARROW[tt], ang = [-Math.PI / 2, 0, Math.PI / 2, Math.PI][d], off = ((t * 1.6) % 1) * TS * 0.12;
        cx.save(); cx.translate(x + TS / 2, y + TS / 2); cx.rotate(ang);
        cx.fillStyle = '#2bb38a';
        for (var k = 0; k < 2; k++) { var ox = -TS * 0.12 + k * TS * 0.2 + off - TS * 0.06; cx.beginPath(); cx.moveTo(ox - TS * 0.1, -TS * 0.2); cx.lineTo(ox + TS * 0.08, 0); cx.lineTo(ox - TS * 0.1, TS * 0.2); cx.lineTo(ox - TS * 0.02, 0); cx.closePath(); cx.fill(); }
        cx.restore();
      }
      if (i === L.exit) {
        var cxp = x + TS / 2, cyp = y + TS / 2;
        cx.lineWidth = TS * 0.09;
        if (allGot) {
          cx.shadowColor = '#ffd75e'; cx.shadowBlur = TS * 0.5;
          cx.strokeStyle = '#ffd75e'; cx.beginPath(); cx.arc(cxp, cyp, TS * 0.3, t * 2, t * 2 + 5.2); cx.stroke();
          cx.fillStyle = 'rgba(255,230,140,.85)'; cx.beginPath(); cx.arc(cxp, cyp, TS * 0.18 + Math.sin(t * 4) * TS * 0.02, 0, 6.283); cx.fill();
          cx.shadowBlur = 0;
        } else {
          cx.strokeStyle = '#5d6f94'; cx.beginPath(); cx.arc(cxp, cyp, TS * 0.3, 0, 6.283); cx.stroke();
          var left = L.sparks.length - popcount(got);
          cx.fillStyle = '#5d6f94'; cx.font = 'bold ' + Math.round(TS * 0.32) + 'px sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle';
          cx.fillText(String(left), cxp, cyp + 1);
        }
      }
    }
    // sparks
    L.sparks.forEach(function (c, k) {
      if (got & (1 << k)) return;
      var p = cxy(c), bob = Math.sin(t * 3 + k) * TS * 0.05;
      cx.shadowColor = '#ffd75e'; cx.shadowBlur = TS * 0.4; cx.fillStyle = '#ffd75e';
      drawStar(p[0], p[1] + bob, TS * 0.24, t * 0.8 + k); cx.fill(); cx.shadowBlur = 0;
    });
    // blocks
    function drawBlock(px, py) {
      cx.fillStyle = 'rgba(0,0,0,.25)'; rr(px - TS * 0.38, py - TS * 0.3, TS * 0.76, TS * 0.76, TS * 0.14); cx.fill();
      cx.fillStyle = '#a8865a'; rr(px - TS * 0.38, py - TS * 0.38, TS * 0.76, TS * 0.76, TS * 0.14); cx.fill();
      cx.fillStyle = '#c9a676'; rr(px - TS * 0.3, py - TS * 0.32, TS * 0.6, TS * 0.42, TS * 0.1); cx.fill();
      cx.strokeStyle = '#8a6a42'; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(px - TS * 0.15, py - TS * 0.1); cx.lineTo(px + TS * 0.1, py + TS * 0.05); cx.stroke();
    }
    blocks.forEach(function (b) { var p = cxy(b); drawBlock(p[0], p[1]); });
    if (movingBlock) {
      var mb = movingBlock, f = cxy(mb.from), to = cxy(mb.to), bp = a.phase === 1 ? Math.min(1, a.bt / a.bdur) : 0;
      if (!(mb.fill && bp >= 1)) drawBlock(f[0] + (to[0] - f[0]) * bp, f[1] + (to[1] - f[1]) * bp);
    }
    // hint arrow
    if (G.hintDir >= 0 && !a) {
      var hp = cxy(G.s.p), dd = C.DIRS[G.hintDir], pul = (Math.sin(t * 6) + 1) * 0.5;
      cx.save(); cx.translate(hp[0] + dd[0] * TS * (0.75 + pul * 0.15), hp[1] + dd[1] * TS * (0.75 + pul * 0.15)); cx.rotate(Math.atan2(dd[1], dd[0]));
      cx.fillStyle = '#ffd75e'; cx.shadowColor = '#ffd75e'; cx.shadowBlur = 12;
      cx.beginPath(); cx.moveTo(TS * 0.25, 0); cx.lineTo(-TS * 0.15, -TS * 0.22); cx.lineTo(-TS * 0.15, TS * 0.22); cx.closePath(); cx.fill();
      cx.restore();
    }
    // player
    var pp;
    if (a) {
      var path = a.r.path, pr = Math.min(prog, path.length - 1), k0 = Math.floor(pr), fr = pr - k0;
      var p0 = cxy(path[k0]), p1 = cxy(path[Math.min(k0 + 1, path.length - 1)]);
      pp = [p0[0] + (p1[0] - p0[0]) * fr, p0[1] + (p1[1] - p0[1]) * fr];
    } else pp = cxy(G.s.p);
    var sc = 1;
    if (G.fallT) { var ft = G.fallT.t / 0.5; pp = cxy(G.fallT.cell); sc = Math.max(0, 1 - ft); }
    if (G.over && !a) sc = 1 + Math.sin(t * 8) * 0.06;
    if (COVER) {
      sc = 1.35; pp = [pp[0] + TS * 1.6, pp[1]]; G.lumiFace = 1;
      for (var q = 6; q >= 1; q--) { cx.globalAlpha = 0.08 * (7 - q); cx.fillStyle = '#9fffd6'; cx.beginPath(); cx.arc(pp[0] - q * TS * 0.22, pp[1], TS * 0.32 * (1.3 - q * 0.08), 0, 6.283); cx.fill(); }
      cx.globalAlpha = 1;
    }
    drawLumi(pp[0], pp[1], sc, t);
  }
  function popcount(n) { var c = 0; while (n) { c += n & 1; n >>>= 1; } return c; }

  function drawLumi(x, y, sc, t) {
    var r = TS * 0.32 * sc; if (r <= 0.5) return;
    var sq = G.squash * 0.18, d = C.DIRS[G.lumiFace];
    var sx = 1 + (d[1] ? sq : -sq * 0.5), sy = 1 + (d[0] ? sq : -sq * 0.5);
    cx.save(); cx.translate(x, y + Math.sin(t * 3) * TS * 0.02); cx.scale(sx, sy);
    var g = cx.createRadialGradient(0, 0, r * 0.2, 0, 0, r * 2.2); g.addColorStop(0, 'rgba(159,255,214,.55)'); g.addColorStop(1, 'rgba(159,255,214,0)');
    cx.fillStyle = g; cx.beginPath(); cx.arc(0, 0, r * 2.2, 0, 6.283); cx.fill();
    var b = cx.createRadialGradient(-r * 0.3, -r * 0.3, r * 0.1, 0, 0, r); b.addColorStop(0, '#ffffff'); b.addColorStop(1, '#8ff0d0');
    cx.fillStyle = b; cx.beginPath(); cx.arc(0, 0, r, 0, 6.283); cx.fill();
    var ex = d[0] * r * 0.22, ey = d[1] * r * 0.18, blink = (t % 3.2) < 0.12 ? 0.2 : 1;
    cx.fillStyle = '#16204a';
    cx.beginPath(); cx.ellipse(-r * 0.32 + ex, -r * 0.08 + ey, r * 0.12, r * 0.17 * blink, 0, 0, 6.283); cx.fill();
    cx.beginPath(); cx.ellipse(r * 0.32 + ex, -r * 0.08 + ey, r * 0.12, r * 0.17 * blink, 0, 0, 6.283); cx.fill();
    cx.fillStyle = 'rgba(255,140,170,.5)';
    cx.beginPath(); cx.arc(-r * 0.52 + ex, r * 0.22 + ey, r * 0.12, 0, 6.283); cx.fill();
    cx.beginPath(); cx.arc(r * 0.52 + ex, r * 0.22 + ey, r * 0.12, 0, 6.283); cx.fill();
    cx.restore();
  }

  var last = 0;
  function frame(now) {
    var t = now / 1000, dt = Math.min(0.05, last ? t - last : 0); last = t;
    if (G.anim) {
      var a = G.anim;
      if (a.phase === 0) {
        a.t += dt;
        var prog = a.t / a.dur * (a.r.path.length - 1);
        a.r.ev.forEach(function (e) {
          if (e.t === 'spark' && !e.done && prog >= e.at - 0.5) { e.done = 1; Audio.spark(popcount(G.s.got) + (a.sparksSeen++)); burst(e.i, '#ffd75e', 16); if (popcount(G.s.got) + a.sparksSeen === G.L.sparks.length) Audio.open(); }
          if (e.t === 'break' && !e.done && prog >= e.at - 0.2) { e.done = 1; Audio.crack(); burst(e.i, '#bfe8ff', 10); }
        });
        if (a.t >= a.dur) {
          a.t = a.dur;
          var be = a.r.ev.filter(function (e) { return e.t === 'block'; })[0];
          if (be) { a.phase = 1; a.bt = 0; var dx = Math.abs((be.to % G.L.w) - (be.from % G.L.w)) + Math.abs(Math.floor(be.to / G.L.w) - Math.floor(be.from / G.L.w)); a.bdur = Math.max(0.1, dx / 14); Audio.push(); G.squash = 1; }
          else finishMove();
        }
      } else {
        a.bt += dt;
        if (a.bt >= a.bdur) { var be2 = a.r.ev.filter(function (e) { return e.t === 'block'; })[0]; if (be2.fill) { Audio.splash(); burst(be2.to, '#5aa8ff', 12); } finishMove(); }
      }
    }
    if (G.fallT) { G.fallT.t += dt; if (G.fallT.t > 0.6) G.fallT = null; }
    G.squash = Math.max(0, G.squash - dt * 5);
    cx.setTransform(DPR, 0, 0, DPR, 0, 0);
    drawBg(t);
    if (G.L) drawBoard(t);
    for (var i = G.parts.length - 1; i >= 0; i--) {
      var p = G.parts[i]; p.t += dt; if (p.t > p.life) { G.parts.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy = p.vy * 0.96 + 200 * dt;
      cx.globalAlpha = 1 - p.t / p.life; cx.fillStyle = p.c; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.283); cx.fill();
    }
    cx.globalAlpha = 1;
    requestAnimationFrame(frame);
  }

  /* ---------- Input ---------- */
  var KEYS = { ArrowUp: 0, KeyW: 0, ArrowRight: 1, KeyD: 1, ArrowDown: 2, KeyS: 2, ArrowLeft: 3, KeyA: 3 };
  window.addEventListener('keydown', function (e) {
    if (KEYS[e.code] !== undefined) { e.preventDefault(); if (!e.repeat) tryMove(KEYS[e.code]); return; }
    if (e.code === 'KeyZ' || e.code === 'Backspace') { e.preventDefault(); undo(); }
    else if (e.code === 'KeyR') restart();
    else if (e.code === 'KeyH') hint();
    else if ((e.code === 'Enter' || e.code === 'Space') && $('win').classList.contains('on')) { e.preventDefault(); next(); }
    else if (e.code === 'Space') e.preventDefault();
  });
  var sp = null;
  cv.addEventListener('pointerdown', function (e) { Audio.ensure(); sp = [e.clientX, e.clientY, false]; });
  cv.addEventListener('pointermove', function (e) {
    if (!sp || sp[2]) return;
    var dx = e.clientX - sp[0], dy = e.clientY - sp[1], th = Math.max(18, TS * 0.35);
    if (Math.abs(dx) < th && Math.abs(dy) < th) return;
    sp[2] = true; tryMove(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 1 : 3) : (dy > 0 ? 2 : 0));
  });
  window.addEventListener('pointerup', function () { sp = null; });
  window.addEventListener('touchend', function () { Audio.ensure(); }, { passive: true });
  document.addEventListener('contextmenu', function (e) { e.preventDefault(); });

  function bind(id, f) { $(id).addEventListener('click', function (e) { Audio.ensure(); e.stopPropagation(); f(); $(id).blur(); }); }
  bind('bMenu', openMenu); bind('bUndo', undo); bind('bRestart', restart); bind('hint', hint);
  bind('bSound', function () { save.muted = !save.muted; persist(); Audio.apply(); hud(); });
  bind('bReplay', function () { if (G.mode === 'daily') { $('win').classList.remove('on'); G.over = false; restart(); SDK.start(); } else loadLevel(G.wi, G.li); });
  bind('bNext', next);
  bind('bClose', function () { hidePanels(); if (G.mode === 'level' && !G.over) SDK.start(); else if (G.over) next(); });
  bind('bDaily', function () { loadLevel(0, 0, true); });

  window.__load = function (wi, li) { loadLevel(wi, li); };
  window.__busy = function () { return !!G.anim; };
  /* ---------- Boot ---------- */
  SDK.init().then(function () {
    SDK.call(function (s) { s.game.loadingStart(); });
    var sv = store.get(); if (sv) for (var k in sv) save[k] = sv[k];
    SDK.call(function (s) {
      Audio.sdkMute = !!(s.game.settings && s.game.settings.muteAudio);
      s.game.addSettingsChangeListener(function (st) { Audio.sdkMute = !!st.muteAudio; Audio.apply(); });
    });
    var c = save.cur || [0, 0];
    if (!WORLDS[c[0]] || !WORLDS[c[0]].levels[c[1]]) c = [0, 0];
    // resume at first unfinished level of the saved world
    var wi = c[0], li = c[1];
    if (save.stars[wi + '-' + li] && WORLDS[wi].levels[li + 1]) li++;
    if (COVER) { document.body.classList.add('cover'); var cm = location.search.match(/cover=(\d+)-(\d+)/); if (cm) { wi = +cm[1]; li = +cm[2]; } }
    layout(); loadLevel(wi, li); if (COVER) tip('');
    SDK.call(function (s) { s.game.loadingStop(); });
    requestAnimationFrame(frame);
  });
})();
