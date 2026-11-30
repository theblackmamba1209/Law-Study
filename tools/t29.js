// Case digests written from the decision text: data shape, syllabus hooks, provision page, digest pages.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const errs = []; const U = 'http://localhost:8811/'; const D = '/home/claude/site/data/';
  const dg = JSON.parse(fs.readFileSync(D + 'digests.json', 'utf8')); const cat = JSON.parse(fs.readFileSync(D + 'catalog.json', 'utf8'));
  const keys = Object.keys(dg.d);
  if (keys.length < 30 || cat.digests !== keys.length || !cat.dghash) errs.push('digest count or catalog hash');
  for (const [k, d] of Object.entries(dg.d)) {
    for (const f of ['n', 'c', 'b', 'q', 'f', 'h', 'doc', 'note']) if (!d[f] || d[f].length < (f === 'n' ? 6 : 12)) errs.push(k + ' missing ' + f);
    if (!Array.isArray(d.r) || d.r.length < 2) errs.push(k + ' reasoning');
    if (!['full', 'parts'].includes(d.v)) errs.push(k + ' verification mark');
    if (!/\?$/.test(d.q)) errs.push(k + ' question does not end in ?');
    if (d.f.split(' ').length < 40 || d.note.split(' ').length < 25) errs.push(k + ' too thin');
    const all = [d.q, d.f, d.h, d.doc, d.note, ...d.r].join(' ');
    if (/  |\s[,.;]| ,|—|\bteh\b|\b(\w+) \1\b/.test(all.replace(/\b(that that|had had)\b/g, ''))) errs.push(k + ' typography: ' + (all.match(/  |\s[,.;]|—|\b(\w+) \1\b/) || [''])[0]);
    const num = k.replace(/\D/g, ''); if (!d.c.includes(num)) errs.push(k + ' citation does not carry its docket number');
  }
  // every digest's docket, date, division and ponente must agree with the header of the decision it was written from, and its prose must be clean
  try { const out = require('child_process').execFileSync('python3', ['-I', __dirname + '/proof_digests.py'], { encoding: 'utf8' }); if (!/ 0 points to look at/.test(out)) errs.push('proofreading: ' + out.split('\n').slice(0, 6).join(' | ')); } catch (e) { errs.push('proofreading could not run: ' + e.message.slice(0, 120)); }
  if (!Object.values(dg.by).every(k => dg.d[k])) errs.push('a syllabus entry points at a missing digest');
  if (keys.some(k => !Object.values(dg.by).includes(k))) errs.push('a digest is not attached to any syllabus entry');
  const syl = fs.readFileSync(D + 'syllabus.json', 'utf8'), SY = JSON.parse(syl);
  const cl2n = SY.courses.find(c => c.id === 'cl2').items.filter(i => i.t === 'c').length;
  if (!dg.stats.cl2 || dg.stats.cl2.done < 30 || dg.stats.cl2.total !== cl2n || cl2n < 1990) errs.push('cl2 stats ' + JSON.stringify(dg.stats.cl2) + ' vs ' + cl2n);
  // a case citation must never be filed as the topic of the cases under it (the syllabus parser once read "SJS v. DDB 570 SCRA 410" as a heading)
  for (const c of SY.courses) for (const i of c.items) if (i.t === 'c' && /[\w.]\s+[vV]s?\.?\s+[A-Z]/.test(i.topic || '') && !/^\d|^Rule/.test(i.topic || '')) { errs.push(c.id + ' case filed under a case name: ' + i.n + ' / ' + i.topic); break; }
  // coherence: syllabus order covers every digest, cross-references resolve, threads are well formed
  for (const [c, ks] of Object.entries(dg.o || {})) if (ks.some(k => !dg.d[k] || !(dg.tp[k] || {}).hasOwnProperty(c))) errs.push('order/topic for ' + c);
  if (keys.some(k => !Object.values(dg.o || {}).some(ks => ks.includes(k)))) errs.push('a digest is missing from every syllabus order');
  for (const [k, v] of Object.entries(dg.x || {})) for (const [nm, kk] of v) if (!dg.d[kk] || kk === k || ![dg.d[k].q, dg.d[k].f, dg.d[k].h, dg.d[k].doc, dg.d[k].note, ...dg.d[k].r].join(' ').includes(nm)) errs.push('cross-reference ' + k + ' -> ' + nm);
  if (!dg.th || dg.th.length < 10) errs.push('threads missing');
  const thc = Object.fromEntries((dg.th || []).map(t => [t.id, t.c]));
  if (!dg.br || dg.br.length < 6 || !dg.ov || dg.ov.length < 2) errs.push('course bridges or overview missing');
  for (const x of dg.br || []) if (!thc[x.a] || !thc[x.b] || thc[x.a] === thc[x.b] || x.why.length < 60) errs.push('bridge ' + x.a + '/' + x.b);
  // every course with digests is joined to every other course by at least one bridge
  const cs = Object.keys(dg.stats); for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) if (!(dg.br || []).some(x => [thc[x.a], thc[x.b]].sort().join() === [cs[i], cs[j]].sort().join())) errs.push('no bridge between ' + cs[i] + ' and ' + cs[j]);
  for (const t of dg.th || []) { if (!t.id || !t.title || t.keys.length < 2 || t.keys.some(k => !dg.d[k]) || t.text.length < 2 || !/\?$/.test(t.ask) || t.approach.length < 40) errs.push('thread ' + t.id); }
  for (const bad of ['Mison v. Gallegas', 'G.R. No. 220598, July 21, 2016', 'GR 181881, October 8, 2011']) if (syl.includes(bad)) errs.push('syllabus still has ' + bad);
  for (const [w, tag] of [[390, 'm'], [1280, 'd']]) {
    const pg = await b.newPage({ viewport: { width: w, height: 900 } });
    pg.on('pageerror', e => errs.push(tag + ' ' + e.message));
    const go = async h => { await pg.goto(U + h, { waitUntil: 'networkidle' }); await pg.waitForTimeout(800); };
    const ev = f => pg.evaluate(f);
    await go('#/syllabus');
    let r = await ev(() => ({ card: [...document.querySelectorAll('a.codecard')].find(a => a.getAttribute('href') === '#/digests')?.textContent, cl2: [...document.querySelectorAll('a.codecard')].find(a => a.getAttribute('href') === '#/syllabus/cl2')?.textContent }));
    if (!/Case digests/.test(r.card || '') || !/with a digest/.test(r.cl2 || '')) errs.push(tag + ' syllabus index cards');
    await go('#/syllabus/cl2');
    r = await ev(() => ({ note: document.querySelector('.note.blue')?.textContent, folds: document.querySelectorAll('.sy-c .dgst').length, has: document.querySelectorAll('.sy-c.has-dg').length, over: document.documentElement.scrollWidth > innerWidth + 1 }));
    console.log(tag, 'cl2', JSON.stringify(r).slice(0, 200));
    if (!new RegExp('of ' + cl2n.toLocaleString('en-US') + ' case entries have a digest').test(r.note || '') || r.folds < 30 || r.folds !== r.has) errs.push(tag + ' cl2 digest folds ' + r.folds);
    if (r.over) errs.push(tag + ' syllabus scrolls sideways');
    await pg.click('.sy-c .dgst > summary'); await pg.waitForTimeout(200);
    r = await ev(() => { const d = document.querySelector('.sy-c .dgst[open]'); return d && { labels: [...d.querySelectorAll('.dgx b')].map(x => x.textContent), steps: d.querySelectorAll('.d-s li').length, bench: d.querySelector('.d-b')?.textContent, wide: d.scrollWidth > d.clientWidth + 1 }; });
    if (!r || !/^The question\|Facts\|Held\|Reasoning\|Doctrine\|A judge’s note(\|Read with)?$/.test(r.labels.join('|')) || r.steps < 2 || !/Division|En Banc/.test(r.bench) || !/read in full|checked against the decision/.test(r.bench) || r.wide) errs.push(tag + ' digest fold content ' + JSON.stringify(r));
    await go('#/syllabus/cl2?only=digests');
    r = await ev(() => ({ n: document.querySelectorAll('.sy-c').length, plain: document.querySelectorAll('.sy-c:not(.has-dg)').length, chk: document.querySelector('#syd')?.checked }));
    if (r.n < 30 || r.plain || !r.chk) errs.push(tag + ' digests-only filter ' + JSON.stringify(r));
    await go('#/digests');
    r = await ev(() => ({ rows: document.querySelectorAll('a.dgrow').length, note: document.querySelector('.note.blue')?.textContent }));
    if (r.rows < keys.length || !/digests so far/.test(r.note || '')) errs.push(tag + ' digest index ' + JSON.stringify(r));
    r = await ev(() => ({ secs: [...document.querySelectorAll('.dgcourse')].map(s => s.dataset.c), topics: document.querySelectorAll('.dgtopic').length, th: document.querySelectorAll('a.thcard').length, first: document.querySelector('.dgcourse[data-c="crim1"] a.dgrow .cn')?.textContent, br: document.querySelectorAll('.bridge.card').length }));
    if (r.br !== dg.br.length || r.secs.join() !== Object.keys(dg.stats).join() || r.topics < 20 || r.th !== dg.th.length || r.first !== dg.d[dg.o.crim1[0]].n) errs.push(tag + ' digest index grouping ' + JSON.stringify(r));
    await pg.fill('#dgq', 'extradit'); await pg.waitForTimeout(150);
    r = await ev(() => ({ rows: [...document.querySelectorAll('a.dgrow')].filter(a => a.offsetParent).length, heads: [...document.querySelectorAll('.dgtopic')].filter(a => a.offsetParent).length })); if (r.rows < 2 || r.rows > 8 || r.heads < 1 || r.heads > r.rows) errs.push(tag + ' digest filter ' + JSON.stringify(r));
    await pg.fill('#dgq', ''); await pg.selectOption('#dgc', 'crim2'); await pg.waitForTimeout(150);
    r = await ev(() => ({ secs: [...document.querySelectorAll('.dgcourse')].filter(s => s.offsetParent).map(s => s.dataset.c), th: [...document.querySelectorAll('a.thcard')].filter(a => a.offsetParent).map(a => a.dataset.c) }));
    if (r.secs.join() !== 'crim2' || !r.th.length || r.th.some(c => c !== 'crim2')) errs.push(tag + ' course filter ' + JSON.stringify(r));
    r = await ev(() => [...document.querySelectorAll('.bridge.card')].filter(a => a.offsetParent).map(a => a.dataset.c));
    if (!r.length || r.some(c => !c.split(' ').includes('crim2'))) errs.push(tag + ' bridges under course filter ' + JSON.stringify(r));
    // a thread page: synthesis with links, the cases in order, and a problem with its approach folded
    const t0 = dg.th[0]; await go('#/thread/' + t0.id);
    r = await ev(() => ({ br: document.querySelectorAll('.thread .bridge').length, h1: document.querySelector('.thread h1')?.textContent, links: document.querySelectorAll('.thread > p a.dglink').length, items: document.querySelectorAll('.thlist li').length, ask: !!document.querySelector('.thask details:not([open])'), over: document.documentElement.scrollWidth > innerWidth + 1, nav: document.querySelectorAll('.btn.ghost').length }));
    if (r.br !== (dg.br || []).filter(x => x.a === t0.id || x.b === t0.id).length || r.h1 !== t0.title || r.links < t0.keys.length || r.items !== t0.keys.length || !r.ask || r.over || r.nav < 1) errs.push(tag + ' thread page ' + JSON.stringify(r));
    await go('#/thread/nope'); if (!(await ev(() => /not here/.test(document.querySelector('main').textContent)))) errs.push(tag + ' missing thread page');
    // inline links: Del Castillo's note names Nugas, and the page shows where it sits and its thread
    await go('#/digest/GR-169084');
    r = await ev(() => ({ inl: [...document.querySelectorAll('.d-n a.dglink')].map(a => a.getAttribute('href')), thr: [...document.querySelectorAll('.d-x a.dgthr')].map(a => a.getAttribute('href')), where: document.querySelector('.dgwhere')?.textContent || '', ord: /syllabus order: case \d+ of \d+/.test(document.querySelector('main').textContent) }));
    if (!r.inl.includes('#/digest/GR-172606') || !r.thr.includes('#/thread/unlawful-aggression') || !/Self Defense/i.test(r.where) || !r.ord) errs.push(tag + ' digest links ' + JSON.stringify(r));
    await go('#/digest/GR-211362');
    r = await ev(() => ({ h1: document.querySelector('.dgpage h1')?.textContent, parts: document.querySelectorAll('.dgpage .dgx > div').length, nav: document.querySelectorAll('.btn.ghost').length, assigned: document.querySelector('main')?.textContent.includes('Constitutional Law 2'), over: document.documentElement.scrollWidth > innerWidth + 1 }));
    if (!/Cudia/.test(r.h1 || '') || r.parts < 7 || r.nav < 1 || !r.assigned || r.over) errs.push(tag + ' digest page ' + JSON.stringify(r));
    await go('#/digest/nope'); if (!(await ev(() => /not here/.test(document.querySelector('main').textContent)))) errs.push(tag + ' missing digest page');
    // a provision page carries the digest beside the assigned case
    await go('#/p/const1987/art-iii-sec-1'); await pg.click('[data-tab="cases"]').catch(() => {}); await pg.waitForTimeout(500);
    r = await ev(() => ({ folds: document.querySelectorAll('.panel .dgst').length, tabs: [...document.querySelectorAll('[data-tab]')].map(x => x.dataset.tab) }));
    console.log(tag, 'Art. III Sec. 1 folds', r.folds, r.tabs.join(','));
    if (r.folds < 15) errs.push(tag + ' provision page digest folds ' + r.folds);
    await go('#/about'); if (!(await ev(() => /full digest written after reading the decision/.test(document.querySelector('main').textContent)))) errs.push(tag + ' about page does not describe the digests');
    await pg.close();
  }
  await b.close();
  console.log(errs.length ? 'FAIL\n' + errs.join('\n') : 'NO ERRORS');
})();
