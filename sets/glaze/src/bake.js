/* NODE_PATH=$(npm root -g) node src/bake.js [--draft] [--out dir] name... */
/* Set RENDER_LOCK to a file to take turns with other renders: the lock is held for at most 50 seconds. */
const { spawn } = require('child_process'); let held = null, since = 0;
const lock = () => new Promise((ok) => { if (!process.env.RENDER_LOCK || held) return ok(); held = spawn('flock', [process.env.RENDER_LOCK, 'sh', '-c', 'echo ok; cat'], { stdio: ['pipe', 'pipe', 'inherit'] }); held.stdout.once('data', () => { since = Date.now(); ok(); }); });
const unlock = () => new Promise((ok) => { if (!held) return ok(); held.once('exit', () => { held = null; ok(); }); held.stdin.end(); });
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const args = process.argv.slice(2); const draft = args.includes('--draft'); const oi = args.indexOf('--out');
const out = oi >= 0 ? args[oi + 1] : path.join(__dirname, '../assets');
const want = args.filter((a, i) => !a.startsWith('--') && (oi < 0 || i !== oi + 1));
(async () => {
  const jobs = require('./jobs.js');
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); p.on('console', m => console.log(m.text())); p.setDefaultTimeout(0);
  await p.goto('file://' + path.join(__dirname, 'bake.html'));
  for (const n of Object.keys(jobs)) {
    if (want.length && !want.some(x => n === x || (x.endsWith('*') && n.startsWith(x.slice(0, -1))))) continue;
    const j = { ...jobs[n] }; const t = Date.now();
    if (draft) { const s = j.draft || .5; j.w = Math.round(j.w * s); j.h = Math.round(j.h * s); j.spp = Math.min(j.spp, 3); }
    try {
      let url = null; await p.evaluate(j => window.start(j), j);
      while (!url) { await lock(); url = await p.evaluate(() => window.work(4000)); if (Date.now() - since > 45000) await unlock(); }
      fs.writeFileSync(path.join(out, n + (j.png ? '.png' : '.webp')), Buffer.from(url.split(',')[1], 'base64'));
      console.log(n, j.w + 'x' + j.h, ((Date.now() - t) / 1000).toFixed(1) + 's');
    } catch (e) { console.log(n, 'FAILED', String(e).slice(0, 900)); }
  }
  await unlock(); await b.close();
})();
