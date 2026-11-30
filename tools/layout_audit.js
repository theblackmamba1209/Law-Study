// Layout audit: every kind of page, at phone, tablet and desktop widths.
// Reports sideways scrolling, elements that leave the screen, clipped text, overlapping siblings,
// content hidden under the fixed bars, and graphics whose labels leave their frame.
// usage: node layout_audit.js [widths=360,390,768,1280,1920] [per=3] [out=/tmp/layout.json]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const arg = k => (process.argv.slice(2).find(a => a.startsWith(k + '=')) || '').split('=')[1];
const WIDTHS = (arg('widths') || '360,390,768,1280,1920').split(',').map(Number);
const PER = +(arg('per') || 3), OUT = arg('out') || '/tmp/layout.json';
const STATE = arg('state') ? fs.readFileSync(arg('state'), 'utf8') : null, ONLY = arg('routes') ? arg('routes').split(',') : null;
const U = 'http://localhost:8811/';
const SEED = ['#/', '#/welcome', '#/map', '#/review', '#/syllabus', '#/progress', '#/search?q=due+process', '#/about', '#/digests', '#/digest/GR-211362', '#/digest/GR-203335',
  '#/syllabus/cl2?only=digests', '#/syllabus/crim1', '#/syllabus/recent', '#/shifts', '#/shifts/psych-incapacity', '#/enforce', '#/govern', '#/history', '#/treaties', '#/library', '#/laws',
  '#/p/const1987/art-iii-sec-1', '#/p/rpc/art-248', '#/p/civil/art-1156', '#/p/family/art-36', '#/p/admincode/book-iv-ch-3-sec-12', '#/code/const1987', '#/code/rpc', '#/code/nirc'];
const probe = () => {
  const vw = document.documentElement.clientWidth, out = [];
  const vis = e => { if (e.checkVisibility && !e.checkVisibility()) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.01; };
  const name = e => { let n = e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 3).join('.') : ''); const p = e.parentElement; if (p && p !== document.body) n = p.tagName.toLowerCase() + (p.className && typeof p.className === 'string' ? '.' + p.className.trim().split(/\s+/)[0] : '') + ' > ' + n; return n; };
  const scrolls = e => { for (let p = e.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/auto|scroll|hidden|clip/.test(s.overflowX) && p !== document.documentElement && p !== document.body) return true; if (s.position === 'fixed') return false; } return false; };
  if (document.documentElement.scrollWidth > vw + 1) out.push(['page-scrolls-sideways', 'html', document.documentElement.scrollWidth - vw]);
  const all = [...document.querySelectorAll('body *')].filter(e => !e.closest('svg') || e.tagName === 'svg');
  for (const e of all) {
    if (!vis(e)) continue; const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if ((r.right > vw + 1.5 || r.left < -1.5) && !scrolls(e) && s.position !== 'fixed' && !e.closest('.wl-hero,.rays,[aria-hidden="true"],.skip')) out.push(['leaves-screen', name(e), Math.round(Math.max(r.right - vw, -r.left))]);
    // text cut off by its own box
    if (e.childElementCount === 0 && e.textContent.trim() && /hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 2 && s.textOverflow !== 'ellipsis' && !s.webkitLineClamp.match(/\d/)) out.push(['text-clipped', name(e), e.scrollWidth - e.clientWidth, e.textContent.trim().slice(0, 40)]);
    // a child wider than its parent, where the parent neither scrolls nor clips
    const p = e.parentElement; if (p && p !== document.body) { const pr = p.getBoundingClientRect(), ps = getComputedStyle(p); if (r.width > pr.width + 2 && r.right > pr.right + 2 && !/auto|scroll|hidden|clip/.test(ps.overflowX) && s.position !== 'absolute' && s.position !== 'fixed' && !scrolls(e) && ps.display !== 'contents' && !e.closest('svg')) out.push(['wider-than-parent', name(e), Math.round(r.right - pr.right)]); }
    if (e.tagName === 'TABLE' && e.scrollWidth > vw && !scrolls(e)) out.push(['table-too-wide', name(e), e.scrollWidth - vw]);
  }
  // overlapping siblings in normal flow
  for (const p of document.querySelectorAll('body *')) {
    if (p.closest('svg') || p.childElementCount < 2 || p.childElementCount > 80) continue;
    const kids = [...p.children].filter(k => { if (!vis(k)) return false; const s = getComputedStyle(k); return !/absolute|fixed|sticky/.test(s.position) && s.float === 'none' && k.tagName !== 'BR' && !/^inline$|contents/.test(s.display); });
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
      const a = kids[i].getBoundingClientRect(), b = kids[j].getBoundingClientRect();
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 3 && oy > 3) { const sa = getComputedStyle(kids[i]), sb = getComputedStyle(kids[j]); if ((parseFloat(sa.marginTop) < -2 || parseFloat(sb.marginTop) < -2 || parseFloat(sb.marginLeft) < -2) && oy < 14) continue; out.push(['overlap', name(kids[i]) + '  ×  ' + name(kids[j]), Math.round(Math.min(ox, oy))]); }
    }
  }
  // text of one inline box running over the next inside buttons, chips, cards (labels wider than the control)
  for (const e of document.querySelectorAll('button, .chip, .btn, .tab, nav a, .meter, .cz')) { if (!vis(e) || e.closest('.stagepath')) continue; if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX === 'visible') out.push(['label-wider-than-control', name(e), e.scrollWidth - e.clientWidth, e.textContent.trim().slice(0, 30)]); if (e.scrollHeight > e.clientHeight + 3 && getComputedStyle(e).overflowY === 'hidden') out.push(['label-cut-vertically', name(e), e.scrollHeight - e.clientHeight, e.textContent.trim().slice(0, 30)]); }
  // graphics: text or shapes outside the frame
  for (const svg of document.querySelectorAll('svg')) {
    if (!vis(svg)) continue; const sr = svg.getBoundingClientRect(); const ps = svg.parentElement.getBoundingClientRect();
    if (sr.width > ps.width + 2 && !scrolls(svg)) out.push(['graphic-wider-than-frame', name(svg), Math.round(sr.width - ps.width)]);
    if (getComputedStyle(svg).overflow === 'visible') continue;
    for (const t of svg.querySelectorAll('text')) { const r = t.getBoundingClientRect(); if (r.width && (r.right > sr.right + 1.5 || r.left < sr.left - 1.5 || r.bottom > sr.bottom + 1.5 || r.top < sr.top - 1.5)) out.push(['graphic-label-outside', name(svg), Math.round(Math.max(r.right - sr.right, sr.left - r.left, r.bottom - sr.bottom, sr.top - r.top)), t.textContent.trim().slice(0, 30)]); }
    const ts = [...svg.querySelectorAll('text')].map(t => [t, t.getBoundingClientRect()]).filter(x => x[1].width);
    for (let i = 0; i < ts.length && ts.length < 60; i++) for (let j = i + 1; j < ts.length; j++) { const a = ts[i][1], b = ts[j][1]; const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (ox > 2 && oy > 2) out.push(['graphic-labels-overlap', name(svg), Math.round(Math.min(ox, oy)), ts[i][0].textContent.trim().slice(0, 18) + ' / ' + ts[j][0].textContent.trim().slice(0, 18)]); }
  }
  return out;
};
const bars = () => {  // at the very bottom of the page, is the last piece of content clear of the fixed bottom bar?
  const nav = [...document.querySelectorAll('body *')].filter(e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return s.position === 'fixed' && r.width > innerWidth * 0.6 && r.bottom >= innerHeight - 2 && r.height < 140 && r.height > 20 && s.display !== 'none'; })[0];
  if (!nav) return null; const top = nav.getBoundingClientRect().top; const m = document.querySelector('main'); if (!m) return null;
  let last = null, lb = -1e9; for (const e of m.querySelectorAll('*')) { if (e.childElementCount === 0 && e.textContent.trim()) { const r = e.getBoundingClientRect(); if (r.height > 0 && r.width > 0 && r.bottom > lb && getComputedStyle(e).visibility !== 'hidden' && (!e.checkVisibility || e.checkVisibility())) { lb = r.bottom; last = e; } } }
  if (!last) return null; const b = lb; return b > top + 1 ? ['hidden-under-bottom-bar', last.tagName.toLowerCase() + ': ' + last.textContent.trim().slice(0, 30), Math.round(b - top)] : null;
};
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  // 1. find the pages: crawl from the seeds, keep PER examples of each kind of address
  const ctx0 = await b.newContext({ viewport: { width: 1280, height: 900 } }); const p0 = await ctx0.newPage();
  const kind = h => h.replace(/^#\//, '').split('?')[0].split('/').slice(0, h.startsWith('#/p/') || h.startsWith('#/code/') ? 1 : 1)[0] + (h.includes('?') ? '?' + h.split('?')[1].split('=')[0] : '') + '/' + h.split('?')[0].split('/').length;
  const routes = new Map(); const counts = {}; const queue = [...SEED];
  const add = h => { if (routes.has(h)) return false; const k = kind(h); counts[k] = (counts[k] || 0) + 1; if (counts[k] > PER && !SEED.includes(h)) return false; routes.set(h, k); return true; };
  SEED.forEach(add);
  for (let i = 0; i < queue.length && i < 60; i++) {
    await p0.goto(U + queue[i], { waitUntil: 'networkidle' }).catch(() => {}); await p0.waitForTimeout(500);
    const links = await p0.evaluate(() => [...new Set([...document.querySelectorAll('a[href^="#/"]')].map(a => a.getAttribute('href')))]);
    for (const h of links) if (add(h)) queue.push(h);
  }
  await ctx0.close();
  const list = ONLY || [...routes.keys()]; console.log('pages:', list.length, 'kinds:', Object.keys(counts).length);
  const found = [];
  await Promise.all(WIDTHS.map(async w => {
    const ctx = await b.newContext({ viewport: { width: w, height: w < 700 ? 780 : 900 }, deviceScaleFactor: 1, hasTouch: w < 700, isMobile: w < 700 }); if (STATE) await ctx.addInitScript(st => { try { localStorage.setItem('sinag.codal.v1', st); } catch (e) {} }, STATE); const pg = await ctx.newPage();
    const errs = []; pg.on('pageerror', e => errs.push(e.message));
    for (const h of list) {
      await pg.goto(U + h, { waitUntil: 'networkidle' }).catch(() => {}); await pg.waitForTimeout(450);
      const states = [['', async () => {}]];
      // open what can be opened: folds, tabs, the reading-size panel
      states.push(['folds open', async () => { await pg.evaluate(() => { document.querySelectorAll('details').forEach((d, i) => { if (i < 40) d.open = true; }); }); }]);
      const tabs = await pg.evaluate(() => [...document.querySelectorAll('[data-tab]')].map(t => t.dataset.tab));
      for (const t of tabs.slice(0, 6)) states.push(['tab ' + t, async () => { await pg.click(`[data-tab="${t}"]`).catch(() => {}); await pg.waitForTimeout(250); }]);
      for (const [label, act] of states) {
        await act(); await pg.waitForTimeout(120);
        const r = await pg.evaluate(probe).catch(e => [['probe-failed', String(e).slice(0, 80), 0]]);
        if (label === '' || label === 'folds open') { for (let k = 0, hh = 0; k < 8; k++) { const nh = await pg.evaluate(() => { window.scrollTo(0, document.documentElement.scrollHeight); return document.documentElement.scrollHeight; }); await pg.waitForTimeout(110); if (nh === hh) break; hh = nh; }
        const bb = await pg.evaluate(bars).catch(() => null); if (bb) r.push(bb);
        await pg.evaluate(() => window.scrollTo(0, 0)); }
        for (const x of r) found.push({ w, h, state: label, type: x[0], el: x[1], px: x[2], text: x[3] || '' });
      }
    }
    for (const e of errs) found.push({ w, h: '', state: '', type: 'script-error', el: e, px: 0, text: '' });
    await ctx.close(); console.log('width', w, 'done; findings so far', found.length);
  }));
  await b.close();
  fs.writeFileSync(OUT, JSON.stringify({ routes: list, found }, null, 0));
  const g = {}; for (const f of found) { const k = f.type + ' | ' + f.el; (g[k] = g[k] || { n: 0, w: new Set(), ex: f.h + (f.state ? ' [' + f.state + ']' : ''), px: 0, text: f.text }).n++; g[k].w.add(f.w); g[k].px = Math.max(g[k].px, f.px); }
  const rows = Object.entries(g).sort((a, b) => b[1].n - a[1].n);
  console.log(rows.length ? rows.map(([k, v]) => `${String(v.n).padStart(4)}  ${k}  (${v.px}px; widths ${[...v.w].join(',')}; e.g. ${v.ex}${v.text ? '; “' + v.text + '”' : ''})`).join('\n') : 'NO LAYOUT FINDINGS');
  console.log('LAYOUT_DONE');
})();
