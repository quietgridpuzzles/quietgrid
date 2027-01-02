/* Lumi Slide art: hand-coded vector drawings shared by game and cover. */
(function (root) {
  'use strict';
  var TAU = Math.PI * 2;
  function hash(n) { n = (n ^ 61) ^ (n >>> 16); n = n + (n << 3); n = n ^ (n >>> 4); n = Math.imul(n, 0x27d4eb2d); return ((n ^ (n >>> 15)) >>> 0) / 4294967296; }

  // Lumi: a warm little ember spirit. o: {look:[dx,dy], mood, t, sq:[sx,sy]}
  function lumi(cx, x, y, r, o) {
    o = o || {}; var t = o.t || 0, look = o.look || [0, 0.3], mood = o.mood || 'idle', sq = o.sq || [1, 1];
    cx.save(); cx.translate(x, y); cx.scale(sq[0], sq[1]);
    // soft shadow
    cx.fillStyle = 'rgba(60,30,40,.28)'; cx.beginPath(); cx.ellipse(0, r * 0.92, r * 0.8, r * 0.2, 0, 0, TAU); cx.fill();
    // flame hair: three licking tongues
    var fl = Math.sin(t * 9) * 0.08 + Math.sin(t * 13.7) * 0.05;
    [[-0.38, 0.95, -0.55], [0.02, 1.35, -0.1], [0.4, 1.0, 0.45]].forEach(function (f, i) {
      var w2 = Math.sin(t * (8 + i * 3) + i) * 0.07;
      cx.save(); cx.translate(r * f[0], -r * 0.55); cx.rotate(f[2] + fl + w2 - look[0] * 0.25);
      var fg = cx.createLinearGradient(0, -r * f[1], 0, r * 0.25); fg.addColorStop(0, '#fff3b0'); fg.addColorStop(0.45, '#ffb032'); fg.addColorStop(1, '#ff6a1f');
      cx.fillStyle = fg; cx.beginPath(); cx.moveTo(0, -r * (f[1] + w2));
      cx.bezierCurveTo(r * 0.46, -r * f[1] * 0.35, r * 0.4, r * 0.2, 0, r * 0.3);
      cx.bezierCurveTo(-r * 0.4, r * 0.2, -r * 0.36, -r * f[1] * 0.3, 0, -r * (f[1] + w2)); cx.fill();
      cx.restore();
    });
    // body
    var b = cx.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.05, 0, 0, r * 1.05);
    b.addColorStop(0, '#fffbe0'); b.addColorStop(0.4, '#ffd45a'); b.addColorStop(0.8, '#ffa22e'); b.addColorStop(1, '#f07a1c');
    cx.fillStyle = b; cx.beginPath(); cx.arc(0, 0, r, 0, TAU); cx.fill();
    cx.strokeStyle = '#b8521e'; cx.lineWidth = Math.max(1.5, r * 0.075); cx.stroke();
    // rim light (cool, from the ice)
    cx.strokeStyle = 'rgba(170,230,255,.55)'; cx.lineWidth = r * 0.06; cx.beginPath(); cx.arc(0, 0, r * 0.9, 0.3, 1.5); cx.stroke();
    cx.fillStyle = 'rgba(255,255,255,.85)'; cx.beginPath(); cx.ellipse(-r * 0.4, -r * 0.48, r * 0.2, r * 0.11, -0.6, 0, TAU); cx.fill();
    var ex = look[0] * r * 0.18, ey = look[1] * r * 0.14;
    var blink = mood !== 'happy' && (t % 3.4) < 0.11 ? 0.15 : 1;
    // eyes
    [-1, 1].forEach(function (s) {
      var px = s * r * 0.3 + ex, py = -r * 0.06 + ey;
      if (mood === 'happy') {
        cx.strokeStyle = '#3a1d1a'; cx.lineWidth = r * 0.09; cx.lineCap = 'round';
        cx.beginPath(); cx.arc(px, py + r * 0.06, r * 0.12, Math.PI * 1.1, Math.PI * 1.9); cx.stroke();
      } else {
        cx.fillStyle = '#3a1d1a'; cx.beginPath(); cx.ellipse(px, py, r * 0.13, r * 0.18 * blink * (mood === 'ouch' ? 0.5 : 1), 0, 0, TAU); cx.fill();
        if (blink > 0.5) { cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(px - r * 0.04, py - r * 0.07, r * 0.05, 0, TAU); cx.fill(); cx.beginPath(); cx.arc(px + r * 0.04, py + r * 0.05, r * 0.025, 0, TAU); cx.fill(); }
      }
      cx.fillStyle = 'rgba(255,95,120,.45)'; cx.beginPath(); cx.ellipse(s * r * 0.55 + ex * 0.6, r * 0.2 + ey, r * 0.13, r * 0.08, 0, 0, TAU); cx.fill();
    });
    // mouth
    var mx = ex * 0.8, my = r * 0.24 + ey;
    cx.fillStyle = '#3a1d1a'; cx.strokeStyle = '#3a1d1a'; cx.lineWidth = r * 0.07; cx.lineCap = 'round';
    if (mood === 'slide') { cx.beginPath(); cx.ellipse(mx, my + r * 0.02, r * 0.08, r * 0.1, 0, 0, TAU); cx.fill(); }
    else if (mood === 'happy') { cx.beginPath(); cx.moveTo(mx - r * 0.2, my - r * 0.03); cx.quadraticCurveTo(mx, my + r * 0.36, mx + r * 0.2, my - r * 0.03); cx.closePath(); cx.fill();
      cx.fillStyle = '#ff6f8e'; cx.beginPath(); cx.ellipse(mx, my + r * 0.12, r * 0.08, r * 0.05, 0, 0, TAU); cx.fill(); }
    else if (mood === 'ouch') { cx.beginPath(); cx.moveTo(mx - r * 0.12, my + r * 0.04); cx.lineTo(mx - r * 0.04, my - r * 0.02); cx.lineTo(mx + r * 0.04, my + r * 0.04); cx.lineTo(mx + r * 0.12, my - r * 0.02); cx.stroke(); }
    else { cx.beginPath(); cx.arc(mx, my - r * 0.06, r * 0.13, 0.25, Math.PI - 0.25); cx.stroke(); }
    cx.restore();
  }

  // A cluster of warm, rounded boulders with snow caps. (x,y) = tile top-left.
  function rock(cx, x, y, S, seed) {
    var h1 = hash(seed * 7 + 1), h2 = hash(seed * 13 + 5), flip = h1 > 0.5 ? 1 : -1;
    cx.fillStyle = 'rgba(30,25,45,.3)'; cx.beginPath(); cx.ellipse(x + S * 0.52, y + S * 0.8, S * 0.44, S * 0.13, 0, 0, TAU); cx.fill();
    function stone(px, py, w, h, tone) {
      var g = cx.createRadialGradient(px - w * 0.3, py - h * 0.45, w * 0.05, px, py, w * 1.1);
      g.addColorStop(0, tone[0]); g.addColorStop(0.6, tone[1]); g.addColorStop(1, tone[2]);
      cx.fillStyle = g; cx.beginPath();
      cx.moveTo(px - w, py + h * 0.35);
      cx.bezierCurveTo(px - w * 1.05, py - h * 0.5, px - w * 0.45, py - h * 1.05, px + w * 0.1, py - h);
      cx.bezierCurveTo(px + w * 0.7, py - h * 0.95, px + w * 1.05, py - h * 0.35, px + w, py + h * 0.3);
      cx.quadraticCurveTo(px, py + h * 0.62, px - w, py + h * 0.35); cx.closePath(); cx.fill();
      cx.strokeStyle = '#4d3f3a'; cx.lineWidth = Math.max(1.2, S * 0.03); cx.stroke();
      // speckles
      cx.fillStyle = 'rgba(70,55,50,.45)';
      for (var i = 0; i < 4; i++) { var a = hash(seed * 31 + i * 17 + w | 0) * TAU, d = hash(seed * 11 + i * 5) * 0.55;
        cx.beginPath(); cx.arc(px + Math.cos(a) * w * d, py + Math.sin(a) * h * d * 0.5, S * 0.018, 0, TAU); cx.fill(); }
      // snow cap
      cx.fillStyle = '#fbfdff'; cx.beginPath();
      cx.moveTo(px - w * 0.78, py - h * 0.42);
      cx.bezierCurveTo(px - w * 0.55, py - h * 1.15, px + w * 0.6, py - h * 1.18, px + w * 0.86, py - h * 0.36);
      cx.quadraticCurveTo(px + w * 0.6, py - h * 0.14, px + w * 0.35, py - h * 0.3);
      cx.quadraticCurveTo(px + w * 0.1, py - h * 0.1, px - w * 0.15, py - h * 0.3);
      cx.quadraticCurveTo(px - w * 0.5, py - h * 0.12, px - w * 0.84, py - h * 0.36); cx.fill();
      cx.fillStyle = 'rgba(170,200,235,.5)'; cx.beginPath(); cx.ellipse(px + w * 0.25, py - h * 0.5, w * 0.25, h * 0.06, 0, 0, TAU); cx.fill();
    }
    stone(x + S * (0.48 - flip * 0.06), y + S * 0.6, S * (0.38 + h2 * 0.05), S * 0.54, ['#9b8573', '#6a5649', '#3f322c']);
    stone(x + S * (0.5 + flip * 0.28), y + S * 0.74, S * 0.17, S * 0.2, ['#93806f', '#634f43', '#3b2f29']);
  }

  // Lantern on a wooden post: the exit. (cx0, cy0) = tile centre.
  function lantern(cx, x, y, S, lit, left, t) {
    var py = y + S * 0.38;
    cx.fillStyle = 'rgba(30,25,45,.3)'; cx.beginPath(); cx.ellipse(x, py, S * 0.22, S * 0.07, 0, 0, TAU); cx.fill();
    cx.fillStyle = '#6e4529'; cx.fillRect(x - S * 0.045, y - S * 0.1, S * 0.09, S * 0.48);
    cx.fillStyle = '#8c5a37'; cx.fillRect(x - S * 0.045, y - S * 0.1, S * 0.03, S * 0.48);
    var lx = x, ly = y - S * 0.22, w = S * 0.46, h = S * 0.5;
    if (lit) {
      var g = cx.createRadialGradient(lx, ly, 0, lx, ly, S * 0.9); g.addColorStop(0, 'rgba(255,200,100,.55)'); g.addColorStop(1, 'rgba(255,200,100,0)');
      cx.fillStyle = g; cx.beginPath(); cx.arc(lx, ly, S * 0.9, 0, TAU); cx.fill();
    }
    cx.fillStyle = '#3b2a26'; cx.beginPath(); cx.moveTo(lx - w * 0.62, ly - h * 0.42); cx.lineTo(lx, ly - h * 0.78); cx.lineTo(lx + w * 0.62, ly - h * 0.42); cx.closePath(); cx.fill();
    cx.fillStyle = lit ? '#ffd27a' : '#46506a';
    cx.fillRect(lx - w / 2, ly - h * 0.42, w, h * 0.8);
    if (lit) {
      var fl = Math.sin(t * 10) * 0.08;
      cx.fillStyle = '#fff3c4'; cx.beginPath(); cx.moveTo(lx, ly - h * (0.3 + fl)); cx.quadraticCurveTo(lx + w * 0.2, ly, lx, ly + h * 0.15); cx.quadraticCurveTo(lx - w * 0.2, ly, lx, ly - h * (0.3 + fl)); cx.fill();
    } else {
      cx.fillStyle = '#c9d4ee'; cx.font = 'bold ' + Math.round(S * 0.26) + 'px "Trebuchet MS",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle';
      cx.fillText(String(left), lx, ly - h * 0.02);
    }
    cx.strokeStyle = '#3b2a26'; cx.lineWidth = Math.max(1.5, S * 0.035); cx.strokeRect(lx - w / 2, ly - h * 0.42, w, h * 0.8);
    cx.beginPath(); cx.moveTo(lx, ly - h * 0.42); cx.lineTo(lx, ly + h * 0.38); cx.stroke();
    cx.fillStyle = '#3b2a26'; cx.fillRect(lx - w * 0.6, ly + h * 0.36, w * 1.2, h * 0.1);
  }

  root.LumiArt = { lumi: lumi, rock: rock, lantern: lantern, hash: hash };
})(this);
