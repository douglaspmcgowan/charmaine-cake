// smooth.js: the fondant way of changing page. A palm is pressed on the place that was touched, then on the places round it, one after another.
// Under each the old words flatten into the sheet and are smoothed away. Cakes are lifted off as the palm reaches them and carried to the nearest edge; new ones are set down where the sheet is smooth.
import { away, setDown } from './hands.js'
export default {
  name: 'smooth', way: 1, dur: .95,
  dir: () => 1,
  hit(c, x, y) { const far = Math.max(Math.hypot(c.ox, c.oy), Math.hypot(c.w - c.ox, c.oy), Math.hypot(c.ox, c.h - c.oy), Math.hypot(c.w - c.ox, c.h - c.oy)); return Math.min(.62, Math.hypot(x - c.ox, y - c.oy) / far * .62) + .30 },
  carry(c, it, k) { return away(c, it, k, Math.max(0, this.hit(c, it.x + it.w / 2, it.y + it.h / 2) - .36), .40) },
  arrive: setDown,
}
