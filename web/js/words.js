// words.js: everything about lettering. The page asks for the width of a text and for its pieces; where the pieces come from is settled here:
// a whole line baked by Blender, letters from a baked alphabet, or, for signs nobody baked, letters worked out in the browser from a font.
// Everything is measured with capitals 1 high. A piece is { set, uv, x, y, w, h, t0, t1 }: which pictures, where in them, where it goes, and when it is laid.
import { relief } from './relief.js'
import { HAVE } from './have.js'
import { file as bring, picture } from './get.js'
import { VS, SPLIT } from './shaders.js'
const rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x) }
let G, style = 'chunky', sets = {}, lines = new Map(), own = null, script = null                            // script: every word of the headings and buttons, joined up; their pictures are fetched when a page needs them
const plain = s => s.replace(/[’‘]/g, "'").replace(/[“”]/g, '"').replace(/[\u2010-\u2015]/g, '-')
export const spell = s => plain(s).toUpperCase()
const root = new URL('../assets/words/', import.meta.url).href, of = tone => sets[tone] || sets.brown || sets.cream

// ---- letters worked out here
const FACE = 'Playpen', CAP = 60, CW = 128, CH = 128
const MOST = 256, BASE = 98
// accents, as strokes of a round tip over a capital whose middle is at 0 and whose top is at 38. An accented letter is the letter made by hand with one of these laid on it
const MARKS = { '\u0300': 'M-9 15L5 27', '\u0301': 'M9 15L-5 27', '\u0302': 'M-13 27L0 15L13 27', '\u0303': 'M-15 25C-9 13-4 16 0 20S9 26 15 15', '\u0308': 'M-11 22h.1M11 22h.1', '\u030a': 'M7 20A7 7 0 1 1 6.9 19', '\u030c': 'M-13 15L0 27L13 15', '\u0327': 'M1 101C10 104 9 114-5 114', '\u0304': 'M-12 22H12', '\u0306': 'M-12 15C-9 29 9 29 12 15', '\u0307': 'M0 22h.1', '\u030b': 'M-5 15L-13 27M11 15L3 27', '\u0328': 'M9 98C1 106 3 115 13 113' }
const MORE = ['•', ...Object.keys(MARKS), ...'ÆØŒÐÞŁ%#$€£*=_;[]~<>½°+@&']          // drawn along with the first one needed, as each drawing takes a moment. Past MOST a letter is shown as a dot
const apart = (ch, a) => { if (!a || a.glyphs.has(ch)) return [ch]; const d = [...ch.normalize('NFD')]; return d.length === 2 && a.glyphs.has(d[0]) && MARKS[d[1]] ? d : [ch] }
function ownGlyphs(chars) {
  const all = [...new Set(['•', ...(own?.chars || MORE), ...chars])].slice(0, MOST), cols = 16, rows = Math.max(4, 2 ** Math.ceil(Math.log2(Math.ceil(all.length / cols)))), w = cols * CW, h = rows * CH, cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), c = cv.getContext('2d', { willReadFrequently: true }), fat = style === 'cutouts' ? 1 : 3
  c.fillStyle = c.strokeStyle = '#fff'; c.lineJoin = c.lineCap = 'round'; c.lineWidth = fat; c.textBaseline = 'alphabetic'; c.font = `600 ${CAP / .70}px ${FACE}, "Trebuchet MS", sans-serif`; const g = new Map()
  all.forEach((ch, i) => { const x = i % cols * CW, y = (i / cols | 0) * CH, mark = MARKS[ch], adv = mark ? 0 : c.measureText(ch).width; c.save(); c.beginPath(); c.rect(x + 1, y + 1, CW - 2, CH - 2); c.clip(); if (mark) { c.translate(x + 64, y); c.lineWidth = /h\.1/.test(mark) ? 12 : 9; c.stroke(new Path2D(mark)); c.lineWidth = fat } else { c.fillText(ch, x + 20, y + BASE); c.strokeText(ch, x + 20, y + BASE) } c.restore(); g.set(ch, [{ uv: [x / w, y / h, (x + CW) / w, (y + CH) / h], x: -(mark ? 64 : 20) / CAP, y: -(BASE - CAP) / CAP, w: CW / CAP, h: CH / CAP, adv: mark ? 0 : (adv + fat * .6) / CAP }]) })
  const d = c.getImageData(0, 0, w, h).data, m = new Float32Array(w * h); for (let i = 0; i < m.length; i++) m[i] = d[i * 4 + 3] / 255
  const r = relief(m, w, h, { round: style === 'cutouts' ? 4 : 9, flat: style === 'cutouts' ? .1 : .2, colour: [1, .965, .90], drop: 7 }); for (let i = 0; i < w * h; i++) r.cast[i * 4 + 1] = 255 * Math.min(1, Math.max(0, (i % w % CW - 14) / (CW - 40)))
  if (own) G.drop(own.ink, own.cast); const up = b => G.texture(w, h, { from: new ImageData(b, w, h), mips: true }); own = { own: true, chars: all, glyphs: g, ink: up(r.ink), cast: up(r.cast) }
}
const need = (s, a) => { const miss = [...s].flatMap(ch => apart(ch, a)).filter(ch => ch !== ' ' && !a?.glyphs.has(ch) && !own?.glyphs.has(ch)); if (miss.length && !(own?.chars.length >= MOST)) ownGlyphs(own || a ? miss : [...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,\'&@+/-:?!()"', ...miss]) }
// the letters of a text one after another: [set, drawing, where it starts], and the whole width
function run(text, tone) {
  const s = spell(text), a = of(tone); need(s, a); let x = 0, was = null; const out = [], at = [0], used = {}
  ;[...s].forEach((full, i) => { const [ch, mark] = apart(full, a), over = m => { const g = own.glyphs.get(m)?.[0]; if (g) out.push([own, g, was.x + was.wide / 2, i]) }; if (MARKS[ch] && was) { over(ch); at.push(x); return } if (ch === ' ') { const p = was?.baked && a.pairs?.[was.ch]?.[' ']; x = p ? was.x + p : x + (a?.space ?? .42); was = null; at.push(x); return } const all = a?.glyphs.get(ch), k = used[ch] = (used[ch] ?? Math.floor(rnd(s.length + ch.charCodeAt(0)) * 7)) + 1, g = all ? all[k % all.length] : (own.glyphs.get(ch) || own.glyphs.get('•'))[0]; if (was && all) { const p = a.pairs?.[was.ch]?.[ch]; if (p != null && was.baked) x = was.x + p } out.push([all ? a : own, g, x, i]); was = { ch, x, baked: !!all, wide: all ? g.x * 2 + g.w : g.adv }; if (mark) over(mark); x += g.adv; at.push(x) }); return { out, at, w: x, s }
}

export async function open(gfx, name) {
  G = gfx; style = name; if (own) { G.drop(own.ink, own.cast); own = null } for (const s of [...Object.values(sets), ...lines.values()]) { G.drop(s.ink, s.cast); if (s.when) G.drop(s.when) } sets = {}; lines = new Map(); if (script) for (const e of script.values()) drop(e); script = null
  try { await document.fonts.load(`800 40px ${FACE}`) } catch { }
  if (HAVE.words?.includes(name)) await load(name)
}
export const joined = () => !!script                                           // the letters run into one another: they stand taller and hang lower than capitals
export const setting = () => style === 'cutouts' || style === 'ropes' ? 1 : 0       // laid down whole, piece by piece, or piped along its length
let split; async function pair(file, w, h) { const i = await picture(root + file); split ||= G.program(VS, SPLIT); const c = G.texture(0, 0, { from: i }), a = G.target(w, h, { mips: true }), b = G.target(w >> 1, h >> 1, { mips: true }); G.draw(split, { c, half_: 0 }, a.f, w, h); G.draw(split, { c, half_: 1 }, b.f, w >> 1, h >> 1); for (const t of [a, b]) { G.mips(t.t); G.gl.deleteFramebuffer(t.f) } G.drop(c); return { ink: a.t, cast: b.t } }
async function load(name) {
  const twin = { loose: 'chunky', ropes: 'cutouts' }[name] || name, json = f => bring(root + f).then(r => r.json()), [index, alphabet] = await Promise.all([json('index.json'), json('alphabet.json')]), a = alphabet[twin] || {}     // the script styles write the name; the small words with them come from their sister in capitals

  await Promise.all(['brown', 'cream'].map(async tone => {
    const t = a[tone]; if (!t) return; const [w, h] = t.px, c = t.cap * t.u, glyphs = new Map(); for (const [ch, all] of Object.entries(t.glyphs)) glyphs.set(ch, all.map(([x, y, gw, gh, ox, oy]) => ({ uv: [x / w, y / h, (x + gw) / w, (y + gh) / h], x: -ox / c, y: 1 - oy / c, w: gw / c, h: gh / c, adv: 0 })))
    const pairs = {}; let gap = 0, m = 0; for (const [p, row] of Object.entries(a.pairs)) { pairs[p] = {}; let sum = 0, n = 0; for (const [q, d] of Object.entries(row)) if (d > 0) { pairs[p][q] = d / 120; if (/[A-Z0-9]/.test(q)) { sum += d / 120; n++ } } if (row[' '] && n) { gap += row[' '] / 120 - sum / n; m++ } glyphs.get(p)?.forEach(g => { g.adv = n ? sum / n : g.w }) } sets[tone] = { ...await pair(t.file, w, h), glyphs, pairs, brown: tone === 'brown', space: m ? gap / m : .42, tint: t.tint }
  }))
  const all = Object.entries(index[name] || {}); if (all.some(([, e]) => e.brown?.word)) script = new Map(all.filter(([, e]) => e.brown?.word).map(([text, { brown: e }]) => { const c = e.cap; return [text, { e, used: 0, coming: null, set: { ink: null, cast: null, tint: e.tint, brown: true, caps: e.long / c, rate: .115 * c / e.long }, adv: (e.ink[1] - e.ink[0]) / c, x: -e.ink[0] / c, y: 1 - e.baseline[0] / c, w: e.size[0] / c, h: e.size[1] / c }] }))
  await Promise.all(all.flatMap(([text, e]) => e.big ? [['cream', text, e.big]] : e.brown && text === 'See the cakes' ? [['brown', text, e.brown]] : []).map(async ([tone, text, e]) => {
    const [w, h] = e.px, c = e.cap, set = { ...await pair(e.file, w, h), tint: e.tint, brown: tone === 'brown', caps: e.long && e.long / c, rate: e.long && .115 * c / e.long, adv: (e.ink[1] - e.ink[0]) / c }, y = 1 - e.baseline[0] / c, x0 = -e.ink[0] / c, P = (l, r, t0, t1) => ({ set, uv: [l, 0, r, 1], x: x0 + l * e.size[0] / c, y, w: (r - l) * e.size[0] / c, h: e.size[1] / c, t0, t1 })
    if (e.path && style !== 'ropes') set.when = timed(e, w, h)
    set.pieces = e.pieces && style !== 'ropes' ? e.pieces.map((p, i) => { const L = e.pieces, l = i ? (L[i - 1][3] + p[1]) / 2 / w : 0, r = i < L.length - 1 ? (p[3] + L[i + 1][1]) / 2 / w : 1; return P(l, r, p[0] * .8, p[0] * .8 + .2) }) : letters(e).map(l => ({ ...P(l.u[0], l.u[1], 0, 1), cut: l.cut })); lines.set(tone + spell(text), set)
  }))
}
// a rolled word as the letters it is put down in: where each is in the picture, and the two lines it was cut along, left and right, each at eight places from the top edge to the bottom
function letters(e) {
  if (style !== 'ropes' || !e.cuts) return [{ u: [0, 1] }]; const c = [Array(8).fill(-1), ...e.cuts, Array(8).fill(2)], m = .10 * e.cap / e.size[0]
  return c.slice(1).map((r, i) => { const l = c[i]; return { u: [Math.max(0, Math.min(...l) - m), Math.min(1, Math.max(...r) + m)], cut: [...l, ...r] } })
}
// when each spot of a piped line is covered, from the nozzle's own path: the first moment the round end of the rope reaches it
function timed(e, w, h) {
  const W = w >> 1, H = h >> 1, z = e.u / 2, m = new Float32Array(W * H).fill(9), near = m.slice(), put = (t, x, y, r) => { const R = r * 2.4, x0 = Math.max(0, Math.floor(x - R)), x1 = Math.min(W - 1, Math.ceil(x + R)), y0 = Math.max(0, Math.floor(y - R)), y1 = Math.min(H - 1, Math.ceil(y + R)); for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const d = Math.hypot(i + .5 - x, j + .5 - y), q = j * W + i, k = d < r ? 0 : d / r; if (d < R && (k < near[q] || !k && t < m[q])) { m[q] = t; near[q] = k } } }
  const P = e.path, on = t => !e.strokes || e.strokes.some(s => t >= s[0] - 1e-4 && t <= s[1] + 1e-4); for (let k = 0; k < P.length; k++) { const a = P[k], b = P[k + 1]; put(a[0], a[1] * z, a[2] * z, a[3] * z); if (!b || !on((a[0] + b[0]) / 2)) continue; const n = Math.ceil(Math.hypot(b[1] - a[1], b[2] - a[2]) * z * 3); for (let i = 1; i < n; i++) { const f = i / n; put(...a.map((v, q) => (v + (b[q] - v) * f) * (q ? z : 1))) } }
  for (let pass = 0; pass < 14; pass++) { const o = m.slice(); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) if (o[j * W + i] > 2) { let c = 9; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const v = i + a < 0 || i + a >= W ? 9 : o[(j + b) * W + i + a] ?? 9; c = Math.min(c, v) } if (c < 2) m[j * W + i] = c + .0015 } }       // carried on past the edges, for the shade
  const d = new Float32Array(W * H * 4); for (let i = 0; i < m.length; i++) d[i * 4] = Math.min(m[i], 1); const t = G.texture(W, H, { half: true }); G.gl.bindTexture(G.gl.TEXTURE_2D, t); G.gl.texSubImage2D(G.gl.TEXTURE_2D, 0, 0, 0, W, H, G.gl.RGBA, G.gl.FLOAT, d); return t
}
// ---- joined-up words: headings and yellow buttons are written, everything smaller is in capitals, which are easier to read small
const SPACE = .34, parted = t => plain(t).split(/\s+/).filter(Boolean)
export const written = (el, text) => { if (!script || !el.closest('h1,h2,.button') || el.closest('.month') || el.dataset.words === 'cream' || lines.has('brown' + spell(text))) return false; const ws = parted(text); return ws.length > 0 && ws.every(w => script.has(w)) }
const drop = o => { if (o.set.ink) G.drop(o.set.ink, o.set.cast); o.set.ink = o.set.cast = null; o.coming = null }
let turn = 0; export const on = { arrived: null }                                  // told when a late word has come
function fetched(o) { o.used = turn; const mine = script; return o.coming ||= pair(o.e.file, ...o.e.px).then(p => { if (script !== mine) return G.drop(p.ink, p.cast); Object.assign(o.set, p) }).catch(() => { o.coming = null }) }
// the words of a page, asked for before it is shown. Gives up waiting after a while: a word that comes later is laid when it comes. Those not used for a long time are let go
export function ask(root) {
  if (!script) return; turn++; const need = new Set(); for (const el of root.querySelectorAll('[data-words]')) { const t = el.textContent.trim(); if (written(el, t)) parted(t).forEach(w => need.add(w)) }
  for (const o of script.values()) if (o.set.ink && o.used < turn - 12) drop(o); return Promise.race([Promise.all([...need].map(w => fetched(script.get(w)))), new Promise(r => setTimeout(r, 900))])
}
export const ready = w => w.lines.every(l => l.pieces.every(p => { if (p.set.ink) return true; if (p.word) fetched(p.word).then(() => p.set.ink && on.arrived?.()); return false }))
export function measure(text, tone) { if (tone === 'script') { const ws = parted(text); return ws.reduce((s, w) => s + script.get(w).adv, 0) + SPACE * Math.max(0, ws.length - 1) } const l = lines.get(tone + spell(text)); return l ? l.adv : run(text, tone).w }
export const stops = text => { const { at } = run(text, 'brown'), out = [0]; let k = 0; for (const ch of text) { k += [...spell(ch)].length; for (let i = 0; i < ch.length; i++) out.push(at[k]) } return out }                                  // where each letter starts, for the mark that shows where typing goes
export function pieces(text, tone) {
  if (tone === 'script') { const ws = parted(text), all = ws.reduce((s, w) => s + script.get(w).set.caps, 0); let x = 0, t = 0, i = 0; return ws.flatMap((w, j) => { const o = script.get(w), n = o.set.caps / all, p = letters(o.e).map(({ u, cut }, k) => ({ set: o.set, word: o, cut, uv: [u[0], 0, u[1], 1], x: x + o.x + u[0] * o.w, y: o.y, w: o.w * (u[1] - u[0]), h: o.h, t0: t, t1: t + n * (j < ws.length - 1 ? .9 : 1), i: i + k, new: !k })); x += o.adv + SPACE; t += n; i += w.length + 1; return p }) }
  const l = lines.get(tone + spell(text)); if (l) return l.pieces; const { out, s } = run(text, tone), n = out.length || 1
  // no two letters sit quite alike: a little turned, raised and larger or smaller, the same each time for the same text
  const seed = [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7), cut = setting(), [turn, up, size] = cut ? [1.2, .015, .02] : [.8, .012, .015], some = (i, k) => Math.max(-2, Math.min(2, (rnd(seed + i * 3.1 + k) + rnd(seed + i * 5.7 + k + 9) + rnd(seed + i * 7.3 + k + 21) - 1.5) * 2))
  return out.map(([set, g, x, i], k) => { const dot = /[.,]/.test(s[i]), z = 1 + (dot ? 0 : some(i, 40) * size); return { set, turn: dot ? 0 : some(i, 0) * turn / 57.3, uv: g.uv, x: x + g.x + g.w * (1 - z) / 2, y: 1 + (g.y - 1) * z + (dot ? 0 : some(i, 80) * up), w: g.w * z, h: g.h * z, t0: k / n, t1: (k + 1) / n, i } })
}
// how a text is put on by hand: when each letter is, and how long it all takes. Sets t0 and t1 (0 to 1 of dur) on the pieces of its rows. step: how long until the next text is begun.
// Piped: along its length, the nozzle lifted between words. Cut or rolled: one letter is brought, laid and pressed while the other hand fetches the next, so few are in the air at once, and never at an even pace.
// Small capitals are too many for that: they go down a word at a time, kept together as they were cut
export function hands(rows, cap) {
  const big = cap > 30, all = rows.flatMap(r => r.pieces), chars = rows.reduce((s, r) => s + r.text.length, 0), n = rows.length
  if (!setting()) { const caps = rows.reduce((s, r) => s + (r.pieces[0]?.set.caps ? r.pieces.reduce((s, p) => s + p.set.caps, 0) : r.text.length * 2.2), 0), dur = big ? Math.min(2.4, .35 + .080 * caps) : Math.min(1, .2 + .038 * chars); return { dur, step: dur * (big ? .97 : .3) } }
  const rolled = all.every(p => p.cut || p.word), single = rolled || big && chars <= 17, each = single ? big ? .95 : .80 : big ? 1 : .76, gap = single ? big ? .30 : .12 : big ? .34 : .14, sets = []
  rows.forEach(r => { const ws = [], by = []; let w = 0; for (const c of spell(r.text)) { if (c === ' ') w++; else ws.push(w); by.push(w) } const known = r.pieces.every(p => p.i >= 0); r.pieces.forEach((p, i) => sets.push(single ? '' : known ? r.text + by[p.i] : ws.length !== r.pieces.length ? '' : r.text + ws[i])) })
  let t = 0, g = 0; const own = [], at = all.map((p, i) => { if (i && !(sets[i] && sets[i] === sets[i - 1])) { g++; const q = rnd(g * 3.3 + chars); t += gap * (.62 + .60 * q + (q > .86 ? .5 : 0) + (p.new ? .5 : 0)) } own.push(sets[i] ? .42 + .16 * rnd(g * 5.1 + chars) : rnd(i * 5.1 + chars)); return t }), k = Math.min(1, (big ? 4.8 : 1.2) / (t || 1)), dur = t * k + .03 + each
  let i = 0; rows.forEach((r, j) => { r.pieces = r.pieces.map(p => { const a = at[i] * k; return { ...p, own: own[i++], t0: a / dur * n - j, t1: (a + each) / dur * n - j } }) }); return { dur, step: t * k + (big ? gap * 1.4 : .12) }        // stage.js spreads the rows over the time; here they share it
}
// break a text into lines no wider than max (capitals 1 high), as even as they can be
// a word longer than the line is cut where the line ends
function chop(word, max, tone) { if (!(max > 0)) return [word]; const out = []; while (word.length > 1 && measure(word, tone) > max) { let n = 1; while (n < word.length - 1 && measure(word.slice(0, n + 1), tone) <= max) n++; out.push(word.slice(0, n)); word = word.slice(n) } return [...out, word] }
export function wrap(text, max, tone) {
  return text.split(/\n/).flatMap(p => { const ws = p.split(/\s+/).filter(Boolean).flatMap(x => chop(x, max, tone)), lens = ws.map(x => measure(x, tone)), sp = tone === 'script' ? SPACE : of(tone)?.space ?? .42, fit = m => { const out = []; let cur = [], w = 0; ws.forEach((word, i) => { if (cur.length && w + sp + lens[i] > m) { out.push(cur.join(' ')); cur = []; w = 0 } w += (cur.length ? sp : 0) + lens[i]; cur.push(word) }); if (cur.length) out.push(cur.join(' ')); return out }
    const first = fit(max); if (first.length < 2) return first; let lo = Math.max(...lens), hi = max; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fit(m).length > first.length) lo = m; else hi = m } return fit(hi) })
}
