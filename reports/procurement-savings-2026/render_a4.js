const { chromium } = require('playwright');
// usage: node render_a4.js a4.html a4
(async () => {
  const [file, prefix] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto('file://' + process.cwd() + '/' + file); await p.evaluate(() => document.fonts.ready);
  const pgs = await p.$$('section.pg');
  for (let i = 0; i < pgs.length; i++) await pgs[i].screenshot({ path: `out/${prefix}-${i + 1}.png` });
  const ov = await p.evaluate(() => [...document.querySelectorAll('.pg')].map(pg => { const b = pg.querySelector('.bd,.cv-mid'); const kids = [...b.children]; const mx = Math.max(...kids.map(k => k.getBoundingClientRect().bottom)); return Math.round(mx - b.getBoundingClientRect().bottom); }));
  console.log('overflow px (<=0 ok)', ov);
  await p.pdf({ path: `out/${prefix}.pdf`, width: '210mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
  console.log('errors', errs); await b.close();
})();
