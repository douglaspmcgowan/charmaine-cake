// hands.js: how a hand moves a cake. Both ways of changing page use it.
export const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }, smooth = (a, b, x) => ease((x - a) / (b - a))
// Taken away: lifted straight up first, then carried out over the nearest edge, leaning the way it goes. from, long: when it starts and how long it takes, as shares of the change
export function away(c, it, k, from, long) {
  const side = it.x + it.w / 2 < c.w / 2 ? -1 : 1, far = side > 0 ? c.w - it.x + it.w * .35 : it.x + it.w * 1.35
  return T => { const e = Math.min(1, Math.max(0, ((T - c.t0) / c.dur - from) / long)), out = smooth(.24, 1.25, e) / smooth(.24, 1.25, 1)
    return { dx: side * far * k * out ** 1.35, dy: -it.h * .05 * k * smooth(0, .4, e), up: .95 * smooth(0, .5, e), tilt: side * .07 * smooth(.2, .6, e), gone: e >= 1 } }
}
// Set down: carried in over the nearest edge at hand height, held over its place, then lowered slower and slower, and it stays where it touches
export const setDown = (e, o) => ({ slide: (o.from || 1) * (1 - Math.min(1, e / .62)) ** 2.1, drop: .8 * (1 - smooth(.40, 1.12, e) / smooth(.40, 1.12, .94)) * (e < .94 ? 1 : 0), tilt: -(o.from || 1) * .075 * (1 - smooth(.35, .92, e)) })
