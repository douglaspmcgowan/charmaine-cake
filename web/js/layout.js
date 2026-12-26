// layout.js: reads the real page (headings, links, buttons, fields) and hands the stage a list of what to draw where. The HTML decides the places; this only breaks lines and measures.
//   data-words="cream|brown"   its text is icing. The font size decides the size. data-fit: as wide as its text. data-span: as large as its box allows
//   data-button                a yellow button under it          data-hollow="depth"   pressed into the icing (data-round: corner in px)
//   data-field                 what is typed in it is icing      data-cake="036"       a cake standing clear of the icing
import * as words from './words.js'
import { clamp } from './stage.js'
import { SPEED } from '../settings.js'
import { calm } from './calm.js'
import { PACE, share } from './pace.js'
const CAP = .78, LEAD = 1.62, TALL = 1.86, known = new WeakMap()
let st, root, focusRing = null, pressed = ''
export const attach = (stage, el) => { st = stage; root = el; words.on.arrived = () => { lay(); st.wake(.3) } }
export const capOf = el => parseFloat(getComputedStyle(el).fontSize) * CAP
const mem = el => { let m = known.get(el); if (!m) known.set(el, m = {}); return m }

// a typed text broken into lines, remembering where each line starts, so the mark for typing can be put anywhere
function flow(text, max, many) { if (!many) return [{ from: 0, text }]; const out = []; let from = 0; for (const p of text.split('\n')) { let at = 0; while (true) { const rest = p.slice(at), s = words.stops(rest); let n = rest.length; if (s[n] > max) { n = s.findIndex(x => x > max) - 1; const sp = rest.lastIndexOf(' ', n); n = Math.max(1, sp > 0 ? sp + 1 : n) } out.push({ from: from + at, text: rest.slice(0, n) }); at += n; if (at >= p.length) break } from += p.length + 1 } return out }

export function layout() {
  const { items, X } = st, all = [...root.querySelectorAll('[data-words],[data-button],[data-hollow],[data-field],[data-cake],[data-state]')].filter(e => e.offsetParent !== null || e.getClientRects().length), list = { words: [], buttons: [], hollows: [], cakes: [] }
  // first the sizes: lines are broken, and every element is made as tall as its icing
  const work = []; for (const el of all) if (el.dataset.words !== undefined) { const m = mem(el), text = el.textContent.trim(), cs = getComputedStyle(el), tone = m.tone = words.written(el, text) ? 'script' : el.dataset.words; let cap = parseFloat(cs.fontSize) * CAP; const fit = el.dataset.fit !== undefined, room = fit ? (parseFloat(cs.maxWidth) || innerWidth - (el.closest('.button') ? 100 : 48)) : el.clientWidth; if (el.dataset.span !== undefined || fit) cap = Math.min(cap, room * .985 / words.measure(text, tone)); work.push([el, m, text, cap, room, fit, cs.textAlign]) }
  const bar = work.filter(x => x[0].closest('.top')); if (bar.length) { const wide = bar.reduce((s, x) => s + words.measure(x[2], 'brown') * x[3], 0), room = root.querySelector('.top').clientWidth - bar.length * 20 - 10, k = Math.min(1, room / wide); for (const x of bar) x[3] *= k }      // the menu always fits on one line, whatever the letters
  for (const [el, m, text, cap, room, fit, align] of work) {
    const lead = m.lead = m.tone === 'script' ? TALL : LEAD, key = [text, m.tone, cap.toFixed(2), room | 0, words.setting()].join('|'); if (m.key !== key || m.gen !== X.gen) { const lines = fit || el.dataset.span !== undefined ? [text] : words.wrap(text, room / cap, m.tone), again = m.text === text && m.gen === X.gen; Object.assign(m, { key, text, cap, gen: X.gen }); m.wide = 0; m.rows = lines.map(t => { const w = words.measure(t, m.tone) * cap; m.wide = Math.max(m.wide, w); return { text: t, w, pieces: words.pieces(t, m.tone) } }); if (!again) { m.start = undefined; m.dur = undefined } }
    const n = m.rows.length || 1; el.style.height = Math.ceil(cap * (1 + (n - 1) * lead) + cap * .5) + 'px'; if (fit) el.style.width = Math.ceil(m.wide) + 'px'; m.align = align
  }
  for (const el of all) if (el.matches('textarea[data-field]')) { const cap = capOf(el), n = flow(el.value, (el.clientWidth - 40) / cap, true).length; el.style.height = Math.max(parseFloat(getComputedStyle(el).minHeight) || 150, n * cap * LEAD + 50) + 'px' }
  // then the places
  const sy = scrollY, place = el => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top + sy, w: r.width, h: r.height } }, btn = new Map()
  for (const el of all) { const d = el.dataset, m = mem(el), r = place(el)
    if (d.button !== undefined) { const b = m.b ||= { el }; Object.assign(b, r); if (b.gen !== X.gen) { b.gen = X.gen; b.start = null; b.show = 0 } list.buttons.push(b); btn.set(el, b); const h = m.h ||= { el, depth: 0 }; Object.assign(h, { x: r.x - 4, y: r.y - 3, w: r.w + 8, h: r.h + 6, round: .25 }); list.hollows.push(h) }
    if (d.hollow !== undefined || d.field !== undefined) { const h = m.h ||= { el, d: 0 }; Object.assign(h, r, { depth: +(d.hollow || (X.kind === 'frosting' ? .10 : .07)) * (document.activeElement === el || d.state === 'focus' ? 1.9 : 1), round: +(d.round || 26) / st.view.k }); list.hollows.push(h) }
    if (d.state === 'pressed' && m.b) { m.b.press = 1; m.h.depth = .06 }                                                        // the parts page holds a part in one state
    if (d.state === 'focus' && d.field === undefined) { const h = m.h ||= { el, d: 0, depth: 0, x: r.x - 2, y: r.y, w: r.w + 4, h: r.h, round: .2 }; h.held = 1; if (!list.hollows.includes(h)) list.hollows.push(h) }
    if (d.cake !== undefined) { const c = m.c ||= { el, id: d.cake }, k = Math.min(r.w, r.h); if (c.gen !== X.gen) { c.gen = X.gen; c.start = null; c.alpha = 0 } Object.assign(c, { x: r.x + (r.w - k) / 2, y: r.y + (r.h - k), w: k, h: k }); list.cakes.push(c) }
    if (d.words !== undefined) { const w = m.w ||= { el }, cap = m.cap; if (m.start === undefined) { m.start = null; w.start = null; if (m.timed !== m.rows) { m.timed = m.rows; m.time = words.hands(m.rows, cap) } w.dur = m.time.dur / SPEED.letters; w.step = m.time.step / SPEED.letters } Object.assign(w, r, { cap, tone: d.words || 'brown', fade: el.closest(':disabled') ? .38 : 1 }); const n = m.rows.length; w.lines = m.rows.map((l, k) => ({ x: m.align === 'center' ? (r.w - l.w) / 2 : m.align === 'right' ? r.w - l.w : 0, y: cap * .25 + k * cap * m.lead, pieces: l.pieces, n, k })); w.button = btn.get(el.closest('[data-button]')); list.words.push(w) }
    if (d.field !== undefined) typed(el, m, r, list.words, list.buttons) }
  for (const b of items.buttons) if (!list.buttons.includes(b) && (b.gen === X.gen || b.put) && b.show > .5 && !calm.matches) { items.taken.push({ ...b, off: X.time }); b.gen = null }
  Object.assign(items, list); ring(); const now = X.gen + list.hollows.map(h => [h.x, h.y, h.w, h.h, h.depth].map(Math.round).join()).join('|'); if (now !== pressed) { pressed = now; st.stale() }          // typing leaves the icing itself alone
  if (X.stayWhen) keep(X.stayWhen); lay(); st.wake(.1)
}

// what is in a field, letter by letter: a new letter is piped as it is typed
function typed(el, m, r, out, strips) {
  const many = el.tagName === 'TEXTAREA', v = el.value, was = m.typed ?? null, cap = capOf(el), max = (r.w - 40) / cap, rows = flow(v, max, many), now = st.X.time, t = m.w ||= { el }; let same = 0; if (was !== null) while (same < v.length && was[same] === v[same]) same++
  let tail = 0; if (was !== null) while (tail < v.length - same && tail < was.length - same && was[was.length - 1 - tail] === v[v.length - 1 - tail]) tail++
  m.typed = v; const focused = document.activeElement === el, at = focused ? el.selectionStart ?? v.length : -1, rowOf = i => { let k = 0; rows.forEach((l, j) => { if (i >= l.from) k = j }); return k }
  let slide = 0; if (!many) { const s = words.stops(v), end = s[s.length - 1], here = at >= 0 ? s[at] : 0; if (end > max) slide = clamp(here - max * .9, 0, end - max) }
  const total = many ? 0 : words.measure(v), pad = !many && getComputedStyle(el).textAlign === 'center' && total < max ? (r.w - total * cap) / 2 : 20; m.rowsAt = { rows, slide, cap, many, pad }; Object.assign(t, r, { cap, tone: 'brown', start: now - 99, dur: 0 }); const top = many ? 25 : (r.h - cap) / 2
  t.lines = rows.map((l, k) => ({ x: pad - slide * cap, y: top + k * cap * LEAD, n: 1, k: 0, pieces: words.pieces(l.text).map(p => { const i = l.from + p.i, fresh = was !== null && i >= same && i < v.length - tail; return { ...p, start: fresh ? now : -99 } }).filter(p => p.x + p.w * .5 >= slide - .05 && p.x + p.w * .5 < slide + max + .6) })); out.push(t)
  // chosen text lies on a strip of yellow, as everything chosen does, one strip a row
  const to = focused ? el.selectionEnd ?? at : -1; if (to > at) { rows.forEach((l, k) => { const a = Math.max(at, l.from) - l.from, b = Math.min(to, l.from + l.text.length) - l.from; if (b <= a) return; const s = words.stops(l.text), x0 = clamp(pad + ((s[a] ?? 0) - slide) * cap - cap * .22, 6, r.w - 6), x1 = clamp(pad + ((s[b] ?? 0) - slide) * cap + cap * .16, 6, r.w - 6); if (x1 > x0) { const c = (m.strips ||= [])[k] ||= { z: 0 }; Object.assign(c, { x: r.x + x0, y: r.y + top + k * cap * LEAD - cap * .2, w: x1 - x0, h: cap * 1.4, start: now - 99, show: 1 }); strips.push(c) } }) }
  if (at >= 0 && !(to > at)) { const k = rowOf(at), l = rows[k], x = words.stops(l.text)[at - l.from] ?? 0, c = m.caret ||= {}, bar = words.pieces('I')[0], g = .72; Object.assign(c, r, { cap: cap * 1.25, tone: 'cream', start: now - 99, dur: 0, lines: [{ x: pad + (x - slide) * cap - cap * .13, y: top + k * cap * LEAD - cap * .12, n: 1, k: 0, pieces: [{ ...bar, x: bar.x * g, w: bar.w * g, start: -99 }] }] }); out.push(c) }
}
export function caretAt(el, x, y) { const m = known.get(el), f = m?.rowsAt; if (!f) return null; const r = el.getBoundingClientRect(), k = f.many ? clamp(Math.floor((y - r.top - 25 + f.cap * .3) / (f.cap * LEAD)), 0, f.rows.length - 1) : 0, l = f.rows[k], s = words.stops(l.text), at = (x - r.left - f.pad) / f.cap + f.slide; let b = 0; s.forEach((v, i) => { if (Math.abs(v - at) < Math.abs(s[b] - at)) b = i }); return l.from + b }

// the ring pressed round whatever the keyboard is on
const seenFocus = el => { try { return el.matches(':focus-visible') } catch { return true } }                    // Safari before 15.4 does not know the word
export function ring() {
  const el = document.activeElement, on = el && el !== document.body && root.contains(el) && seenFocus(el) && !el.matches('h1,h2'), { hollows } = st.items; if (focusRing) focusRing.ring = 0
  for (const h of hollows) h.ring = h.held || 0; if (!on) { st.wake(.1); return } const t = el.dataset.ring ? el.querySelector(el.dataset.ring) || el : el.closest('[data-hollow],[data-button],[data-field]') || el, h = known.get(t)?.h
  if (t.matches('[data-field]')) return st.wake(.1); if (h && hollows.includes(h)) h.ring = 1; else { const r = t.getBoundingClientRect(); focusRing ||= { d: 0, depth: 0, r: 0 }; Object.assign(focusRing, { x: r.left - 2, y: r.top + scrollY, w: r.width + 4, h: r.height, round: .2, ring: 1, r: 0 }); if (!hollows.includes(focusRing)) hollows.push(focusRing) } st.stale(); st.wake(.3)
}

// decide when each thing is laid: in reading order, as it comes near the screen, one flowing into the next
let queue = 0, most = null
export function within(s = PACE.small) { most = s }                                              // the next things are laid in this many seconds: small changes inside a page
export function hold(until) { queue = until }                                        // nothing is laid before this
export function lay() {
  const { items, X, view } = st, now = X.time, still = calm.matches || X.done, near = o => o.y - view.scroll < view.h - 8 && o.y + o.h - view.scroll > -40
  const todo = [...items.buttons.filter(b => b.start == null && near(b)), ...items.words.filter(w => w.start == null && near(w) && words.ready(w))].sort((a, b) => (a.y + (a.lines ? 6 : 0)) - (b.y + (b.lines ? 6 : 0)) || a.x - b.x); if (X.waiting) return
  const step = t => t.lines ? t.step ?? t.dur * .5 : .10, all = todo.reduce((s, t) => s + step(t), 0), quick = Math.min(1, (most ?? PACE.page[X.after ? 'frosting' : X.kind]) / SPEED.letters / (all || 1))      // a full page is laid faster, not over a longer time, and only then by more hands
  const pace = X.after ? 1 : Math.max(.62, quick), most0 = most; most = null
  for (const t of todo) { if (still) { t.start = now - 99; if (t.lines) { t.dur = 0; known.get(t.el).start = t.start } else t.show = 1; continue } const at = Math.max(now, queue, X.after?.(t) ?? 0, t.button?.start > now - 1 ? t.button.start + PACE.label[X.kind] * share(t.button) : 0); t.start = at; if (t.lines) t.dur *= pace; else t.brisk = !!X.after || most0 != null; queue = (t.button ? Math.max(now, queue) : at) + step(t) * quick * (X.after ? .08 : 1); if (t.lines) known.get(t.el).start = at }
  if (queue > now) st.wake(queue - now + 1); if (!X.cakeLater) for (const c of items.cakes) if (c.awaits) continue; else if (c.start == null && c.tex && !near(c)) c.start = now - 99; else if (c.start == null && c.tex) {   // one that is not on the screen yet simply stands there when it is reached
    c.from = X.hintDir ? -X.hintDir : c.x + c.w / 2 < view.w / 2 ? -1 : 1; c.start = still ? now - 99 : Math.max(now, X.after?.(c) ?? 0, X.cakesAt || 0); X.cakesAt = c.start + PACE.next * (c.el.closest('.types') ? .4 : 1); st.wake(c.start - now + 1) }
}
export function keep(pred) {                                          // things that are the same on both pages are simply there, not laid again
  const { items, X } = st; for (const w of items.words) if (pred(w)) { w.start = X.time - 99; w.dur = 0; const m = known.get(w.el); if (m) m.start = w.start }
  for (const c of items.cakes) if (pred(c)) { c.start = X.time - 99; c.alpha = 1 }
}
