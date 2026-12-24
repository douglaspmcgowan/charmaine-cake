// smooth.js: the fondant way of changing page. A palm is pressed on the place that was touched, then on the places round it, one after another.
// Under each the old words flatten into the sheet and are smoothed away. Cakes are lifted off as the palm reaches them and carried to the nearest edge; new ones are set down where the sheet is smooth.
const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }, smooth = (a, b, x) => ease((x - a) / (b - a))
export default {
  name: 'smooth', way: 1, dur: .72,
  dir: () => 1,
  hit(c, x, y) { const far = Math.max(Math.hypot(c.ox, c.oy), Math.hypot(c.w - c.ox, c.oy), Math.hypot(c.ox, c.h - c.oy), Math.hypot(c.w - c.ox, c.h - c.oy)); return Math.min(.62, Math.hypot(x - c.ox, y - c.oy) / far * .62) + .30 },
  carry(c, it, k) {
    const cx = it.x + it.w / 2, cy = it.y + it.h / 2, t0 = this.hit(c, cx, cy) - .30, side = cx < c.w / 2 ? -1 : 1, far = side > 0 ? c.w - it.x + 24 : it.x + it.w + 24
    return T => { const t = Math.min(1, (T - c.t0) / c.dur), e = (t - t0) / .36
      return { dx: side * far * k * smooth(.22, 1, e) ** 1.5, dy: 0, up: 1.05 * smooth(0, .4, e), tilt: side * .09 * Math.sin(Math.PI * Math.min(1, Math.max(0, e))), gone: e >= 1 } }
  },
  arrive(e, o) {
    const rebound = e > .8 ? .07 * Math.sin(Math.PI * (e - .8) / .2) * 4 * (1 - e) : 0
    return { slide: 0, drop: .95 * (1 - smooth(0, .8, e)) ** 1.3 + Math.max(0, rebound), tilt: (o.from || 1) * .06 * (1 - smooth(0, .8, e)) }
  },
}
