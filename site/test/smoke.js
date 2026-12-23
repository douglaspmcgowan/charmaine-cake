// Opens every page at two sizes, places an order, and tries the site without WebGL. Serve the repository root on port 8123 first.
// NODE_PATH=$(npm root -g) node site/test/smoke.js [pages|phone|order|orderphone|plain|motion ...] [--shots=folder]
// SITE=http://.../index.html tests another address. Icing is drawn at a low resolution here, because test machines often have no graphics card.
const { chromium } = require('playwright'), assert = require('assert'), at = process.env.SITE || 'http://localhost:8123/site/index.html';
const args = process.argv.slice(2), shots = args.find(a => a.startsWith('--shots='))?.slice(8), want = args.filter(a => !a.startsWith('--')), WIDE = [1280, 800], PHONE = [390, 844];
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }), bad = [];
  const open = async ([w, h], hash = '', o = {}, plain) => {
    const p = await (await b.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce', ...o })).newPage(); p.setDefaultTimeout(40000);
    p.on('pageerror', e => bad.push(e.message)); p.on('console', m => m.type() === 'error' && bad.push(m.text())); p.on('response', r => r.status() >= 400 && bad.push(r.status() + ' ' + r.url()));
    await p.addInitScript(plain => { window.CC_SCALE = .5; if (plain) HTMLCanvasElement.prototype.getContext = () => null; }, plain); await p.goto(at + '#/' + hash, { waitUntil: 'commit' }); await still(p); return p;
  };
  const still = p => p.waitForFunction(() => window.CC?.still?.(), null, { timeout: 40000 }), cake = p => p.waitForSelector('.view3d.is-on', { state: 'attached' });
  const pages = async (size, plain) => {
    const p = await open(size, '', {}, plain); assert.equal(await p.evaluate(() => document.documentElement.classList.contains('is-iced')), !plain, 'icing is ' + (plain ? 'off' : 'on'));
    for (const r of ['', 'making', 'cakes', 'cakes/gramophone', 'flavours', 'order', 'about', 'care', 'contact', 'cakes/nothing', 'nothing']) {
      await p.evaluate(r => { location.hash = '#/' + r; }, r); await p.waitForTimeout(120); await still(p); const s = await p.evaluate(() => ({ h1: document.querySelectorAll('h1').length, wide: document.documentElement.scrollWidth - innerWidth, title: document.title }));
      assert.equal(s.h1, 1, r + ' has one main heading'); assert(s.wide <= 0, `${r} is ${s.wide}px too wide at ${size[0]}`); assert.equal(/not found/.test(s.title), /nothing/.test(r), r + ' title: ' + s.title);
    }
    await p.evaluate(() => { location.hash = '#/cakes'; }); await p.waitForTimeout(120); await still(p); await p.check('[name=occasion][value=Wedding]', { force: true }); assert.equal(await p.locator('.card:visible').count(), await p.evaluate(() => CC.CAKES.filter(c => c.occasion === 'Wedding').length), 'the filter shows only weddings');
  };
  const order = async size => {
    const p = await open(size, 'cakes/gramophone'), shot = n => shots && p.screenshot({ path: `${shots}/order-${size[0]}-${n}.jpg`, type: 'jpeg' }), next = async () => { await p.click('[data-next]'); await p.waitForTimeout(150); }, pick = (n, v) => p.check(`[name=${n}][value="${v}"]`, { force: true }), step = () => p.textContent('.order__at');
    await p.click('[data-like]'); await p.waitForTimeout(120); await still(p); await cake(p); assert(await p.locator('.like').count(), 'the similar cake is carried over');
    await next(); assert(await p.isVisible('#o-date-error'), 'an empty date is reported'); await shot(0); await pick('occasion', 'Birthday'); await p.fill('#o-date', '2099-06-01'); await next();
    await p.fill('#o-guests', '120'); assert.equal(await p.locator('[name=tiers]:checked').getAttribute('value'), await p.evaluate(() => String(CC.tiersFor(120)))); await next(); await pick('sponge', 'chocolate'); await next();
    await pick('colour', 'sky'); await p.fill('#o-message', '<b>Hello'); await shot(1); await next(); await next(); assert(await p.isVisible('#o-name-error'), 'an empty name is reported'); await p.fill('#o-name', 'Sample'); await p.fill('#o-contact', '555 010 0199'); await next();
    assert.equal(await p.locator('.summary b').count(), 0, 'the message stays text'); assert.match(await p.textContent('.summary'), /<b>Hello/); await p.reload({ waitUntil: 'commit' }); await still(p); await cake(p); assert.match(await step(), /6 of 6/, 'the order survives a reload'); await shot(2);
    await p.click('[data-finish]'); await p.waitForSelector('[data-save]'); await p.waitForTimeout(600); await shot(3); const [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-save]')]); assert.equal(d.suggestedFilename(), 'cake-order.txt'); await p.click('[data-new]'); assert.match(await step(), /1 of 6/);
  };
  const jobs = {
    pages: () => pages(WIDE), phone: () => pages(PHONE), plain: () => pages(WIDE, true), order: () => order(WIDE), orderphone: () => order(PHONE),
    async motion() { const p = await open([800, 500], 'care', { reducedMotion: 'no-preference' }); await p.click('#nav a[href="#/contact"], .menu'); if (!/contact/.test(p.url())) await p.click('#nav a[href="#/contact"]'); await p.waitForTimeout(300); await still(p); assert.match(await p.title(), /Contact/); assert.equal(await p.evaluate(() => [...document.querySelectorAll('.tools img')].filter(i => i.style.visibility === 'visible').length), 0, 'the knife and bag are put away'); }
  };
  for (const j of want.length ? want : Object.keys(jobs)) { const t = Date.now(); await jobs[j]().catch(e => { bad.push(`${j}: ${e.message}`); }); console.log(j, ((Date.now() - t) / 1000).toFixed(0) + 's'); }
  await b.close(); if (bad.length) { console.log([...new Set(bad)].join('\n')); process.exit(1); } console.log('all passed');
})().catch(e => { console.error(e.message); process.exit(1); });
