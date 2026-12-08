const { chromium } = require('playwright');
// usage: node render.js file.html prefix [scale]
(async () => {
  const [file, prefix, sc] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1587, height: 1123 }, deviceScaleFactor: +(sc || 1) });
  const errs = []; p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + process.cwd() + '/' + file); await p.evaluate(() => document.fonts.ready);
  const pages = await p.$$('section.page');
  for (let i = 0; i < pages.length; i++) await pages[i].screenshot({ path: `out/${prefix}${i + 1}${sc === '2' ? '@2x' : ''}.png` });
  const ov = await p.evaluate(() => [...document.querySelectorAll('.page')].map(pg => { const b = pg.querySelector('.body'); const last = [...b.children].pop().getBoundingClientRect(); return Math.round(last.bottom - b.getBoundingClientRect().bottom); }));
  console.log('foot overflow px (must be <=0)', ov);
  await p.pdf({ path: `out/${prefix}.pdf`, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
  console.log('errors', errs);
  await b.close();
})();
