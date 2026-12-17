// Render 1000x1500 Pinterest/social images for the main puzzle pages from the built site.
// Usage: node tools/pins.js <base_url_of_local_server> <outdir> <manifest.json>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, outdir, manifestPath] = process.argv.slice(2);
  const pages = JSON.parse(fs.readFileSync(manifestPath));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 1500 } });
  for (const pg of pages) {
    await p.goto(base + pg.path);
    const ok = await p.evaluate((pg) => {
      const pz = document.querySelector('.puzzle') || document.querySelector('main');  // guide pages have no .puzzle
      if (!pz) return false;
      const el = pz.querySelector('table.sudoku, table.lgrid, table.ws, svg.maze, .fut, table.sky, table.nono, .crypto, table.kak, ol.scr, svg.diagram');
      if (!el) return false;
      const clone = el.cloneNode(true);
      document.body.innerHTML = '';
      document.body.style.margin = '0';
      const w = document.createElement('div');
      w.style.cssText = 'width:1000px;height:1500px;background:#fbf8f2;display:flex;flex-direction:column;font-family:system-ui,sans-serif;overflow:hidden';
      w.innerHTML = `<div style="background:#24575f;color:#fff;padding:46px 50px 38px;text-align:center">
        <div style="font-size:${pg.headline.length > 28 ? 64 : 76}px;font-weight:800;line-height:1.08">${pg.headline}</div>
        <div style="font-size:34px;color:#f3d27a;font-weight:700;margin-top:16px">${pg.sub}</div></div>
        <div id="pv" style="flex:1;display:flex;align-items:center;justify-content:center;padding:30px;overflow:hidden"></div>
        <div style="background:#24575f;color:#fff;text-align:center;padding:26px;font-size:34px;font-weight:700">Free printable · answers included<div style="font-size:24px;font-weight:500;color:#cfe3e0;margin-top:6px">Quiet Grid Puzzles</div></div>`;
      document.body.appendChild(w);
      const pv = w.querySelector('#pv'); pv.appendChild(clone);
      clone.querySelectorAll('input').forEach(i => { const e = document.createElement('em'); i.replaceWith(e); });
      if (clone.matches('.crypto, ol.scr')) { clone.style.width = clone.matches('.crypto') ? '390px' : '520px'; }
      // scale preview to fit
      const r = clone.getBoundingClientRect(); const box = pv.getBoundingClientRect();
      const s = Math.min((box.width - 140) / r.width, (box.height - 120) / r.height, 2.2);
      clone.style.transform = `scale(${s})`; clone.style.transformOrigin = 'center center';
      return true;
    }, pg);
    if (!ok) { console.log('skip', pg.path); continue; }
    await p.screenshot({ path: `${outdir}/${pg.slug}.png` });
    console.log('pin', pg.slug);
  }
  await b.close();
})();
