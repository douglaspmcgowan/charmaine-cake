// words.js: everything about lettering. The page asks for the width of a text and for its pieces; where the pieces come from is settled here:
// a whole line baked by Blender, letters from a baked alphabet, or, for signs nobody baked, letters worked out in the browser from a font.
// Everything is measured with capitals 1 high. A piece is { set, uv, x, y, w, h, t0, t1 }: which pictures, where in them, where it goes, and when it is laid.
import { relief } from './relief.js'
import { HAVE } from './have.js'
import { picture } from './ground.js'
import { VS, SPLIT } from './shaders.js'
const rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x) }
let G, style = 'chunky', sets = {}, lines = new Map(), own = null
const plain = s => s.replace(/[’‘]/g, "'").replace(/[“”]/g, '"').replace(/[\u2010-\u2015]/g, '-')
export const spell = s => plain(s).toUpperCase()
const root = new URL('../assets/words/', import.meta.url).href, of = tone => sets[tone] || sets.brown || sets.cream

// ---- letters worked out here
const FACE = 'Playpen', CAP = 60, CW = 128, CH = 128
function ownGlyphs(chars) {
  const all = [...new Set([...(own?.chars || []), ...chars])], cols = 16, rows = Math.max(4, 2 ** Math.ceil(Math.log2(Math.ceil(all.length / cols)))), w = cols * CW, h = rows * CH, cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), c = cv.getContext('2d', { willReadFrequently: true }), fat = style === 'cutouts' ? 1 : 5
  c.fillStyle = c.strokeStyle = '#fff'; c.lineJoin = c.lineCap = 'round'; c.lineWidth = fat; c.textBaseline = 'alphabetic'; c.font = `800 ${CAP / .70}px ${FACE}, "Trebuchet MS", sans-serif`; const g = new Map()
  all.forEach((ch, i) => { const x = i % cols * CW, y = (i / cols | 0) * CH, adv = c.measureText(ch).width; c.save(); c.beginPath(); c.rect(x + 1, y + 1, CW - 2, CH - 2); c.clip(); c.fillText(ch, x + 20, y + 86); c.strokeText(ch, x + 20, y + 86); c.restore(); g.set(ch, [{ uv: [x / w, y / h, (x + CW) / w, (y + CH) / h], x: -20 / CAP, y: -(86 - CAP) / CAP, w: CW / CAP, h: CH / CAP, adv: (adv + fat * .6) / CAP }]) })
  const d = c.getImageData(0, 0, w, h).data, m = new Float32Array(w * h); for (let i = 0; i < m.length; i++) m[i] = d[i * 4 + 3] / 255
  const r = relief(m, w, h, { round: style === 'cutouts' ? 4 : 9, flat: style === 'cutouts' ? .1 : .2, colour: [1, .965, .90], drop: 7 }); for (let i = 0; i < w * h; i++) r.cast[i * 4 + 1] = 255 * Math.min(1, Math.max(0, (i % w % CW - 14) / (CW - 40)))
  if (own) G.drop(own.ink, own.cast); const up = b => G.texture(w, h, { from: new ImageData(b, w, h), mips: true }); own = { own: true, chars: all, glyphs: g, ink: up(r.ink), cast: up(r.cast) }
}
const need = (s, a) => { const miss = [...s].filter(ch => ch !== ' ' && !a?.glyphs.has(ch) && !own?.glyphs.has(ch)); if (miss.length) ownGlyphs(own || a ? miss : [...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,\'&@+/-:?!()"', ...miss]) }
// the letters of a text one after another: [set, drawing, where it starts], and the whole width
function run(text, tone) {
  const s = spell(text), a = of(tone); need(s, a); let x = 0, was = null; const out = [], at = [0], used = {}
  ;[...s].forEach((ch, i) => { if (ch === ' ') { const p = was?.baked && a.pairs?.[was.ch]?.[' ']; x = p ? was.x + p : x + (a?.space ?? .42); was = null; at.push(x); return } const all = a?.glyphs.get(ch), k = used[ch] = (used[ch] ?? Math.floor(rnd(s.length + ch.charCodeAt(0)) * 7)) + 1, g = all ? all[k % all.length] : own.glyphs.get(ch)[0]; if (was && all) { const p = a.pairs?.[was.ch]?.[ch]; if (p != null && was.baked) x = was.x + p } out.push([all ? a : own, g, x, i]); was = { ch, x, baked: !!all }; x += g.adv; at.push(x) }); return { out, at, w: x, s }
}

export async function open(gfx, name) {
  G = gfx; style = name; if (own) { G.drop(own.ink, own.cast); own = null } for (const s of [...Object.values(sets), ...lines.values()]) G.drop(s.ink, s.cast); sets = {}; lines = new Map()
  try { await document.fonts.load(`800 40px ${FACE}`) } catch { }
  if (HAVE.words?.includes(name)) await load(name)
}
export const setting = () => style === 'cutouts' || style === 'ropes' ? 1 : 0       // laid down whole, piece by piece, or piped along its length
let split; async function pair(file, w, h) { const i = await picture(root + file); split ||= G.program(VS, SPLIT); const c = G.texture(0, 0, { from: i }), a = G.target(w, h, { mips: true }), b = G.target(w >> 1, h >> 1, { mips: true }); G.draw(split, { c, half_: 0 }, a.f, w, h); G.draw(split, { c, half_: 1 }, b.f, w >> 1, h >> 1); for (const t of [a, b]) { G.mips(t.t); G.gl.deleteFramebuffer(t.f) } G.drop(c); return { ink: a.t, cast: b.t } }
async function load(name) {
  const twin = { loose: 'chunky', ropes: 'cutouts' }[name] || name, json = f => fetch(root + f).then(r => r.json()), [index, alphabet] = await Promise.all([json('index.json'), json('alphabet.json')]), a = alphabet[twin] || {}     // the script styles write the name; the small words with them come from their sister in capitals

  await Promise.all(['brown', 'cream'].map(async tone => {
    const t = a[tone]; if (!t) return; const [w, h] = t.px, c = t.cap * t.u, glyphs = new Map(); for (const [ch, all] of Object.entries(t.glyphs)) glyphs.set(ch, all.map(([x, y, gw, gh, ox, oy]) => ({ uv: [x / w, y / h, (x + gw) / w, (y + gh) / h], x: -ox / c, y: 1 - oy / c, w: gw / c, h: gh / c, adv: 0 })))
    const pairs = {}; let gap = 0, m = 0; for (const [p, row] of Object.entries(a.pairs)) { pairs[p] = {}; let sum = 0, n = 0; for (const [q, d] of Object.entries(row)) if (d > 0) { pairs[p][q] = d / 120; if (/[A-Z0-9]/.test(q)) { sum += d / 120; n++ } } if (row[' '] && n) { gap += row[' '] / 120 - sum / n; m++ } glyphs.get(p)?.forEach(g => { g.adv = n ? sum / n : g.w }) } sets[tone] = { ...await pair(t.file, w, h), glyphs, pairs, brown: tone === 'brown', space: m ? gap / m : .42, tint: t.tint }
  }))
  await Promise.all(Object.entries(index[name] || {}).flatMap(([text, e]) => e.big ? [['cream', text, e.big]] : e.brown && text === 'See the cakes' ? [['brown', text, e.brown]] : []).map(async ([tone, text, e]) => {
    const [w, h] = e.px, c = e.cap, set = { ...await pair(e.file, w, h), tint: e.tint, brown: tone === 'brown', adv: (e.ink[1] - e.ink[0]) / c }, y = 1 - e.baseline[0] / c, x0 = -e.ink[0] / c, P = (l, r, t0, t1) => ({ set, uv: [l, 0, r, 1], x: x0 + l * e.size[0] / c, y, w: (r - l) * e.size[0] / c, h: e.size[1] / c, t0, t1 })
    set.pieces = e.pieces ? e.pieces.map((p, i) => { const L = e.pieces, l = i ? (L[i - 1][3] + p[1]) / 2 / w : 0, r = i < L.length - 1 ? (p[3] + L[i + 1][1]) / 2 / w : 1; return P(l, r, p[0] * .8, p[0] * .8 + .2) }) : [P(0, 1, 0, 1)]; lines.set(tone + spell(text), set)
  }))
}
export function measure(text, tone) { const l = lines.get(tone + spell(text)); return l ? l.adv : run(text, tone).w }
export const stops = text => run(text, 'brown').at                                   // where each letter starts, for the mark that shows where typing goes
export function pieces(text, tone) {
  const l = lines.get(tone + spell(text)); if (l) return l.pieces; const { out, s } = run(text, tone), n = out.length || 1
  // no two letters sit quite alike: a little turned, raised and larger or smaller, the same each time for the same text
  const seed = [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7), cut = setting(), [turn, up, size] = cut ? [1.2, .015, .02] : [.8, .012, .015], some = (i, k) => Math.max(-2, Math.min(2, (rnd(seed + i * 3.1 + k) + rnd(seed + i * 5.7 + k + 9) + rnd(seed + i * 7.3 + k + 21) - 1.5) * 2))
  return out.map(([set, g, x, i], k) => { const dot = /[.,]/.test(s[i]), z = 1 + (dot ? 0 : some(i, 40) * size); return { set, turn: dot ? 0 : some(i, 0) * turn / 57.3, uv: g.uv, x: x + g.x + g.w * (1 - z) / 2, y: 1 + (g.y - 1) * z + (dot ? 0 : some(i, 80) * up), w: g.w * z, h: g.h * z, t0: k / n, t1: (k + 1) / n, i } })
}
// break a text into lines no wider than max (capitals 1 high), as even as they can be
export function wrap(text, max, tone) {
  return text.split(/\n/).flatMap(p => { const ws = p.split(/\s+/).filter(Boolean), lens = ws.map(x => measure(x, tone)), sp = of(tone)?.space ?? .42, fit = m => { const out = []; let cur = [], w = 0; ws.forEach((word, i) => { if (cur.length && w + sp + lens[i] > m) { out.push(cur.join(' ')); cur = []; w = 0 } w += (cur.length ? sp : 0) + lens[i]; cur.push(word) }); if (cur.length) out.push(cur.join(' ')); return out }
    const first = fit(max); if (first.length < 2) return first; let lo = Math.max(...lens), hi = max; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fit(m).length > first.length) lo = m; else hi = m } return fit(hi) })
}
