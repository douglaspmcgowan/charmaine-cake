// words.js: everything about lettering. The page asks for the width of a text and for its pieces; where the pieces come from is settled here:
// a whole line baked by Blender, letters from a baked alphabet, or, for signs nobody baked, letters worked out in the browser from a font.
// Everything is measured with capitals 1 high. A piece is { set, uv, x, y, w, h, t0, t1 }: which pictures, where in them, where it goes, and when it is laid.
import { relief } from './relief.js'
import { HAVE } from './have.js'
const CAPITALS = new Set(['chunky', 'cutouts']), rnd = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x) }
let G, style = 'chunky', baked = null, own = null, later = () => { }
const plain = s => s.replace(/[’‘]/g, "'").replace(/[“”]/g, '"').replace(/[\u2010-\u2015]/g, '-')
export const spell = s => { s = plain(s); return CAPITALS.has(style) ? s.toUpperCase() : s }

// ---- letters worked out here
const FACE = 'Playpen', CAP = 60, CW = 128, CH = 128
function ownGlyphs(chars) {
  const all = [...new Set([...(own?.chars || []), ...chars])], cols = 16, rows = Math.max(4, 2 ** Math.ceil(Math.log2(Math.ceil(all.length / cols)))), w = cols * CW, h = rows * CH, cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), c = cv.getContext('2d', { willReadFrequently: true }), fat = style === 'cutouts' ? 1 : 5
  c.fillStyle = c.strokeStyle = '#fff'; c.lineJoin = c.lineCap = 'round'; c.lineWidth = fat; c.textBaseline = 'alphabetic'; c.font = `800 ${CAP / .70}px ${FACE}, "Trebuchet MS", sans-serif`; const g = new Map()
  all.forEach((ch, i) => { const x = i % cols * CW, y = (i / cols | 0) * CH, adv = c.measureText(ch).width; c.save(); c.beginPath(); c.rect(x + 1, y + 1, CW - 2, CH - 2); c.clip(); c.fillText(ch, x + 20, y + 86); c.strokeText(ch, x + 20, y + 86); c.restore(); g.set(ch, [{ uv: [x / w, y / h, (x + CW) / w, (y + CH) / h], x: -20 / CAP, y: -(86 - CAP) / CAP, w: CW / CAP, h: CH / CAP, adv: (adv + fat * .6) / CAP }]) })
  const d = c.getImageData(0, 0, w, h).data, m = new Float32Array(w * h); for (let i = 0; i < m.length; i++) m[i] = d[i * 4 + 3] / 255
  const r = relief(m, w, h, { round: style === 'cutouts' ? 4 : 9, flat: style === 'cutouts' ? .1 : .2, colour: [1, .965, .90], drop: 7 }); for (let i = 0; i < w * h; i++) r.cast[i * 4 + 1] = 255 * Math.min(1, Math.max(0, (i % w % CW - 14) / (CW - 40)))
  if (own) G.drop(own.ink, own.cast); const up = b => G.texture(w, h, { from: new ImageData(b, w, h), mips: true }); own = { chars: all, glyphs: g, ink: up(r.ink), cast: up(r.cast) }
}
const need = s => { const miss = [...s].filter(ch => ch !== ' ' && !baked?.glyphs.has(ch) && !own?.glyphs.has(ch)); if (miss.length) ownGlyphs(own ? miss : [...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,\'&@+/-:?!()"', ...miss].filter(ch => !baked?.glyphs.has(ch))) }
const glyph = (ch, i) => { const a = baked?.glyphs.get(ch); if (a) return [baked, a[Math.floor(rnd(i + ch.charCodeAt(0)) * a.length)]]; return [own, own.glyphs.get(ch)[0]] }
const SPACE = () => baked?.space ?? .42

export async function open(gfx, name, done) {
  G = gfx; style = name; later = done || later; if (own) { G.drop(own.ink, own.cast); own = null } if (baked) { G.drop(baked.ink, baked.cast); for (const l of baked.lines.values()) G.drop(l.ink, l.cast); baked = null }
  try { await document.fonts.load(`800 40px ${FACE}`) } catch { }
  if (HAVE.words?.includes(name)) baked = await load(name)
}
export const setting = () => style === 'cutouts' || style === 'ropes' ? 1 : 0       // laid down whole, piece by piece, or piped along its length
async function load() { return null }
export function measure(text) { const s = spell(text), l = baked?.lines.get(s); if (l) return l.adv; need(s); let w = 0; [...s].forEach((ch, i) => { w += ch === ' ' ? SPACE() : glyph(ch, i)[1].adv }); return w }
// where each letter starts, for the mark that shows where typing goes
export function stops(text) { const s = spell(text); need(s); let w = 0; const r = [0]; [...s].forEach((ch, i) => { w += ch === ' ' ? SPACE() : glyph(ch, i)[1].adv; r.push(w) }); return r }
export function pieces(text) {
  const s = spell(text), l = baked?.lines.get(s); if (l) return [{ set: l, uv: [0, 0, 1, 1], x: l.x, y: l.y, w: l.w, h: l.h, t0: 0, t1: 1 }]
  need(s); let x = 0; const n = [...s].filter(c => c !== ' ').length || 1, out = []; let k = 0
  ;[...s].forEach((ch, i) => { if (ch === ' ') { x += SPACE(); return } const [set, g] = glyph(ch, i), j = (rnd(i * 3.1 + s.length) - .5) * .05; out.push({ set, uv: g.uv, x: x + g.x, y: g.y + j, w: g.w, h: g.h, t0: k / n, t1: (k + 1.05) / n, i }); x += g.adv; k++ }); return out
}
// break a text into lines no wider than max (capitals 1 high), as even as they can be
export function wrap(text, max, limit = 9) {
  const parts = spell(text).split(/\n/).flatMap(p => { const ws = p.split(/\s+/).filter(Boolean), lens = ws.map(measure), sp = SPACE(), fit = m => { const out = []; let cur = [], w = 0; ws.forEach((word, i) => { if (cur.length && w + sp + lens[i] > m) { out.push(cur.join(' ')); cur = []; w = 0 } w += (cur.length ? sp : 0) + lens[i]; cur.push(word) }); if (cur.length) out.push(cur.join(' ')); return out }
    const first = fit(max); if (first.length < 2) return first; let lo = Math.max(...lens), hi = max; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fit(m).length > first.length) lo = m; else hi = m } return fit(hi) })
  return parts.slice(0, limit)
}
