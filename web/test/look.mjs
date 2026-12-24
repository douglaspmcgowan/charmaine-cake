// look.mjs: take a picture of an address, with time under our control. node web/test/look.mjs OUT.png '#/cakes' [WxH] [query] [steps] [js to run before the last steps]
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright')
const [out, hash = '#/', size = '390x844', query = '', steps = '60', js = ''] = process.argv.slice(2), [width, height] = size.split('x').map(Number), base = process.env.SITE || 'http://localhost:8124/web/index.html'
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: +process.env.DPR || 1, hasTouch: width < 700 })
p.on('pageerror', e => console.log('ERROR', e.stack)); p.on('console', m => m.type() === 'error' && console.log('CONSOLE', m.text())); p.on('response', r => r.status() >= 400 && console.log(r.status(), r.url()))
await p.addInitScript(() => { window.CAKE_HOLD = true }); await p.goto(`${base}?${query}${hash}`, { waitUntil: 'commit' }); await p.waitForFunction(() => window.CAKE?.stage?.X.on, null, { timeout: 40000 })
const run = async n => { for (let i = 0; i < n; i++) { await p.evaluate(() => { for (let i = 0; i < 4; i++) CAKE.stage.advance(1 / 30) }); await p.waitForTimeout(25) } await p.evaluate(() => CAKE.stage.paint()) }
await run(Math.ceil(steps / 4)); if (js) { for (const part of js.split('||')) { const m = part.match(/^\s*steps (\d+)$/); if (m) await run(Math.ceil(m[1] / 4)); else { const r = await p.evaluate(part); if (r !== undefined) console.log(JSON.stringify(r)) } } }
await p.evaluate(() => CAKE.stage.paint()); await p.screenshot({ path: out }); await b.close()
