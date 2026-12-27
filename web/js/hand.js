// hand.js: how a hand holds a cake. Nothing here moves by itself at an even pace: a cake is gripped, lifted by one side first, held not quite still, and put down on one edge.
export const REST = .06                                                               // how high a cake floats when nobody holds it
const some = t => (Math.sin(t * 2.1) + Math.sin(t * 3.7 + 1.3) * .6 + Math.sin(t * 6.1 + 4) * .25) / 1.85
// c.lift: how high it is wanted. c.side: which side the hand came from. c.grip: where on the cake the pointer is, -1 to 1
export function held(c, dt, t, quiet) {
  const to = c.lift || REST; c.up ??= REST; c.sway ??= 0; if (quiet) { const ch = c.up !== to || c.sway; c.up = to; c.sway = 0; return !!ch }
  if (c.goal !== to) { c.resting = c.goal === undefined && c.up === to; c.goal = to; c.since = t; c.vu ||= 0; c.vs ||= 0 } if (c.resting) return false
  const s = t - c.since, high = to > REST, side = c.side || 1, at = c.grip || 0
  const up = high ? s < .11 ? REST - .05 : to + .014 * some(t) : to, sway = high ? s < .11 ? 0 : side * (s < .5 ? .075 : .016) + at * .035 + .008 * some(t * .8 + 9) : c.up > to + .03 ? side * .038 : 0
  for (let left = dt; left > 1e-4; left -= .016) { const d = Math.min(left, .016); c.vu += ((up - c.up) * (high ? 62 : 85) - c.vu * (high ? 10.5 : 13)) * d; c.up += c.vu * d; c.vs += ((sway - c.sway) * 90 - c.vs * 12) * d; c.sway += c.vs * d
    if (!high && to === REST && c.up < REST) { c.up = REST; c.vu *= c.vu < -.12 ? -.24 : 0 } }                                    // it touches, and gives a little
  if (!high && Math.abs(c.up - to) + Math.abs(c.vu) * .1 + Math.abs(c.sway) + Math.abs(c.vs) * .1 < .002) { c.up = to; c.sway = c.vu = c.vs = 0; c.resting = true } return true
}
// Turning a cake: the hand gives it a push, it glides and slows, the hand takes hold again. A plan is a list of [how far round, how long it takes, how long until the next]
export const glide = x => { x = Math.min(1, Math.max(0, x)); const a = 1 - (1 - x) ** 2.6; return a * (x < .22 ? x / .22 * (2 - x / .22) : 1) }
export const pushes = { show: a => [[a + 2, 1.05, .35], [a - 2, 1.5, .3], [a, .95, 0]], round: (a, n) => [[a + (n % 3 === 1 ? 3 : 2), .85 + .22 * ((n * 7) % 3), .16 + .17 * ((n * 5) % 3)]], home: a => [[0, .35 + .13 * Math.abs(a), 0]] }
