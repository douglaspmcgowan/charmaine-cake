// cakeart.js: the pictures and films of the cakes. A cake's picture is fetched as it nears the screen and let go once it is far away.
import { HAVE } from './have.js'
import { picture } from './ground.js'
import { makes } from '../makes.js'
const root = new URL('../', import.meta.url).href, pics = new Map()
let list = null; const films = async () => list ||= HAVE.make?.length ? await fetch(root + 'assets/make/index.json').then(r => r.json()) : {}
const take = (g, id) => { let p = pics.get(id); if (!p) { p = { tex: null, used: 0 }; pics.set(id, p); picture(`${root}assets/cakes/${id}.webp`).then(i => { if (pics.get(id) !== p) return; p.tex = g.texture(0, 0, { from: i, mips: true }); p.done?.forEach(f => f()) }).catch(() => pics.delete(id)); p.done = [] } return p }

export function near(st, then) {                                                     // called when something moves or the page changes
  const { items, view, g } = st, keep = new Set(); for (const c of items.cakes) { const y = c.y - view.scroll; if (y > view.h * 1.8 || y + c.h < -view.h * .8) { if (y > view.h * 3 || y + c.h < -view.h * 2) { if (c.tex) { c.tex = null; if (c.start != null) c.start = -99 } } else if (c.tex) keep.add(c.id); continue } keep.add(c.id); const p = take(g, c.id); if (p.tex) { if (!c.tex) { c.tex = p.tex; then() } } else p.done.push(() => { if (st.items.cakes.includes(c)) { c.tex = p.tex; then() } }) }
  const sweep = () => { if (st.leaving.length || st.X.turn) return setTimeout(sweep, 400); const now = new Set(st.items.cakes.filter(c => c.tex).map(c => c.id)); for (const [id, p] of pics) if (p.tex && !keep.has(id) && !now.has(id)) { g.drop(p.tex); pics.delete(id) } }; setTimeout(sweep, 900)       // only after every leaving cake has gone: a let-go picture's name can be given to the next one
}

// her cakes that were drawn from all sides: 025 in sixty steps, 036 in twenty-four
export const SIDES = { '025': { n: 60, at: i => `${root}../site/assets/turn/${String(i).padStart(2, '0')}.webp` }, '036': { n: 24, sheet: `${root}../site/assets/spin/036.webp`, cols: 6, rows: 4 } }
export function turner(g, id, wake) {
  const s = SIDES[id], slot = [null, null], img = []; let a = 0, v = 0, held = false, ok = false, sheet = null
  if (s.sheet) picture(s.sheet).then(i => { sheet = g.texture(0, 0, { from: i }); ok = true; wake() }); else (async () => { for (const step of [6, 2, 1]) await Promise.all(Array.from({ length: s.n / step }, (_, k) => k * step).filter(i => !img[i]).map(async i => { img[i] = await picture(s.at(i)) })).then(() => { ok = true; s.step = step; wake() }) })()
  const load = (k, i) => { if (slot[k]?.i === i) return slot[k].t; const other = slot[1 - k]; if (other?.i === i) { slot.reverse(); return slot[k].t } if (slot[k]) g.drop(slot[k].t); slot[k] = { i, t: g.texture(0, 0, { from: img[i], mips: true }) }; return slot[k].t }
  const part = i => [(i % s.cols) / s.cols, (i / s.cols | 0) / s.rows, 1 / s.cols, 1 / s.rows]
  return { premul: false, get ready() { return ok }, get angle() { return ((a * 360 / s.n) % 360 + 360) % 360 }, hold(on) { held = on; if (on) v = 0 }, push(d) { a += d; v = d * 60; wake() }, nudge(d) { v = d; wake() },
    tick(dt) { if (held) { v *= .8; return false } if (Math.abs(v) < .4) { const r = Math.round(a), d = r - a; if (Math.abs(d) < .01) { a = r; v = 0; return false } a += d * Math.min(1, dt * 10); return true } a += v * dt; v *= Math.exp(-dt * 3); return true },
    now() { if (!ok) return null; const st = s.sheet ? 1 : s.step || 6, x = a / st, m = s.n / st, i0 = ((Math.floor(x) % m) + m) % m * st, i1 = (i0 + st) % s.n, f = x - Math.floor(x), k = Math.max(0, Math.min(1, (f - .25) / .5)); return s.sheet ? { a: sheet, b: sheet, pa: part(i0), pb: part(i1), mix: k } : { a: load(0, i0), b: k > 0 ? load(1, i1) : load(0, i0), mix: k } },
    end() { slot.forEach(x => x && g.drop(x.t)); if (sheet) g.drop(sheet); ok = false } }
}

// a film drawn as a picture that changes. rate: how much faster than it was made
export const films_ = new Set()                                                      // every film that exists, so all can be paused when the page is out of sight
export function film(g, src, { rate = 1, wrap } = {}) {
  const v = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto' }); v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); let tex = null, at = -1, over = false, done, own = null, step = 0;
  // fetched whole, so it plays from hosts that cannot send a part of a file. Where a phone refuses to play films by itself (low power), its pictures are stepped through instead
  const straight = () => { if (over || v.src === src) return f.stop(); v.src = src }, loaded = fetch(src).then(r => { if (!r.ok) throw 0; return r.blob() }).then(b => { if (over) return; v.src = own = URL.createObjectURL(b) }).catch(() => straight());
  const end = new Promise(r => done = r), f = { v, end, get tex() { return tex }, get ready() { return !!tex }, get over() { return over }, get time() { return v.currentTime }, get length() { return v.duration || 0 },
    rate, async play() { const slow = setTimeout(() => f.stop(), 9000); await loaded; clearTimeout(slow); if (over) return; const guard = setTimeout(() => { if (v.currentTime === 0) step = performance.now() }, 1500); v.defaultPlaybackRate = v.playbackRate = f.rate; try { await v.play(); v.playbackRate = f.rate } catch { clearTimeout(guard); step ||= performance.now() } },
    tick() { if (over && at === 1e9) return false;
      if (v.readyState >= 2 && !(step && v.seeking) && v.currentTime !== at) { at = v.currentTime; const { gl } = g; if (!tex) tex = g.texture(1, 1); gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.BROWSER_DEFAULT_WEBGL); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, v) }
      if (step && !over && !v.seeking) { const t = (performance.now() - step) / 1000, end_ = v.duration; if (!(v.readyState >= 1)) { if (t > 3) f.stop() } else if (t * f.rate >= end_ - .05) { over = true; done() } else if (v.paused) v.currentTime = t * f.rate; else step = 0 } if (v.ended && !over) { over = true; done() } return true },
    stop() { over = true; at = 1e9; v.pause(); done() }, end_() { films_.delete(f); v.pause(); v.removeAttribute('src'); v.load(); if (own) URL.revokeObjectURL(own); if (tex) g.drop(tex); tex = null } }
  v.addEventListener('error', () => { if (v.src || v.currentSrc) straight() }); films_.add(f); return f
}
export async function making(id, way) {                                              // the film of a cake being made. On the home page `way` is the one chosen in settings.js; every other cake has its own way in makes.js
  if (way === 'none') return null; const l = await films(), all = (Array.isArray(l) ? l : []).filter(x => x.file.startsWith(id + '-') && HAVE.make.includes(x.file.replace('.mp4', ''))), want = id === 'home' ? way : makes[id]?.way, f = all.find(x => x.way === want) || all.find(x => x.way === 'timelapse') || all[0]; if (!f) return null
  const b = f.box_css; return { ...f, src: `${root}assets/make/${f.file}`, box: b ? [b.left / 100, b.top / 100, (b.left + b.width) / 100, (b.top + b.height) / 100] : null }
}
export const loading = (name) => HAVE.load?.includes(name) ? `${root}assets/load/${name}.mp4` : null
