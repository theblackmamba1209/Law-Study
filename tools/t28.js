// Welcome page, written context on every provision, case marks, reading size, week strip, case errata.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const errs = []; const U = 'http://localhost:8811/';
  for (const [w, tag] of [[390, 'm'], [1280, 'd']]) {
    const pg = await b.newPage({ viewport: { width: w, height: 900 } });
    pg.on('pageerror', e => errs.push(tag + ' ' + e.message));
    await pg.goto(U, { waitUntil: 'networkidle' }); await pg.evaluate(() => localStorage.clear()); await pg.reload({ waitUntil: 'networkidle' }); await pg.waitForTimeout(600);
    const ev = f => pg.evaluate(f);
    const go = async h => { await pg.goto(U + h, { waitUntil: 'networkidle' }); await pg.waitForTimeout(700); };
    // a first visit with no hash opens on the welcome page
    let r = await ev(() => ({ h1: document.querySelector('.wl-hero h1')?.textContent, ledger: [...document.querySelectorAll('.wl-ledger b')].map(x => x.textContent), steps: document.querySelectorAll('.wl-steps > li').length,
      fields: document.querySelectorAll('.wl-fields li').length, links: [...document.querySelectorAll('.wl a[href]')].map(a => a.getAttribute('href')), blanks: document.querySelectorAll('.cz').length,
      over: document.documentElement.scrollWidth > innerWidth + 1, svg: !!document.querySelector('.wl-house svg') }));
    console.log(tag, 'welcome', JSON.stringify({ h1: r.h1, ledger: r.ledger, steps: r.steps, fields: r.fields, blanks: r.blanks }));
    if (!/by heart/.test(r.h1 || '') || r.ledger[0] !== '13,094' || r.ledger[1] !== '25,223' || r.steps !== 4 || r.fields !== 8 || r.blanks !== 3 || !r.svg) errs.push(tag + ' welcome page content');
    if (r.over) errs.push(tag + ' welcome page scrolls sideways');
    for (const h of ['#/shifts', '#/govern', '#/enforce', '#/laws', '#/treaties', '#/syllabus/recent', '#/about', '#/lesson/read-provision']) if (!r.links.includes(h)) errs.push(tag + ' welcome missing link ' + h);
    // the recall blanks reveal the words
    for (let i = 0; i < 3; i++) await pg.click('.cz:not(.on)');
    r = await ev(() => ({ t: document.querySelector('.wl-cloze').textContent, n: document.querySelector('#czn').textContent }));
    if (!/deprived of life, liberty, or property without due process of law, nor shall any person be denied the equal protection of the laws/.test(r.t) || !/active recall/.test(r.n)) errs.push(tag + ' cloze reveal');
    // an explicit #/ is always Today; after starting, a bare URL is Today as well
    await go('#/'); r = await ev(() => ({ next: !!document.querySelector('.next h1'), week: document.querySelectorAll('.week .wd').length, wl: !!document.querySelector('.wl') }));
    if (!r.next || r.week !== 7 || r.wl) errs.push(tag + ' Today page');
    await go('#/welcome'); await pg.click('.wl-go'); await pg.waitForTimeout(600);
    await pg.goto(U, { waitUntil: 'networkidle' }); await pg.waitForTimeout(600);
    if (!(await ev(() => !!document.querySelector('.next h1')))) errs.push(tag + ' returning visitor should see Today');
    // a standard clause gets its explanation
    await go('#/p/lgc/section-536');
    r = await ev(() => ({ chip: document.querySelector('.plain .chip')?.textContent, txt: document.querySelector('.plain .explain')?.textContent, traps: document.querySelectorAll('.plain .traps li').length }));
    if (!/kind of clause: effectivity/.test(r.chip || '') || !/when the law starts to bind/.test(r.txt || '') || r.traps < 2) errs.push(tag + ' clause explanation ' + JSON.stringify(r));
    // any other provision without its own note shows where it sits and what its law does
    await go('#/p/lgc/section-444');
    r = await ev(() => ({ h: [...document.querySelectorAll('.panel h3')].map(x => x.textContent), ov: document.querySelector('.plain .ovw .explain')?.textContent }));
    if (!r.h.includes('Where this provision sits') || !/Republic Act No. 7160/.test(r.ov || '')) errs.push(tag + ' law context on provision');
    // a provision with its own note keeps it, with no fallback card
    await go('#/p/rpc/article-248');
    r = await ev(() => ({ own: [...document.querySelectorAll('.plain .chip')].map(x => x.textContent), sits: [...document.querySelectorAll('.panel h3')].some(x => x.textContent === 'Where this provision sits') }));
    if (!r.own.includes('Written for this provision') || r.sits) errs.push(tag + ' own note');
    // every code page opens with the overview
    for (const c of ['ra9262', 'civil', 'admincode', 'remotenot']) { await go('#/code/' + c); if (!(await ev(() => (document.querySelector('.ovw .explain')?.textContent || '').length > 80))) errs.push(tag + ' overview missing on ' + c); }
    // a case that the Court later changed is marked wherever it is listed
    await go('#/p/family/article-36'); await pg.click('[data-tab="cases"]').catch(() => {}); await pg.waitForTimeout(400);
    r = await ev(() => [...document.querySelectorAll('a.shmark')].map(a => a.textContent + '|' + a.getAttribute('href')));
    console.log(tag, 'marks on FC 36', r.length, r.slice(0, 3).join(' ; '));
    if (!r.some(x => /#\/shifts\/psych-incapacity/.test(x))) errs.push(tag + ' no shift mark on Family Code Art. 36 cases');
    // reading size
    await pg.click('#aa'); await pg.click('#aapanel button[data-v="1.25"]'); await pg.waitForTimeout(200);
    r = await ev(() => ({ fs: parseFloat(getComputedStyle(document.documentElement).fontSize), saved: JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k => /sinag|codal/i.test(k)) || '') || '{}').settings?.tz }));
    if (Math.abs(r.fs - 20) > 0.6) errs.push(tag + ' text size not applied: ' + r.fs);
    await pg.reload({ waitUntil: 'networkidle' }); await pg.waitForTimeout(700);
    if (Math.abs((await ev(() => parseFloat(getComputedStyle(document.documentElement).fontSize))) - 20) > 0.6) errs.push(tag + ' text size not kept after reload');
    if (await ev(() => document.documentElement.scrollWidth > innerWidth + 1)) errs.push(tag + ' larger text makes the page scroll sideways');
    await pg.close();
  }
  await b.close();
  // data checks
  const D = '/home/claude/site/data/';
  const ov = JSON.parse(fs.readFileSync(D + 'overviews.json', 'utf8')); const cat = JSON.parse(fs.readFileSync(D + 'catalog.json', 'utf8'));
  for (const c of cat.codes) if (!ov.codes[c.id] || ov.codes[c.id].x.length < 80 || !ov.codes[c.id].k.length) errs.push('no overview for ' + c.id);
  if (!cat.ohash) errs.push('catalog has no ohash');
  const pol = JSON.parse(fs.readFileSync(D + 'cases/const1987.json', 'utf8')); const all = JSON.stringify(pol) + fs.readFileSync(D + 'syllabus.json', 'utf8') + fs.readFileSync(D + 'cases/civil.json', 'utf8');
  for (const bad of ['Jational', 'Brancisco', 'Epralinag', 'Mufioz', 'Bjercito', 'Pge-Llamanzares', 'S8People', 'GR 2015728', 'GR 20481,', '123 SCRA 99 [1933]', '150 SCRA 353 [1587]', 'Republlic', 'Equitorial'])
    if (all.includes(bad)) errs.push('case list still has ' + bad);
  const pr = JSON.parse(fs.readFileSync(D + 'proofreading.json', 'utf8'));
  const cm = pr.errata.filter(e => e.code === 'cases'); if (cm.length < 150 || cm.some(e => !e.applied)) errs.push('case errata log: ' + cm.length + ' entries, unapplied ' + cm.filter(e => !e.applied).length);
  const rec = fs.readFileSync(D + 'recent.json', 'utf8'); if (/SinghConcurring|v\. v\. |Petitioner,"/.test(rec)) errs.push('recent rulings still carry a garbled entry');
  console.log(errs.length ? 'FAIL\n' + errs.join('\n') : 'NO ERRORS');
})();
