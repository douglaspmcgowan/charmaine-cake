// Opens every page at two sizes, then places an order. Serve the repository root on port 8123 first.
// NODE_PATH=$(npm root -g) node site/test/smoke.js [folder for screenshots]
const { chromium } = require('playwright'), assert = require('assert'); const out = process.argv[2], at = (process.env.SITE || 'http://localhost:8123/site/') + 'index.html';
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }), bad = [];
  const open = async (w, h, o = {}) => { const p = await (await b.newContext({ viewport: { width: w, height: h }, ...o })).newPage(); p.on('pageerror', e => bad.push(e.message)); p.on('console', m => m.type() === 'error' && bad.push(m.text())); p.on('response', r => r.status() >= 400 && bad.push(r.status() + ' ' + r.url())); return p; };
  const settle = p => p.waitForFunction(() => document.getElementById('loader').hidden && !CC.spread.up, null, { timeout: 40000 }).catch(async e => { throw Error('the loader is stuck: ' + JSON.stringify(await p.evaluate(() => [location.hash, innerWidth, CC.spread.up, CC.spread.mode, loader.hidden, document.readyState]))); });
  for (const [w, h] of [[1280, 800], [390, 844]]) {
    const p = await open(w, h, { reducedMotion: 'reduce' }); await p.goto(at); await settle(p);
    for (const r of ['', 'cakes', 'cakes/gramophone', 'flavours', 'order', 'about', 'care', 'contact', 'cakes/nothing', 'nothing']) {
      await p.evaluate(r => { location.hash = '#/' + r; }, r); await p.waitForTimeout(150); await settle(p); const s = await p.evaluate(() => ({ h1: document.querySelectorAll('h1').length, wide: document.documentElement.scrollWidth - innerWidth, title: document.title }));
      assert.equal(s.h1, 1, r + ' has one main heading'); assert(s.wide <= 0, `${r} is ${s.wide}px too wide at ${w}`); assert.equal(/not found/.test(s.title), /nothing/.test(r), r + ' title: ' + s.title);
    }
    await p.context().close();
  }
  for (const [w, h] of [[1280, 800], [390, 844]]) {
    const p = await open(w, h), shot = n => out && p.screenshot({ path: `${out}/order-${w}-${n}.png` }), next = async () => { await p.click('[data-next]'); await p.waitForTimeout(800); }; await p.goto(at + '#/cakes/gramophone'); await settle(p);
    await p.click('main .ck-btn:has-text("Order one like this")'); await p.waitForTimeout(200); await settle(p); assert(await p.locator('.like').count(), 'the similar cake is carried over');
    await next(); assert(await p.isVisible('#o-date-error'), 'an empty date is reported'); await shot(0);
    await p.check('[name=occasion][value=Birthday]', { force: true }); await p.fill('#o-date', '2099-06-01'); await next();
    await p.fill('#o-guests', '120'); assert.equal(await p.locator('[name=tiers]:checked').getAttribute('value'), await p.evaluate(() => String(CC.tiersFor(120)))); await p.waitForTimeout(900); await shot(1); await next(); await p.check('[name=sponge][value=chocolate]', { force: true }); await p.waitForTimeout(900); await shot(2); await next();
    await p.check('[name=colour][value=sky]', { force: true }); await p.check('[name=finish][value=petals]', { force: true }); await p.fill('#o-message', '<b>Happy birthday'); assert.equal(await p.locator('.order__pic .message text').textContent(), '<b>Happy birthday', 'the message is written as typed'); await p.fill('#o-message', 'Happy birthday'); await p.waitForTimeout(900); await shot(3); await next();
    await next(); assert(await p.isVisible('#o-name-error')); await p.fill('#o-name', 'Sample'); await p.fill('#o-contact', '555 010 0199'); await next(); await p.waitForTimeout(900); await shot(4);
    await p.reload(); await settle(p); assert.match(await p.textContent('.order__at'), /6 of 6/, 'the order survives a reload'); await p.click('[data-done]'); await p.waitForTimeout(1300); await shot(5); await p.waitForSelector('[data-save]', { timeout: 15000 }); await p.waitForTimeout(500); await shot(6);
    const [d] = await Promise.all([p.waitForEvent('download'), p.click('[data-save]')]); assert.equal(d.suggestedFilename(), 'cake-order.txt'); await p.click('[data-new]'); assert.match(await p.textContent('.order__at'), /1 of 6/); await p.context().close();
  }
  await b.close(); if (bad.length) { console.log([...new Set(bad)].join('\n')); process.exit(1); } console.log('every page and the order pass');
})().catch(e => { console.error(e.message); process.exit(1); });
