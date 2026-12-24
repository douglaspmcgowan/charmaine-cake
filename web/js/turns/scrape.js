// scrape.js: the frosting way of changing page. The cakes are lifted off, and one palette knife wipes the board from the top down:
// across, back, and across again, each stroke overlapping the last. It gathers the old words into a roll of icing in front of the blade; the new words and cakes are laid where it has been.
// The calls: way (which picture the shader draws), dur, dir (which way the first stroke runs), hit (when the knife has passed a place), carry (how a cake is taken off), arrive (how a new one is set down).
// bands, START and LONG are the same numbers as in the shader (TOOL in shaders.js); change them together.
import { away, setDown } from './hands.js'
const START = .10, LONG = .40, inv = e => { let a = 0, b = 1; for (let i = 0; i < 14; i++) { const m = (a + b) / 2; m * m * (3 - 2 * m) < e ? a = m : b = m } return (a + b) / 2 }
export const bands = h => Math.min(5, Math.max(2, Math.round(h / 215)))
export default {
  name: 'scrape', way: 0, dur: .84,
  dir: (o, w) => o[0] < w / 2 ? 1 : -1,
  hit(c, x, y) { const H = c.h - c.top, n = bands(H), i = Math.min(n - 1, Math.max(0, Math.floor((y - c.top) / H * n))), d = i % 2 ? -c.dir : c.dir, X = d > 0 ? x : c.w - x
    return START + i / (n - 1) * (1 - START - LONG) + LONG * inv((X + 70) / (c.w + 140)) },
  carry(c, it, k) { return away(c, it, k, .10 * Math.max(0, Math.min(1, (it.y + it.h / 2) / c.h)), .42) },
  arrive: setDown,
}
