// faults.mjs: node web/test/faults.mjs [name]   Checks the checks. Breaks one rule at a time in a copy of the site and expects the checks to notice; a fault nobody notices is a failure here.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'
const root = fileURLToPath(new URL('../../', import.meta.url)), only = process.argv[2], start = +only || 1       // a name, or the number of the first one to try
// name, file, what stands there, what it becomes, which checks should notice
const FAULTS = [
  ['a button made by hand', 'web/js/pages.js', /$/, "\nexport const stray = '<button>x</button>'\n", 'parts'],
  ['typing is lost when the icing comes', 'web/js/main.js', "if (first && set === location.href && ", 'if (false && ', 'b'],
  ['an older answer wins over what was just typed', 'web/js/main.js', 'else if (i.value !== v) {', 'else if (!i.value) {', 'b'],
  ['movement runs by frames, not by time', 'web/js/stage.js', '!raf && !drawing && !X.hold', '!raf && !X.hold', 'd'],
  ['going back forgets the place', 'web/js/address.js', /scrolled = \(y/, 'scrolled = (_, y = 0', 'b'],
  ['an unfinished order can be sent', 'web/js/order.js', "STEPS.slice(0, -1).find(s => missing[s]().length)                ", 'undefined                ', 'b'],
  ['Start again keeps the old order', 'web/js/main.js', 'order.clear(); pictures.clear(); visit', 'visit', 'b'],
  ['a mistake does not lead to its field', 'web/js/main.js', "$('#' + m[0][0]))?.focus()", 'null)?.focus()', 'b'],
  ['an order from a cake forgets its occasion', 'web/js/main.js', "c.occasion in KINDS ? c.occasion : ''", "''", 'b'],
  ['a lost drawing is not noticed', 'web/js/main.js', "addEventListener('webglcontextlost'", "addEventListener('never'", 'b'],
  ['a field without a name', 'web/js/parts.js', 'data-field id="${id}" name="${id}" ${more} value', 'data-field name="${id}" ${more} value', 'c'],
  ['a page too wide for a small phone', 'web/style.css', /$/, '\nmain{min-width:700px}\n', 'c'],
  ['a broken page stays blank', 'web/js/main.js', 'window.TELL(); broken() }', 'window.TELL() }', 'd'],
  ['problems are not told', 'web/js/main.js', "navigator.sendBeacon?.(url", 'void (url', 'd'],
  ['less movement is ignored', 'web/js/calm.js', 'asked.matches || calm.slow', 'false', 'pages'],
  ['an occasion chosen by hand is lost to the next cake', 'web/js/main.js', 'o.picked && o.occasion', 'false', 'b'],
  ['the angle is told before the cake is at rest', 'web/js/main.js', 'if (c.turner?.still)', 'if (c.turner)', 'b'],
  ['the angle is told too early after a drag', 'web/js/main.js', 'spin.el.rest()', "setTimeout(e => e.setAttribute('aria-valuenow', Math.round(art_.angle)), 700, spin.el)", 'b'],
  ['a cake turned by key swings back by itself', 'web/js/main.js', '&& !t.used', '', 'b'],
  ['a slow device flips to and fro', 'web/js/stage.js', '&& !spared', '', 'd'],
  ['a slow device is made to leap too far', 'web/js/stage.js', 'advance(3)', 'advance(30)', 'd'],
  ['a cake is said to turn where it cannot', 'web/js/main.js', 't => canTurn(t, false)', '() => { }', 'b'],
  ['a press after the drawing is lost is an error', 'web/js/main.js', 'if (!stage) return void (wait = press = spin = null);', '', 'b'],
  ['a cake that cannot turn loses the keyboard', 'web/js/main.js', 'if (here) t.tabIndex = -1, t.focus({ preventScroll: true })', '', 'b'],
  ['a cake without its pictures from round it is still said to turn', 'web/js/main.js', 'if (!on && page === pg) canTurn(t, false)', '', 'b'],
  ['the drawing lost during the opening is an error', 'web/js/main.js', 'if (!stage) return; skipping = null;', '', 'b'],
  ['a phone number written another way is refused', 'web/js/order.js', "s.replace(/\\P{Nd}/gu, '').length >= 7", '/^[0-9 ]{7,}$/.test(s)', 'e'],
  ['loading again loses the place', 'web/js/address.js', "from = seen.get(here())", '', 'e'],
  ['a second tap presses the new page', 'web/js/main.js', '< 350', '< 0', 'e'],
  ['a failed opening leaves the page blank', 'web/js/main.js', 'skipping = null; cut = null; broken(); return }', 'return }', 'e'],
  ['every new letter is worked out alone', 'web/js/words.js', 'own?.chars || MORE', 'own?.chars || []', 'e'],
  ['an accented letter is of another kind', 'web/js/words.js', "MARKS[d[1]] ? d : [ch]", 'false ? d : [ch]', 'e'],
  ['long nonsense holds up the place problems are told', 'web/deploy/api/problem.js', '.slice(0, n * 3)', '', 'parts'],
  ['a box of no width breaks its words into letters', 'web/js/words.js', 'if (!(max > 0)) return [word];', '', 'd'],
  ['the drawing leaves the page when the keyboard opens', 'web/js/main.js', 'const down = () => scrollY + cv.getBoundingClientRect().top', 'const down = () => scrollY', 'e'],
  ['the opening cannot be skipped', 'web/js/main.js', "if (skip()) return; if (e.button", 'if (e.button', 'pages'],
  ['the menu lies on the old page after scrolling', 'web/js/main.js', 'still = Math.abs(scrollY - there) < 4', 'still = true', 'pages'],
  ['a page is taken away before the drawing has caught up', 'web/js/stage.js', '    fresh(); const { dur, top: tp }', '    const { dur, top: tp }', 'pages'],
  ['the chosen cake is missing from some questions on a phone', 'web/style.css', '.at-idea .stand,.at-contact .stand{display:block', '.at-idea .stand{display:block', 'd'],
  ['the first step runs off a laptop', 'web/style.css', '(max-height:1100px)', '(max-height:96px)', 'd'],
  ['a heading word was never written', 'web/bake/said.mjs', "'Order sent',", "'Order sent', 'Zebra',", 'parts'],
  ['all letters land together', 'web/js/words.js', 't += gap * (', 't += 0 * (', 'f'],
  ['choosing a day lays the whole month again', 'web/js/main.js', "t.innerHTML = inner; match(el, t.content)", 'el.innerHTML = inner', 'pages'],
  ['a cake shows before its board is set down', 'web/js/layout.js', 'if (c.awaits) continue; else ', '', 'pages'],
  ['the icing burns out when the page is scrolled', 'web/js/stage.js', 'if (!stale) return; g.blend(null);', "if (!stale) return; g.blend('over');", 'pages'],
  ['a heading comes down on the line under it', 'web/style.css', 'margin:var(--s3) 0 .26em}', 'margin:var(--s3) 0 -.7em}', 'pages'],
  ['a size of letter outside the scale', 'web/style.css', '.about{text-align:center;font-size:var(--text)}', '.about{text-align:center;font-size:19px}', 'parts'],
  ['a space outside the scale', 'web/style.css', 'margin:0 -10px var(--s6)}', 'margin:0 -10px 31px}', 'parts'],
  ['a pace that the design system does not know', 'web/js/pace.js', 'small: 1,', 'small: 2,', 'parts'],
  ['a cake under the mouse waits before it turns', 'web/js/main.js', 'hover.t.round() }, PACE.rest * 1000)', 'hover.t.round() }, 2000)', 'pages'],
  ['orders are open to everyone', 'web/deploy/api/orders.js', 'if (!may(req)) return req.query', 'if (false) return req.query', 'f'],
  ['the browser keeps a copy of the pictures sent', 'web/deploy/api/orders.js', "'image/jpeg'); res.setHeader('Cache-Control', 'no-store')", "'image/jpeg'); res.setHeader('Cache-Control', 'private, max-age=600')", 'f'],
  ['an order can be deleted without the key', 'web/deploy/api/orders.js', "if (!may(req)) return say(res, 401, { wrong: 'key' })\n", '\n', 'f'],
  ['a saved order comes back as a new one', 'web/deploy/api/orders.js', 'at: new Date(at).toISOString()', 'at: new Date().toISOString()', 'f'],
  ['a sent order has no number', 'web/js/order.js', 'number: number(id) })', "number: '' })", 'f'],
  ['the answers of a sent order are forgotten', 'web/js/order.js', 'answers = rows(name)', 'answers = [].concat([])', 'f'],
  ['orders without end are taken', 'web/deploy/api/order.js', 'late.length >= HOUR', 'late.length >= 1e9', 'f'],
  ['letters fly in from afar', 'web/js/shaders.js', 'float up=.42*', 'float up=4.2*', 'parts'],
  ['a cake comes in over the edge', 'web/js/turns/hands.js', 'by: [.045 * s * aim', 'by: [3 * s * aim', 'parts'],
  ['the links at the end float in the middle of a short page', 'web/style.css', 'position:sticky;top:calc(100svh - 92px)', '', 'pages'],
  ['a tap builds the cake before its board is down', 'web/js/main.js', 'if (front?.film?.laid)', 'if (front?.film)', 'pages'],
  ['the icing is only made in windows of one shape', 'web/js/main.js', 'src = home ? art', 'src = home && stage.view.gap[0] < .06 ? art', 'pages'],
  ['the icing is made before it can be seen', 'web/js/main.js', "{ fps: 12, held: true }", '{ fps: 12 }', 'pages'],
  ['the first picture lies beside the film', 'web/index.html', 'h/7.75);', 'h/7.5);', 'pages'],
  ['a phone that plays no film waits for ever', 'web/js/cakeart.js', 'still > 5', 'still > 5e9', 'pages'],
  ['the board of the first picture ends before the window', 'web/index.html', 'A=1.8', 'A=0', 'pages'],
  ['a late answer from the film player stops the film', 'web/js/cakeart.js', 'go && v.pause()', 'v.pause()', 'pages'],
  ['a turned phone keeps the film of the other shape', 'web/js/main.js', 'return X.load.end()', 'void 0', 'pages'],
  ['the release is not named after the page itself', 'web/tools/build.mjs', "['index.html', ", '[', 'pages']
]
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'faults-')), missed = []; let n = 0
try {
  for (const f of fs.readdirSync(root)) if (!['web', 'dist', '.git'].includes(f)) fs.symlinkSync(root + f, path.join(tmp, f))
  for (const [i, [name, file, from, to, part]] of FAULTS.entries()) {
    if (+only ? i + 1 < start : only && !name.includes(only)) continue
    fs.rmSync(path.join(tmp, 'web'), { recursive: true, force: true }); fs.cpSync(root + 'web', path.join(tmp, 'web'), { recursive: true, filter: f => !f.startsWith(root + 'web/assets/') }); fs.rmSync(path.join(tmp, 'web/assets'), { recursive: true, force: true }); fs.symlinkSync(root + 'web/assets', path.join(tmp, 'web/assets'))
    const at = path.join(tmp, file), was = fs.readFileSync(at, 'utf8'), now = was.replace(from, () => to); n++
    if (now === was) { missed.push(name); console.log(`FAIL ${name}: nothing to break, bring faults.mjs up to date`); continue }
    fs.writeFileSync(at, now); const r = spawnSync(process.execPath, ['web/test/all.mjs', part], { cwd: tmp, env: { ...process.env, ONCE: '1' }, encoding: 'utf8', timeout: 400000 }), out = r.stdout + r.stderr, said = /^FAIL .*/m.exec(out)?.[0] || /Error: .*/.exec(out)?.[0] || /waiting for .*/.exec(out)?.[0] || ''
    const caught = r.status !== 0 && !/SyntaxError/.test(out) && /^Failed: (?!.*Build)/m.test(out); if (!caught) { missed.push(name); console.log(`FAIL not noticed: ${name}${r.status ? '\n' + out.slice(-600) : ''}`) } else console.log(`noticed: ${name}. ${said.slice(0, 140)}`)
  }
} finally { fs.rmSync(tmp, { recursive: true, force: true }) }
console.log(`${n - missed.length} of ${n} faults noticed`); process.exit(missed.length ? 1 : 0)
