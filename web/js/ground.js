// ground.js: loads the bare icing of a kind and puts it where the shaders expect it. KIND-page repeats both ways; KIND-home has the hill, the cake and the yellow button.
// Until a file is baked, the pictures of the touch trial stand in for it.
import { HAVE } from './have.js'
import * as S from './shaders.js'
import { relief } from './relief.js'
const HP = [3.9, 8.44], cache = new Map()                                          // the tall home picture; the wide one says its own size
export async function unpack(url) {
  const r = await (window.PRELOAD?.[url] || fetch(url)); if (!r.ok) throw new Error(url + ' ' + r.status); const a = await r.arrayBuffer(), n = new DataView(a).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(a, 4, n))), pic = {}
  await Promise.all(Object.entries(head.files).map(async ([f, [at, len]]) => { pic[f] = await picture(URL.createObjectURL(new Blob([new Uint8Array(a, 4 + n + at, len)], { type: 'image/webp' })), true) })); return { head, pic }
}
export async function picture(src, once) { const i = new Image(); i.src = src; await i.decode(); if (once) URL.revokeObjectURL(src); return i }
const get = url => { if (!cache.has(url)) cache.set(url, unpack(url).catch(e => { cache.delete(url); throw e })); return cache.get(url) }
const root = new URL('../', import.meta.url).href, trial = k => `${root}../experiments/out/touch/${k}.bin`, has = n => HAVE.ground?.includes(n), url = n => `${root}assets/ground/${n}.bin`
let P, loaded = '', wide = false
export const across = on => { wide = on }                                        // the window is wider than tall: use the wide home picture
const homeOf = kind => kind + (wide && has(kind + '-home-wide') ? '-home-wide' : '-home')
export const G0 = { far: null, box: [.595, 2.78, 3.31, 5.565], bits: [], button: [.66, 7.0, 3.25, 7.75], home: false, size: HP }
const dot = (g, r, gr, b) => g.texture(1, 1, { from: new ImageData(new Uint8ClampedArray([r, gr, b, 255]), 1, 1) })
function join(g, c, a) { P ||= { join: g.program(S.VS, S.JOIN), smooth: g.program(S.VS, S.SMOOTH) }; const w = c.naturalWidth, h = c.naturalHeight, ct = g.texture(0, 0, { from: c }), at = g.texture(0, 0, { from: a }), t = g.texture(w, h), f = g.frame(t); g.draw(P.join, { c: ct, a: at }, f, w, h); g.mips(t); g.gl.texParameteri(g.gl.TEXTURE_2D, g.gl.TEXTURE_MIN_FILTER, g.gl.LINEAR_MIPMAP_LINEAR); g.gl.deleteFramebuffer(f); g.drop(ct, at); return t }
const swap = (g, k, t) => { if (g.G[k]) g.drop(g.G[k]); g.G[k] = t }

export async function page(g, kind) {                                            // the seamless page and the button
  const real = has(kind + '-page'), d = await get(real ? url(kind + '-page') : trial(kind)), o = { wrap: real ? 'repeat' : 'mirror' }
  if (real) { for (const [k, n] of [['pl', 'low'], ['pd', 'detail'], ['ps', 'slope']]) swap(g, k, g.texture(0, 0, { from: d.pic[n], ...o })); g.G.PG = d.head.size || [7.8, 16.88] }
  else { swap(g, 'pl', kind === 'fondant' ? dot(g, 243, 160, 173) : dot(g, 240, 156, 170)); swap(g, 'pd', g.texture(0, 0, { from: d.pic.detail, ...o })); swap(g, 'ps', dot(g, 128, 128, 128)); g.G.PG = HP }
  await button(g, kind)
}
export async function home(g, kind) {
  const n_ = homeOf(kind); if (loaded === n_) return; const real = has(n_), d = await get(real ? url(n_) : trial(kind)), first = !loaded; loaded = n_; if (!first && real) await button(g, kind)
  for (const [k, n] of [['hl', 'low'], ['hd', 'detail'], ['hs', 'slope'], ['shadow', 'shadow'], ['bits', 'bits']]) if (d.pic[n]) swap(g, k, g.texture(0, 0, { from: d.pic[n] }))
  P ||= { join: g.program(S.VS, S.JOIN), smooth: g.program(S.VS, S.SMOOTH) }
  const raw = g.texture(0, 0, { from: d.pic.field }), [fw, fh] = (d.head.size || HP).map(v => Math.round(v * 80)), t = g.texture(fw, fh, { half: true }), f = g.frame(t); g.draw(P.smooth, { c: raw }, f, fw, fh); g.drop(raw); g.gl.deleteFramebuffer(f); swap(g, 'field', t)
  swap(g, 'cake', join(g, d.pic.cake, d.pic.cakea)); const i = d.pic.field, c = Object.assign(document.createElement('canvas'), { width: i.naturalWidth, height: i.naturalHeight }), x = c.getContext('2d'); x.drawImage(i, 0, 0); const q = x.getImageData(0, 0, c.width, c.height).data
  g.G.HP = d.head.size || HP; Object.assign(G0, { size: g.G.HP, far: { w: c.width, h: c.height, d: Float32Array.from({ length: c.width * c.height }, (_, n) => q[n * 4] / 255 * 2 - 1) }, box: d.head.box, bits: d.pic.bits ? d.head.bits : [], home: true })
}
export function forget(g) { loaded = ''; G0.home = false }
// before a home ground is loaded the shaders still need something in every place
export function blank(g) { for (const [k, c] of Object.entries({ pl: [240, 156, 170], pd: [128, 128, 128], ps: [128, 128, 128], hl: [240, 156, 170], hd: [128, 128, 128], hs: [128, 128, 128], field: [255, 0, 0], shadow: [204, 204, 204], cake: [0, 0, 0], bits: [0, 0, 0] })) if (!g.G[k]) g.G[k] = dot(g, ...c); g.G.PG ||= HP; g.G.HP ||= HP; g.G.fr ??= 1 }

async function button(g, kind) {
  const f = kind + '-button'
  if (has(f)) { const d = await get(url(f)), h = d.head; swap(g, 'but', join(g, d.pic.strip || d.pic.over, d.pic.stripa || d.pic.overa)); swap(g, 'butp', d.pic.pressed ? join(g, d.pic.pressed, d.pic.presseda) : g.G.but); G0.strip = shape(h, d); return }
  if (has(homeOf(kind))) {                                                       // until there is a strip of its own: the button of the home page, its middle drawn out
    const { pic, head } = await get(url(homeOf(kind))), [y0, y1] = head.press, W = head.size[0], b = head.button, px = pic.over.naturalWidth / W, cw = pic.over.naturalWidth, ch = Math.round((y1 - y0) * px), cut = i => { const c = Object.assign(document.createElement('canvas'), { width: cw, height: ch, naturalWidth: cw, naturalHeight: ch }); c.getContext('2d').drawImage(i, 0, -Math.round(y0 * px)); return c }
    swap(g, 'but', join(g, cut(pic.over), cut(pic.overa))); swap(g, 'butp', join(g, pic.pressed, pic.presseda)); G0.strip = { src: [b[0] / W, (b[1] - y0) / (y1 - y0), (b[2] - b[0]) / W, (b[3] - b[1]) / (y1 - y0)], cut: [W, y1 - y0, kind === 'fondant' ? .55 : .62, 0] }; return
  }
  const w = 900, h = 260, s = 200, m = new Float32Array(w * h), knife = kind === 'frosting', n = (x, k) => Math.sin(x * k + 1.3) * .5 + Math.sin(x * k * 2.37 + 4) * .3 + Math.sin(x * k * 5.1) * .2      // stand-in: drawn here
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const X = x - 60, Y = y - 55; let d; if (knife) { const e = 7 * n(Y, .11) + 5 * n(Y, .5); d = Math.min(X + e, 780 + e - X + 6 * n(Y, .23), Y + 4 * n(X, .012), 150 - Y + 4 * n(X, .017)) } else { const qx = Math.abs(X - 390) - 390 + 70, qy = Math.abs(Y - 75 - 2 * n(X, .012)) - 5; d = 70 - Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) } m[y * w + x] = Math.min(1, Math.max(0, d + .5)) }
  const made = flat => { const r = relief(m, w, h, { round: knife ? 12 : 58, flat, colour: [.97, .74, .18], drop: 10, ripple: knife ? (x, y) => 1.2 * n(y, .33) + .4 * n(y, 1.1) : null }); for (let i = 0; i < w * h; i++) { const a = r.ink[i * 4 + 3] / 255, s_ = 1 - r.cast[i * 4] / 204, A = 1 - (1 - a) * (1 - s_); for (let c = 0; c < 3; c++) r.ink[i * 4 + c] = r.ink[i * 4 + c] * a + [110, 30, 45][c] * s_ * (1 - a); r.ink[i * 4 + 3] = 255 * A } return g.texture(0, 0, { from: new ImageData(r.ink, w, h), mips: true }) }
  swap(g, 'but', made(knife ? .5 : .45)); swap(g, 'butp', made(knife ? .7 : .75)); G0.strip = { src: [60 / w, 55 / h, 780 / w, 150 / h], cut: [w / s, h / s, knife ? .55 : .8, 0] }
}
function shape(h, d) { return { src: h.src, cut: h.cut } }
