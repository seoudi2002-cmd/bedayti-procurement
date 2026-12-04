const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1587, height: 1123 }, deviceScaleFactor: +(process.argv[2]||1) });
  const errs = []; p.on('console', m => m.type()==='error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + process.cwd() + '/report.html'); await p.evaluate(() => document.fonts.ready);
  const pages = await p.$$('section.page');
  for (let i = 0; i < pages.length; i++) await pages[i].screenshot({ path: `out/page${i+1}${process.argv[2]==='2'?'@2x':''}.png` });
  // overflow check
  const ov = await p.evaluate(() => [...document.querySelectorAll('.page')].map(pg => { const b = pg.querySelector('.foot').getBoundingClientRect(), r = pg.getBoundingClientRect(); return Math.round(b.bottom - r.bottom); }));
  console.log('foot overflow px', ov, 'fonts', await p.evaluate(()=>[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+f.weight).join(',')));
  await p.pdf({ path: 'out/report-A3.pdf', width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
  console.log('errors', errs);
  await b.close();
})();
