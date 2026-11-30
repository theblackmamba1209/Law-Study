// Back and forward: the two arrows, their enabled state, scroll position remembered per page, survival of a reload.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const errs = []; const U = 'http://localhost:8811/';
  for (const [w, tag] of [[390, 'm'], [1280, 'd']]) {
    const ctx = await b.newContext({ viewport: { width: w, height: 800 } }); const pg = await ctx.newPage();
    pg.on('pageerror', e => errs.push(tag + ' ' + e.message));
    const st = () => pg.evaluate(() => ({ h: location.hash, b: !document.querySelector('#nb').disabled, f: !document.querySelector('#nf').disabled, y: Math.round(scrollY), vis: (() => { const r = document.querySelector('#nb').getBoundingClientRect(); return r.width > 20 && r.top >= 0 && r.right <= innerWidth; })() }));
    const click = async sel => { await pg.click(sel); await pg.waitForTimeout(900); };
    const nav = async h => { await pg.evaluate(x => { location.hash = x; }, h); await pg.waitForTimeout(1100); };
    await pg.goto(U + '#/', { waitUntil: 'networkidle' }); await pg.waitForTimeout(700);
    let s = await st(); if (s.b || s.f || !s.vis) errs.push(tag + ' first page: arrows should be off and visible ' + JSON.stringify(s));
    await nav('#/syllabus/cl2'); await pg.evaluate(() => window.scrollTo(0, 2400)); await pg.waitForTimeout(400);
    s = await st(); if (!s.b || s.f) errs.push(tag + ' second page ' + JSON.stringify(s));
    await nav('#/digests'); await nav('#/digest/GR-153675');
    await click('#nb'); s = await st(); if (s.h !== '#/digests' || !s.b || !s.f) errs.push(tag + ' back 1 ' + JSON.stringify(s));
    await click('#nb'); s = await st(); if (s.h !== '#/syllabus/cl2' || Math.abs(s.y - 2400) > 30) errs.push(tag + ' back 2 should return to where the reader was ' + JSON.stringify(s));
    await click('#nf'); s = await st(); if (s.h !== '#/digests' || s.y !== 0) errs.push(tag + ' forward ' + JSON.stringify(s));
    await pg.reload({ waitUntil: 'networkidle' }); await pg.waitForTimeout(800);
    s = await st(); if (s.h !== '#/digests' || !s.b || !s.f) errs.push(tag + ' after reload ' + JSON.stringify(s));
    // a new page from the middle of the trail drops the forward entries
    await nav('#/about'); s = await st(); if (!s.b || s.f) errs.push(tag + ' new page after going back ' + JSON.stringify(s));
    // the search box rewrites the address without losing the place in the trail
    await nav('#/search?q=due+process'); await click('#nb'); s = await st(); if (s.h !== '#/about' || !s.f) errs.push(tag + ' back from search ' + JSON.stringify(s));
    await click('#nb'); await click('#nb'); await click('#nb'); await pg.waitForTimeout(300);
    s = await st(); if (s.h !== '#/' || s.b) errs.push(tag + ' back to the start ' + JSON.stringify(s));
    await click('#nb').catch(() => {}); s = await st(); if (!/^#\//.test(s.h)) errs.push(tag + ' the back arrow left the app');
    console.log(tag, 'trail ok', JSON.stringify(s));
    await ctx.close();
  }
  await b.close();
  console.log(errs.length ? 'FAIL\n' + errs.join('\n') : 'NO ERRORS');
})();
