// Layout: no page may scroll sideways, lose content off-screen, clip text, overlap blocks or hide content under the bars,
// on a small phone, a phone and a desktop; and the charts must hold their labels when there is study data to draw.
const { execFileSync } = require('child_process');
const run = a => execFileSync('node', ['layout_audit.js', ...a], { cwd: __dirname, encoding: 'utf8', timeout: 600000 });
let out = '';
try {
  execFileSync('node', ['seed_state.js'], { cwd: __dirname });
  out += run(['widths=320,390,1280', 'per=1', 'out=/tmp/t31a.json']);
  out += run(['widths=320,390,768,1280', 'state=/tmp/state.json', 'routes=#/,#/progress,#/review,#/map,#/p/rpc/art-248,#/code/rpc,#/digest/GR-203335', 'out=/tmp/t31b.json']);
} catch (e) { out += 'FAILED TO RUN: ' + e.message; }
const clean = (out.match(/NO LAYOUT FINDINGS/g) || []).length === 2;
console.log(clean ? 'NO ERRORS' : 'FAIL\n' + out.split('\n').filter(l => !/^width|^pages|LAYOUT_DONE/.test(l)).slice(0, 40).join('\n'));
