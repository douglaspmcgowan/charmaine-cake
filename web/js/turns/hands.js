// hands.js: how a hand moves a cake. Both ways of changing page use it.
export const ease = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) }, smooth = (a, b, x) => ease((x - a) / (b - a))
// Everything happens over a cake's own place: nothing comes in or goes out over an edge of the screen. dx, dy: css px, by: shares of the cake's width, up: how high it is held.
// Taken away: loosened with a small tilt, lifted straight up towards the eye, and gone once it is out of the light. from, long: when it starts and how long it takes, as shares of the change
export function away(c, it, k, from, long) {
  const side = it.x + it.w / 2 < c.w / 2 ? -1 : 1
  return T => { const e = Math.min(1, Math.max(0, ((T - c.t0) / c.dur - from) / long)), up = smooth(.08, 1, e)
    return { dx: side * it.w * .05 * k * up, dy: -it.h * .10 * k * up, up: 2 * up, tilt: side * (.035 * smooth(0, .25, e) + .03 * up), alpha: 1 - smooth(.42, 1, e), gone: e >= 1 } }
}
// Set down: held over its place, lowered, stopped just above it to aim, moved a little to where it belongs, then let down until it touches. It stays there
export const setDown = (e, o) => { const s = o.from || 1, aim = 1 - smooth(.48, .70, e)
  return { slide: 0, by: [.045 * s * aim, -.05 * (1 - smooth(0, .5, e)) - .012 * aim], drop: 1.25 * (1 - smooth(0, .5, e)) + .20 * (1 - smooth(.66, .95, e)), tilt: -s * .035 * aim, alpha: smooth(0, .16, e) } }
