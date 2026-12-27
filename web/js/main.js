// main.js: opens the page, follows the address, hands the visitor's finger to the icing, and keeps the order of the making: icing, words, cake.
import { MADE, LOOKS, OPTIONS, SPEED } from '../settings.js'
import { makeStage, clamp, smooth } from './stage.js'
import * as S from './shaders.js'
import * as ground from './ground.js'
import * as words from './words.js'
import * as art from './cakeart.js'
import { layout, lay, within, hold, ring, attach, caretAt } from './layout.js'
import { pageFor, calendar, turnMonth, examples } from './pages.js'; import { pictures, ready as hadPictures } from './pictures.js'; import { inbox, load, tell, look as lookAt } from './inbox.js'; import { w } from './parts.js'
import { TURNS } from './turns/index.js'
import { CAKES, bySlug } from './cakes.js'
import { order, KINDS, missing, after as next, text, post, sms, iso } from './order.js'
import { here, link, visit, watch, place, scrolled, left } from './address.js'
import { calm } from './calm.js'; import { PACE } from './pace.js'
const $ = q => document.querySelector(q), main = $('#main'), cv = $('#icing'), html = document.documentElement, ask = new URLSearchParams(location.search)
const made = Object.hasOwn(LOOKS, ask.get('made')) ? ask.get('made') : MADE, look = { ...LOOKS[made] }; for (const k of ['load', 'letters', 'cake', 'turn']) { const v = ask.get(k), all = k === 'cake' ? OPTIONS.cake : OPTIONS[made][k]; if (all.includes(v)) look[k] = v }
let page = null, stage = null, art_ = null, turning = null, seen = 0, stays = null, press = null, carrying = null, pairHint = null

// ---- without WebGL2: the same page, plain
const face = c => { if (c.dataset.cake.startsWith('own-')) { const p = art.mine(c.dataset.cake); if (p) c.style.backgroundImage = `url(${p.toDataURL()})`; return } c.style.backgroundImage = `url(${new URL(`../assets/cakes/${c.dataset.cake}.webp`, import.meta.url)})` }
const TOLD = { role: 'slider', tabindex: 0, 'aria-valuemin': 0, 'aria-valuemax': 359, 'aria-valuenow': 0, 'aria-valuetext': '0 degrees' }, canTurn = (t, on) => { const here = document.activeElement === t; for (const k in TOLD) if (on) t.setAttribute(k, TOLD[k]); else t.removeAttribute(k); if (!on) { t.setAttribute('role', 'img'); if (here) t.tabIndex = -1, t.focus({ preventScroll: true }) } }          // a cake is only said to turn where it does
function plain() { main.querySelectorAll('[data-turns]').forEach(t => canTurn(t, false)); html.classList.remove('wait', 'soon'); html.style.background = ''; html.classList.add('drawn'); main.querySelectorAll('[data-cake]').forEach(face) }

// ---- the size of things
// The wide home picture (13.4 x 5.6 units) fills the window from top to bottom and its middle is in the middle; the tall one (3.9 x 8.44) fills it from side to side. web/index.html works out the same for the picture that stands there first: change both. gap: how much more than the picture the window shows
const homeView = (w, h) => { const wide = w / h > .95; if (wide) { const k = Math.max(w / 13.4, Math.min(h / 5.6, w / 7.8)); return { wide, k, x: w / 2 - 6.7 * k, y: (h - 5.6 * k) / 2, gap: [0, Math.max(0, (h / k - 5.6) / 2)] } } let k = Math.min(w / 3.9, h / 7.75); if (h > 8.44 * k && w / (h / 8.44) >= 3.6) k = h / 8.44; const full = 8.44 * k, x = w / 2 - 1.95 * k, y = h < full ? -(full - h) * .9 : (h - full) / 2; return { wide, k, x, y, gap: [Math.max(0, x / k), Math.max(0, y / k)] } }
// how far down the page the drawing begins. It stays with the window, but an iPhone moves it along with the page while its keyboard is open
const down = () => scrollY + cv.getBoundingClientRect().top
function measure() {
  if (!stage) return
  const w = html.clientWidth, h = innerHeight, tall = Math.max(h, cv.clientHeight || h); stage.size(w, tall); const home = page.name === 'home'
  if (home) { const v = homeView(w, h); html.classList.toggle('wide', v.wide); ground.across(v.wide); if (ground.G0.home && v.wide !== ground.G0.size[0] > 5) ground.home(stage.g, made).then(() => stage.wake(.3)); for (const [k, x] of [['--k', v.k], ['--x', v.x], ['--y', v.y]]) main.style.setProperty(k, x); stage.look({ k: v.k, ox: -v.x / v.k, oy: -v.y / v.k, home: 1, gap: v.gap, scroll: 0, off: [stage.view.off[0], stage.view.off[1], 0, v.k / 100] }) }
  else { html.classList.remove('wide'); stage.look({ k: 100, ox: 0, oy: 0, home: 0, scroll: down(), off: [stage.view.off[0], stage.view.off[1], 0, 1] }) }
  layout(); art.near(stage, lay)
}


// ---- a second tap that lands where the first one changed the page was meant for the page before it
let tapped = null; const again = e => { if (e.detail && tapped && latest === tapped.n + 1 && performance.now() - tapped.t < 350 && Math.hypot(e.clientX - tapped.x, e.clientY - tapped.y) < 30) { e.preventDefault(); e.stopImmediatePropagation(); return true } }
addEventListener('mousedown', again, true); addEventListener('click', e => { if (!again(e)) tapped = { n: latest, x: e.clientX, y: e.clientY, t: performance.now() } }, true)
// ---- where the finger was, so the change begins there; and a cake that is picked up from a list and set down on its own page
document.addEventListener('pointerdown', e => { press = { x: e.clientX, y: e.clientY, t: performance.now() } }, true)
document.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') press = null }, true)
const origin = () => { if (press && performance.now() - press.t < 2500) return [press.x, press.y]; const a = document.activeElement; if (a && a !== document.body && main.contains(a)) { const r = a.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] } return [innerWidth * .2, innerHeight * .15] }
document.addEventListener('click', e => { const a = e.target.closest?.('.cakes a, .pair a'); if (!a || !stage) return; if (a.closest('.pair')) { pairHint = { dir: /Next/.test(a.getAttribute('aria-label') || '') ? -1 : 1, t: performance.now() }; return }
  const c = stage.items.cakes.find(c => a.contains(c.el)); if (c) carrying = { id: c.id, t: performance.now(), r: { x: c.x, y: c.y - scrollY, w: c.w, h: c.h } } }, true)
function carry(c, from, t0, dur, X) {      // from: where it stood on the list. It is lifted, carried over and set down; it leans the way it goes and the shadow follows it
  const sgn = Math.sign(c.x + c.w / 2 - (from.x + from.w / 2)) || 1
  return T => { const t = clamp((T - t0) / dur), e = smooth(0, .86, t), cur = { x: c.x, y: c.y - scrollY, w: c.w, h: c.h }, f = (a, b) => a + (b - a) * e, settle = t > .86 ? .06 * Math.sin(Math.PI * (t - .86) / .14) : 0
    return { dx: f(from.x, cur.x) - cur.x, dy: f(from.y, cur.y) - cur.y, w: f(from.w, cur.w), h: f(from.h, cur.h), up: Math.max(0, 1.0 * Math.sin(Math.PI * Math.min(1, t / .86)) ** .8 + settle), tilt: sgn * .09 * Math.sin(Math.PI * Math.min(1, t / .86)) * (1 - e), done: t >= 1 } }
}

// ---- problems: what broke and on which page, never what was typed. Only the built site has somewhere to tell
let told = 0; window.TELL = () => { const url = html.dataset.problems; if (!url || !window.PROBLEMS) return; for (; told < window.PROBLEMS.length; told++) navigator.sendBeacon?.(url, JSON.stringify({ release: html.dataset.release, route: here().slice(0, 80), look: made, ...window.PROBLEMS[told] })) }; window.TELL()

// ---- going to an address
const titled = t => t === "Charmaine's Cakes" ? t : t + ", Charmaine's Cakes"
async function go(first) { try { await change(first) } catch (e) { console.error(e); if (window.PROBLEMS?.length < 10) window.PROBLEMS.push({ what: String(e?.message).slice(0, 300), where: 'page' }); window.TELL(); broken() } }
// a page that breaks does not take the site with it: it is shown plainly, with a way on
function broken() { html.classList.remove('iced', made, 'wide'); main.style.minHeight = ''; for (const f of art.films_) f.v.pause(); if (stage) { stage.X.on = false; stage = null } try { page = pageFor(here()); main.innerHTML = link(page.html) } catch { main.innerHTML = link('<h1 tabindex="-1">This page did not open</h1><p><a class="button" href="#/cakes">See the cakes</a></p>') } plain() }
let latest = 0
async function change(first) {
  if (!first) cut?.(); const mine = ++latest, were = place(); if (/^#?\/order\/(idea|summary)/.test(here())) await hadPictures; if (/^#?\/orders/.test(here())) await load(); if (mine !== latest) return
  const next = pageFor(here()), was = page, same = was && was.name === next.name && next.part !== undefined && was.part !== undefined && (!stage || (main.querySelector('h1')?.getBoundingClientRect().top ?? -99) > -8)          // with its heading scrolled away, a step opens from the top like any page

  if (!stage) { page = next; main.innerHTML = link(next.html); main.style.minHeight = ''; document.title = titled(next.title); if (!first) { scrollTo(0, were?.y || 0); focusOn() } if (next.step === 'summary') order.set({ seen: '1' }); plain(); return }
  { const t = document.createElement('template'); t.innerHTML = next.html; await words.ask(t.content); if (mine !== latest || !stage) return }          // its words are at hand before the page turns
  if (next.name === 'home') { ground.across(innerWidth / innerHeight > .95); const p = ground.home(stage.g, made); if (first || !ground.G0.home) { await p; if (mine !== latest || !stage) return } }
  const now_ = performance.now(), carried = carrying && now_ - carrying.t < 1500 && next.name === 'cake' && !tobuild(carrying.id) ? carrying : null, hintDir = pairHint && now_ - pairHint.t < 1500 && next.name === 'cake' && was?.name === 'cake' ? pairHint.dir : 0; carrying = null; pairHint = null
  const { X } = stage, way = calm.matches || look.turn === 'none' || first ? null : look.turn, held = same ? main.querySelector('[data-part]')?.getBoundingClientRect().top : 0
  X.arrive = null; if (way) { const T = TURNS[way], dur = T.dur / SPEED.turn, top = same ? clamp(held - 14, 0, stage.view.h * .7) : 0, o = origin(), dir = hintDir || T.dir(o, stage.view.w), ctx = { w: stage.view.w, h: stage.view.h, ox: o[0], oy: o[1], dir, t0: X.time, dur, top }
    // the menu and an unchanged heading stay, if the new page shows them where they are now
    const oldH1 = main.querySelector('h1')?.textContent, nt = document.createElement('template'); nt.innerHTML = next.html; const there = were?.y ?? (same ? scrollY : 0), still = Math.abs(scrollY - there) < 4, topNext = still && !!nt.content.querySelector('.top') && !!was?.html?.includes('class="top"'), h1 = nt.content.querySelector('h1')?.textContent
    const row = still && same && next.name === 'cakes'; for (const w of stage.items.words) w.stay = !!(topNext && w.el?.closest('.top') || row && w.el?.closest('.types') || still && same && w.el?.matches('h1') && w.el.textContent === h1); stays = { top: topNext, h1: still && same && h1 === oldH1 ? h1 : null, row }; for (const b of stage.items.buttons) b.put = b.stay = row && !!b.el.closest('.types')
    stage.leave(T, ctx, c => c.id === carried?.id && !c.el.closest('.types') || row && !!c.el.closest('.types')); hold(0); X.done = false; X.arrive = T.arrive.bind(T); X.hintDir = hintDir
    X.after = o => ctx.t0 + ctx.dur * Math.min(.96, T.hit(ctx, o.x + (o.w || 0) * (o.lines ? .3 : .5), o.y - scrollY + (o.h || 0) / 2) + (o.lines ? .03 : .08)) } else { X.after = null; stays = null; X.hintDir = 0; X.arrive = null }
  const oldTurner = art_, look_ = hover; art_ = hover = null; for (const t of [oldTurner, look_?.t]) if (t && !(look_?.t === t && carried?.id === look_.id)) setTimeout(() => t.end(), 1300); X.gen = (X.gen || 0) + 1; X.cakesAt = 0; const [ox, oy] = stage.view.off, r = same ? [ox, oy] : [Math.random() * 7.8, Math.random() * 16.88]; if (!first && !calm.matches) { stage.view.off = [...(same ? [Math.random() * 7.8, Math.random() * 16.88] : r), 0, 1] } if (same && held > 14) stage.view.off = [ox, oy, 0, 1]
  const keep = same && !were && scrollY > 0 ? scrollY : 0; for (const c of stage.items.cakes) if (c.film) { c.film.stop(); c.film.end_(); c.film = null } page = next; if (first && set === location.href && !/^order(s|-in)$/.test(next.name)) { set = null; const at = $('[data-pictures]'), t = document.createElement('template'); t.innerHTML = next.html; if (at) at.innerHTML = t.content.querySelector('[data-pictures]').innerHTML } else main.innerHTML = link(next.html); if (html.classList.contains('soon')) [...main.querySelectorAll('[data-cake]')].slice(0, 4).forEach(face); document.title = titled(next.title); if (next.step === 'summary') order.set({ seen: '1' }); if (were?.y) { main.style.minHeight = were.high + 'px'; scrollTo(0, were.y) } else if (!first && !keep) scrollTo(0, 0)
  stage.view.home = -1; X.stayWhen = stays ? w => stays.top && w.el?.closest('.top') || stays.row && w.el?.closest('.types') || stays.h1 && w.el?.matches('h1') && w.el.textContent === stays.h1 : null; measure(); X.stayWhen = null; main.style.minHeight = ''
  if (carried) { const c = stage.items.cakes.find(c => c.id === carried.id), T = TURNS[way], d = T ? T.dur / SPEED.turn : .7; if (c) { c.carried = 1; c.start = X.time - 99; c.alpha = 1; const t0 = X.time; if (look_?.id === carried.id) { c.turner = art_ = look_.t; art_.home() } c.move = carry(c, carried.r, t0, d, X) } }
  if (!first) focusOn(); after(first)
}
const focusOn = () => { const h = main.querySelector('h1'); h?.focus({ preventScroll: true }) }
const repicture = () => { if (!stage) main.querySelectorAll('[data-cake]').forEach(face); else { layout(); art.near(stage, lay); lay() } }
const filmed = async id => { const m = look.cake === 'none' ? null : await art.making(id); if (!m || !stage) return null; madeOnce.add(id); return Object.assign(art.film(stage.g, m.src, { rate: Math.max(1, m.seconds / 4) * SPEED.cake, fps: m.fps || 8, mips: true }), { fade: 1 }) }
// A cake that has not been seen made yet is made: its empty board is set down like any cake, and the work starts as it touches. Nothing of the cake shows before that.
const tobuild = id => !calm.matches && look.cake !== 'none' && !madeOnce.has(id) && art.filmed(id)
async function build(c, coming) {
  const pg = page, ok = () => stage && page === pg, late = new Promise(r => setTimeout(r, 2500)), stand = () => { if (!ok()) return; c.awaits = false; c.start = null; lay(); stage.wake(.3) }; c.awaits = true; c.start = null; c.alpha = 0
  const f = await Promise.race([coming, late]); if (!f || !ok() || !stage.items.cakes.includes(c)) { coming.then(f => f?.end_()); return stand() }
  f.pace(.1); f.play(); c.film = f; await Promise.race([new Promise(r => { const t = setInterval(() => { f.tick(); if (f.ready || f.over || !ok()) { clearInterval(t); r() } }, 30) }), late]); if (!ok()) return
  if (!f.ready || f.over) { c.film = null; f.end_(); return stand() }
  await (stage.X.turn ? new Promise(r => setTimeout(r, 1000 * (1 - stage.X.turn.t) * stage.X.turn.dur * .8)) : 0); if (!ok()) return; c.awaits = false; c.from = 1; c.start = stage.X.time; stage.wake(2); setTimeout(() => { if (ok()) { f.laid = true; f.pace(stage.X.fast); stage.wake(4) } }, PACE.board * 1000 / SPEED.cake / stage.X.fast); return f.end
}
// the film of the cake under the mouse or the finger is sent for before the press
const ahead = async id => { if (!tobuild(id)) return; const m = await art.making(id); if (m) (window.PRELOAD ||= {})[m.src] ||= fetch(m.src).catch(() => null) }
const madeOnce = new Set(), shownOnce = new Set()
function after(first) {
  if (page.name === 'order-in') { const id = here().split('/').pop(), o = inbox.orders.find(o => o.id === id), pg = page; if (o) lookAt(o, () => page === pg && repicture()) }
  if (page.name === 'parts') for (const c of stage.items.cakes) if (c.el.dataset.state === 'turned' && art.turns(c.id)) { c.turner = art.turner(stage.g, c.id, () => stage?.wake(.2)); c.turner.ready.then(() => { c.turner.push(3); c.turner.hold(true) }) }
  if (page.name === 'cake' || page.name === 'home' && !first) { const c = stage.items.cakes[0]; if (c && tobuild(c.id)) build(c, filmed(c.id)) }          // on the first opening of the front page it waits until half the words are down
  const t = main.querySelector('[data-turns]'); if (t) { canTurn(t, true); const c = stage.items.cakes.find(c => c.el === t), say = () => { const n = Math.round(art_?.angle || 0) % 360; t.setAttribute('aria-valuenow', n); t.setAttribute('aria-valuetext', n + ' degrees') }, begin = () => { if (!c.turner) { c.turner = art_ = art.turner(stage.g, c.id, () => stage?.wake(.2)); c.turner.ready.then(on => { if (!on && page === pg) canTurn(t, false) }) } return c.turner }, pg = page, rest = () => begin().ready.then(on => { clearInterval(t.resting); if (on) t.resting = setInterval(() => { if (page !== pg || !stage) return clearInterval(t.resting); if (c.turner?.still) { clearInterval(t.resting); say() } }, 100) }); t.begin = begin; t.rest = rest          // the angle is told once the cake has come to rest
    t.addEventListener('keydown', e => { if (!stage || t.getAttribute('role') !== 'slider' || e.altKey || e.ctrlKey || e.metaKey) return; const d = { ArrowLeft: -1, ArrowRight: 1, ArrowDown: -1, ArrowUp: 1 }[e.key]; if (d) { e.preventDefault(); t.used = 1; begin().nudge(d * 5.2); rest() } if (e.key === 'Home') { e.preventDefault(); t.used = 1; begin().home(); rest() } })
    // once the cake is standing it is turned a little to each side, so it is plain that it can be
    const wait = setInterval(async () => { if (page !== pg || !stage) return clearInterval(wait); if (c.film || c.start == null || stage.X.time < c.start + 1.3 || document.hidden) return; clearInterval(wait); if (navigator.connection?.saveData) return; if (await begin().ready && stage && page === pg && !calm.matches && !t.used && !shownOnce.has(c.id)) { shownOnce.add(c.id); c.turner.show() } }, 300) }
}
// small changes inside a page: the pieces that stay are left alone
function redo(el, inner) { const t = document.createElement('template'); t.innerHTML = inner; match(el, t.content); within(); refresh() }
// what is there is made like what is wanted: only what differs is touched, so letters that say the same are not laid again. Days, cakes and pictures are told apart by what they are, the rest by their place
const keyOf = e => e.nodeType !== 1 ? '#' : e.dataset.day || e.dataset.unpicture || e.dataset.cake || e.id || e.nodeName + '.' + e.className
function match(el, want) {
  const had = [...el.childNodes]; let at = null
  for (const n of [...want.childNodes]) {
    const i = had.findIndex(h => keyOf(h) === keyOf(n) && h.nodeName === n.nodeName), old = i < 0 ? null : had.splice(i, 1)[0], use = old || n, next = at ? at.nextSibling : el.firstChild
    if (use !== next) el.insertBefore(use, next); at = use; if (!old) continue
    if (n.nodeType !== 1) { if (old.data !== n.data) old.data = n.data; continue }
    for (const x of [...old.attributes]) if (!n.hasAttribute(x.name) && x.name !== 'style') old.removeAttribute(x.name)
    for (const x of n.attributes) if (old.getAttribute(x.name) !== x.value) old.setAttribute(x.name, x.value)
    if (n.nodeName !== 'TEXTAREA') match(old, n)
  }
  for (const h of had) h.remove()
}

// ---- what the visitor does
document.addEventListener('click', e => {
  if (e.target.name === 'occasion') order.set({ picked: '1' })                         // also when the one pressed was already chosen: from then on no cake changes it
  const t = e.target.closest('a,button'); if (!t) return; const d = t.dataset
  if (d.like !== undefined) { const c = bySlug(d.like); const o = order.get(); order.set({ like: c.slug, occasion: o.picked && o.occasion ? o.occasion : c.occasion in KINDS ? c.occasion : '' }) }
  if (d.unlike !== undefined) { order.set({ like: '' }); page = { ...page, html: pageFor(here()).html }; if (stage) { redo(main, link(page.html)); repicture() } else go(false); focusOn() }
  if (d.month) { turnMonth(+d.month); redo($('[data-calendar]'), calendar()); ($(`[data-month="${d.month}"]:not(:disabled)`) || $(`[data-month="1"]`))?.focus() }
  if (d.day) { order.set({ date: d.day }); redo($('[data-calendar]'), calendar()); $(`[data-day="${d.day}"]`).focus({ preventScroll: true }); wrong() }
  if (d.by) { const i = $('#people'), v = clamp((parseInt(i.value) || 0) + +d.by, 1, 999); i.value = v; order.set({ people: String(v) }); wrong(); refresh() }
  if (d.clear !== undefined) { order.clear(); pictures.clear(); visit('#/order') }
  if (d.undo !== undefined) { order.undo(); pictures.undo(); visit('#/order/summary') }
  if (d.send) send(d.send)
  if (d.add !== undefined) $('[data-file]').click()
  if (d.unpicture) { pictures.drop(d.unpicture); order.set({ id: '' }); redo($('[data-pictures]'), examples()); repicture(); $('[data-add]')?.focus({ preventScroll: true }) }
  if (d.out !== undefined) tell({ out: true }).then(() => go(false))
  if (d.mark) desk({ state: d.mark }); if (d.mail !== undefined) desk({ mail: true })
  if (d.remove !== undefined) { if (d.sure === undefined) { d.sure = ''; t.firstChild.textContent = 'Delete for good'; refresh() } else desk({ remove: true }) }
})
const refresh = () => { if (stage) layout() }
// what is missing, said under its own field where there is more than one, and gone to
let amiss = []
function wrong(list) { const all = amiss = list || []; let changed = false; for (const p of main.querySelectorAll('[data-wrong]')) { const t = all.filter(([id]) => !p.dataset.wrong || p.dataset.wrong === id).map(m => m[1]).join(' '); if ((p.dataset.is || '') === t) continue; p.dataset.is = t; p.innerHTML = t && w(t); changed = true } if (!changed) return
  for (const i of main.querySelectorAll('input,textarea')) { const bad = all.some(([id]) => id === i.id || id === i.name); if (bad) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid') } refresh() }
async function add(files) { if (!files.length) return; tellOf('Adding.'); const wrong = await pictures.add(files); order.set({ id: '' }); if (page.step !== 'idea') return; redo($('[data-pictures]'), examples()); repicture(); tellOf(wrong) }
const tellOf = t => { const p = $('[data-said]'); if (p) { p.innerHTML = t && w(t); refresh() } }
// one order that came in: marked, emailed or deleted
async function desk(v) { const id = here().split('/').pop(), bad = await tell({ id, ...v }); if (bad === 'mail') return say('The email did not go. Try again later.'); if (bad === 'lost') return say('That did not work. Try again.'); v.mail && !bad ? go(false) : visit('#/orders') }
const say = t => { const p = $('[data-done]'); if (!p) return; p.innerHTML = '<span data-words="brown"></span>'; p.firstChild.textContent = t; refresh() }
let sending = false; async function send(way) {
  const body = text(bySlug(order.get().like)?.name); if (way === 'text') { location.href = sms(body); return say('The order is in your messages. Send it from there.') }
  if (way === 'send') { if (sending) return; sending = true; say('Sending.'); const wrong = await post(bySlug(order.get().like)?.name, pictures.out()); sending = false; if (wrong) return say(wrong); order.done(bySlug(order.get().like)?.name); pictures.clear(); return visit('#/order/sent') }
  let ok = true; try { await navigator.clipboard.writeText(body) } catch { const f = document.activeElement, a = Object.assign(document.createElement('textarea'), { value: body }); a.style.cssText = 'position:fixed;opacity:0'; document.body.append(a); a.select(); ok = document.execCommand('copy'); a.remove(); f?.focus({ preventScroll: true }) } say(ok ? 'Copied.' : 'Copying did not work. Try again.')
}
document.addEventListener('submit', async e => { e.preventDefault(); if (page.name === 'orders') { const k = $('#key'), bad = await tell({ key: k.value.trim() }); if (!bad) return go(false); wrong([['key', bad === 'key' ? 'That key is not right.' : 'That did not work. Try again.']]); return k.focus() } const s = page.step; if (!s || s === 'summary') return; const m = missing[s](); if (m.length) { wrong(m); ({ occasion: main.querySelector('[name=occasion]'), date: main.querySelector('[data-day][tabindex="0"]') }[m[0][0]] || $('#' + m[0][0]))?.focus(); return } visit('#/order/' + next(s)) })
document.addEventListener('change', e => { if (e.target.matches('[data-file]')) return add([...e.target.files]); if (e.target.name !== 'occasion') return; order.set({ occasion: e.target.value }); $('[data-undo]')?.remove(); wrong(); for (const l of main.querySelectorAll('.kind .choice')) { const on = l.parentNode.contains(e.target); if (on) l.dataset.button = ''; else delete l.dataset.button } refresh() })
document.addEventListener('keyup', e => { if (e.key === ' ' && e.target.name === 'occasion') order.set({ picked: '1' }) })      // a browser sends no click for a choice that is already made
document.addEventListener('input', e => { const { name: n } = e.target; if (n === 'people') e.target.value = e.target.value.normalize('NFKC').replace(/(\d)[.,](?!\d{3}(\D|$)).*/, '$1').replace(/\D/g, ''); if (page.name === 'orders') return refresh(); if (n && n !== 'occasion') { order.set({ [n]: e.target.value }); wrong(amiss.filter(([id]) => id !== n)) } refresh() })
addEventListener('storage', () => { const o = order.get(); for (const i of main.querySelectorAll('[data-field]')) if (i !== document.activeElement && i.name in o && i.value !== o[i.name]) i.value = o[i.name]; refresh() })          // answered in another window
document.addEventListener('keyup', e => /^(Arrow|Home|End)/.test(e.key) && e.target.matches?.('[data-field]') && refresh())                     // not every browser says when the place in a field moves
document.addEventListener('selectionchange', () => document.activeElement?.matches?.('[data-field]') && refresh())
document.addEventListener('focusin', () => { if (stage) { const f = document.activeElement; if (f?.matches('[data-field]')) refresh(); ring() } }); document.addEventListener('focusout', () => setTimeout(refresh, 0))
document.addEventListener('keydown', e => { const b = e.target.closest?.('[data-day]'); if (!b || e.altKey || e.ctrlKey || e.metaKey) return; const d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key]; if (!d) return; e.preventDefault(); const t = new Date(b.dataset.day + 'T12:00'); t.setDate(t.getDate() + d); if (iso(t) < iso(new Date())) return; let n = $(`[data-day="${iso(t)}"]`); if (!n) { turnMonth(d > 0 ? 1 : -1); redo($('[data-calendar]'), calendar()); n = $(`[data-day="${iso(t)}"]`) } main.querySelectorAll('[data-day]').forEach(x => x.tabIndex = x === n ? 0 : -1); n?.focus({ preventScroll: true }) })

// a cake in the list turns round while the mouse rests on it
let hover = null
function round(c) { if (calm.asked || !art.turns(c.id)) return; setTimeout(() => { if (!c.over || !stage?.items.cakes.includes(c)) return; if (hover?.c !== c) { if (hover) { hover.t.end(); hover.c.turner = null } hover = { c, id: c.id, t: art.turner(stage.g, c.id, () => stage?.wake(.2)) }; c.turner = hover.t } hover.left = 0; hover.t.round() }, PACE.rest * 1000) }

// ---- the finger. Up and down scrolls, as anywhere; sideways, or resting, marks the icing
function hands() {
  let wait = null, press = null, spin = null, rests = null; const at = e => stage.unit(e.clientX, e.clientY + (page.name === 'home' ? 0 : scrollY)), btn = t => stage.items.buttons.find(b => b.el === t), cake = t => stage.items.cakes.find(c => t.contains(c.el)), hol = t => stage.items.hollows.find(h => h.el === t)
  // on: pressed. A mouse over it is a fingertip resting on it: it gives a little
  const set = (t, on) => { const b = btn(t), c = cake(t), h = hol(t), light = t === rests; if (b) { b.press = on ? 1 : light ? .32 : 0; if (h) h.depth = on ? .06 : light ? .018 : 0 } else if (h && h.el.dataset.hollow) h.depth = +(h.el.dataset.hollow) * (on ? 1.8 : light ? 1.35 : 1); if (c) c.lift = on ? .01 : c.over ? .24 : 0; stage.wake(.5) }
  addEventListener('pointerdown', e => {
    if (!stage) return; if (skip()) return; if (e.button || !stage.X.on) return; const turn = e.target.closest('[data-turns]'), t = e.target.closest('a,button,label'); if (turn?.getAttribute('role') === 'slider') { spin = { id: e.pointerId, x: e.clientX, el: turn }; return } if (t) { press = t; set(t, true); return } if (e.target.closest('input,textarea,.try')) return
    const p = at(e); if (e.pointerType === 'mouse' || page.name === 'home') stage.down(e.pointerId, p); else { wait = { id: e.pointerId, x: e.clientX, y: e.clientY, p, t: setTimeout(() => { if (wait && stage) stage.down(wait.id, wait.p); wait = null }, 110) } }
  })
  addEventListener('pointermove', e => {
    if (!stage) return; if (spin?.id === e.pointerId) { const d = e.clientX - spin.x; if (!spin.on && Math.abs(d) < 5) return; if (!spin.on) { spin.on = true; try { spin.el.setPointerCapture(e.pointerId) } catch { } } spin.el.begin().hold(true); spin.el.used = 1; art_.push(-d / 440 * art.VIEWS); spin.x = e.clientX; return }
    if (wait?.id === e.pointerId && Math.abs(e.clientX - wait.x) > 6 && Math.abs(e.clientX - wait.x) > Math.abs(e.clientY - wait.y)) { clearTimeout(wait.t); stage.down(wait.id, wait.p); wait = null } if (stage.hand?.n === e.pointerId) { const c = e.getCoalescedEvents?.() || []; stage.move(e.pointerId, (c.length ? c : [e]).map(at)) }
    if (e.pointerType === 'mouse') { const on = e.target.closest?.('a,button,label') || null; if (on !== rests) { const was = rests; rests = on; if (was && was !== press) set(was, false); if (on && on !== press) set(on, false) } const t = e.target.closest?.('.cakes a'); for (const c of stage.items.cakes) { const o = !!t && t.contains(c.el); if (o !== !!c.over) { c.over = o; c.lift = o ? .24 : 0; if (o) c.side = e.clientX < c.x + c.w / 2 ? -1 : 1; stage.wake(.4); if (o) { round(c); setTimeout(() => c.over && ahead(c.id), 150) } } if (o) c.grip = clamp((e.clientX - c.x) / c.w * 2 - 1, -1, 1) } if (hover && !hover.c.over && !hover.left) { hover.left = 1; hover.t.home() } }
  })
  const up = e => { if (!stage) return void (wait = press = spin = null); if (wait) { clearTimeout(wait.t); if (e.type === 'pointerup' && wait.id === e.pointerId) { stage.down(wait.id, wait.p); const id = wait.id; setTimeout(() => stage?.up(id), 70) } wait = null } if (press) { const t = press; press = null; setTimeout(() => stage && set(t, false), 90) } if (spin) { if (spin.on) { art_?.hold(false); art_?.nudge(0); spin.el.rest() } spin = null } stage.up(e.pointerId) }
  addEventListener('keydown', skip); addEventListener('pointerup', up); addEventListener('pointercancel', up)
  document.addEventListener('click', e => { const f = e.target; if (f.matches?.('[data-field]')) { const i = caretAt(f, e.clientX, e.clientY); if (i != null && f.selectionStart === f.selectionEnd) f.setSelectionRange(i, i) } })
  document.addEventListener('dragstart', e => e.preventDefault())
}
let skipping = null, cut = null; const skip = () => { if (!skipping) return false; const s = skipping; skipping = null; s(); return true }

// ---- the first time: icing, then words, then the cake, one flowing into the next. A tap makes it go faster
const shown = (when = () => true) => requestAnimationFrame(() => requestAnimationFrame(function look() { if (!when()) return requestAnimationFrame(look); html.classList.add('drawn'); html.classList.remove('soon'); html.style.background = '' }))   // the canvas is seen only once something is drawn on it
// once the canvas is seen and drawing runs evenly: three pictures in a row without a pause, or a second and a half at most
const steady = () => new Promise(r => { let n = 0, was = 0, from = 0; requestAnimationFrame(function look(t) { if (html.classList.contains('drawn')) { from ||= t; n = t - was < 90 ? n + 1 : 0; if (n > 2 || t - from > 1500) return r() } was = t; requestAnimationFrame(look) }) })
async function opening() {
  const { X, g } = stage, home = page.name === 'home', wide = html.classList.contains('wide'), src = home ? art.loading(look.load + (wide ? '-wide' : '')) : null
  if (calm.matches || look.load === 'none' && look.cake === 'none' || html.classList.contains('soon') && performance.now() > 1050) {          // the last: the words have been there to read already, so they simply turn into icing
     X.done = true; X.waiting = false; X.on = true; lay(); stage.wake(.5); shown(); return }
  X.waiting = true; X.cakeLater = home;
  let icingDone, first = null; const iced = new Promise(r => icingDone = r)
  if (!src) icingDone(); else { const f = first = art.film(g, src, { fps: 12, held: true }); await new Promise(r => { if (f.v.readyState >= 1) r(); else { f.v.addEventListener('loadedmetadata', r, { once: true }); setTimeout(r, 3000) } }); const base = Math.max(.5, (f.length || 3) / PACE.opening) * SPEED.load; let fade = 1; f.pace(base); f.play()
    X.load = { tick(dt) { if (html.classList.contains('wide') !== wide) return X.load.end(); f.tick(); if (f.over || f.length && f.time > f.length - .25 * f.rate) icingDone(); if (f.over) { fade -= dt / .22; if (fade <= 0) { X.load = null; f.end_() } } }, draw(g, P, v, w, h, under) { if (!f.ready) { g.clear(null, w, h, [.95, .93, .90, 1]); return true } under(); g.blend('over'); g.draw(P('load', S.VS, S.LOAD), { film: f.tex, film0: f.tex0, go: f.k, alpha: clamp(fade), V: v, gap: stage.view.gap, keep: wide ? [5, 2.1] : [1.35, 3] }, null, w, h); g.blend(null); return true } }; X.load.fast = () => f.pace(3 * base); X.load.end = () => { f.stop(); f.end_(); X.load = null; icingDone() } }
  const front = stage.items.cakes[0], made_ = home && front ? await filmed(front.id) : null
  if (!stage) return; const pg = page, on = () => stage && page === pg, over = () => { if (cut === stop) cut = null; skipping = null; X.fast = 1 }, stop = () => { X.waiting = X.cakeLater = false; X.load?.end(); if (made_ && front.film !== made_) made_.end_(); over() }; cut = stop
  skipping = () => { X.fast = PACE.hurry; X.load?.fast(); if (front?.film?.laid) front.film.pace(PACE.hurry); stage.wake(4) }                     // a tap: the hands work four times as fast, and nothing is jumped over: the cake still waits for its board
  X.on = true; stage.wake(1); shown(() => !first || first.ready || first.over); if (first) steady().then(() => first.go()); await iced; if (!on()) return
  X.waiting = false; lay(); stage.wake(3); if (!home) { setTimeout(() => on() && over(), 900); return }
  const start = X.time + (Math.max(0, ...stage.items.words.map(w => (w.start ?? 0) + w.dur)) - X.time) * .5; await new Promise(r => { const t = setInterval(() => { if (!on() || X.time >= start) { clearInterval(t); r() } }, 30) }); if (!on()) return
  X.cakeLater = false; if (made_) { await build(front, Promise.resolve(made_)); await made_.end; if (on()) over() } else { lay(); stage.wake(2); setTimeout(() => on() && over(), 900) }
}

// ---- open
// An inner page can be read and used before its icing is there. It is set out once, with the answers so far, and is not replaced when the icing comes, so nobody loses their place in a field.
let set = null
function setOut() {
  const was = [...main.querySelectorAll('[name=occasion],[data-field]')].filter(i => i.type === 'radio' ? i.checked : i.value).map(i => [i.type === 'radio' ? `input[name="${i.name}"][value="${i.value}"]` : `[name="${i.name}"]`, i.value]), f = document.activeElement, at = main.contains(f) && f.id
  main.innerHTML = link(page.html); set = location.href
  for (const [q, v] of was) { const i = $(q); if (!i) continue; if (i.type === 'radio') { i.checked = true; i.dispatchEvent(new Event('change', { bubbles: true })) } else if (i.value !== v) { i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })) } }
  if (at) $('#' + at)?.focus({ preventScroll: true })
}
async function begin() {
  page = pageFor(here()); if (html.classList.contains('soon')) setOut(); stage = ask.has('plain') ? null : makeStage(cv); let ready = !stage, late = false; watch(() => { if (ready || !stage) go(false); else late = true }); { const was = left(); if (was?.y) { main.style.minHeight = was.high + 'px'; scrollTo(0, was.y) } } addEventListener('scroll', () => scrolled(scrollY, main.offsetHeight), { passive: true }); if (!stage) { go(true); return }
  if (window.CAKE_DPR) stage.X.dpr = window.CAKE_DPR; if (window.CAKE_HOLD) stage.X.hold = true
  html.classList.add('iced', made); html.classList.remove('wait'); stage.X.kind = made; stage.X.gen = 1; stage.X.waiting = true; attach(stage, main); ground.blank(stage.g); try { ground.across(innerWidth / innerHeight > .95); await Promise.all([ground.page(stage.g, made), words.open(stage.g, look.letters)]); html.classList.toggle('script', words.joined()); do { late = false; await go(true) } while (late); ready = true }   // an address changed while the icing was still coming is followed here
  catch (e) { console.error(e); html.classList.remove('iced', made); stage = null; go(true); return }
  hands(); let last = [html.clientWidth, innerHeight]; new ResizeObserver(() => { const n = [html.clientWidth, innerHeight]; if (n[0] !== last[0] || page.name === 'home' && Math.abs(n[1] - last[1]) > 1) { last = n; measure() } }).observe(html); addEventListener('resize', () => { const n = [html.clientWidth, innerHeight]; if (n[0] !== last[0] || Math.abs(n[1] - last[1]) > 90 || page.name === 'home') { last = n; measure() } })
  const moved = () => { if (!stage || page.name === 'home') return; stage.view.scroll = down(); stage.wake(.05); art.near(stage, lay); lay() }; addEventListener('scroll', moved, { passive: true }); for (const t of ['scroll', 'resize']) window.visualViewport?.addEventListener(t, moved); document.addEventListener('visibilitychange', () => { if (!stage) return; for (const f of art.films_) { if (document.hidden) f.v.pause(); else if (!f.over && f.v.paused && f.v.currentTime > 0) f.v.play().catch(() => f.stop()) } stage.wake(.3) })
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (!stage) return; skipping = null; cut?.(); stage.X.load?.end(); stage.X.on = false; html.classList.remove('iced', made); stage = null; plain() })
  try { await opening() } catch (e) { console.error(e); if (window.PROBLEMS?.length < 10) window.PROBLEMS.push({ what: String(e?.message).slice(0, 300), where: 'opening' }); window.TELL(); skipping = null; cut = null; broken(); return }
  if (ask.has('try') && !('real' in html.dataset)) (await import('./try.js')).panel({ made, look, stage })
}
window.CAKE = { get stage() { return stage }, get page() { return page }, look, layout, steps(n = 1, dt = 1 / 30) { for (let i = 0; i < n; i++) stage.advance(dt); stage.paint() }, skip, get opening() { return !!cut } }
begin().finally(() => window.CAKE.open = true)
