// Builds a realistic study state (12 weeks of reviews) so that the charts have something to draw. Writes /tmp/state.json.
const fs = require('fs'); const DAY = 864e5, now = Date.now();
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const ids = []; for (let i = 1; i <= 160; i++) ids.push('rpc|art-' + i); for (let i = 1; i <= 22; i++) ids.push('const1987|art-iii-sec-' + i); for (let i = 1156; i <= 1200; i++) ids.push('civil|art-' + i);
const cards = {};
ids.forEach((k, i) => {
  const ivl = [0.5, 1, 2, 4, 9, 16, 30, 55][i % 8] * (0.7 + rnd() * 0.6), reps = 1 + (i % 7), lapses = i % 11 === 0 ? 6 : i % 5 === 0 ? 2 : 0;
  const last = now - rnd() * ivl * 1.4 * DAY; const hist = []; for (let j = reps; j > 0; j--) hist.push([last - j * ivl * DAY * 0.5, [3, 3, 4, 2, 1][(i + j) % 5]]); hist.push([last, 3]);
  cards[k] = { s: +ivl.toFixed(2), d: +(3 + rnd() * 5).toFixed(2), ivl: +ivl.toFixed(2), reps, lapses, seen: last - 20 * DAY, last, due: last + ivl * DAY, hist };
});
const days = {}; for (let d = 0; d < 84; d++) { const t = new Date(now - d * DAY); const key = new Date(t - t.getTimezoneOffset() * 60000).toISOString().slice(0, 10); if (d % 6 === 3) continue; days[key] = { r: Math.round(rnd() * 55), n: Math.round(rnd() * 12) }; }
const cal = []; for (let i = 0; i < 45; i++) cal.push({ c: i % 3, s: 40 + (i * 17) % 60, k: ids[i], t: now });
const S = { cards, notes: {}, marks: {}, flags: { 'rpc|art-248': 1 }, days, last: 'rpc|art-248', tutor: {}, hooks: {}, lessons: {}, lastBy: {}, b2: {}, cal, shift: {}, enf: { day1: {}, best: null }, seen: {},
  settings: { newPerDay: 10, focus: null, figure: '', hl: { op: false, cond: true, exc: true, num: true, pen: true, def: true }, hlv: 2, passcode: '', welcomed: 1 } };
fs.writeFileSync('/tmp/state.json', JSON.stringify(S)); console.log('state: cards', ids.length, 'days', Object.keys(days).length);
