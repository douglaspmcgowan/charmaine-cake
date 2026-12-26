// scrape.js: the frosting way of changing page. One palette knife is put down where the finger was and pulled away from it, then back past it the other way,
// then across the rest of the board, the nearest places first, each stroke overlapping the last. It gathers the old words into a roll of icing in front of the blade; the new words and cakes are laid where it has been.
// The calls: way (which picture the shader draws), dur, dir (which way the first stroke runs), list (the strokes, for the shader), hit (when the knife has passed a place), carry (how a cake is taken off), arrive (how a new one is set down).
import { away, setDown } from './hands.js'
const LONG = .40, OFF = 70, inv = e => { let a = 0, b = 1; for (let i = 0; i < 14; i++) { const m = (a + b) / 2; m * m * (3 - 2 * m) < e ? a = m : b = m } return (a + b) / 2 }, some = n => { const x = Math.sin(n * 91.7 + 4.1) * 43758.5; return x - Math.floor(x) - .5 }
// every stroke: middle and half height, slant and bow, from and to, when it starts and how long it takes. In css px and shares of the change
function strokes(c) {
  if (c.strokes) return c.strokes; const H = c.h - c.top, n = Math.min(5, Math.max(2, Math.round(H / 215))), high = H / n, half = high / 2 + 30, y0 = Math.min(H - high * .5, Math.max(high * .5, c.oy - c.top)), first = Math.min(n - 1, Math.floor(y0 / high)), x = Math.min(c.w - 20, Math.max(20, c.ox)), out = [], put = (row, from, to, t0, long) => { const k = out.length; out.push({ y: (row + .5) * high, half: half * (1 + .16 * some(k + c.ox)), slant: 46 * some(k * 3 + c.oy), bow: 26 * some(k * 5 + c.ox + 2), from, to, t0, long, top: row === 0, end: row === n - 1 }) }
  const far = c.dir > 0 ? c.w + OFF : -OFF, near = c.dir > 0 ? -OFF : c.w + OFF, share = Math.abs(near - x) / (c.w + OFF), l0 = .20 + .18 * Math.abs(far - x) / (c.w + OFF), l1 = .16 + .20 * share; put(first, x, far, 0, l0); put(first, x, near, .12, l1)
  const rest = [...Array(n).keys()].filter(r => r !== first).sort((a, b) => Math.abs((a + .5) * high - y0) - Math.abs((b + .5) * high - y0)); rest.forEach((r, i) => { const d = (i % 2 ? -1 : 1) * c.dir; put(r, d > 0 ? -OFF : c.w + OFF, d > 0 ? c.w + OFF : -OFF, .24 + (rest.length > 1 ? i / (rest.length - 1) : 1) * (1 - .24 - LONG), LONG) })
  for (const s of out) { if (s.top) { const low = s.y + s.half; s.y = (low - 90) / 2; s.half = low - s.y } if (s.end) { const up = s.y - s.half; s.y = (up + H + 90) / 2; s.half = s.y - up } } return c.strokes = out            // the first and last go past the edge of the screen
}
export default {
  name: 'scrape', way: 0, dur: .86,
  dir: (o, w) => o[0] < w / 2 ? 1 : -1,
  list(c) { const all = strokes(c), a = new Float32Array(28), b = a.slice(); all.forEach((s, i) => { a.set([s.y / 100, s.half / 100, s.slant / 100, s.bow / 100], i * 4); b.set([s.from / 100, s.to / 100, s.t0, s.long], i * 4) }); return { 'rowOf[0]': a, 'run[0]': b, count: all.length } },
  hit(c, x, y) { let t = 0, best = 9; for (const s of strokes(c)) { const off = Math.abs(y - c.top - s.y) / s.half, d = Math.sign(s.to - s.from), gone = d * (x - s.from) / Math.abs(s.to - s.from); if (gone < -.02 || off > best + .001) continue; const at = s.t0 + s.long * inv(Math.min(1, Math.max(0, gone))); t = Math.abs(off - best) < .3 && best < 1 ? Math.max(t, at) : at; best = Math.min(best, off) } return t },
  carry(c, it, k) { return away(c, it, k, .7 * Math.max(0, Math.min(.5, this.hit(c, it.x + it.w / 2, it.y + it.h / 2) - .22)), .42) },
  arrive: setDown,
}
