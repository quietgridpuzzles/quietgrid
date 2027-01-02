/* Cushion Cats - code-drawn art (cushions, cats, boxes, room). */
(function (root) {
  'use strict';
  // cushion colours: base, dark edge, light top
  var COL = [null,
    ['#ff8fa3', '#d8607a', '#ffc2cd'], // pink
    ['#ffb554', '#d9862a', '#ffd79e'], // apricot
    ['#8fd17a', '#5ea84d', '#c3ebb6'], // mint
    ['#6fb8ef', '#4489c7', '#b4dcfa'], // sky
    ['#b79cf2', '#8a6cd0', '#dccdfb'], // lilac
    ['#ffd95a', '#d9ae2a', '#fff0a8']  // butter
  ];
  var CATS = [ // fur, darker, inner ear, patch
    ['#f4a55a', '#d27c34', '#ffc9b5', null],
    ['#9aa3b5', '#737c8f', '#f6c3c8', null],
    ['#4b4652', '#2f2b35', '#e8a4b4', '#ffffff'],
    ['#fff6ea', '#e2d3bf', '#ffc0c8', '#f2a254'],
    ['#d9b38c', '#b48c63', '#ffd0c0', '#7a5a3e']
  ];

  function rr(c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }

  function cushion(c, x, y, s, col, alpha) {
    var p = COL[col] || COL[1], m = s * 0.06, w = s - 2 * m;
    c.save(); if (alpha != null) c.globalAlpha = alpha;
    // shadow
    c.fillStyle = 'rgba(60,30,40,.18)'; rr(c, x + m, y + m + s * 0.05, w, w, s * 0.26); c.fill();
    // body
    var g = c.createLinearGradient(x, y, x, y + s);
    g.addColorStop(0, p[2]); g.addColorStop(0.55, p[0]); g.addColorStop(1, p[1]);
    c.fillStyle = g; rr(c, x + m, y + m, w, w, s * 0.26); c.fill();
    // stitched seam
    c.strokeStyle = 'rgba(255,255,255,.75)'; c.lineWidth = Math.max(1, s * 0.035); c.setLineDash([s * 0.07, s * 0.06]);
    rr(c, x + m + s * 0.12, y + m + s * 0.12, w - s * 0.24, w - s * 0.24, s * 0.16); c.stroke(); c.setLineDash([]);
    // button tuft
    c.fillStyle = p[1]; c.beginPath(); c.arc(x + s / 2, y + s / 2, s * 0.07, 0, 7); c.fill();
    c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.arc(x + s / 2 - s * 0.02, y + s / 2 - s * 0.02, s * 0.025, 0, 7); c.fill();
    // sheen
    c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.ellipse(x + s * 0.34, y + s * 0.25, s * 0.16, s * 0.06, -0.4, 0, 7); c.fill();
    c.restore();
  }

  function box(c, x, y, s) {
    var m = s * 0.07, w = s - 2 * m;
    c.fillStyle = 'rgba(60,30,40,.18)'; rr(c, x + m, y + m + s * 0.05, w, w, s * 0.08); c.fill();
    var g = c.createLinearGradient(x, y, x, y + s); g.addColorStop(0, '#e2b77e'); g.addColorStop(1, '#c28d52');
    c.fillStyle = g; rr(c, x + m, y + m, w, w, s * 0.08); c.fill();
    c.strokeStyle = '#a8743f'; c.lineWidth = Math.max(1, s * 0.03); rr(c, x + m, y + m, w, w, s * 0.08); c.stroke();
    // flaps + tape
    c.beginPath(); c.moveTo(x + m, y + m + w * 0.32); c.lineTo(x + m + w, y + m + w * 0.32); c.stroke();
    c.fillStyle = 'rgba(255,240,200,.75)'; c.fillRect(x + s / 2 - s * 0.08, y + m, s * 0.16, w * 0.32);
    c.fillStyle = '#9c6a38'; c.font = 'bold ' + (s * 0.2) + 'px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.globalAlpha = 0.5; c.fillText('\u2665', x + s / 2, y + s * 0.64); c.globalAlpha = 1;
  }

  // Sleeping cat curled on a little round bed. t = time (s), awake 0..1 (eyes open on wake)
  function cat(c, x, y, s, kind, t, awake) {
    var k = CATS[kind % CATS.length], cx = x + s / 2, cy = y + s / 2;
    var br = 1 + Math.sin(t * 2.2 + kind) * 0.025 * (1 - awake);
    c.save(); c.translate(cx, cy + s * 0.04); c.scale(br, 1 / br);
    // bed
    c.fillStyle = 'rgba(60,30,40,.18)'; c.beginPath(); c.ellipse(0, s * 0.3, s * 0.44, s * 0.13, 0, 0, 7); c.fill();
    c.fillStyle = '#7fc8c0'; c.beginPath(); c.ellipse(0, s * 0.22, s * 0.44, s * 0.17, 0, 0, 7); c.fill();
    c.fillStyle = '#a9e0d9'; c.beginPath(); c.ellipse(0, s * 0.18, s * 0.36, s * 0.1, 0, 0, 7); c.fill();
    // tail
    c.strokeStyle = k[1]; c.lineWidth = s * 0.09; c.lineCap = 'round';
    c.beginPath(); c.moveTo(s * 0.26, s * 0.12); c.quadraticCurveTo(s * 0.36, -s * 0.1, s * 0.12, -s * 0.14); c.stroke();
    // body
    c.fillStyle = k[0]; c.beginPath(); c.ellipse(s * 0.04, s * 0.06, s * 0.3, s * 0.2, 0, 0, 7); c.fill();
    if (k[3]) { c.fillStyle = k[3]; c.beginPath(); c.ellipse(s * 0.12, s * 0.02, s * 0.12, s * 0.09, 0.3, 0, 7); c.fill(); }
    // head
    var hx = -s * 0.15, hy = -s * 0.04;
    c.fillStyle = k[0];
    c.beginPath(); c.moveTo(hx - s * 0.17, hy - s * 0.04); c.lineTo(hx - s * 0.14, hy - s * 0.25); c.lineTo(hx - s * 0.03, hy - s * 0.12); c.fill();
    c.beginPath(); c.moveTo(hx + s * 0.17, hy - s * 0.04); c.lineTo(hx + s * 0.14, hy - s * 0.25); c.lineTo(hx + s * 0.03, hy - s * 0.12); c.fill();
    c.fillStyle = k[2];
    c.beginPath(); c.moveTo(hx - s * 0.135, hy - s * 0.08); c.lineTo(hx - s * 0.125, hy - s * 0.19); c.lineTo(hx - s * 0.06, hy - s * 0.12); c.fill();
    c.beginPath(); c.moveTo(hx + s * 0.135, hy - s * 0.08); c.lineTo(hx + s * 0.125, hy - s * 0.19); c.lineTo(hx + s * 0.06, hy - s * 0.12); c.fill();
    c.fillStyle = k[0]; c.beginPath(); c.ellipse(hx, hy, s * 0.19, s * 0.16, 0, 0, 7); c.fill();
    if (k[3] && kind % 2) { c.fillStyle = k[3]; c.beginPath(); c.ellipse(hx + s * 0.08, hy - s * 0.06, s * 0.08, s * 0.06, 0, 0, 7); c.fill(); }
    // face
    c.strokeStyle = '#3b2a2e'; c.lineWidth = Math.max(1, s * 0.03); c.lineCap = 'round';
    if (awake > 0.5) {
      c.fillStyle = '#3b2a2e';
      c.beginPath(); c.arc(hx - s * 0.07, hy, s * 0.032, 0, 7); c.arc(hx + s * 0.07, hy, s * 0.032, 0, 7); c.fill();
      c.fillStyle = '#fff'; c.beginPath(); c.arc(hx - s * 0.06, hy - s * 0.012, s * 0.011, 0, 7); c.arc(hx + s * 0.08, hy - s * 0.012, s * 0.011, 0, 7); c.fill();
    } else {
      c.beginPath(); c.arc(hx - s * 0.07, hy - s * 0.01, s * 0.04, 0.2, Math.PI - 0.2); c.stroke();
      c.beginPath(); c.arc(hx + s * 0.07, hy - s * 0.01, s * 0.04, 0.2, Math.PI - 0.2); c.stroke();
    }
    c.fillStyle = '#ff8fa3'; c.beginPath(); c.moveTo(hx - s * 0.02, hy + s * 0.045); c.lineTo(hx + s * 0.02, hy + s * 0.045); c.lineTo(hx, hy + s * 0.07); c.fill();
    c.fillStyle = 'rgba(255,140,160,.45)';
    c.beginPath(); c.ellipse(hx - s * 0.12, hy + s * 0.06, s * 0.035, s * 0.02, 0, 0, 7); c.ellipse(hx + s * 0.12, hy + s * 0.06, s * 0.035, s * 0.02, 0, 0, 7); c.fill();
    // paws
    c.fillStyle = k[3] || k[0]; c.beginPath(); c.ellipse(hx - s * 0.04, hy + s * 0.16, s * 0.06, s * 0.035, 0, 0, 7); c.ellipse(hx + s * 0.08, hy + s * 0.16, s * 0.06, s * 0.035, 0, 0, 7); c.fill();
    c.restore();
    // z's
    if (awake < 0.5) {
      var ph = (t * 0.5 + kind * 0.37) % 1;
      c.save(); c.globalAlpha = Math.sin(ph * Math.PI) * 0.85; c.fillStyle = '#6a5a8c';
      c.font = 'bold ' + (s * (0.16 + ph * 0.1)) + 'px "Trebuchet MS",sans-serif'; c.textAlign = 'center';
      c.fillText('z', x + s * (0.62 + ph * 0.18), y + s * (0.3 - ph * 0.28)); c.restore();
    }
  }

  // Cosy room background: wallpaper, window with night/sun, wooden floor.
  function room(c, W, H, roomIx, t) {
    var walls = [['#ffe9d6', '#ffd9c0'], ['#e6efe0', '#d4e4cc'], ['#fff1cf', '#ffe2a8']];
    var wl = walls[roomIx % 3];
    var g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, wl[0]); g.addColorStop(1, wl[1]);
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    // wallpaper dots
    var u = Math.max(W, H) / 22;
    c.fillStyle = 'rgba(255,255,255,.55)';
    for (var yy = 0; yy < H * 0.8; yy += u) for (var xx = ((yy / u) % 2) * u / 2; xx < W; xx += u) { c.beginPath(); c.arc(xx, yy, u * 0.09, 0, 7); c.fill(); }
    // floor
    var fy = H * 0.84;
    var fg = c.createLinearGradient(0, fy, 0, H); fg.addColorStop(0, '#c9875a'); fg.addColorStop(1, '#a86a42');
    c.fillStyle = fg; c.fillRect(0, fy, W, H - fy);
    c.strokeStyle = 'rgba(90,50,30,.25)'; c.lineWidth = 2;
    for (var px = 0; px < W; px += u * 2.2) { c.beginPath(); c.moveTo(px, fy); c.lineTo(px - u, H); c.stroke(); }
    c.fillStyle = '#e8b98e'; c.fillRect(0, fy - 6, W, 8);
  }

  root.CatArt = { COL: COL, CATS: CATS, rr: rr, cushion: cushion, box: box, cat: cat, room: room };
})(this);
