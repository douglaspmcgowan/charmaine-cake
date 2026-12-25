// iphone.mjs: a site in the iPhone simulator's own Safari, driven by touch. Needs a Mac with Xcode; .github/workflows/iphone.yml has one.
// SITE: the address. OUT: where the pictures and the film go.
import fs from 'node:fs'; import { execFileSync as sh, spawn } from 'node:child_process'
const base = process.env.SITE, out = process.env.OUT || 'iphone', T = Date.now(), bad = []; let n = 0; fs.mkdirSync(out, { recursive: true })
const ok = (yes, what) => { n++; console.log(`${yes ? 'ok  ' : 'FAIL'} ${what}`); if (!yes) bad.push(what) }, sleep = ms => new Promise(r => setTimeout(r, ms)), sim = (...a) => sh('xcrun', ['simctl', ...a], { encoding: 'utf8', timeout: 600000 })
const all = Object.entries(JSON.parse(sim('list', 'devices', 'available', '-j')).devices).filter(([k]) => /iOS/.test(k)).sort(([a], [b]) => a.localeCompare(b, 'en', { numeric: true })), [system, phones] = all.reverse().find(([, l]) => l.some(d => /^iPhone/.test(d.name))), phone = phones.filter(d => /^iPhone \d+( Pro)?$/.test(d.name)).pop() || phones.find(d => /^iPhone/.test(d.name))
console.log(phone.name, system.split('.').pop()); if (phone.state !== 'Booted') sim('boot', phone.udid); sim('bootstatus', phone.udid, '-b'); for (let i = 0; i < 8; i++) try { sim('openurl', phone.udid, base + '/'); break } catch { console.log('the phone is still starting'); await sleep(15000) }
for (let i = 1; i < 7; i++) { await sleep(5000); sim('io', phone.udid, 'screenshot', `${out}/0-first-visit-${i}.png`) }          // also without a driver there is something to look at

const PORT = 4455, at = `http://localhost:${PORT}`; let driver
const ask = async (method, path, body) => { const r = await fetch(at + path, { method, body: body && JSON.stringify(body), headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(path === '/session' ? 180000 : 45000) }), { value } = await r.json(); if (!r.ok) throw new Error(`${path}: ${value?.error} ${value?.message}`); return value }
let id; for (let i = 0; i < 5 && !id; i++) {
  driver = spawn('safaridriver', ['-p', PORT], { stdio: 'inherit' }); for (let k = 0; k < 40; k++) { try { await ask('GET', '/status'); break } catch { await sleep(1000) } }
  try { id = (await ask('POST', '/session', { capabilities: { alwaysMatch: { browserName: 'safari', platformName: 'iOS', 'safari:useSimulator': true, 'safari:deviceUDID': phone.udid } } })).sessionId } catch (e) { console.log(String(e.message)); driver.kill(); try { sim('launch', phone.udid, 'com.apple.mobilesafari') } catch { } await sleep(10000) }
}
if (!id) { driver.kill(); console.log('Safari in the simulator did not answer'); process.exit(1) }
const s = '/session/' + id, js = (f, ...args) => ask('POST', s + '/execute/sync', { script: `return (${f}).apply(null, arguments)`, args }), go = path => ask('POST', s + '/url', { url: base + path }), shot = name => sim('io', phone.udid, 'screenshot', `${out}/${name}.png`)
const until = async (f, ms = 25000, ...a) => { for (const end = Date.now() + ms; Date.now() < end; await sleep(250)) if (await js(f, ...a).catch(() => false)) return true; return false }
const touch = async moves => { await ask('POST', s + '/actions', { actions: [{ type: 'pointer', id: 'finger', parameters: { pointerType: 'touch' }, actions: moves }] }); await ask('DELETE', s + '/actions').catch(e => console.log('letting go: ' + e.message)) }, move = (x, y, duration = 0) => ({ type: 'pointerMove', origin: 'viewport', x: Math.round(x), y: Math.round(y), duration }), down = { type: 'pointerDown', button: 0 }, up = { type: 'pointerUp', button: 0 }
const find = (sel, text) => js((sel, text) => { const e = [...document.querySelectorAll(sel)].find(e => !text || e.textContent.trim() === text || e.getAttribute('aria-label') === text); if (!e) return null; const v = e.getBoundingClientRect(); if (v.top < 60 || v.bottom > innerHeight - 10) e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] }, sel, text || null)
const tap = async (sel, text) => { const p = await find(sel, text); if (!p) throw new Error(`nothing to tap: ${sel} ${text || ''}`); await touch([move(...p), down, { type: 'pause', duration: 60 }, up]) }, isAt = path => until(p => location.pathname === p, 15000, path)
const press = async (sel, text) => { const e = Object.values(await js((sel, text) => { const e = [...document.querySelectorAll(sel)].find(e => !text || e.textContent.trim() === text || e.getAttribute('aria-label') === text); e?.scrollIntoView({ block: 'center' }); return e }, sel, text || null))[0]; await ask('POST', `${s}/element/${e}/click`, {}) }          // Safari's own tap on a thing
const listen = () => js(() => { window.TOUCHED = []; for (const t of ['pointerdown', 'pointerup', 'pointercancel', 'touchstart', 'touchend', 'touchcancel', 'click']) addEventListener(t, e => TOUCHED.push(t + '@' + Math.round(performance.now()) + (e.defaultPrevented ? '!' : '')), true) }), told = async what => console.log(`${what}: ${await js(() => TOUCHED.splice(0).join(' ')).catch(e => e.message)}`)
const type = async (sel, text) => { const e = Object.values(await ask('POST', s + '/element', { using: 'css selector', value: sel }))[0]; await ask('POST', `${s}/element/${e}/value`, { text }) }
const iced = () => until(() => window.CAKE && CAKE.stage && CAKE.stage.X.on && document.documentElement.classList.contains('drawn'))
const film = name => { const f = spawn('xcrun', ['simctl', 'io', phone.udid, 'recordVideo', '--codec', 'h264', '--force', `${out}/${name}.mp4`], { stdio: 'ignore' }); return () => new Promise(r => { f.on('exit', r); f.kill('SIGINT'); setTimeout(r, 15000) }) }

try {
  console.log(await js(() => navigator.userAgent + ' ' + innerWidth + 'x' + innerHeight + ' x' + devicePixelRatio))
  for (const way of ['?plain', '?load=none']) for (const [name, f] of [['a finger', tap], ['Safari', press]]) { try { await go('/' + way); await until(() => window.CAKE?.open || window.CAKE?.stage?.X.on); await sleep(4000); await listen(); await f('a', 'See the cakes'); await sleep(3000); await told(`${way}, tapped by ${name}`); console.log('  now at ' + await js(() => location.pathname)) } catch (e) { console.log(`${way}, ${name}: ${e.message}`) } }
  for (const made of ['fondant', 'frosting']) {
    const more = `?made=${made}`, end = film(made); await sleep(1500)
    try {
      await go('/' + more); for (const t of [1, 2, 3, 5]) { await sleep(t === 1 ? 600 : 1300); shot(`${made}-1-opening-${t}`) }
      ok(await iced(), `${made}: the home page is drawn`); await sleep(9000); shot(`${made}-2-home`)
      ok(await js(() => document.documentElement.scrollWidth <= innerWidth), `${made}: nothing runs off the side`)
      await press('a', 'See the cakes'); ok(await isAt('/cakes'), `${made}: a tap opens the cakes`); await sleep(400); shot(`${made}-3-changing`); await sleep(4000); shot(`${made}-3-cakes`)
      ok(await until(() => CAKE.stage.items.cakes.filter(c => c.tex).length >= 2), `${made}: the cakes have their pictures`)
      await touch([move(200, 600), down, move(200, 250, 350), up]); await sleep(2500); ok(await js(() => scrollY > 100), `${made}: a finger moves the page`); shot(`${made}-4-scrolled`)
      await press('.cakes a'); ok(await until(() => /^\/cakes\/./.test(location.pathname), 15000), `${made}: a tap opens a cake`); await sleep(5000); shot(`${made}-5-cake`)
      const p = await find('[data-turns]'); if (p) { const was = await js(() => document.querySelector('[data-turns]').getAttribute('aria-valuenow')); await touch([move(p[0] - 60, p[1]), down, move(p[0] + 80, p[1], 500), up]); await sleep(3500); ok(await js(w => document.querySelector('[data-turns]').getAttribute('aria-valuenow') !== w, was), `${made}: a finger turns the cake`); shot(`${made}-6-turned`) } else ok(false, `${made}: the cake can be turned`)
      await go('/order' + more); await iced(); await sleep(2500); await press('.kind .choice'); await sleep(700); shot(`${made}-7-occasion`); await press('button', 'Continue'); ok(await isAt('/order/date'), `${made}: on to the date`); await sleep(2500)
      await press('[data-month="1"]'); await sleep(900); await press('[data-day]:not(:disabled)'); await sleep(900); shot(`${made}-8-date`); await press('button', 'Continue'); ok(await isAt('/order/people'), `${made}: on to the people`); await sleep(2500)
      await type('#people', '30'); await sleep(900); shot(`${made}-9-people`); await press('button', 'Continue'); ok(await isAt('/order/idea'), `${made}: on to the idea`); await sleep(2500)
      await type('#idea', 'Sample: two tiers in blue, José on top'); await sleep(1500); shot(`${made}-10-idea`); ok(await js(() => { const r = document.querySelector('#idea').getBoundingClientRect(), v = visualViewport; return r.top < v.height + v.offsetTop && r.bottom > v.offsetTop }), `${made}: what is typed stays in view`); await press('button', 'Continue'); ok(await isAt('/order/contact'), `${made}: on to the contact`); await sleep(2500)
      await type('#name', 'Sample'); await type('#reach', '555-010-0199'); await sleep(900); shot(`${made}-11-contact`); await press('button', 'Continue'); ok(await isAt('/order/summary'), `${made}: on to the summary`); await sleep(3500); shot(`${made}-12-summary`)
      ok(await js(() => /José on top/.test(document.querySelector('main').textContent) && /555-010-0199/.test(document.querySelector('main').textContent)), `${made}: the summary holds the answers`)
      ok(await js(() => (window.PROBLEMS || []).length === 0), `${made}: no errors ${JSON.stringify(await js(() => window.PROBLEMS || []))}`); await js(() => localStorage.clear())
    } catch (e) { ok(false, `${made}: ${e.message}`); try { shot(`${made}-stopped`) } catch { } } finally { await end() }
  }
} finally { await ask('DELETE', s).catch(() => { }); driver.kill() }
console.log(`${n - bad.length} of ${n} checks in the iPhone simulator passed in ${Math.round((Date.now() - T) / 1000)} s`); process.exit(bad.length ? 1 : 0)
