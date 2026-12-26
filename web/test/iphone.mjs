// iphone.mjs: a site in the iPhone simulator's own Safari, driven by touch. Needs a Mac with Xcode; .github/workflows/iphone.yml has one.
// SITE: the address. OUT: where the pictures and the film go.
import fs from 'node:fs'; import { execFileSync as sh, spawn } from 'node:child_process'
const base = process.env.SITE, out = process.env.OUT || 'iphone', T = Date.now(), bad = []; let n = 0; fs.mkdirSync(out, { recursive: true })
const ok = (yes, what) => { n++; console.log(`${yes ? 'ok  ' : 'FAIL'} ${what}`); if (!yes) bad.push(what) }, sleep = ms => new Promise(r => setTimeout(r, ms)), sim = (...a) => sh('xcrun', ['simctl', ...a], { encoding: 'utf8', timeout: 600000 })
const all = Object.entries(JSON.parse(sim('list', 'devices', 'available', '-j')).devices).filter(([k]) => /iOS/.test(k)).sort(([a], [b]) => a.localeCompare(b, 'en', { numeric: true })), [system, phones] = all.reverse().find(([, l]) => l.some(d => /^iPhone/.test(d.name))), phone = phones.filter(d => /^iPhone \d+( Pro)?$/.test(d.name)).pop() || phones.find(d => /^iPhone/.test(d.name))
console.log(phone.name, system.split('.').pop()); if (phone.state !== 'Booted') sim('boot', phone.udid); sim('bootstatus', phone.udid, '-b'); for (let i = 0; i < 8; i++) try { sim('openurl', phone.udid, base + '/'); break } catch { console.log('the phone is still starting'); await sleep(15000) }
for (let i = 1; i < 7; i++) { await sleep(5000); sim('io', phone.udid, 'screenshot', `${out}/0-first-visit-${i}.png`) }          // also without a driver there is something to look at

const at = 'http://127.0.0.1:4723', driver = spawn('appium', ['--log-level', 'error:debug', '--log', `${out}/appium.log`], { stdio: 'inherit' })
const ask = async (method, path, body) => { const r = await fetch(at + path, { method, body: body && JSON.stringify(body), headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(path === '/session' ? 900000 : 60000) }), { value } = await r.json(); if (!r.ok) throw new Error(`${path}: ${value?.error} ${value?.message}`); return value }
for (let k = 0; k < 90; k++) { try { await ask('GET', '/status'); break } catch { await sleep(1000) } }
let id; for (let i = 0; i < 2 && !id; i++) try { id = (await ask('POST', '/session', { capabilities: { alwaysMatch: { platformName: 'iOS', browserName: 'Safari', 'appium:automationName': 'XCUITest', 'appium:udid': phone.udid, 'appium:noReset': true, 'appium:isHeadless': true, 'appium:simulatorStartupTimeout': 600000, 'appium:newCommandTimeout': 600, 'appium:wdaLaunchTimeout': 600000, 'appium:wdaStartupRetries': 2, 'appium:webviewConnectTimeout': 60000 } } })).sessionId } catch (e) { console.log(String(e.message).slice(0, 900)) }
if (!id) { driver.kill(); console.log('Safari in the simulator did not answer'); process.exit(1) }
const s = '/session/' + id, js = (f, ...args) => ask('POST', s + '/execute/sync', { script: `return (${f}).apply(null, arguments)`, args }), go = path => ask('POST', s + '/url', { url: base + path }), shot = name => sim('io', phone.udid, 'screenshot', `${out}/${name}.png`)
const until = async (f, ms = 25000, ...a) => { for (const end = Date.now() + ms; Date.now() < end; await sleep(250)) if (await js(f, ...a).catch(() => false)) return true; return false }
// real touches on the glass of the phone. Where the page starts on the glass is found by touching it once
const glass = (what, args) => ask('POST', s + '/execute/sync', { script: 'mobile: ' + what, args: [args] }); let top = 59
const drag = (x, y, x2, y2) => glass('dragFromToForDuration', { fromX: Math.round(x), fromY: Math.round(y + top), toX: Math.round(x2), toY: Math.round(y2 + top), duration: .05 })
const find = (sel, text) => js((sel, text) => { const e = [...document.querySelectorAll(sel)].find(e => !text || e.textContent.trim() === text || e.getAttribute('aria-label') === text); if (!e) return null; const v = e.getBoundingClientRect(); if (v.top < 60 || v.bottom > visualViewport.height - 10) e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] }, sel, text || null)
const tap = async (sel, text) => { const p = await find(sel, text); if (!p) throw new Error(`nothing to tap: ${sel} ${text || ''}`); await glass('tap', { x: Math.round(p[0]), y: Math.round(p[1] + top) }) }, isAt = path => until(p => location.pathname === p, 15000, path)
const listen = () => js(() => { window.TOUCHED = []; for (const t of ['pointerdown', 'pointerup', 'pointercancel', 'mouseover', 'mousemove', 'mousedown', 'touchstart', 'touchend', 'touchcancel', 'click']) addEventListener(t, e => TOUCHED.push(t + '@' + Math.round(performance.now()) + (e.defaultPrevented ? '!' : '')), true) }), told = async what => console.log(`${what}: ${await js(() => TOUCHED.splice(0).join(' ')).catch(e => e.message)}`)
// typed on the phone's own keyboard, after a real tap in the box
const type = async (sel, text) => {
  await tap(sel); await sleep(1800); ok(await js(sel => document.activeElement === document.querySelector(sel), sel), `a tap puts the caret in ${sel}`)
  const web = (await ask('GET', s + '/contexts')).map(c => c.id || c).find(c => /^WEBVIEW/.test(c)); await ask('POST', s + '/context', { name: 'NATIVE_APP' })
  try { const e = Object.values(await ask('GET', s + '/element/active'))[0]; await ask('POST', `${s}/element/${e}/value`, { text }) } finally { await ask('POST', s + '/context', { name: web }) }
  await sleep(600); const got = await js(sel => { const e = document.querySelector(sel), r = e.getBoundingClientRect(), v = visualViewport; return { value: e.value, seen: r.top >= 0 && r.top + 30 < v.height, at: [r.top, v.offsetTop, v.height, innerHeight].map(Math.round).join(' '), off: Math.round(document.querySelector('#icing').getBoundingClientRect().top - CAKE.stage.view.scroll + scrollY) } }, sel)
  ok(got.value === text, `${sel} holds what was typed: ${got.value}`); ok(got.seen, `${sel} is in view while typing: ${got.at}`); ok(Math.abs(got.off) <= 1, `the drawing lies under the page while typing in ${sel}: ${got.off}`)
}
const iced = () => until(() => window.CAKE && CAKE.stage && CAKE.stage.X.on && document.documentElement.classList.contains('drawn'))
const film = name => { const f = spawn('xcrun', ['simctl', 'io', phone.udid, 'recordVideo', '--codec', 'h264', '--force', `${out}/${name}.mp4`], { stdio: 'ignore' }); return () => new Promise(r => { f.on('exit', r); f.kill('SIGINT'); setTimeout(r, 15000) }) }

try {
  console.log(await js(() => navigator.userAgent + ' ' + innerWidth + 'x' + innerHeight + ' x' + devicePixelRatio))
  await go('/?plain'); await sleep(5000); await listen(); await js(() => addEventListener('pointerdown', e => window.HIT = [e.clientX, e.clientY], true)); await glass('tap', { x: 40, y: 300 }); await sleep(1500); const hit = await js(() => window.HIT); console.log('touched at 40,300, heard at ' + hit); if (hit) top = 300 - hit[1]
  // a new Safari lays a tip of its own over the foot of the page; it is closed with its cross, as a person would
  { const web = await ask('GET', s + '/context'); await ask('POST', s + '/context', { name: 'NATIVE_APP' }); try {
    const { width, height } = await ask('GET', s + '/window/rect'), cross = await ask('POST', s + '/elements', { using: '-ios predicate string', value: "type == 'XCUIElementTypeButton' AND label IN {'Close', 'close', 'Dismiss', 'dismiss', 'Close tip'} AND visible == 1" }).catch(() => []); console.log(`a tip of Safari's own: ${cross.length ? 'its cross is found' : 'no cross by name, the place of it is touched'}`)
    if (cross.length) await ask('POST', `${s}/element/${Object.values(cross[0])[0]}/click`, {}); else await glass('tap', { x: Math.round(width * .903), y: Math.round(height * .702) }); await sleep(1500) } catch (e) { console.log('the tip: ' + e.message) } finally { await ask('POST', s + '/context', { name: web }) } shot('0-tip-closed') }
  // just after Safari starts, the simulator passes on the touch and not always the click, whatever the page: tap until it does
  for (let i = 1; i <= 5; i++) { await go('/?plain'); await sleep(4000); await tap('a', 'See the cakes'); if (await isAt('/cakes')) { console.log(`taps heard before a click, just after starting: ${i}`); break } }
  for (const way of ['?plain', '?load=none', '?load=none&made=frosting']) { await go('/' + way); await until(() => window.CAKE?.open || window.CAKE?.stage?.X.on); await sleep(4000); await listen(); await tap('a', 'See the cakes'); ok(await isAt('/cakes'), `${way}: a tap opens the cakes`); await told('  heard') }
  for (const made of ['fondant', 'frosting']) {
    const more = `?made=${made}`, end = film(made); await sleep(1500)
    try {
      await js(() => localStorage.clear()); await go('/' + more); for (const t of [1, 2, 3, 5]) { await sleep(t === 1 ? 600 : 1300); shot(`${made}-1-opening-${t}`) }
      ok(await iced(), `${made}: the home page is drawn`); await sleep(9000); shot(`${made}-2-home`)
      ok(await js(() => document.documentElement.scrollWidth <= innerWidth), `${made}: nothing runs off the side`)
      await tap('a', 'See the cakes'); ok(await isAt('/cakes'), `${made}: a tap opens the cakes`); await sleep(400); shot(`${made}-3-changing`); await sleep(4000); shot(`${made}-3-cakes`)
      ok(await until(() => CAKE.stage.items.cakes.filter(c => c.tex).length >= 2), `${made}: the cakes have their pictures`)
      await drag(200, 560, 200, 200); await sleep(2500); ok(await js(() => scrollY > 100), `${made}: a finger moves the page`); shot(`${made}-4-scrolled`)
      await tap('.cakes a'); ok(await until(() => /^\/cakes\/./.test(location.pathname), 15000), `${made}: a tap opens a cake`); await sleep(5000); shot(`${made}-5-cake`)
      const p = await find('[data-turns]'); if (p) { await js(() => { window.SEEN = new Set(); setInterval(() => { const c = CAKE.stage?.items.cakes.find(c => c.turner); if (c) SEEN.add(Math.round(c.turner.angle / 45) % 8) }, 40) }); await drag(p[0] - 60, p[1], p[0] + 80, p[1]); await sleep(3500); const sides = await js(() => SEEN.size); ok(sides > 3, `${made}: a finger turns the cake, ${sides} sides of 8 seen`); shot(`${made}-6-turned`) } else ok(false, `${made}: the cake can be turned`)
      await go('/order' + more); await iced(); await sleep(2500); await tap('.kind .choice'); await sleep(700); shot(`${made}-7-occasion`); await tap('button', 'Continue'); ok(await isAt('/order/date'), `${made}: on to the date`); await sleep(2500)
      await tap('[data-month="1"]'); await sleep(900); await tap('[data-day]:not(:disabled)'); await sleep(900); shot(`${made}-8-date`); await tap('button', 'Continue'); ok(await isAt('/order/people'), `${made}: on to the people`); await sleep(2500)
      await type('#people', '30'); await sleep(900); shot(`${made}-9-people`); await listen(); await tap('button', 'Continue'); const atidea = await isAt('/order/idea'); if (!atidea) await told('  heard'); ok(atidea, `${made}: on to the idea`); await sleep(2500)
      await type('#idea', 'Sample: two tiers in blue, José on top'); await sleep(1500); shot(`${made}-10-idea`); ok(await js(() => { const r = document.querySelector('#idea').getBoundingClientRect(), v = visualViewport; return r.top < v.height && r.bottom > 0 }), `${made}: what is typed stays in view`); await listen(); await tap('button', 'Continue'); ok(await isAt('/order/details'), `${made}: on to the details`); await sleep(2500); shot(`${made}-10-details`); await tap('button', 'Continue'); const atcontact = await isAt('/order/contact'); if (!atcontact) await told('  heard'); ok(atcontact, `${made}: on to the contact`); await sleep(2500)
      await type('#name', 'Sample'); await type('#reach', '555-010-0199'); await sleep(900); shot(`${made}-11-contact`); await listen(); await tap('button', 'Continue'); const atsummary = await isAt('/order/summary'); if (!atsummary) await told('  heard'); ok(atsummary, `${made}: on to the summary`); await sleep(3500); shot(`${made}-12-summary`)
      ok(await js(() => /José on top/.test(document.querySelector('main').textContent) && /555-010-0199/.test(document.querySelector('main').textContent)), `${made}: the summary holds the answers`)
      // the last tap, answered here instead of by the site, so that no order is left there
      await js(() => { const real = window.fetch; window.SENT = []; window.fetch = (at, how) => String(at).endsWith('/api/order') ? (window.SENT.push(JSON.parse(how.body)), Promise.resolve(new Response('{"ok":true}', { status: 200 }))) : real(at, how) }); await tap('button', 'Send the order'); ok(await isAt('/order/sent'), `${made}: the order is sent`); await sleep(3500); shot(`${made}-13-sent`)
      ok(await js(() => { const t = document.querySelector('main').textContent, id = window.SENT[0]?.id.replace(/-/g, '').slice(0, 6).toUpperCase(); return window.SENT.length === 1 && t.includes('Order ' + id) && /José on top/.test(t) }), `${made}: it has a number and repeats the answers`)
      ok(await js(() => (window.PROBLEMS || []).length === 0), `${made}: no errors ${JSON.stringify(await js(() => window.PROBLEMS || []))}`); await js(() => localStorage.clear())
    } catch (e) { ok(false, `${made}: ${e.message}`); try { shot(`${made}-stopped`) } catch { } } finally { await end() }
  }
} finally { await ask('DELETE', s).catch(() => { }); driver.kill() }
console.log(`${n - bad.length} of ${n} checks in the iPhone simulator passed in ${Math.round((Date.now() - T) / 1000)} s`); process.exit(bad.length ? 1 : 0)
