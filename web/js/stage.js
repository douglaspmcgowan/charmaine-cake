// stage.js: the one canvas everything is drawn on. It holds the icing and its marks, and draws, back to front: icing, hollows, buttons, words, cakes standing clear.
// It knows nothing about pages: layout.js hands it lists of things with their places in css pixels, and it draws the ones on the screen when something changes.
import { open } from './gl.js'
import * as S from './shaders.js'
import { G0 } from './ground.js'
import * as words from './words.js'
import { SPEED, TOUCH } from '../settings.js'
import { calm } from './calm.js'; import { PACE, share } from './pace.js'
import { held } from './hand.js'
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }
const OFF = .36, ARRIVE = e => ({ slide: 0, drop: 1.05 * (1 - smooth(0, .78, e)), tilt: 0 })

export function makeStage(cv) {
  const g = open(cv); if (!g) return null
  const { gl, G } = g, prog = {}, P = (n, vs, fs, attrs) => prog[n] ||= g.program(vs, fs, attrs)
  const X = { kind: 'frosting', time: 0, awake: 0, touched: -99, owed: 0, on: false, hold: false, dpr: null, fast: 1, load: null, turn: null, cakeLater: false, frames: 0 }
  const view = { k: 100, ox: 0, oy: 0, scroll: 0, w: 1, h: 1, dpr: 1, home: 0, gap: [0, 0], off: [0, 0, 0, 1] }, items = { words: [], buttons: [], hollows: [], cakes: [], taken: [] }
  let sim, live, liveF, hol, N = [1, 1], cell = .0125, SM = [0, 0, 1, 1], stale = true, raf = 0, last = 0, drawing = false, crawl = 0, brisk = 0, spared = false, leaving = []
  const frost = () => X.kind === 'frosting', quiet = () => calm.matches
  const wake = (s = .05) => { X.awake = Math.max(X.awake, X.time + s); if (!raf && !drawing && !X.hold && X.on) { last = 0; raf = requestAnimationFrame(tick) } }

  // ---- where the page is
  const V = () => [1 / (view.k * view.dpr), view.ox, view.oy + view.scroll / view.k, cv.height]
  const unit = (x, y) => [x / view.k + view.ox, y / view.k + view.oy], span = () => [view.w / view.k, view.h / view.k]
  let soft = 1, late = 0, moving = false, sharp = 0                                             // a device that cannot keep up draws fewer pixels while things move, and all of them once they rest
  const fine = () => (X.dpr || Math.min(devicePixelRatio || 1, 2)) * (moving ? soft : 1), grain = () => { const d = fine(); if (d === view.dpr) return false; view.dpr = d; cv.width = Math.round(view.w * d); cv.height = Math.round(view.h * d); return true }
  function size(w, h, now) { const dpr = fine(); if (!now && w === view.w && h === view.h && dpr === view.dpr) return; view.w = w; view.h = h; view.dpr = dpr; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); wake(.1) }
  function look(v) { const was = JSON.stringify([view.k, view.ox, view.home]); Object.assign(view, v); if (!sim || JSON.stringify([view.k, view.ox, view.home]) !== was || Math.abs(SM[2] - span()[0]) > .02 || SM[3] < span()[1] + .3) pan(); wake(.1) }
  function pan() {                                                                 // a fresh, unmarked state the size of the screen and a bit
    const [sw, sh] = span(), room = sh + (view.home ? .2 : 1.6), dens = Math.min(80, Math.sqrt(760000 / (sw * room))); cell = 1 / dens; const n = [Math.round(sw * dens), Math.round(room * dens)]
    if (!sim || n[0] !== N[0] || n[1] !== N[1]) { if (sim) { g.drop(...sim, ...live, hol); gl.deleteFramebuffer(liveF) } N = n; const o = { half: true, wrapY: 'repeat' }; sim = [0, 1].map(() => g.target(...N, o)); live = [g.texture(...N, o), g.texture(...N, o)]; liveF = g.frame(...live); hol = g.target(...N, o) }
    SM = [view.ox, 0, sw, room]; SM[1] = around(); clear()
  }
  const around = () => { const c = SM[3] / N[1], top = view.oy + view.scroll / view.k, spare = SM[3] - span()[1]; return Math.round((top - spare / 2) / c) * c }
  function follow() {                                                              // scrolled: marks stay with the page; what comes into reach is smooth
    const top = view.oy + view.scroll / view.k, c = SM[3] / N[1]; if (top >= SM[1] - 1e-6 && top + span()[1] <= SM[1] + SM[3] + 1e-6) return
    const was = SM[1], y = around(), d = y - was; SM[1] = y; stale = true; const rows = Math.min(N[1], Math.round(Math.abs(d) / c)), from = d > 0 ? was + SM[3] : y; if (!rows) return
    const r0 = ((Math.round(from / c) % N[1]) + N[1]) % N[1], a = Math.min(rows, N[1] - r0); for (const s of sim) { g.clear(s.f, ...N, [0, 0, 0, 0], [0, r0, N[0], a]); if (rows > a) g.clear(s.f, ...N, [0, 0, 0, 0], [0, 0, N[0], rows - a]) }
  }
  function clear() { for (const s of sim) g.clear(s.f, ...N); hand = null; Object.assign(fin, { z: 0, v: 0, px: 0, py: 0 }); X.touched = -99; X.owed = 0; stale = true }

  // ---- a finger: this is the approved touch, unchanged
  const fin = { x: 0, y: 0, z: 0, v: 0, px: 0, py: 0 }; let hand = null
  const near = (a, b, d) => a + clamp(b - a, -d, d), begin = p => ({ to: [p], p, f: p, sp: 0, still: 0, w: .18, deep: .034 })
  function step(o) { const [a, b] = sim; g.blend(null); g.draw(P('step', S.VS, S.STEP), { s: a.t, SM, V: V(), seg: o.seg || [0, 0, 0, 0], tool: o.tool || [1, 0, 0, 0], extra: o.extra || [0, 0, 0, 0], dt: o.dt || 0, heal: o.heal || 0, relax: o.relax || 0 }, b.f, ...N); sim.reverse(); stale = true }
  function dig(h, dt, passes) {
    let n = 0, moved = 0
    while (h.to.length && n < passes) { const t = h.to[0], dx = t[0] - h.p[0], dy = t[1] - h.p[1], L = Math.hypot(dx, dy), e = L > 1e-4 ? Math.min(1, .12 / L) : 1, q = [h.p[0] + dx * e, h.p[1] + dy * e], m = Math.hypot(q[0] - h.p[0], q[1] - h.p[1])
      if (L < .015 || m < .010) { if (h.to.length > 1) { h.to.shift(); continue } break }
      const w0 = h.w, d0 = h.deep, fast = smooth(1.2, 9, h.sp); h.w = near(w0, mix(.175, .205, fast), m * .12); h.deep = near(d0, mix(.080, .058, fast), m * .26); step({ seg: [...h.p, ...q], tool: [h.w, h.deep, 1, 0], extra: [d0, w0, 0, 0] }); h.p = q; moved += m; n++ }
    h.sp = mix(h.sp, moved / Math.max(dt, .008), .12); h.still = moved ? 0 : h.still + dt
    if (!moved && h.still > .08 && h.still < 1.2) { h.deep = near(h.deep, .086, dt * .05); step({ seg: [...h.p, ...h.p], tool: [h.w, h.deep, .2, 0], extra: [h.deep, h.w, 0, 0] }) }
  }
  function feel(dt) {
    const h = hand; if (h) { const t = h.to[h.to.length - 1] || h.f; h.f = t; h.to.length = 0; const q = t; if (!h.in) { fin.x = q[0]; fin.y = q[1]; h.in = 1 } const k = 1 - Math.exp(-dt * 26), dx = (q[0] - fin.x) * k, dy = (q[1] - fin.y) * k; fin.x += dx; fin.y += dy;
      fin.px += dx * .55; fin.py += dy * .55; h.sp = mix(h.sp, Math.hypot(dx, dy) / Math.max(dt, .008), .3); h.still += dt; const deep = mix(.150, .070, smooth(.6, 7, h.sp)) * mix(.75, 1, smooth(0, .7, h.still)); fin.z += (deep - fin.z) * (1 - Math.exp(-dt * 16)); fin.v = 0
      step({ dt, relax: 0, seg: [fin.x - dx, fin.y - dy, fin.x, fin.y], tool: [.25, deep * .55, 1, 0] }) }
    else if (quiet()) fin.z *= Math.exp(-dt * 12); else { fin.v += (-fin.z * 260 - fin.v * 22) * dt; fin.z = Math.max(0, fin.z + fin.v * dt) }
    const m = Math.hypot(fin.px, fin.py), top = .15; if (m > 1e-5) { const s = top * Math.tanh(m / top) / m * Math.exp(-dt * (h ? 2.6 : 9)); fin.px *= s; fin.py *= s } if (fin.z < .0015) fin.z = 0; if (fin.z) stale = true; return fin.z > 0
  }
  function icing(dt) {
    const still = X.time - X.touched; let busy = false; if (hand) { X.touched = X.time; busy = true }
    if (frost()) { if (hand) dig(hand, dt, 8) } else busy = feel(dt) || busy
    if (busy) wake(1.2); if (still > 11 && !busy) return
    const fr = frost(), ease = fr && still > 2 ? .92 * dt * smooth(2, 3, still) : 0, sink = Math.min(ease * .35, X.owed); X.owed = busy ? .916 : X.owed - sink; if (still < (fr ? 10 : 9)) wake(.1)
    if (busy) step({}); step({ dt, heal: ease ? (still > 8.5 ? 5 : ease / dt) : 0, relax: fr ? sink / dt : still < 9 && !hand ? 1 : 0 })
  }

  // ---- things that move by themselves
  const toward = (o, k, to, dt, rate) => { const d = to - (o[k] ?? to); if (Math.abs(d) < .002) { const ch = o[k] !== to; o[k] = to; return ch } o[k] = quiet() ? to : (o[k] ?? to) + d * (1 - Math.exp(-dt * rate)); return true }
  function things(dt) {
    let busy = false; for (const h of items.hollows) if (toward(h, 'd', h.depth, dt, 16) | toward(h, 'r', h.ring || 0, dt, 22)) { busy = true; stale = true }
    for (const b of items.buttons) if (toward(b, 'z', b.press || 0, dt, b.press ? 30 : 12) | toward(b, 'show', b.start == null ? 0 : clamp((X.time - b.start) / (PACE.button[X.kind] * share(b))), 1, 99)) busy = true
    if (items.taken.length) { busy = true; for (const b of items.taken) b.show = 1 - clamp((X.time - b.off) / OFF); items.taken = items.taken.filter(b => b.show) }          // one that is no longer wanted is gathered up again the way it was made
    for (const w of items.words) if (w.dur && w.start != null && X.time < w.start + w.dur + .05) busy = true; else if (w.dur && w.start != null) w.dur = 0
    for (const c of items.cakes) { if (c.move) busy = true; if (!c.tex) continue; if (c.start != null) { const e = quiet() ? 1 : clamp((X.time - c.start) / (1.05 / SPEED.cake)); if (X.time < c.start && !quiet()) { busy = true; c.alpha = 0; c.drop = c.slide = 0 } else if (e < 1) { busy = true; const a = (X.arrive || ARRIVE)(e, { from: c.from || 1, enter: X.hintDir }); c.slide = a.slide; c.drop = a.drop; c.tilt = a.tilt; c.by = a.by; c.alpha = a.alpha ?? 1 } else if (c.drop !== 0 || c.alpha !== 1 || c.tilt) { c.drop = c.slide = c.tilt = 0; c.by = null; c.alpha = 1; busy = true } } else { c.alpha = 0 }
      if (held(c, dt, X.time, quiet())) busy = true
      if (c.turner && c.turner.tick(dt)) busy = true
      if (c.film) { if (c.film.tick()) busy = true; if (c.film.over && c.film.fade <= 0) { c.film.end_(); c.film = null } } }
    leaving = leaving.filter(c => X.time < c.gone); if (leaving.length) busy = true
    if (X.turn) { X.turn.t = Math.min(1, X.turn.t + dt / X.turn.dur); busy = true; if (X.turn.t >= 1) { X.turn = null } }
    if (X.load) { X.load.tick(dt); busy = true }
    if (busy) wake(.12)
  }
  function advance(dt) { X.time += dt; let left = Math.min(dt, .3); while (left > 1e-4) { const d = Math.min(left, .034); icing(d); left -= d } things(dt) }

  // ---- drawing
  function hollows() {                                                              // press every hollow near the screen into its own picture
    g.clear(hol.f, ...N); const out = []; for (const h of items.hollows) { if (Math.abs(h.d || 0) < .001 && (h.r || 0) < .01) continue; const [x, y] = unit(h.x + h.w / 2, h.y + h.h / 2), w = h.w / 2 / view.k, t = h.h / 2 / view.k; if (y + t < SM[1] - .5 || y - t > SM[1] + SM[3] + .5) continue; for (const c of [0, 1]) out.push(x, y, w, t, h.d || 0, Math.min(h.round ?? .3, w, t), h.r || 0, c) }
    if (!out.length) return; g.blend('add'); g.swarm(P('press', S.PRESSV, S.PRESSF, ['box', 'how']), { SM }, new Float32Array(out), out.length / 8, 8, hol.f, ...N); g.blend(null)
  }
  const seen = (o, m = 60) => { const y = o.y - (o.fixed ? 0 : view.scroll); return y + o.h > -m && y < view.h + m }
  function buttons(to, w, h, v, skip) { g.blend('over'); const st = G0.strip; if (!st) return; const lay = b => { if (!seen(b) || !b.show || skip && b.stay) return; const [bx, by] = unit(b.x, b.y), H = b.h / view.k, W = b.w / view.k;
      g.draw(P('but', S.BUTV, S.BUTF), { box: [bx, by, W, H], src: st.src, cut: [st.cut[0], st.cut[1], st.cut[2], b.x], V: v, SM, C: [w, h], a0: live[0], a1: live[1], pressin: clamp(b.z || 0), show: b.show }, to, w, h) }; if (!to) items.taken.forEach(lay); items.buttons.forEach(lay) }
  const UNCUT = [...Array(8).fill(-1), ...Array(8).fill(2)]
  // held: 1 only the letters still in the hand, which are over the cakes. 0 only the others. Left out: all
  function lettering(to, w, h, v, skip, held) {
    const sets = new Map(); for (const i of items.words) { if (i.start == null || !seen(i) || skip && i.stay) continue; if (i.clip && i.clip.w < 4) continue
      const c = i.cap / view.k, brown = i.tone === 'brown', press = i.button ? 2 + clamp(i.button.z || 0) : 0; for (const l of i.lines) { const [lx, ly] = unit(i.x + l.x, i.y + l.y); for (const p of l.pieces) { if (!p.set.ink) continue; if (held !== undefined) { const n = l.n || 1, t0 = p.start ?? i.start + i.dur * ((l.k || 0) + p.t0) / n, long = p.start != null ? .5 : i.dur * (p.t1 - p.t0) / n, up = words.setting() && i.dur + (p.start ?? 0) > 0 && X.time > t0 && X.time < t0 + long * .38 ? 1 : 0; if (up !== held) continue } const tone = brown && !p.set.brown ? 1 : 0; let s = sets.get(p.set); if (!s) sets.set(p.set, s = []); const n = l.n || 1, k = l.k || 0, own = p.start, more = [c, p.own ?? .5, p.set.rate || .035, 0, ...(p.cut || UNCUT)], quick = words.setting() ? .5 : .3; if (own != null) { s.push(lx + p.x * c, ly + p.y * c, p.w * c, p.h * c, ...p.uv, own, X.time < own + quick + .1 ? quick : 0, 0, 1, tone, press, i.fade ?? 1, p.turn || 0, ...more) } else s.push(lx + p.x * c, ly + p.y * c, p.w * c, p.h * c, ...p.uv, i.start, i.dur, (k + p.t0) / n, (k + p.t1) / n, tone, press, i.fade ?? 1, p.turn || 0, ...more) } } }
    g.blend('over'); for (const [s, a] of sets) for (const lay of [0, 1]) g.swarm(P('word', S.WORDV, S.WORDF, ['box', 'uv', 'when', 'how', 'more', 'l0', 'l1', 'r0', 'r1']), { lay, ink: s.ink, shed: s.cast, timing: s.when || s.cast, exact: s.when ? 1 : 0, tone: s.tint || [.35, 1.03], V: v, SM, C: [w, h], clock: X.time, setting: words.setting(), a0: live[0], a1: live[1] }, new Float32Array(a), a.length / 36, 36, to, w, h)
  }
  const WHOLE = [0, 0, 1, 1]
  function cakes(list, v) {
    const w = cv.width, h = cv.height, C = [w, h]; for (const pass of [0, 1]) for (const c of list) { if (!c.tex || !c.alpha || !(c.V || seen(c, 160))) continue; const [x, y] = c.at || unit(c.x, c.y), k = c.k || view.k; let up = (c.up || 0) + (c.drop || 0), slide = c.slide || 0, al = c.alpha; let tilt = (c.tilt || 0) + (c.sway || 0), bw = c.w, bh = c.h, mx = (c.by?.[0] || 0) * bw / k, my = (c.by?.[1] || 0) * bh / k; if (c.move) { const m = c.move(X.time); if (m.gone) continue; mx = m.dx / k; my = (m.dy || 0) / k; up += m.up; tilt = m.tilt; al *= m.alpha ?? 1; if (m.w) { bw = m.w; bh = m.h } if (m.done) c.move = null } else if (c.V) { const e = clamp(1 - (c.gone - X.time) / c.dur); up += smooth(0, .4, e) * 1.1; slide = c.from * smooth(.1, 1, e) ** 1.4 }
      const far = slide < 0 ? x + c.w / k * 1.4 - (c.V || v)[1] : (c.V || v)[1] + view.w / k + c.w / k * .4 - x, t = c.turner?.now(), box = [x + slide * far + mx, y + my, bw / k, bh / k], fit = t?.fit; const plain_ = [...box], near = t ? 1 - Math.min(t.th, 16 - t.th) / .15 : 0; if (t) box.splice(0, 4, box[0] + fit[0] * box[2], box[1] + fit[1] * box[3], box[2] * fit[2], box[3] * fit[2]); const pose = [up, 1 + up * .16, tilt, al], dark = seated(c) && !c.V && !c.move ? [up, pose[1], tilt, al * (.34 + .66 * smooth(0, .4, up))] : pose, at = { box, pose, C, V: c.V || v, SM, a0: live[0], cake: t?.a || c.tex, part: t?.pa || WHOLE, part2: t?.pb || WHOLE, between: t?.mix || 0, reel: 0, go: 0, film0: c.tex, pre: c.premul ? 1 : 0 }
      if (c.film && !t && c.film.over) c.film.fade = Math.max(0, c.film.fade - .06)
      if (c.film?.ready && !t && c.film.fade > 0) { const fade = c.film.over ? c.film.fade : 1, film = { film: c.film.tex, film0: c.film.tex0, go: c.film.k }        // the film goes over into the picture of the finished cake, and throws the same shadow
        if (!pass) { g.blend('shade'); g.draw(P('shade', S.FLOATV, S.SHADEF), { ...at, pose: dark, cake: c.film.tex, ...film, reel: 1, big: 1.6 + .75 * Math.max(0, pose[0]), solid: 1 }, null, w, h) } else { g.blend('over'); if (c.film.over) g.draw(P('float', S.FLOATV, S.FLOATF), { ...at, big: 1 }, null, w, h); g.draw(P('film', S.FLOATV, S.FILMF), { ...at, pose: [up, 1 + up * .16, tilt, al * fade], ...film, big: 1 }, null, w, h) } continue }
      if (!pass) { g.blend('shade'); g.draw(P('shade', S.FLOATV, S.SHADEF), { ...at, pose: dark, big: 1.6 + .75 * Math.max(0, pose[0]), solid: 1 }, null, w, h) } else { g.blend('over'); if (t) g.draw(P('round', S.FLOATV, S.ROUNDF), { ...at, dep: t.dep, eye: t.eye, geo: t.geo, th: t.th, big: 1 }, null, w, h); if (!t || near > 0) g.draw(P('float', S.FLOATV, S.FLOATF), t ? { ...at, box: plain_, cake: c.tex, part: WHOLE, pose: [up, 1 + up * .16, tilt, al * near], big: 1 } : { ...at, big: 1 }, null, w, h) } } g.blend(null)   // just as it begins to turn, the still picture goes over into the turning ones
  }
  // a cake without a board sits on the ledge of the front page. sat: how much of it is down on the icing, 0 to 1
  const seated = c => c.el?.classList.contains('front'), sat = () => { const c = items.cakes.find(seated); if (!c?.tex || !c.alpha || c.move) return 0; return (c.film?.ready && !c.film.over && c.film.length ? (.35 + .65 * smooth(.05, .75, c.film.time / c.film.length)) : 1) * c.alpha * (1 - smooth(0, .5, (c.up || 0) + (c.drop || 0))) }
  function ground(to, w, h, v, bare) { g.blend(null); g.draw(P('page', S.VS, S.PAGE), { a0: live[0], a1: live[1], V: v, SM, home: view.home, gap: view.gap, off: view.off, stand: view.home && !bare ? sat() : 0 }, to, w, h) }
  function fresh() {                                                               // the icing as it is now, where the page is now
    follow(); if (!stale) return; g.blend(null); const v = V(), m = Math.hypot(fin.px, fin.py); G.fr = frost() ? 1 : 0; G.home = view.home; hollows(); g.draw(P('live', S.VS, S.LIVE), { s: sim[0].t, hol: hol.t, SM, V: v, fin: [fin.x, fin.y, fin.z, .27], pull: [fin.px, fin.py, 0, 0], wr: smooth(.02, .11, m) * smooth(.01, .06, fin.z) }, liveF, ...N); stale = false
  }
  function paint() {
    X.frames++; fresh(); const v = V(), w = cv.width, h = cv.height; G.fr = frost() ? 1 : 0; G.home = view.home
    if (X.load && X.load.draw(g, P, v, w, h, () => ground(null, w, h, v))) { } else ground(null, w, h, v)
    if (X.turn) { g.blend('over'); const t = X.turn; g.draw(P('turn', S.VS, S.TURN), { ...t.list, old: t.old.t, oldw: t.oldw.t, C: [w, h], V: v, way: t.way, top: t.top, org: t.org, turn: [t.t, view.w / 100, view.h / 100 - t.top, t.seed] }, null, w, h) }
    buttons(null, w, h, v); lettering(null, w, h, v, 0, 0); cakes(items.cakes, v); if (leaving.length) cakes(leaving, v); lettering(null, w, h, v, 0, 1)
  }
  function tick(ms) { raf = 0; if (X.hold || !X.on) return; const dt = clamp((ms - (last || ms - 16)) / 1000, .004, 1); if (last) { crawl = dt > .25 && !X.waiting ? crawl + 1 : 0; brisk = dt < .05 ? brisk + 1 : 0; if (brisk > 40 && calm.slow && !spared) { calm.slow = false; spared = true } late = Math.max(0, late + (dt > .042 ? 1 : -.5)); if (late > 9 && soft > .72) { soft *= .85; late = 0 } } last = ms; moving = true; grain(); drawing = true; try { advance(dt * X.fast); if (crawl > 7 && !calm.slow) { calm.slow = true; advance(3) } paint() } finally { drawing = false } if (!raf && X.time < X.awake && !document.hidden) raf = requestAnimationFrame(tick); clearTimeout(sharp); if (!raf) sharp = setTimeout(() => { if (raf || !X.on) return; moving = false; if (grain()) paint() }, 500) }        // drawn in full only once it has rested a while, so it never goes from soft to sharp and back in the middle of something

  // ---- taking the old page away: keep a picture of it, and of its words alone, for the knife to carry off
  let kept = null; const NONE = { 'rowOf[0]': new Float32Array(28), 'run[0]': new Float32Array(28), count: 0 }
  function leave(T, ctx, stays) {
    fresh(); const { dur, top: tp } = ctx, top = tp, v = V(), v2 = [v[0] * 2, v[1], v[2], cv.height / 2], w = cv.width, h = cv.height, w2 = w >> 1, h2 = h >> 1; if (!kept || kept.w !== w || kept.h !== h) { if (kept) g.drop(kept.old, kept.oldw); kept = { w, h, old: g.target(w, h, { mips: true }), oldw: g.target(w2, h2) } }
    ground(kept.old.f, w, h, v, 1); buttons(kept.old.f, w, h, v, 1); lettering(kept.old.f, w, h, v, 1); g.blend(null); g.mips(kept.old.t)
    g.clear(kept.oldw.f, w2, h2); buttons(kept.oldw.f, w2, h2, v2, 1); lettering(kept.oldw.f, w2, h2, v2, 1); g.blend(null)
    const gone = X.time + dur + .05                                               // what the tool carries off: each cake goes when the tool reaches it, in the tool's own way
    leaving = items.cakes.filter(c => c.tex && c.alpha && seen(c, 0) && !stays(c)).map(c => ({ ...c, film: null, V: v, k: view.k, at: unit(c.x, c.y), move: T.carry(ctx, { x: c.x, y: c.y - view.scroll, w: c.w, h: c.h }, 1), gone, dur }))
    X.turn = { ...kept, t: 0, dur, way: T.way, top: top / 100, seed: Math.random() * 90, org: [0, 0, 0, 0] }
    const far = Math.max(Math.hypot(ctx.ox, ctx.oy), Math.hypot(ctx.w - ctx.ox, ctx.oy), Math.hypot(ctx.ox, ctx.h - ctx.oy), Math.hypot(ctx.w - ctx.ox, ctx.h - ctx.oy)); X.turn.list = T.list?.(ctx) || NONE; X.turn.org = [ctx.ox / 100, ctx.oy / 100 - top / 100, ctx.dir, far / 100]; wake(dur + .2)
  }
  return { g, X, view, items, wake, size, look, pan, clear, unit, paint, advance, leave, fin, V, P,
    stale() { stale = true }, get leaving() { return leaving }, get sim() { return { SM, N, cell } },
    get hand() { return hand }, down(id, p) { if (hand || !TOUCH) return; hand = begin(p); hand.n = id; wake(1) },
    move(id, ps) { if (!hand || hand.n !== id) return; for (const p of ps) hand.to.push(p); if (hand.to.length > 40) hand.to.splice(0, hand.to.length - 40); wake(1) },
    up(id) { if (!hand || hand.n !== id) return; X.touched = X.time; hand = null; wake(1.2) }, start() { X.on = true; wake(.3) } }
}
