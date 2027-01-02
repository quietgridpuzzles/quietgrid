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
  // Progress is written to the CrazyGames data module (cross-device) AND localStorage
  // (backup); on load the copy with more progress wins.
  var store = {
    sdkData: function () { try { var d = SDK.on() && SDK.g().data; return d && typeof d.getItem === 'function' ? d : null; } catch (e) { return null; } },
    read: function (fn) { try { var raw = fn(); return raw ? JSON.parse(raw) : null; } catch (e) { return null; } },
    get: function () {
      var d = this.sdkData();
      var a = d ? this.read(function () { return d.getItem(SAVE_KEY); }) : null;
      var b = this.read(function () { return localStorage.getItem(SAVE_KEY); });
      var score = function (o) { if (!o || !o.stars) return -1; var n = 0; for (var k in o.stars) n += o.stars[k]; return n; };
      return score(a) >= score(b) ? (a || b) : b;
    },
    set: function (o) {
      var raw = JSON.stringify(o), d = this.sdkData();
      try { if (d) d.setItem(SAVE_KEY, raw); } catch (e) { }
      try { localStorage.setItem(SAVE_KEY, raw); } catch (e) { }
    }
  };
  var save = { stars: {}, hints: 3, muted: false, daily: {}, streak: 0, lastDaily: '', seenTips: {}, worldsDone: {}, cur: [0, 0] };
  function persist() { store.set(save); }

  /* ---------- Audio (synthesised, no files) ---------- */
  var Audio = {
    ctx: null, master: null, sdkMute: false, adMuted: false,
    buf: {}, music: null,
    ensure: function () {
      if (!this.ctx) {
        var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
        this.ctx = new AC(); this.master = this.ctx.createGain(); this.master.connect(this.ctx.destination); this.apply();
        this.loadAll();
      }
      if (this.ctx.state === 'suspended') this.ctx.resume();
      this.startMusic();
    },
    loadAll: function () {
      var self = this, names = ['spark1', 'spark2', 'spark3', 'bump1', 'bump2', 'bump3', 'crack1', 'crack2', 'snow1', 'snow2', 'push1', 'fall', 'open', 'click', 'undo', 'win', 'chime'];
      names.forEach(function (n) {
        var src = (window.LUMI_SFX && window.LUMI_SFX[n]) || ('sfx/' + n + '.mp3');
        var got = function (ab) { try { self.ctx.decodeAudioData(ab, function (b) { self.buf[n] = b; }, function () { }); } catch (e) { } };
        if (src.indexOf('data:') === 0) { var bin = atob(src.split(',')[1]), u = new Uint8Array(bin.length); for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); got(u.buffer); }
        else { try { fetch(src).then(function (r) { return r.arrayBuffer(); }).then(got).catch(function () { }); } catch (e) { } }
      });
    },
    startMusic: function () {
      if (this.music || !this.ctx) return;
      try {
        var el = new window.Audio(window.LUMI_MUSIC || 'music.mp3'); el.loop = true; el.crossOrigin = 'anonymous';
        var src = this.ctx.createMediaElementSource(el), g = this.ctx.createGain(); g.gain.value = 0.28;
        src.connect(g); g.connect(this.master); this.music = el; el.play().catch(function () { });
      } catch (e) { this.music = 1; }
    },
    play: function (n, vol, rate) {
      var b = this.buf[n]; if (!b || !this.ctx || this.muted()) return !!b;
      var s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = b; s.playbackRate.value = rate || 1; g.gain.value = vol == null ? 0.8 : vol;
      s.connect(g); g.connect(this.master); s.start(); this.last = s; return true;
    },
    stopWin: function () { try { if (this.winSrc) this.winSrc.stop(); } catch (e) { } this.winSrc = null; },
    pick: function (a) { return a[Math.random() * a.length | 0]; },
    click: function () { this.play('click', 0.5); },
    undoS: function () { this.play('undo', 0.5); },
    snow: function () { this.play(this.pick(['snow1', 'snow2']), 0.9) || this.bump(); },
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
    slide: function (d) { this.noise(Math.min(0.45, d), 1600, 0.16); },
    bump: function () { this.play(this.pick(['bump1', 'bump2', 'bump3']), 0.9, 0.95 + Math.random() * 0.1) || this.tone(140, 0.12, 'triangle', 0.35, 70); },
    spark: function (k) { if (this.play(this.pick(['spark1', 'spark2', 'spark3']), 0.7, Math.pow(1.122, k || 0))) return; this.tone(880 * Math.pow(1.122, k || 0), 0.18, 'sine', 0.25); this.tone(1760 * Math.pow(1.122, k || 0), 0.12, 'sine', 0.1, null, 0.03); },
    crack: function () { this.play(this.pick(['crack1', 'crack2']), 0.7) || this.noise(0.12, 900, 0.5); },
    push: function () { this.play('push1', 0.8) || this.tone(110, 0.25, 'sawtooth', 0.12, 60); },
    splash: function () { this.play('fall', 0.8); this.noise(0.35, 500, 0.35); this.tone(300, 0.3, 'sine', 0.12, 80); },
    win: function (perfect, world) {
      this.stopWin();
      if (this.play(world ? 'win' : 'chime', world ? 0.7 : 0.75, perfect && !world ? 1.12 : 1)) { this.winSrc = this.last; if (perfect && !world) this.play('spark3', 0.45, 1.5); return; } var n = [523, 659, 784, 1047]; for (var i = 0; i < 4; i++) this.tone(n[i], 0.3, 'triangle', 0.25, null, i * 0.09); },
    open: function () { this.play('open', 0.6) || this.tone(660, 0.4, 'sine', 0.2, 1320); }
  };

  /* ---------- Game state ---------- */
  var G = {
    mode: 'level', wi: 0, li: 0, lv: null, L: null, s: null, hist: [], moves: 0,
    anim: null, queue: [], hintDir: -1, over: false, dailyKey: '', parts: [], shake: 0, lumiFace: 2, squash: 0, trail: [], lumiPos: null, levelsSinceAd: 0, idleT: 0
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
    Audio.stopWin();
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
    if (!r) { Audio.bump(); G.squash = 1; G.ouchT = 0.45; return; }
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
    if (r.path.length > 1) { if (G.L.tiles[r.s.p] === 's') Audio.snow(); else Audio.bump(); dust(r.s.p); if (r.path.length > 3) G.shake = 0.12; }
    hud();
    if (G.queue.length) tryMove(G.queue.shift());
  }
  function undo() {
    if (G.anim || G.over || !G.hist.length) return;
    G.s = G.hist.pop(); Audio.undoS(); G.moves = Math.max(0, G.moves - 1); G.hintDir = -1; hud();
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
    G.over = true; SDK.stop(); SDK.happy();
    var st = starsFor(G.moves, G.lv.par); Audio.win(st === 3, G.mode === 'level' && G.li === WORLDS[G.wi].levels.length - 1); var exitC = G.L.exit;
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
      $('winP').textContent = G.moves + (G.moves === 1 ? ' move' : ' moves') + ' (par ' + G.lv.par + ').' + (st < 3 ? ' Match par for 3 stars.' : '') + extra;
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
      b.textContent = (lock ? '🔒 ' : '') + (wi + 1) + '. ' + W.name;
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

  var SPR = {}, sprLeft = 0, SPR_NAMES = ['tile_ice', 'tile_crack', 'tile_hole', 'tile_snow', 'rock1', 'rock2', 'rock3', 'lantern_off', 'lantern_on', 'spark', 'crate', 'snowmound', 'arrow', 'lumi_idle', 'lumi_slide', 'lumi_ouch', 'lumi_happy'];
  SPR_NAMES.forEach(function (n) { var im = new Image(); sprLeft++; im.onload = function () { SPR[n] = im; sprLeft--; }; im.onerror = function () { sprLeft = 1e9; }; im.src = (window.LUMI_SPR && window.LUMI_SPR[n]) || ('sprites/' + n + '.webp'); });
  function sprOk() { return sprLeft === 0; }
  // draw sprite n centred on x with its bottom at by, height h (or width w if wide)
  function spr(n, x, by, size, flip, rot) {
    var im = SPR[n], k = size / Math.max(im.width, im.height), w = im.width * k, h = im.height * k;
    cx.save(); cx.translate(x, by - h / 2); if (rot) cx.rotate(rot); if (flip) cx.scale(-1, 1);
    cx.drawImage(im, -w / 2, -h / 2, w, h); cx.restore();
  }
  var bgCache = null, bgKey = '', bgImg = new Image(), bgReady = false;
  bgImg.onload = function () { bgReady = true; bgKey = ''; };
  bgImg.src = window.LUMI_BG || 'bg.jpg';
  function buildBg() {
    var c = document.createElement('canvas'); c.width = Math.round(W * DPR); c.height = Math.round(H * DPR);
    var g = c.getContext('2d'); g.scale(DPR, DPR);
    if (bgReady) {
      var iw = bgImg.width, ih = bgImg.height, k = Math.max(W / iw, H / ih), dw = iw * k, dh = ih * k;
      g.drawImage(bgImg, (W - dw) / 2, Math.min(0, Math.max(H - dh, (H - dh) * 0.72)), dw, dh);
      g.fillStyle = 'rgba(20,15,50,.18)'; g.fillRect(0, 0, W, H);
      var vg0 = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75);
      vg0.addColorStop(0, 'rgba(0,0,0,0)'); vg0.addColorStop(1, 'rgba(20,0,30,.45)');
      bgCache = c; bgVig = vg0; return;
    }
    var sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#0a0b26'); sky.addColorStop(0.45, '#2b2a6b'); sky.addColorStop(0.72, '#7a4a78'); sky.addColorStop(1, '#e48a63');
    g.fillStyle = sky; g.fillRect(0, 0, W, H);
    var R = C.rng(7);
    for (var i = 0; i < 160; i++) { var s = R() * 1.6 + 0.3; g.globalAlpha = 0.3 + R() * 0.7; g.fillStyle = '#fff'; g.fillRect(R() * W, R() * H * 0.7, s, s); }
    g.globalAlpha = 1;
    var mx = W * 0.82, my = H * 0.16, mr = Math.min(W, H) * 0.055;
    var mg = g.createRadialGradient(mx, my, mr * 0.5, mx, my, mr * 5); mg.addColorStop(0, 'rgba(220,235,255,.35)'); mg.addColorStop(1, 'rgba(220,235,255,0)');
    g.fillStyle = mg; g.fillRect(0, 0, W, H);
    g.fillStyle = '#eef4ff'; g.beginPath(); g.arc(mx, my, mr, 0, 6.283); g.fill();
    g.fillStyle = 'rgba(180,200,235,.5)'; g.beginPath(); g.arc(mx - mr * 0.3, my - mr * 0.1, mr * 0.22, 0, 6.283); g.arc(mx + mr * 0.25, my + mr * 0.3, mr * 0.14, 0, 6.283); g.fill();
    var layers = [['#24336e', 0.62, 0.16], ['#1a2758', 0.72, 0.12], ['#111b43', 0.82, 0.09]];
    layers.forEach(function (ly, li) {
      var base = H * ly[1], amp = H * ly[2], x = 0, y = base;
      g.fillStyle = ly[0]; g.beginPath(); g.moveTo(0, H); g.lineTo(0, base);
      var peaks = [];
      while (x < W) { var w = (60 + R() * 140) * (1 + li * 0.3), py = base - amp * (0.3 + R() * 0.7); peaks.push([x + w / 2, py, w]); g.lineTo(x + w / 2, py); x += w; g.lineTo(x, base - amp * R() * 0.25); }
      g.lineTo(W, H); g.closePath(); g.fill();
      g.fillStyle = 'rgba(235,245,255,' + (0.55 - li * 0.15) + ')';
      peaks.forEach(function (p) { var s = p[2] * 0.16; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[0] - s, p[1] + s * 1.1); g.lineTo(p[0] - s * 0.3, p[1] + s * 0.8); g.lineTo(p[0] + s * 0.2, p[1] + s * 1.2); g.lineTo(p[0] + s, p[1] + s * 1.1); g.closePath(); g.fill(); });
    });
    // front hill with pines and cosy cabins
    var hy = H * 0.86;
    g.fillStyle = '#0c1233'; g.beginPath(); g.moveTo(0, H); g.lineTo(0, hy);
    for (var x2 = 0; x2 <= W; x2 += 30) g.lineTo(x2, hy - Math.sin(x2 / 260) * H * 0.03 - Math.sin(x2 / 97) * H * 0.008); g.lineTo(W, H); g.closePath(); g.fill();
    var pineAt = function (px, s) { var py = hy - Math.sin(px / 260) * H * 0.03; g.fillStyle = '#0a102c';
      for (var k = 0; k < 3; k++) { g.beginPath(); g.moveTo(px, py - s * (1.1 - k * 0.3) - s * 0.5); g.lineTo(px - s * (0.35 + k * 0.12), py - s * (0.55 - k * 0.3) + s * 0.1); g.lineTo(px + s * (0.35 + k * 0.12), py - s * (0.55 - k * 0.3) + s * 0.1); g.fill(); }
      g.fillStyle = 'rgba(240,248,255,.35)'; g.beginPath(); g.moveTo(px, py - s * 1.6); g.lineTo(px - s * 0.12, py - s * 1.35); g.lineTo(px + s * 0.12, py - s * 1.35); g.fill(); };
    var cabin = function (px, s) { var py = hy - Math.sin(px / 260) * H * 0.03 + s * 0.1;
      var lg = g.createRadialGradient(px, py - s * 0.4, 0, px, py - s * 0.4, s * 2.2); lg.addColorStop(0, 'rgba(255,170,80,.35)'); lg.addColorStop(1, 'rgba(255,170,80,0)'); g.fillStyle = lg; g.fillRect(px - s * 2.2, py - s * 2.6, s * 4.4, s * 4.4);
      g.fillStyle = '#1a1430'; g.fillRect(px - s * 0.6, py - s * 0.7, s * 1.2, s * 0.7);
      g.beginPath(); g.moveTo(px - s * 0.8, py - s * 0.65); g.lineTo(px, py - s * 1.2); g.lineTo(px + s * 0.8, py - s * 0.65); g.fill();
      g.fillStyle = '#eef4ff'; g.beginPath(); g.moveTo(px - s * 0.8, py - s * 0.65); g.lineTo(px, py - s * 1.2); g.lineTo(px + s * 0.8, py - s * 0.65); g.lineTo(px + s * 0.6, py - s * 0.75); g.lineTo(px, py - s * 1.08); g.lineTo(px - s * 0.6, py - s * 0.75); g.fill();
      g.fillStyle = '#ffc861'; g.fillRect(px - s * 0.35, py - s * 0.48, s * 0.22, s * 0.2); g.fillRect(px + s * 0.12, py - s * 0.48, s * 0.22, s * 0.2);
      g.fillStyle = '#1a1430'; g.fillRect(px + s * 0.3, py - s * 1.15, s * 0.14, s * 0.3); };
    var u = Math.min(W, H) * 0.05;
    for (var pi2 = 0; pi2 < 14; pi2++) pineAt(R() * W, u * (0.7 + R() * 0.6));
    cabin(W * 0.12, u * 1.1); cabin(W * 0.88, u * 0.9); pineAt(W * 0.08, u * 1.2); pineAt(W * 0.93, u * 1.3);
    var vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,10,.55)');
    bgCache = c; bgVig = vg;
  }
  var bgVig = null, flakes = [];
  for (var fi = 0; fi < 70; fi++) flakes.push([Math.random(), Math.random(), Math.random() * 2 + 0.8, Math.random() * 6]);
  function dust(cell) {
    var p = cxy(cell);
    for (var i = 0; i < 8; i++) { var a = Math.random() * 6.283; G.parts.push({ x: p[0], y: p[1] + TS * 0.2, vx: Math.cos(a) * 70, vy: -Math.abs(Math.sin(a)) * 60, life: 0.35 + Math.random() * 0.2, t: 0, c: '#eaf6ff', r: TS * 0.04 + Math.random() * 2 }); }
  }
  function drawBg(t) {
    var k = W + 'x' + H + 'x' + DPR; if (k !== bgKey) { buildBg(); bgKey = k; }
    cx.setTransform(1, 0, 0, 1, 0, 0); cx.drawImage(bgCache, 0, 0); cx.setTransform(DPR, 0, 0, DPR, 0, 0);
    var wc = WORLDS[G.wi] ? WORLDS[G.wi].color : '#7fd3ff', cols = ['#5dffc4', wc, '#ff8fb8'];
    cx.globalCompositeOperation = 'lighter';
    for (var b = 0; b < (bgReady ? 0 : 3); b++) {
      var y0 = H * (0.1 + b * 0.07);
      var ag = cx.createLinearGradient(0, y0 - H * 0.12, 0, y0 + H * 0.14);
      ag.addColorStop(0, 'rgba(0,0,0,0)'); ag.addColorStop(0.6, cols[b]); ag.addColorStop(1, 'rgba(0,0,0,0)');
      cx.globalAlpha = 0.13; cx.fillStyle = ag; cx.beginPath();
      for (var x = 0; x <= W + 20; x += 20) cx.lineTo(x, y0 - H * 0.1 + Math.sin(x / (170 + b * 40) + t * (0.25 + b * 0.07) + b * 2) * H * 0.05);
      for (x = W + 20; x >= 0; x -= 20) cx.lineTo(x, y0 + H * 0.12 + Math.sin(x / (210 + b * 30) + t * 0.3 + b) * H * 0.05);
      cx.closePath(); cx.fill();
    }
    cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
    cx.fillStyle = '#fff';
    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i], fy = ((f[1] + t * 0.02 * f[2]) % 1) * H, fx = (f[0] * W + Math.sin(t * 0.6 + f[3]) * 18 + W) % W;
      cx.globalAlpha = 0.25 + f[2] * 0.15; cx.beginPath(); cx.arc(fx, fy, f[2], 0, 6.283); cx.fill();
    }
    cx.globalAlpha = 1;
  }
  function drawLights(t) {
    if (!G.L) return;
    cx.globalCompositeOperation = 'lighter';
    function light(x, y, r, col, a) { var g = cx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0)); cx.fillStyle = g; cx.fillRect(x - r, y - r, r * 2, r * 2); }
    if (G.lumiPos) light(G.lumiPos[0], G.lumiPos[1], TS * 2.4, 'rgba(255,170,80,A)', 0.2);
    var got = G.anim ? G.anim.prev.got : G.s.got;
    G.L.sparks.forEach(function (c, k) { if (!(got & (1 << k))) { var p = cxy(c); light(p[0], p[1], TS * 0.8, 'rgba(255,210,90,A)', 0.14); } });
    if (G.L.exit >= 0 && C.allGot(G.L, G.s)) { var e = cxy(G.L.exit); light(e[0], e[1], TS * 2, 'rgba(255,220,120,A)', 0.35); }
    cx.globalCompositeOperation = 'source-over';
    cx.fillStyle = bgVig; cx.fillRect(0, 0, W, H);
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
    var pad = TS * 0.24, dep = TS * 0.24, BW = L.w * TS + pad * 2, BH = L.h * TS + pad * 2;
    // wooden frame with thickness + soft shadow
    cx.save(); cx.shadowColor = 'rgba(10,5,20,.6)'; cx.shadowBlur = TS * 0.8; cx.shadowOffsetY = TS * 0.35;
    cx.fillStyle = '#3e2416'; rr(OX - pad, OY - pad + dep, BW, BH, TS * 0.3); cx.fill(); cx.restore();
    var wg = cx.createLinearGradient(0, OY - pad, 0, OY + BH); wg.addColorStop(0, '#b07a4f'); wg.addColorStop(1, '#7c4e30');
    cx.fillStyle = wg; rr(OX - pad, OY - pad, BW, BH, TS * 0.3); cx.fill();
    cx.strokeStyle = 'rgba(70,40,22,.45)'; cx.lineWidth = Math.max(1, TS * 0.02);
    for (var pl = 1; pl < 4; pl++) { var yy = OY - pad + BH * pl / 4; cx.beginPath(); cx.moveTo(OX - pad + 4, yy); cx.lineTo(OX - pad + 4 + pad * 0.6, yy); cx.moveTo(OX + L.w * TS + pad * 0.4 - 4, yy); cx.lineTo(OX + L.w * TS + pad - 4, yy); cx.stroke(); }
    cx.fillStyle = '#e0c08a'; [[OX - pad * 0.5, OY - pad * 0.5], [OX + L.w * TS + pad * 0.5, OY - pad * 0.5], [OX - pad * 0.5, OY + L.h * TS + pad * 0.5], [OX + L.w * TS + pad * 0.5, OY + L.h * TS + pad * 0.5]].forEach(function (n) { cx.beginPath(); cx.arc(n[0], n[1], Math.max(1.5, TS * 0.035), 0, 6.283); cx.fill(); });
    cx.fillStyle = '#1c2c52'; rr(OX - TS * 0.03, OY - TS * 0.03, L.w * TS + TS * 0.06, L.h * TS + TS * 0.06, TS * 0.16); cx.fill();
    var lip = TS * 0.11, m = Math.max(1.5, TS * 0.035), rad = TS * 0.16;
    // pass 1: floor tiles with bevel + lip
    var SP = sprOk();
    for (var i = 0; i < L.tiles.length; i++) {
      var x = OX + (i % L.w) * TS, y = OY + Math.floor(i / L.w) * TS, tt = L.tiles[i];
      if (SP) {
        var ti = TS * 0.02, isH = C.isHole(L, view, i), fl2 = (L.holeAt[i] !== undefined) || (L.crackAt[i] !== undefined && (fill & (1 << (16 + L.crackAt[i]))));
        var arD = C.ARROW[tt], tn = isH ? 'tile_hole' : tt === 's' ? 'tile_snow' : (tt === 'c' && !fl2) ? 'tile_crack' : arD !== undefined ? 'arrow' : 'tile_ice';
        cx.save(); cx.translate(x + TS / 2, y + TS / 2); if (tn === 'arrow') cx.rotate([-Math.PI / 2, 0, Math.PI / 2, Math.PI][arD]);
        cx.drawImage(SPR[tn], -TS / 2 + ti, -TS / 2 + ti, TS - ti * 2, TS - ti * 2); cx.restore();
        if (fl2 && !isH) { cx.fillStyle = 'rgba(120,95,80,.5)'; rr(x + TS * 0.08, y + TS * 0.08, TS * 0.84, TS * 0.84, TS * 0.12); cx.fill(); }
        continue;
      }
      if (C.isHole(L, view, i)) {
        var wg = cx.createLinearGradient(0, y, 0, y + TS); wg.addColorStop(0, '#020817'); wg.addColorStop(0.45, '#0b2a5c'); wg.addColorStop(1, '#1d4f8f');
        cx.fillStyle = wg; rr(x + m, y + m, TS - m * 2, TS - m * 2, rad); cx.fill();
        cx.strokeStyle = 'rgba(140,200,255,.45)'; cx.lineWidth = Math.max(1, TS * 0.025); cx.beginPath();
        cx.ellipse(x + TS / 2, y + TS * 0.62, TS * (0.2 + 0.06 * Math.sin(t * 2 + i)), TS * 0.07, 0, 0, 6.283); cx.stroke();
        continue;
      }
      var filled = (L.holeAt[i] !== undefined) || (L.crackAt[i] !== undefined && (fill & (1 << (16 + L.crackAt[i]))));
      var top = tt === 's' ? ['#ffffff', '#dfeaf8', '#a9bcd9'] : filled ? ['#a7b2c6', '#7e8aa3', '#5b6680'] : ['#e4f7ff', '#a6dbfb', '#5f9fd4'];
      cx.fillStyle = top[2]; rr(x + m, y + m + lip * 0.6, TS - m * 2, TS - m * 2 - lip * 0.6, rad); cx.fill();
      var tg = cx.createLinearGradient(x, y, x + TS * 0.6, y + TS); tg.addColorStop(0, top[0]); tg.addColorStop(1, top[1]);
      cx.fillStyle = tg; rr(x + m, y + m, TS - m * 2, TS - m * 2 - lip, rad); cx.fill();
      if (tt !== 's' && !filled) {
        cx.fillStyle = 'rgba(255,255,255,.55)'; cx.beginPath(); cx.moveTo(x + TS * 0.18, y + TS * 0.58); cx.lineTo(x + TS * 0.5, y + TS * 0.18); cx.lineTo(x + TS * 0.6, y + TS * 0.18); cx.lineTo(x + TS * 0.28, y + TS * 0.58); cx.fill();
        cx.fillStyle = 'rgba(255,255,255,.35)'; cx.beginPath(); cx.moveTo(x + TS * 0.34, y + TS * 0.62); cx.lineTo(x + TS * 0.62, y + TS * 0.27); cx.lineTo(x + TS * 0.66, y + TS * 0.27); cx.lineTo(x + TS * 0.38, y + TS * 0.62); cx.fill();
      }
      if (tt === 'c') {
        cx.strokeStyle = '#3d6ea8'; cx.lineWidth = Math.max(1.5, TS * 0.045); cx.lineCap = 'round'; cx.beginPath();
        cx.moveTo(x + TS * 0.18, y + TS * 0.22); cx.lineTo(x + TS * 0.45, y + TS * 0.46); cx.lineTo(x + TS * 0.38, y + TS * 0.76);
        cx.moveTo(x + TS * 0.45, y + TS * 0.46); cx.lineTo(x + TS * 0.82, y + TS * 0.38); cx.moveTo(x + TS * 0.62, y + TS * 0.42); cx.lineTo(x + TS * 0.7, y + TS * 0.72); cx.stroke();
        cx.strokeStyle = 'rgba(255,255,255,.6)'; cx.lineWidth = Math.max(1, TS * 0.015); cx.stroke();
      } else if (C.ARROW[tt] !== undefined) {
        var d = C.ARROW[tt], ang = [-Math.PI / 2, 0, Math.PI / 2, Math.PI][d], off = ((t * 1.6) % 1) * TS * 0.14;
        cx.save(); cx.translate(x + TS / 2, y + TS / 2 - lip / 2); cx.rotate(ang);
        cx.shadowColor = '#3dffc0'; cx.shadowBlur = TS * 0.25;
        for (var k = 0; k < 2; k++) { var ox = -TS * 0.12 + k * TS * 0.2 + off - TS * 0.06; cx.globalAlpha = k ? 1 : 0.55 + 0.45 * (1 - off / (TS * 0.14));
          cx.fillStyle = '#22c995'; cx.beginPath(); cx.moveTo(ox - TS * 0.1, -TS * 0.2); cx.lineTo(ox + TS * 0.08, 0); cx.lineTo(ox - TS * 0.1, TS * 0.2); cx.lineTo(ox - TS * 0.02, 0); cx.closePath(); cx.fill(); }
        cx.globalAlpha = 1; cx.restore();
      }
    }
    // pass 2: things with height (drawn top-to-bottom so they overlap correctly)
    for (i = 0; i < L.tiles.length; i++) {
      x = OX + (i % L.w) * TS; y = OY + Math.floor(i / L.w) * TS; tt = L.tiles[i];
      if (SP) {
        if (tt === '#') spr('rock' + (1 + (LumiArt.hash(i * 7 + L.w) * 3 | 0)), x + TS / 2, y + TS * 0.94, TS * 0.92);
        if (i === L.exit) spr(allGot ? 'lantern_on' : 'lantern_off', x + TS / 2, y + TS * 0.92, TS * 1.25);
        if (i === L.exit && !allGot) { cx.fillStyle = 'rgba(30,20,40,.75)'; cx.beginPath(); cx.arc(x + TS * 0.8, y + TS * 0.22, TS * 0.17, 0, 6.283); cx.fill(); cx.fillStyle = '#ffe9b0'; cx.font = 'bold ' + Math.round(TS * 0.22) + 'px "Trebuchet MS",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(String(L.sparks.length - popcount(got)), x + TS * 0.8, y + TS * 0.23); }
        continue;
      }
      if (tt === '#') {
        LumiArt.rock(cx, x, y, TS, i + 1);
      } else if (tt === 's' && !C.isHole(L, view, i)) {
        [[0.3, 0.42, 0.2], [0.62, 0.38, 0.18], [0.46, 0.6, 0.22], [0.74, 0.64, 0.14]].forEach(function (b) {
          var bg = cx.createRadialGradient(x + TS * (b[0] - 0.06), y + TS * (b[1] - 0.08), 1, x + TS * b[0], y + TS * b[1], TS * b[2]);
          bg.addColorStop(0, '#ffffff'); bg.addColorStop(1, '#c9d8ee'); cx.fillStyle = bg; cx.beginPath(); cx.arc(x + TS * b[0], y + TS * b[1] - TS * 0.06, TS * b[2], 0, 6.283); cx.fill(); });
      }
      if (i === L.exit) LumiArt.lantern(cx, x + TS / 2, y + TS / 2 - lip / 2, TS, allGot, L.sparks.length - popcount(got), t);
    }
    // sparks
    L.sparks.forEach(function (c, k) {
      if (got & (1 << k)) return;
      var p = cxy(c), bob = Math.sin(t * 3 + k) * TS * 0.05;
      if (SP) { spr('spark', p[0], p[1] + TS * 0.3 + bob, TS * (0.6 + 0.03 * Math.sin(t * 5 + k))); return; }
      cx.shadowColor = '#ffd75e'; cx.shadowBlur = TS * 0.4; cx.fillStyle = '#ffd75e';
      drawStar(p[0], p[1] + bob, TS * 0.27, t * 0.8 + k); cx.fill(); cx.shadowBlur = 0; cx.strokeStyle = '#e07b1f'; cx.lineWidth = Math.max(1.5, TS * 0.035); cx.lineJoin = 'round'; cx.stroke();
    });
    // blocks
    function drawBlock(px, py) {
      if (SP) { spr('crate', px, py + TS * 0.42, TS * 0.84); return; }
      var h = TS * 0.14, sz = TS * 0.74;
      cx.fillStyle = 'rgba(10,30,70,.35)'; cx.beginPath(); cx.ellipse(px, py + TS * 0.3, TS * 0.42, TS * 0.13, 0, 0, 6.283); cx.fill();
      cx.fillStyle = '#7a5733'; rr(px - sz / 2, py - sz / 2 - h + h, sz, sz, TS * 0.14); cx.fill();
      var bg = cx.createLinearGradient(px, py - sz / 2 - h, px, py + sz / 2 - h); bg.addColorStop(0, '#e0bd86'); bg.addColorStop(1, '#b08655');
      cx.fillStyle = bg; rr(px - sz / 2, py - sz / 2 - h, sz, sz, TS * 0.14); cx.fill();
      cx.strokeStyle = 'rgba(110,75,40,.6)'; cx.lineWidth = Math.max(1, TS * 0.03);
      cx.beginPath(); cx.moveTo(px - sz * 0.3, py - h - sz * 0.15); cx.lineTo(px + sz * 0.05, py - h + sz * 0.02); cx.lineTo(px + sz * 0.3, py - h - sz * 0.05); cx.stroke();
      cx.fillStyle = '#f5faff'; rr(px - sz / 2 + 2, py - sz / 2 - h - 1, sz - 4, sz * 0.18, TS * 0.08); cx.fill();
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
    G.lumiPos = pp;
    if (a && !COVER) { G.trail.push([pp[0], pp[1]]); if (G.trail.length > 10) G.trail.shift(); } else if (G.trail.length) G.trail.shift();
    for (var q = 0; q < G.trail.length; q++) { cx.globalAlpha = 0.05 + 0.04 * q; cx.fillStyle = '#ffc070'; cx.beginPath(); cx.arc(G.trail[q][0], G.trail[q][1], TS * 0.12 + q * TS * 0.018, 0, 6.283); cx.fill(); }
    cx.globalAlpha = 1;
    drawLumi(pp[0], pp[1], sc, t);
  }
  function popcount(n) { var c = 0; while (n) { c += n & 1; n >>>= 1; } return c; }

  function drawLumi(x, y, sc, t) {
    var r = TS * 0.36 * sc; if (r <= 0.5) return;
    var sq = G.squash * 0.18, d = C.DIRS[G.lumiFace];
    var sx = 1 + (d[1] ? sq : -sq * 0.5), sy = 1 + (d[0] ? sq : -sq * 0.5);
    var mood = G.over ? 'happy' : (G.ouchT > 0 || G.fallT) ? 'ouch' : G.anim ? 'slide' : 'idle';
    if (COVER) mood = 'happy';
    if (sprOk()) {
      var n = mood === 'happy' ? 'lumi_happy' : mood === 'ouch' ? 'lumi_ouch' : (mood === 'slide' && d[0]) ? 'lumi_slide' : 'lumi_idle';
      cx.save(); cx.translate(x, y + r * 0.95); cx.scale(sx, sy);
      spr(n, 0, r * 0.1, r * 2.9, d[0] < 0, 0);
      cx.restore(); return;
    }
    LumiArt.lumi(cx, x, y + Math.sin(t * 3) * TS * 0.02, r, { t: t, look: d, mood: mood, sq: [sx, sy] });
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
    G.squash = Math.max(0, G.squash - dt * 5); G.ouchT = Math.max(0, (G.ouchT || 0) - dt);
    cx.setTransform(DPR, 0, 0, DPR, 0, 0);
    drawBg(t);
    G.shake = Math.max(0, (G.shake || 0) - dt);
    var sh = G.shake > 0 ? G.shake * TS * 0.25 : 0;
    cx.save(); if (sh) cx.translate((Math.random() - 0.5) * sh, (Math.random() - 0.5) * sh);
    if (G.L) drawBoard(t);
    for (var i = G.parts.length - 1; i >= 0; i--) {
      var p = G.parts[i]; p.t += dt; if (p.t > p.life) { G.parts.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy = p.vy * 0.96 + 200 * dt;
      cx.globalAlpha = 1 - p.t / p.life; cx.fillStyle = p.c; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.283); cx.fill();
    }
    cx.globalAlpha = 1;
    cx.restore();
    drawLights(t);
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

  function bind(id, f) { $(id).addEventListener('click', function (e) { Audio.ensure(); if (id !== 'bUndo') Audio.click(); e.stopPropagation(); f(); $(id).blur(); }); }
  bind('bMenu', openMenu); bind('bUndo', undo); bind('bRestart', restart); bind('hint', hint);
  bind('bSound', function () { save.muted = !save.muted; persist(); Audio.apply(); hud(); });
  bind('bReplay', function () { if (G.mode === 'daily') { $('win').classList.remove('on'); G.over = false; restart(); SDK.start(); } else loadLevel(G.wi, G.li); });
  bind('bNext', next);
  bind('bClose', function () { hidePanels(); if (G.mode === 'level' && !G.over) SDK.start(); else if (G.over) next(); });
  bind('bDaily', function () { loadLevel(0, 0, true); });

  window.__load = function (wi, li) { loadLevel(wi, li); };
  window.__busy = function () { return !!G.anim; };
  window.__snd = function () { return Object.keys(Audio.buf).length + (Audio.music ? 100 : 0); };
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
