// scrape.js: the frosting way of changing page. One palette knife, set down at the side the finger was on and drawn across to the other.
// It pushes a roll of the old icing, old words and old cakes ahead of it; the icing behind it is fresh, and the new words and cakes are laid in its wake.
// The calls: way (which picture the shader draws), dur, dir (which way the knife runs), hit (when it reaches a place), carry (how a cake is pushed off), arrive (how a new one is set down).
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }, smooth = (a, b, x) => ease((x - a) / (b - a))
const inv = e => { let t = e; for (let i = 0; i < 6; i++) t -= (3 * t * t - 2 * t * t * t - e) / Math.max(.2, 6 * t - 6 * t * t); return Math.min(1, Math.max(0, t)) }
export const LAG = .09                                         // the blade is slanted: a point this far above or below the finger is reached later by this much
const front = (c, e) => -70 + (c.w + 140) * e                  // the blade's edge, in px from the side it began at, at the finger's height
export default {
  name: 'scrape', way: 0, dur: .7,
  dir: (o, w) => o[0] < w / 2 ? 1 : -1,
  axis: (c, x) => c.dir > 0 ? x : c.w - x,
  hit(c, x, y) { const lag = LAG * Math.abs(y - c.oy), X = this.axis(c, x); return inv((X + lag + 70) / (c.w + 140)) },
  carry(c, it, k) {                                            // it: a cake going out, { x, y, w, h } in px; returns what it looks like at time T
    const cx = it.x + it.w / 2, cy = it.y + it.h / 2, X = this.axis(c, cx), lag = LAG * Math.abs(cy - c.oy), t0 = this.hit(c, cx - c.dir * it.w / 2, cy)
    return T => { const t = Math.min(1, (T - c.t0) / c.dur), d = Math.max(0, front(c, ease(t)) - lag + it.w / 2 - X), on = smooth(t0 - .02, t0 + .10, t), wob = Math.sin((t - t0) * 31) * .012
      return { dx: c.dir * d * k, dy: 0, up: .16 * on, tilt: c.dir * (.07 * on + wob * on), gone: d > c.w + it.w } }
  },
  arrive(e, o) {                                               // a new cake is lowered from just above and in front, a little tilted, and settles
    const rebound = e > .78 ? .09 * Math.sin(Math.PI * (e - .78) / .22) * (1 - e) * 4 : 0
    return { slide: 0, drop: 1.05 * (1 - smooth(0, .78, e)) ** 1.3 + Math.max(0, rebound), tilt: (o.from || 1) * .10 * (1 - smooth(0, .8, e)) }
  },
}
