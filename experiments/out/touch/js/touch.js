// touch.js: the home screen as something you can put a finger in. shaders.js says how the icing behaves; this file moves the finger, the cake and the button, and stops when nothing is moving.
import { VS, STEP, LIVE, PAGE, BITV, BITF, CAKEV, CAKEF, SMOOTH } from './shaders.js'
const $ = q => document.querySelector(q), cv = $('#c'), go = $('#go'), say = $('#say'), calm = matchMedia('(prefers-reduced-motion:reduce)')
const W = 3.9, H = 8.44, N = [312, 676], BX = 1.95, BY = 7.37, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, S = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }
const gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }), sorry = 'This phone or browser can’t draw the icing, so this trial can’t run here.'
if (!gl || !(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))) { say.textContent = sorry; throw new Error('no WebGL2 with half-float drawing') }

// ---- drawing
const program = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) { say.textContent = sorry; throw new Error(gl.getShaderInfoLog(h)) } gl.attachShader(p, h) }
  gl.bindAttribLocation(p, 0, 'q'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = [gl.getUniformLocation(p, a.name), a.type] } return { p, u } }
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
function draw(g, vals, to, w, h) { gl.useProgram(g.p); let unit = 0; for (const k in g.u) { const [at, type] = g.u[k], v = vals[k] ?? T[k]; if (v === undefined) throw new Error('missing ' + k); if (type === gl.SAMPLER_2D) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(at, unit++) } else if (type === gl.FLOAT) gl.uniform1f(at, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(at, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(at, v); else gl.uniform4fv(at, v) }
  gl.bindFramebuffer(gl.FRAMEBUFFER, to || null); gl.viewport(0, 0, w, h); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4) }
const texture = (w, h, half) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, half ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, half ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); for (const [k, v] of [['MIN_FILTER', 'LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl[v]); return t }
const frame = (...ts) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); return f }
const progs = { smooth: program(VS, SMOOTH), step: program(VS, STEP), live: program(VS, LIVE), page: program(VS, PAGE), bit: program(BITV, BITF), cake: program(CAKEV, CAKEF), join: program(VS, `#version 300 es
precision highp float;in vec2 v;uniform sampler2D c,a;out vec4 o;void main(){float k=texture(a,v).r;k=k<.008?0.:k;o=vec4(texture(c,v).rgb*k,k);}`) }
const T = {}, sim = [0, 1].map(() => { const t = texture(...N, true); return { t, f: frame(t) } }), live = [texture(...N, true), texture(...N, true)], liveF = frame(...live)

// ---- the pictures of each kind, in one file
const kinds = {}, fetchKind = k => kinds[k] ||= (async () => {
  const r = await fetch(`./${k}.bin`); if (!r.ok) throw new Error(k + ' missing'); const a = await r.arrayBuffer(), n = new DataView(a).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(a, 4, n))), pic = {}
  await Promise.all(Object.entries(head.files).map(async ([f, [at, len]]) => { const i = new Image(), u = URL.createObjectURL(new Blob([new Uint8Array(a, 4 + n + at, len)], { type: 'image/webp' })); i.src = u; await i.decode(); pic[f] = i; URL.revokeObjectURL(u) })); return { head, pic } })().catch(e => { delete kinds[k]; throw e })
let far = null, box = [0, 0, 1, 1], bits = []
function put({ head, pic }) {
  for (const k in T) gl.deleteTexture(T[k]); const up = i => { const t = texture(1, 1); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, i); return t }
  for (const k of ['low', 'detail', 'shadow', 'bits', 'field', 'slope']) T[k] = up(pic[k])
  { const t = texture(...N, true), f = frame(t); draw(progs.smooth, { c: T.field }, f, ...N); gl.deleteTexture(T.field); T.field = t; gl.deleteFramebuffer(f) }
  for (const k of ['over', 'pressed', 'cake']) { const c = up(pic[k]), a = up(pic[k + 'a']), w = pic[k].naturalWidth, h = pic[k].naturalHeight, t = texture(w, h), f = frame(t); draw(progs.join, { c, a }, f, w, h); gl.bindTexture(gl.TEXTURE_2D, t); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); T[k] = t; gl.deleteTexture(c); gl.deleteTexture(a); gl.deleteFramebuffer(f) }
  const i = pic.field, c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; far = { w: c.width, h: c.height, d: Float32Array.from({ length: c.width * c.height }, (_, n) => d[n * 4] / 255 * 2 - 1) }; box = head.box; bits = head.bits }
function away(x, y) { const a = clamp(x / W * far.w - .5, 0, far.w - 1.001), b = clamp(y / H * far.h - .5, 0, far.h - 1.001), i = a | 0, j = b | 0, f = a - i, g = b - j, q = far.d, k = j * far.w + i; return mix(mix(q[k], q[k + 1], f), mix(q[k + far.w], q[k + far.w + 1], f), g) }
function outside(p, d) { let [x, y] = p; for (let i = 0; i < 6; i++) { const s = away(x, y); if (s >= d) break; const e = .04, gx = away(x + e, y) - away(x - e, y), gy = away(x, y + e) - away(x, y - e), g = Math.hypot(gx, gy) || 1; x += gx / g * (d - s); y += gy / g * (d - s) } return [x, y] }

// ---- where the page falls on the screen
const view = { k: 1, ky: 1, x: 0, y: 0, w: 1, h: 1, pr: 1 }; let map = [0, 0, 0, 0], screen = [0, 0, 0, 0]
function size() { const w = innerWidth, h = innerHeight, bar = 40, pr = Math.min(devicePixelRatio || 1, 2), k = Math.min(w / W, (h - bar) / (.872 * H) / .88), ky = Math.min(k, (h - bar) / (.872 * H)), x = w / 2, y = bar + (h - bar) / 2 - .03 * H * ky; Object.assign(view, { k, ky, x, y, w, h, pr }); cv.width = Math.round(w * pr); cv.height = Math.round(h * pr)
  map = [1 / (pr * k * W), -1 / (pr * ky * H), .5 - x / (k * W), .5 + (h - y) / (ky * H)]; screen = [2 * W * k / w, -2 * H * ky / h, 2 * (x - .5 * W * k) / w - 1, 1 - 2 * (y - .5 * H * ky) / h]
  Object.assign(go.style, { left: x - 1.33 * k + 'px', top: y + 2.78 * ky + 'px', width: 2.66 * k + 'px', height: .74 * ky + 'px' }); wake(.1) }
const at = e => [(e.clientX - view.x) / view.k + W / 2, H / 2 + (e.clientY - view.y) / view.ky]

// ---- what is moving
const X = { kind: location.hash.slice(1) === 'fondant' ? 'fondant' : 'frosting', ready: false, time: 0, awake: 0, touched: -99 }, lean = { x: 0, y: 0, u: 0, v: 0, tx: 0, ty: 0 }, press = { z: 0, v: 0, on: 0 }
const fin = { x: 0, y: 0, z: 0, v: 0, px: 0, py: 0 }                               // the finger as the fondant feels it: where, how deep, how far it drags the skin
const bow = { x: 0, y: 0, u: 0, v: 0, z: 0 }                                       // the little heap in front of the blade
let hand = null, tail = null, count = 0, raf = 0, last = 0
const wake = s => { X.awake = Math.max(X.awake, X.time + s); if (!raf && !TOUCH.hold) { last = 0; raf = requestAnimationFrame(tick) } }, frost = () => X.kind === 'frosting'
function step(o) { const a = sim[0], b = sim[1]; draw(progs.step, { s: a.t, fr: frost() ? 1 : 0, seg: o.seg || [0, 0, 0, 0], tool: o.tool || [1, 0, 0, 0], extra: o.extra || [0, 0, 0, 0], dt: o.dt || 0, heal: o.heal || 0, relax: o.relax || 0, lean: o.lean || [0, 0, 0, 0] }, b.f, ...N); sim.reverse() }
function clear() { for (const s of sim) { gl.bindFramebuffer(gl.FRAMEBUFFER, s.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT) } hand = tail = null; Object.assign(lean, { x: 0, y: 0, u: 0, v: 0, tx: 0, ty: 0 }); Object.assign(fin, { z: 0, v: 0, px: 0, py: 0 }) }

// ---- a finger. It starts loaded, digs deeper the slower it goes, slides round the cake and lifts off gradually.
const near = (a, b, d) => a + clamp(b - a, -d, d)      // depth and width change along the stroke, never in a jump
const begin = p => { const q = outside(p, .15); return { to: [p], p: q, f: p, sp: 0, went: 0, still: 0, id: ++count % 97, on: .12, w: .185, deep: .055 } }
function dig(h, dt, passes) {
  let n = 0, moved = 0
  while (h.to.length && n < passes) { const g = h.to[0], dx = g[0] - h.p[0], dy = g[1] - h.p[1], L = Math.hypot(dx, dy)
    const e = L > 1e-4 ? Math.min(1, .058 / L) : 1, want = [h.p[0] + dx * e, h.p[1] + dy * e], q = outside(want, h.w * .80), m = Math.hypot(q[0] - h.p[0], q[1] - h.p[1])
    if (L < .022 || m < .012) { if (h.to.length > 1) { h.to.shift(); continue } if (away(...g) > .1 && L > .45) { h.p = outside(g, .15); h.went = 0; h.on = .12; h.id = ++count % 97 } break }     // round the far side of the cake: lift and start again there
    moved += m; h.went += m; h.on = 1; const w0 = h.w, fast = S(1.2, 9, h.sp), w = h.w = near(h.w, mix(.165, .215, fast), m * .09), d0 = h.deep, depth = h.deep = near(h.deep, mix(.078, .036, fast), m * .07); step({ seg: [...h.p, ...q], tool: [w, depth, h.on, h.went - m], extra: [h.id, .9, d0, w0] }); h.p = q; h.dir = [(q[0] - h.p0?.[0] || 0), (q[1] - h.p0?.[1] || 0)]; h.p0 = q; n++; if (Math.hypot(g[0] - q[0], g[1] - q[1]) < .022) h.to.shift() }
  h.sp = mix(h.sp, moved / Math.max(dt, .008), .10); h.still = moved ? 0 : h.still + dt
  if (!moved && h.still > .10 && h.still < 1.1) step({ seg: [...h.p, ...h.p], tool: [h.w * .92, .05 + .055 * S(.1, 1, h.still), .30, h.went], extra: [h.id, 0, .05 + .055 * S(.1, 1, h.still), h.w * .92] })                                     // held still, it sinks
}
function feel(dt) {                                                               // the fondant's finger: a dent that follows, a skin that is dragged a little and lets go
  const h = hand; if (h && !h.cake) { const g = h.to[h.to.length - 1] || h.f; h.f = g; h.to.length = 0; const q = outside(g, .20), jump = Math.hypot(q[0] - fin.x, q[1] - fin.y); if (!h.in) { fin.x = q[0]; fin.y = q[1]; h.in = 1 } const k = 1 - Math.exp(-dt * 26), dx = (q[0] - fin.x) * k, dy = (q[1] - fin.y) * k; fin.x += dx; fin.y += dy; if (away(fin.x, fin.y) < .16) [fin.x, fin.y] = outside([fin.x, fin.y], .16)
    fin.px += dx * .55; fin.py += dy * .55; h.sp = mix(h.sp, Math.hypot(dx, dy) / Math.max(dt, .008), .3); h.still += dt; const deep = mix(.150, .070, S(.6, 7, h.sp)) * mix(.75, 1, S(0, .7, h.still)); fin.z += (deep - fin.z) * (1 - Math.exp(-dt * 16)); fin.v = 0
    step({ dt, relax: 0, seg: [fin.x - dx, fin.y - dy, fin.x, fin.y], tool: [.25, deep * .55, 1, 0] }) }
  else if (calm.matches) fin.z *= Math.exp(-dt * 12); else { fin.v += (-fin.z * 260 - fin.v * 22) * dt; fin.z = Math.max(0, fin.z + fin.v * dt) }
  const m = Math.hypot(fin.px, fin.py), top = .15; if (m > 1e-5) { const s = top * Math.tanh(m / top) / m * Math.exp(-dt * (h && !h.cake ? 2.6 : 9)); fin.px *= s; fin.py *= s } if (fin.z < .0015) fin.z = 0; return fin.z > 0 }
function advance(dt) {
  X.time += dt; const soft = calm.matches, still = X.time - X.touched; let busy = false
  if (hand && !hand.cake) { X.touched = X.time; busy = true }
  if (frost()) { if (hand && !hand.cake) dig(hand, dt, 8)
    if (tail) { const t = tail; t.on -= dt / .13; if (t.on <= 0 || !t.d) tail = null; else { const q = outside([t.p[0] + t.d[0] * dt * t.on, t.p[1] + t.d[1] * dt * t.on], t.w * .8), m = Math.hypot(q[0] - t.p[0], q[1] - t.p[1]); if (m > .008) { const w = t.w * (.55 + .45 * t.on), d = t.deep0 * t.on; step({ seg: [...t.p, ...q], tool: [w, d, .9, t.went], extra: [t.id, 0, t.deep, t.w1] }); t.deep = d; t.w1 = w; t.went += m; t.p = q } } busy = true } }
  else busy = feel(dt) || busy
  { const rk = hand?.cake, kx = rk ? hand.lx : 0, ky = rk ? hand.ly : 0, K = soft ? 90 : 190, C = soft ? 19 : 15; for (let i = 0; i < 2; i++) { const t = dt / 2; lean.u += ((kx - lean.x) * K - lean.u * C) * t; lean.v += ((ky - lean.y) * K - lean.v * C) * t; lean.x += lean.u * t; lean.y += lean.v * t } if (Math.abs(lean.x) + Math.abs(lean.y) + (Math.abs(lean.u) + Math.abs(lean.v)) * .05 > .004 || rk) { busy = true; X.leaning = 1 } else { lean.x = lean.y = lean.u = lean.v = 0; X.leaning = 0 } }
  { const K = soft ? 200 : 420, C = soft ? 29 : press.on ? 34 : 19; for (let i = 0; i < 2; i++) { press.v += ((press.on - press.z) * K - press.v * C) * dt / 2; press.z += press.v * dt / 2 } if (Math.abs(press.z - press.on) + Math.abs(press.v) * .03 > .002) busy = true; else { press.z = press.on; press.v = 0 } }
  { const h = hand, go_ = frost() && h && !h.cake && h.dir ? S(.4, 3, h.sp) * h.on : 0; if (go_) { bow.x = h.p[0]; bow.y = h.p[1]; const L = Math.hypot(...h.dir) || 1, t = Math.min(1, dt * 14); bow.u = mix(bow.u, h.dir[0] / L, t); bow.v = mix(bow.v, h.dir[1] / L, t) } bow.z += (go_ * .040 - bow.z) * Math.min(1, dt * (go_ ? 12 : 5)); if (bow.z < .001) bow.z = 0; else busy = true }
  if (busy) wake(1.2)
  const quiet = X.time - X.touched, mend = frost() && X.touched > 0 && quiet > 1.1 && quiet < 13 ? (quiet > 11 ? 2.5 : .62 * S(1.1, 3, quiet)) : 0, rest = !frost() && X.touched > 0 && quiet < 9; if (X.touched > 0 && quiet < (frost() ? 13 : 9)) wake(.1)
  if (busy) step({}); step({ dt, heal: mend, relax: rest && !(hand && !hand.cake) ? 1 : 0, lean: [lean.x, lean.y, X.leaning && hand?.cake ? 1 : 0, 0] }) }
function paint() { const fr = frost() ? 1 : 0, m = Math.hypot(fin.px, fin.py), pz = press.z
  draw(progs.live, { s: sim[0].t, fr, fin: [fin.x, fin.y, fin.z, .27], pull: [fin.px, fin.py, 0, 0], press: [BX, BY, pz], bow: [bow.x, bow.y, bow.u, bow.v], heap: bow.z, wr: S(.02, .11, m) * S(.01, .06, fin.z), lean: [lean.x, lean.y, X.leaning ? 1 : 0, 0] }, liveF, ...N)
  const tilt = [lean.x * .022, lean.y * .014, lean.x * .017], w = cv.width, h = cv.height; draw(progs.page, { a0: live[0], a1: live[1], fr, map, pressin: clamp(pz), rock: tilt.slice(0, 2) }, null, w, h)
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); bits.forEach((b, i) => draw(progs.bit, { a1: live[1], screen, bit: [...b, i] }, null, w, h)); draw(progs.cake, { a0: live[0], fr, box, screen, tilt, tint: [0, 0, 0, 0] }, null, w, h); gl.disable(gl.BLEND) }
function tick(ms) { raf = 0; if (TOUCH.hold || !X.ready) return; const dt = clamp((ms - (last || ms - 16)) / 1000, .004, .034); last = ms; advance(dt); paint(); if (X.time < X.awake && !document.hidden) raf = requestAnimationFrame(tick) }

// ---- hands
const down = (id, p) => { if (!X.ready || hand) return; tail = null; const s = away(...p); hand = begin(p); hand.n = id; if (s < .0) Object.assign(hand, { cake: 1, from: p, lx: 0, ly: 0 }), nudge(p); wake(1) }
const nudge = p => { const dx = (p[0] - hand.from[0]) * 1.6 + (hand.from[0] - BX) * .25, dy = (p[1] - hand.from[1]) * 1.6, m = Math.hypot(dx, dy) || 1, k = Math.tanh(m) / m; hand.lx = dx * k; hand.ly = dy * k }
const move = (id, ps) => { if (!hand || hand.n !== id) return; if (hand.cake) nudge(ps[ps.length - 1]); else for (const p of ps) hand.to.push(p); if (hand.to.length > 40) hand.to.splice(0, hand.to.length - 40); wake(1) }
const up = id => { if (!hand || hand.n !== id) return; const h = hand; if (!h.cake && frost()) { bow.x = h.p[0]; bow.y = h.p[1]; const d = h.dir, L = d ? Math.hypot(...d) : 0; if (L && h.sp > .25) tail = { p: h.p, d: [d[0] / L * Math.min(h.sp, 4) * .8, d[1] / L * Math.min(h.sp, 4) * .8], on: Math.min(1, h.on), w: h.w, went: h.went, id: h.id, deep: h.deep, deep0: h.deep, w1: h.w } } X.touched = h.cake ? X.touched : X.time; hand = null; wake(1.2) }
cv.addEventListener('pointerdown', e => { if (e.button) return; try { cv.setPointerCapture(e.pointerId) } catch { } down(e.pointerId, at(e)) }); cv.addEventListener('pointermove', e => { const c = e.getCoalescedEvents?.() || []; move(e.pointerId, (c.length ? c : [e]).map(at)) }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(n, e => up(e.pointerId))
let held = 0; const push = on => { if (on) { held = X.time; press.on = 1 } else { const w = Math.max(0, .12 - (X.time - held)); setTimeout(() => { press.on = 0; wake(1.5) }, w * 1000) } wake(1.5) }
go.addEventListener('pointerdown', () => push(1)); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) go.addEventListener(n, () => press.on && push(0)); go.addEventListener('click', e => { if (e.detail === 0) { push(1); push(0) } }); go.addEventListener('contextmenu', e => e.preventDefault())
async function choose(k) { X.kind = k; X.ready = false; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-pressed', b.dataset.kind === k)); say.textContent = ''; try { const d = await fetchKind(k); if (X.kind !== k) return; put(d); clear(); X.touched = -99; X.ready = true; wake(.3) } catch (e) { console.error(e); if (X.kind === k) say.textContent = 'The icing didn’t load. Check the connection, then press its name to try again.' } }
document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => { try { history.replaceState(null, '', '#' + b.dataset.kind) } catch { } choose(b.dataset.kind) }))
addEventListener('resize', size); document.addEventListener('visibilitychange', () => wake(.3)); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); X.ready = false; say.textContent = 'The phone ran out of drawing memory. Reload the page to carry on.' })
const TOUCH = window.TOUCH = { X, lean, press, fin, view, hold: false, away, steps(n = 1, dt = 1 / 60) { for (let i = 0; i < n; i++) advance(dt) }, paint, down: (x, y) => down(1, [x, y]), move: (...p) => move(1, p), up: () => up(1), get hand() { return hand }, get asleep() { return !raf },
  write(a) { for (const q of sim) { gl.bindTexture(gl.TEXTURE_2D, q.t); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, ...N, gl.RGBA, gl.FLOAT, a) } X.touched = X.time },
  read() { gl.bindFramebuffer(gl.FRAMEBUFFER, sim[0].f); const a = new Float32Array(N[0] * N[1] * 4); gl.readPixels(0, 0, ...N, gl.RGBA, gl.FLOAT, a); return a } }
size(); choose(X.kind)
