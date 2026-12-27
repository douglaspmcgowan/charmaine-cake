// cakeart.js: the pictures and films of the cakes. A cake's picture is fetched as it nears the screen and let go once it is far away.
import { HAVE } from './have.js'
import { file, picture } from './get.js'
import { pushes, glide } from './hand.js'
import { makes } from '../makes.js'
import { SIDES } from './sides.js'
const root = new URL('../', import.meta.url).href, pics = new Map()
let list = null; const films = async () => list ||= HAVE.make?.length ? await file(root + 'assets/make/index.json').then(r => r.json()).catch(() => null) : {}          // without it the cakes simply stand there
const own = new Map(); export const give = (id, canvas) => { own.set(id, canvas); pics.delete(id) }, mine = id => own.get(id)                    // a picture that is not one of hers: an example added to an order
// a picture that does not come is asked for every few seconds, for as long as it is wanted
const take = (g, id) => { let p = pics.get(id); if (!p) { p = { tex: null, used: 0 }; pics.set(id, p); const ask = () => (id.startsWith('own-') ? own.has(id) ? Promise.resolve(own.get(id)) : Promise.reject() : picture(`${root}assets/cakes/${id}.webp`)).then(i => { if (pics.get(id) !== p) return; p.tex = g.texture(0, 0, { from: i, mips: true }); p.done?.forEach(f => f()) }).catch(() => id.startsWith('own-') ? pics.delete(id) : setTimeout(() => pics.get(id) === p && ask(), 8000)); p.done = []; ask() } return p }

export function near(st, then) {                                                     // called when something moves or the page changes
  const { items, view, g } = st, keep = new Set(); for (const c of items.cakes) { const y = c.y - view.scroll; if (y > view.h * 1.8 || y + c.h < -view.h * .8) { if (y > view.h * 3 || y + c.h < -view.h * 2) { if (c.tex) { c.tex = null; if (c.start != null) c.start = -99 } } else if (c.tex) keep.add(c.id); continue } keep.add(c.id); const p = take(g, c.id); if (p.tex) { if (!c.tex) { c.tex = p.tex; then() } } else if (!p.done.some(f => f.c === c)) p.done.push(Object.assign(() => { if (st.items.cakes.includes(c)) { c.tex = p.tex; then() } }, { c })) }
  const sweep = () => { if (st.leaving.length || st.X.turn) return setTimeout(sweep, 400); const now = new Set(st.items.cakes.filter(c => c.tex).map(c => c.id)); for (const [id, p] of pics) if (p.tex && !keep.has(id) && !now.has(id)) { g.drop(p.tex); pics.delete(id) } }; setTimeout(sweep, 900)       // only after every leaving cake has gone: a let-go picture's name can be given to the next one
}

// her cakes that can be turned: sixteen pictures from round it on one sheet, and how far back every point is on another. sides.js lists them
export const VIEWS = 16, turns = id => id in SIDES
export function turner(g, id, wake) {
  const s = SIDES[id]; let a = 0, v = 0, held = false, sheet = null, dep = null, over = false, mode = '', plan = [], from = 0, t0 = 0, n = 0
  const ready = Promise.all([picture(`${root}assets/turn/${id}.webp`), picture(`${root}assets/turn/${id}.d.webp`)]).then(([i, d]) => { if (over) return; sheet = g.texture(0, 0, { from: i }); dep = g.texture(0, 0, { from: d }); wake(); return true }).catch(() => false)
  const part = i => [(i % 4) / 4, (i >> 2) / 4, .25, .25], go = m => { mode = m; plan = pushes[m](a, n = 0); from = a; t0 = 0; v = 0; wake() }
  return { ready, get still() { return !held && !mode && !v && a === Math.round(a) }, get angle() { return ((a * 360 / VIEWS) % 360 + 360) % 360 }, hold(on) { held = on; mode = ''; if (on) v = 0 }, push(d) { a += d; v = v * .5 + d * 30; wake() }, nudge(d) { mode = ''; v += d; wake() },
    show() { go('show') }, round() { go('round') }, home() { a = ((a + VIEWS / 2) % VIEWS + VIEWS) % VIEWS - VIEWS / 2; go('home') },                      // show: a look to one side and the other. round: push after push, while the mouse is on it. home: back to the front
    tick(dt) { if (!sheet) return false; t0 += dt; if (held) { v *= .8; return false }
      if (mode) { const [to, long, rest] = plan[0]; a = from + (to - from) * glide(t0 / long); if (t0 < long + rest) return true; a = from = to; t0 = 0; plan.shift(); if (!plan.length) { if (mode === 'round') plan = pushes.round(a, ++n); else mode = '' } if (!mode && a % VIEWS === 0) a = 0; return true }
      if (Math.abs(v) < .14) { v = 0; const to = Math.round(a), d = to - a; if (!d) return false; a = Math.abs(d) < .004 ? to : a + d * (1 - Math.exp(-dt * 5)); if (a % VIEWS === 0) a = 0; return true }          // it settles on the nearest finished picture, which is the sharpest
      a += v * dt; v *= Math.exp(-dt * 2.6); return true },
    now() { if (!sheet || a === 0) return null; const th = ((a % VIEWS) + VIEWS) % VIEWS, i = Math.floor(th) % VIEWS; return { a: sheet, dep, th, pa: part(i), pb: part((i + 1) % VIEWS), mix: th - Math.floor(th), eye: s.slice(0, 3), geo: s.slice(3, 6), fit: s.slice(6) } },
    end() { over = true; if (sheet) g.drop(sheet, dep); sheet = dep = null } }
}

// a film drawn as a picture that changes. rate: how much faster than it was made
export const films_ = new Set()                                                      // every film that exists, so all can be paused when the page is out of sight
// held: it stays at its first picture until go(). A phone whose player does not answer is asked once more, and after that the page goes on without the film: nothing here waits for ever. If the machine stands still in between it goes on from the picture last seen, so that none of the work is missed
// Its pictures come 8 or 12 a second; each goes over into the next, so nothing jumps: tex0 and tex are the last two and k how far it has gone from one to the other
export function film(g, src, { rate = 1, fps = 0, mips, held } = {}) {
  const v = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto' }); v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); let tex = null, tex0 = null, count = -2, came = 0, at = -1, over = false, done, own = null, step = 0, last = 0, back = 0, still = -1, stir = 0, seen = 0, again = false, go = null, wait = held ? new Promise(r => go = r) : null;
  // fetched whole, so it plays from hosts that cannot send a part of a file. Where a phone refuses to play films by itself (low power), its pictures are stepped through instead
  const straight = () => { if (over || v.src === src) return f.stop(); v.src = src }, loaded = file(src).then(r => r.blob()).then(b => { if (over) return; v.src = own = URL.createObjectURL(b) }).catch(() => straight());
  const end = new Promise(r => done = r), f = { v, end, get tex() { return tex }, get tex0() { return tex0 || tex }, get k() { const x = Math.min(1, fps ? (performance.now() - came) / 1000 * fps * v.playbackRate : 1); return x * x * (3 - 2 * x) }, get ready() { return !!tex }, get over() { return over }, get time() { return v.currentTime }, get length() { return v.duration || 0 },
    rate, pace(x) { f.rate = rate * x; if (!step) v.defaultPlaybackRate = v.playbackRate = f.rate }, async play() { const slow = setTimeout(() => f.stop(), 9000); await loaded; clearTimeout(slow); if (over) return; if (held) { still = 0; stir = 0; const answer = v.play().then(() => go && v.pause(), () => { }); await Promise.race([answer, new Promise(r => setTimeout(r, 1200))]); await wait; if (over) return; if (v.currentTime > .02) v.currentTime = 0; last = 0 } const guard = setTimeout(() => { if (v.currentTime === 0) step = performance.now() }, 1500); v.defaultPlaybackRate = v.playbackRate = f.rate; try { await v.play(); v.playbackRate = f.rate } catch { clearTimeout(guard); step ||= performance.now() } },
    go() { go?.(); go = null }, tick() { if (over && at === 1e9) return false;
      if (still >= 0 && !over) { const now = performance.now(); if (at !== seen || held && go && tex) { seen = at; still = 0 } else still += Math.min(.5, (now - (stir || now)) / 1000); stir = now; if (still > 5) { f.stop(); return true } if (still > 2 && !tex && !again) { again = true; v.src = own || src; v.load(); v.play().then(() => go && v.pause(), () => { }) } }
      if (held && !go) { const now = performance.now(); if (last && now - last > 300 && back < 3 && !step && !over && at < 1e9 && v.currentTime - at > .3) { back++; v.currentTime = at + .05 } last = now }
      if (v.readyState >= 2 && !(step && v.seeking) && v.currentTime !== at && (!fps || Math.floor(v.currentTime * fps - .2) !== count || v.ended)) { at = v.currentTime; count = Math.floor(at * fps - .2); const { gl } = g; if (fps && tex) { [tex, tex0] = [tex0 || g.texture(1, 1, { mips }), tex]; came = performance.now() } if (!tex) tex = g.texture(1, 1, { mips }); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.BROWSER_DEFAULT_WEBGL); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, v); if (mips) g.mips(tex) }
      if (step && !over && !v.seeking) { const t = (performance.now() - step) / 1000, end_ = v.duration; if (!(v.readyState >= 1)) { if (t > 3) f.stop() } else if (t * f.rate >= end_ - .05) { over = true; done() } else if (v.paused) v.currentTime = t * f.rate; else step = 0 } if (v.ended && !over) { over = true; done() } return true },
    stop() { go?.(); over = true; at = 1e9; v.pause(); done() }, end_() { films_.delete(f); v.pause(); v.removeAttribute('src'); v.load(); if (own) URL.revokeObjectURL(own); if (tex) g.drop(tex); if (tex0) g.drop(tex0); tex = tex0 = null } }
  v.addEventListener('error', () => { if (v.src || v.currentSrc) straight() }); films_.add(f); return f
}
export async function making(id) {                                                   // the film of a cake being made, in its own way: makes.js
  const l = await films(), all = (Array.isArray(l) ? l : []).filter(x => x.file.startsWith(id + '-') && HAVE.make.includes(x.file.replace('.mp4', ''))), want = makes[id]?.way, f = all.find(x => x.way === want) || all.find(x => x.way === 'timelapse') || all[0]; if (!f) return null
  const b = f.box_css; return { ...f, src: `${root}assets/make/${f.file}`, box: b ? [b.left / 100, b.top / 100, (b.left + b.width) / 100, (b.top + b.height) / 100] : null }
}
export const filmed = id => (HAVE.make || []).some(f => f.startsWith(id + '-'))
export const loading = (name) => HAVE.load?.includes(name) ? `${root}assets/load/${name}.mp4` : null
