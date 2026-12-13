const { chromium } = require('playwright');
(async () => { const b = await chromium.launch();
  const jobs = [['landscape-1920x1080', 1920, 1080, 'img=cover-ai.png&pos=center 80%25&top=21&fs=8'],
                ['portrait-800x1200', 800, 1200, 'img=cover-ai.png&pos=40%25 50%25&top=10&fs=17'],
                ['square-800x800', 800, 800, 'img=cover-ai.png&pos=center 30%25&top=31&fs=15']];
  for (const [n, w, h, q] of jobs) { const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto('http://localhost:8765/tools/cover/ai-cover.html?' + q); await p.waitForTimeout(600);
    await p.screenshot({ path: '/tmp/c3-' + n + '.png' }); await p.close(); }
  await b.close(); })();
