import { CAKES, GROUPS } from './cakes.js';
import { MAP, MODELS } from './data.js';
const $ = (q, e = document) => e.querySelector(q), $$ = (q, e = document) => [...e.querySelectorAll(q)];
const el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h) e.innerHTML = h; return e; };
const byId = Object.fromEntries(CAKES.map(c => [c.id, c])), modelCake = Object.fromEntries(CAKES.filter(c => c.model).map(c => [c.model, c]));
const still = matchMedia('(prefers-reduced-motion:reduce)').matches, fine = matchMedia('(pointer:fine)').matches;
const FR = ['gilt', 'cookie', 'choc', 'icing'], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const thick = t => t < .5 ? 4 * t ** 3 * (1 - .35 * (1 - 2 * t)) / .999 : 1 - (2 - 2 * t) ** 3.2 / 2 / 1.0;   // slow start, long settle, like buttercream
const soft3 = t => t * t * (3 - 2 * t);   // short fade between two pictures, so a held knife shows one clean frame
const soft = t => 1 - (1 - t) ** 3;
if (fine) document.body.classList.add('fine');

/* ---- one clock for every timed move, so Skip can finish them all ---- */
const live = new Set();
function tween(ms, fn, ease = thick, delay = 0) {
  if (still) { ms = Math.min(ms, 1); delay = 0; }
  return new Promise(done => {
    const t0 = performance.now() + delay, j = { end() { live.delete(j); fn(1); done(); } }; live.add(j); if (delay <= 0) fn(0);
    const step = now => { if (!live.has(j)) return; if (window.__hold && now > t0 + ms * window.__hold) return fn(ease(window.__hold)); const t = (now - t0) / ms; if (t >= 1) return j.end(); if (t >= 0) fn(ease(t)); requestAnimationFrame(step); };
    requestAnimationFrame(step);
  });
}
const skipB = $('#skip'); let skips = 0;
async function skippable(p) { skips++; skipB.classList.add('on'); await p; if (!--skips) skipB.classList.remove('on'); }
skipB.onclick = () => { while (live.size) [...live].forEach(j => j.end()); };

/* ---- crumbs ---- */
const fx = $('#fx'), g = fx.getContext('2d'), sheet = new Image(); sheet.src = 'parts/crumbs.webp'; let bits = [], ticking = 0;
const fit = () => { fx.width = innerWidth; fx.height = innerHeight; }; fit();
function crumbs(x, y, n = 6, dir = 0, kinds = [0, 1, 2, 4]) {
  if (still) return;
  for (let i = 0; i < n && bits.length < 240; i++) bits.push({ x: x + (Math.random() - .5) * 14, y, vx: dir * 90 + (Math.random() - .5) * 190, vy: -60 - Math.random() * 160, r: Math.random() * 6, w: (Math.random() - .5) * 14, s: 4 + 13 * Math.random() ** 3, k: kinds[Math.random() * kinds.length | 0], a: 1 });
  if (!ticking) { ticking = performance.now(); requestAnimationFrame(fall); }
}
function fall(now) {
  const dt = Math.min(.04, (now - ticking) / 1000); ticking = now; g.clearRect(0, 0, fx.width, fx.height);
  bits = bits.filter(b => b.y < innerHeight + 20 && b.a > 0);
  for (const b of bits) { b.vy += 1500 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.r += b.w * dt; const w = sheet.width / 6; g.save(); g.translate(b.x, b.y); g.rotate(b.r); if (w) g.drawImage(sheet, b.k * w, 0, w, sheet.height, -b.s, -b.s, 2 * b.s, 2 * b.s); g.restore(); }
  if (bits.length) requestAnimationFrame(fall); else { ticking = 0; g.clearRect(0, 0, fx.width, fx.height); }
}

/* ---- knife cursor ---- */
const kn = $('#knife'), K = { x: innerWidth * .8, y: innerHeight * .2, a: -38 };
function knife(x, y, a = -38) { Object.assign(K, { x, y, a }); kn.style.transform = `translate(${x}px,${y}px) rotate(${a}deg)`; }
knife(K.x, K.y); const showKnife = on => kn.classList.toggle('on', !!on);

/* ---- the room ---- */
const S = { view: '', from: 'room', cut: {}, group: 'all' };
const pan = $('#pan'), scene = el('div', 'scene'), P = { s: 1, x: 0, y: 0, min: 0 };
scene.append(Object.assign(new Image(), { src: 'img/room.webp', width: 1600, height: 1000, alt: '' })); pan.append(scene);
pan.append(Object.assign(new Image(), { id: 'sign', src: 'parts/title.webp', alt: 'Crafty Cakes', width: 990, height: 286 }));
const rect = b => ({ x: b[0] * 1600, y: (1 - b[3]) * 1000, w: (b[2] - b[0]) * 1600, h: (b[3] - b[1]) * 1000 });
const put = (e, r) => Object.assign(e.style, { left: r.x + 'px', top: r.y + 'px', width: r.w + 'px', height: r.h + 'px' });
for (const m of ['carousel', 'hat', 'crown', 'mask', 'ornament', 'gramophone']) {   // back to front
  const im = new Image(); im.alt = ''; im.loading = 'lazy'; im.className = 'c-' + m; im.style.cssText = 'left:0;top:0;opacity:0;transition:opacity .3s'; im.dataset.src = `img/room-${m}.webp`; scene.append(im);
  const b = el('button', 'hot', `<span class="plaque">${modelCake[m].name}</span>`); b.dataset.m = m; b.setAttribute('aria-label', 'Open ' + modelCake[m].name); put(b, rect(MAP[m])); pan.append(b);
  b.onclick = e => { if (!b.moved) location.hash = 'cake/' + modelCake[m].id; b.moved = 0; };
}
[['Gallery', 'gallery'], ['Wedding cakes', 'gallery/w'], ['Birthday cakes', 'gallery/b'], ['Celebrations', 'gallery/c'], ['Order a cake', 'order']].forEach(([t, h], i) => {
  const b = el('button', 'drawer', t), a = MAP['dl' + i], c = MAP['dr' + i]; put(b, rect([a[0], a[1], c[0], c[1]])); b.onclick = () => location.hash = h; pan.append(b);
});
['031', '025', '023'].forEach((id, i) => {
  const c = MAP['pic' + i], r = MAP['picr' + i], w = r[0] - c[0], h = r[1] - c[1], b = el('button', 'hot', `<span class="plaque">${byId[id].name}</span>`);
  b.setAttribute('aria-label', 'Open ' + byId[id].name); put(b, rect([c[0] - w, c[1] - h, c[0] + w, c[1] + h])); b.onclick = () => location.hash = 'cake/' + id; pan.append(b);
});
function place(x = P.x) {
  P.s = Math.max(innerWidth / 1600, innerHeight / 1000); const over = Math.max(0, 1600 * P.s - innerWidth) / 2; P.x = clamp(x, -over, over); P.y = Math.max(0, 1000 * P.s - innerHeight) * -.0; camera(P.x, P.y, P.s);
}
function camera(x, y, s) { pan.style.transform = `translate(${x - 800 * s}px,${y - 500 * s}px) scale(${s})`; }
const mark = m => { const i = $('.c-' + m, scene); if (S.cut[m] && i.dataset.src) { i.src = i.dataset.src; delete i.dataset.src; } i.style.opacity = S.cut[m] ? 1 : 0; };
const toScreen = (nx, ny) => { const b = pan.getBoundingClientRect(); return [b.left + nx * 1600 * P.s, b.top + (1 - ny) * 1000 * P.s]; };

let D = null;                                       // a drag in the room: on an object it cuts, on the wall it cuts the wall
pan.addEventListener('pointerdown', e => {
  if (e.target.closest('.drawer')) return; const h = e.target.closest('.hot');
  D = { x: e.clientX, y: e.clientY, px: P.x, h, m: h && h.dataset.m, id: e.pointerId, trail: [] }; if (h) h.moved = 0; $('#line').classList.remove('on');
});
addEventListener('pointermove', e => {
  if (e.pointerType !== 'touch' || D) K.used = 1, knife(e.clientX, e.clientY, D && D.go ? -62 : -38);
  if (S.view === 'room' && e.pointerType === 'mouse') showKnife(!e.target.closest?.('#bar,.drawer')); 
  if (!D || D.id !== e.pointerId) return; const dx = e.clientX - D.x, dy = e.clientY - D.y;
  if (!D.go && Math.hypot(dx, dy) > 9) { D.go = e.pointerType === 'touch' && Math.abs(dx) > Math.abs(dy) * 1.2 ? 'pan' : 'cut'; if (D.go === 'cut') { score(); if (e.pointerType === 'touch') showKnife(true); } if (D.h) D.h.moved = 1; }
  if (D.go === 'pan') place(D.px + dx);
  if (D.go === 'cut') {
    if (Math.random() < .5) crumbs(e.clientX, e.clientY, 2); score(D.x, D.y, e.clientX, e.clientY); const need = D.m ? rect(MAP[D.m]).h * P.s * .42 : 130;
    if (Math.hypot(dx, dy) > need) { const d = D; D = null; score(); if (d.h) setTimeout(() => d.h.moved = 0, 60); if (d.m) { S.play = 1; location.hash = 'cake/' + modelCake[d.m].id; } else { S.line = [d.x, d.y, e.clientX, e.clientY]; location.hash = 'gallery'; } }
  }
});
addEventListener('pointerup', () => { if (D) { score(); if (D.h) { const h = D.h; setTimeout(() => h.moved = 0, 60); } } D = null; if (!fine) showKnife(false); });
addEventListener('pointercancel', () => { D = null; score(); });
const cutline = el('div'); cutline.style.cssText = 'position:fixed;z-index:35;height:7px;margin-top:-3px;transform-origin:0 50%;border-radius:9px;background:linear-gradient(#0d0402,#f6e6c8 45%,#e0a64c 60%,#2a0f06);pointer-events:none;visibility:hidden;left:0;top:0'; document.body.append(cutline);
function score(x, y, u, v) { cutline.style.visibility = x === undefined ? 'hidden' : 'visible'; if (x !== undefined) { cutline.style.width = Math.hypot(u - x, v - y) + 'px'; cutline.style.transform = `translate(${x}px,${y}px) rotate(${Math.atan2(v - y, u - x)}rad)`; } }

/* ---- cut anything flat in two and show the sponge on both edges ---- */
function split(host, w, h, copy, [x0, y0, x1, y1], strip, T, move, inset = -1) {
  if (y1 < y0) [x0, y0, x1, y1] = [x1, y1, x0, y0]; let dx = x1 - x0, dy = y1 - y0; const n = Math.hypot(dx, dy) || 1; dx /= n; dy /= n;
  const side = (x, y) => (x - x0) * dy - (y - y0) * dx, box = [[0, 0], [w, 0], [w, h], [0, h]], far = w + h, phi = Math.atan2(dy, dx) - Math.PI / 2; host.replaceChildren();
  let E0 = -far, E1 = far + n; if (inset >= 0) for (const [o, d, m] of [[x0, dx, w], [y0, dy, h]]) if (Math.abs(d) > 1e-4) { const a = (inset - o) / d, b = (m - inset - o) / d; E0 = Math.max(E0, Math.min(a, b)); E1 = Math.min(E1, Math.max(a, b)); }   // on a slab the sponge stops at the crust
  const out = [-1, 1].map(s => {
    const pts = []; box.forEach((a, i) => { const b = box[(i + 1) % 4], A = side(...a) * s, B = side(...b) * s; if (A >= 0) pts.push(a); if (A * B < 0) { const t = A / (A - B); pts.push([mix(a[0], b[0], t), mix(a[1], b[1], t)]); } });
    const half = el('div', 'half'), clip = el('div', 'clip'), edge = el('div', 'edge'), hold = el('div'); clip.style.clipPath = `polygon(${pts.map(p => p.map(v => v.toFixed(1) + 'px').join(' ')).join(',')})`; clip.append(copy());
    edge.style.cssText = `width:${T}px;height:${E1 - E0}px;left:${x0 + dx * E0}px;top:${y0 + dy * E0}px;background-image:url(${strip})`; half.append(edge, clip); host.append(half);
    const cx = pts.reduce((q, p) => q + p[0], 0) / pts.length, cy = pts.reduce((q, p) => q + p[1], 0) / pts.length; half.style.transformOrigin = `${cx}px ${cy}px`; return { half, edge, s };
  });
  // side(+) is to the right of the stroke. Its sponge edge faces left, so the strip is mirrored.
  return p => out.forEach(({ half, edge, s }) => { edge.style.transform = `rotate(${phi}rad) scaleX(${-s * Math.min(1, p * 2.6)})`; const m = move(p, s); half.style.transform = `translate(${dy * m.d * s + (m.x || 0)}px,${-dx * m.d * s + (m.y || 0)}px) rotate(${m.r * s}deg)`; });
}
async function wall(open, line) {
  const W = innerWidth, H = innerHeight, H_ = $('#halves'); line = line || [W * .56, H * .1, W * .47, H * .8]; if (still) return;
  const set = split(H_, W, H, () => { const c = $('#room').cloneNode(true); c.removeAttribute('id'); c.style.cssText = 'visibility:visible;opacity:1;transition:none'; $$('button', c).forEach(b => b.tabIndex = -1); $('#line', c)?.remove(); return c; }, line, 'parts/strip-wall.webp', Math.min(120, W * .16), (p, s) => ({ d: p * W * .74, r: p * 5 }));
  H_.classList.add('on'); const cab = $('#cabinet'), back = p => { cab.style.transform = `scale(${mix(.84, 1, p)})`; cab.style.filter = p < 1 ? `brightness(${mix(.25, 1, p)})` : ''; if (p === 1) cab.style.transform = ''; }; let last = 0;
  const run = tween(open ? 1050 : 760, t => { const p = open ? t : 1 - t; set(p); back(open ? t : 1 - t); if (open && t - last > .05 && t < .7) { last = t; for (let i = 0; i < 3; i++) { const q = Math.random(); crumbs(mix(line[0], line[2], q * 1.2) + (Math.random() - .5) * W * .8 * t, mix(line[1], line[3], q * 1.2), 3); } } }, thick, open ? 40 : 0);
  await skippable(run); H_.classList.remove('on'); H_.replaceChildren(); cab.style.transform = cab.style.filter = '';
}

/* ---- the cabinet ---- */
const frame = (c, i, size) => `<span class="fr"><img class="ph" src="photos/${c.id}.webp" alt="" loading="lazy" width="220" height="220"><img src="parts/f-${FR[i % 4]}.webp" alt="" loading="lazy" width="442" height="442"></span>`;
const shelves = $('#shelves'), items = CAKES.map((c, i) => { const b = el('button', 'item', frame(c, i) + `<span class="plaque">${c.name}</span>`); b.dataset.id = c.id; b.setAttribute('aria-label', `Open ${c.name}, ${c.when}`); b.onclick = () => location.hash = 'cake/' + c.id; shelves.append(b); return b; });
const blank = el('button', 'item blank', `<span class="fr"><img src="parts/f-icing.webp" alt="" width="442" height="442"><b>Empty shelf</b></span><span class="plaque">Order a cake</span>`); blank.onclick = () => location.hash = 'order'; shelves.append(blank);
let planks = [];
Object.entries(GROUPS).forEach(([k, t]) => { const b = el('button', 'btn sm', t); b.dataset.k = k; b.onclick = () => location.hash = k === 'all' ? 'gallery' : 'gallery/' + k; $('#filters').append(b); });
function arrange() {
  const W = shelves.clientWidth; if (!W) return; const size = innerWidth < 760 ? Math.min(176, W / 2 - 4) : Math.min(236, W / 3 - 8), n = Math.max(2, Math.floor(W / (size + 18))), step = W / n, rowH = size + 118; let k = 0;
  const show = CAKES.map(c => S.group === 'all' || c.occ === S.group), at = (b, i, last) => { const r = Math.floor(i / n), inRow = Math.min(n, last - r * n), off = (n - inRow) * step / 2; b.style.width = size + 'px'; b.style.transform = `translate(${off + (i % n) * step + (step - size) / 2}px,${r * rowH + 8}px)`; b.pos = [i % n, r]; };
  const total = show.filter(Boolean).length; items.forEach((b, i) => { if (show[i]) b.style.display = ''; }); shelves.offsetWidth; clearTimeout(arrange.t); arrange.t = setTimeout(() => items.forEach(b => { if (b.classList.contains('out')) b.style.display = 'none'; }), 380);   // hidden cakes must not leave room to scroll
  items.forEach((b, i) => { b.classList.toggle('out', !show[i]); if (show[i]) at(b, k++, total); else if (b.pos) b.style.transform = b.style.transform.replace(/ rotate.*|$/, ` rotate(${i % 2 ? 24 : -24}deg) translateY(90px)`); });
  const rows = Math.ceil(total / n); blank.style.width = size + 'px'; blank.style.transform = `translate(${(W - size) / 2}px,${rows * rowH + 8}px)`;
  while (planks.length < rows + 1) { const p = el('div', 'shelf'); p.style.opacity = 0; shelves.append(p); planks.push(p); }
  planks.forEach((p, i) => { p.style.transform = `translateY(${Math.min(i, rows) * rowH + size - 2}px)`; p.style.opacity = i <= rows ? 1 : 0; }); shelves.style.height = (rows + 1) * rowH + 'px';
  $$('#filters .btn').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === S.group)); $('#said').textContent = `${GROUPS[S.group]} shown`;
}
function filter(k) { if (k === S.group) return arrange(); const old = items.filter(b => !b.classList.contains('out')); S.group = k; arrange(); old.filter(b => b.classList.contains('out')).slice(0, 14).forEach(b => { const r = b.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) crumbs(r.left + r.width / 2, r.bottom, 5); }); }

/* ---- one cake, close up ---- */
const cv = $('#cv'), cx = cv.getContext('2d'), cache = {}, V = { m: '', p: 0, a: 0, z: 1, zt: 1 };
const load = src => cache[src] ||= new Promise(ok => { const i = new Image(); i.onload = () => { cache[src].img = i; ok(i); }; i.onerror = () => ok(null); i.src = src; });
const got = src => cache[src]?.img;
const files = m => ({ base: `img/${m}-0.webp`, cut: i => `img/${m}-c${i}.webp`, turn: i => `img/${m}-t${i}.webp` });
function lay() {                                       // where the 3:2 picture sits on this screen
  const W = innerWidth, H = innerHeight, tall = W < 761 && H >= W, M = MODELS[V.m]; let w, h, x, y;
  if (tall) { h = H * .60; w = h * 1.5; const ob = M.obj; const f = Math.min(1, W * .98 / ((ob[2] - ob[0]) * w * 1.12)); w *= f; h *= f; const k = Math.max(1, W / w); w *= k; h *= k; x = clamp(W / 2 - w * (ob[0] + ob[2] + .05) / 2, W - w, 0); y = 0; } else { const s = Math.max(W / 1200, H / 800); w = 1200 * s; h = 800 * s; x = (W - w) * .3; y = (H - h) * .06; }
  const ox = x + w * (M.obj[0] + M.obj[2]) / 2, oy = y + h * mix(M.obj[1], M.obj[3], .55); return { x: ox + (x - ox) * V.z, y: oy + (y - oy) * V.z, w: w * V.z, h: h * V.z, tall };
}
function draw() {
  if (!V.m) return; const d = Math.min(2, devicePixelRatio || 1), W = innerWidth, H = innerHeight; if (cv.width !== W * d | 0 || cv.height !== H * d | 0) { cv.width = W * d; cv.height = H * d; }
  const M = MODELS[V.m], f = files(V.m), L = lay(), b = M.box; cx.setTransform(d, 0, 0, d, 0, 0); cx.fillStyle = '#1a0b06'; cx.fillRect(0, 0, W, H); const base = got(f.base); if (!base) return; cx.imageSmoothingQuality = 'high'; cx.drawImage(base, L.x, L.y, L.w, L.h);
  const step = q => soft3(clamp((q - .3) / .4)), patch = (src, a) => { const i = got(src); if (i && a > .003) { cx.globalAlpha = a; cx.drawImage(i, L.x + b[0] * L.w, L.y + b[1] * L.h, (b[2] - b[0]) * L.w, (b[3] - b[1]) * L.h); cx.globalAlpha = 1; } };
  if (V.p > 0) { const q = V.p * M.cuts, i = Math.floor(q); if (i > 0) patch(f.cut(i), 1); if (i < M.cuts) patch(f.cut(i + 1), step(q - i)); }
  else if (V.a) { const s = Math.sign(V.a), q = Math.abs(V.a) * M.turns, i = Math.floor(q); if (i > 0) patch(f.turn(s * i), 1); if (i < M.turns) patch(f.turn(s * (i + 1)), step(q - i)); }
  if (L.tall) { const y = L.y + L.h, gr = cx.createLinearGradient(0, y - 120, 0, y); gr.addColorStop(0, '#1a0b0600'); gr.addColorStop(1, '#1a0b06'); cx.fillStyle = gr; cx.fillRect(0, y - 120, W, 122); }
}
const slab = $('#slab'); let slabSet = null; const Q = { ry: 26, rx: -7 };
function pose() { slab.style.transform = `rotateX(${Q.rx}deg) rotateY(${Q.ry}deg) scale(${V.z})`; }
function buildSlab(c, i) {
  const size = slab.clientWidth, t = Math.round(size * .24); slab.replaceChildren(); slab.style.setProperty('--z', t / 2 + 'px'); const e = size * .432, L = size * .872;   // layers of sponge behind the picture
  ['left', 'top', 'right', 'bottom'].forEach((k, q) => { const s = el('div', 'side ' + k); s.style.cssText = `width:${t}px;height:${L}px;left:${(size - t) / 2}px;top:${(size - L) / 2}px;transform:rotateZ(${q * 90}deg) rotateY(-90deg) translateZ(${e}px)`; slab.append(s); });
  const face = el('div', 'fr'); slab.append(face); const copy = () => el('div', '', frame(c, i));
  const apply = split(face, size, size, copy, [size * .86, -6, size * .30, size + 6], 'parts/strip-photo.webp', size * .17, (p, s) => s > 0 ? { d: p * size * .20, r: p * 7, y: p * size * .10 } : { d: 0, r: 0 }, size * .062);
  const seam = el('div'); seam.style.cssText = `position:absolute;height:5px;left:${size * .86}px;top:-6px;transform-origin:0 50%;background:linear-gradient(#2a0f06,#f6e6c8,#8f1a1c);border-radius:4px;transform:rotate(${Math.atan2(size + 12, -size * .56)}rad)`; face.append(seam); const len = Math.hypot(size * .56, size + 12);
  slabSet = p => { seam.style.width = clamp(p / .4) * len + 'px'; seam.style.opacity = p > .42 ? 0 : 1; slab.classList.toggle('open', p > .4); apply(clamp((p - .4) / .6)); }; slabSet(0); pose();
}
const setP = p => { V.p = p; V.m ? draw() : slabSet?.(p); const b = $('#cutb'); b.textContent = p > .5 ? 'Put the slice back' : 'Cut the cake'; };
const objBox = () => { if (!V.m) { const r = slab.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; } const L = lay(), o = MODELS[V.m].obj; return [L.x + o[0] * L.w, L.y + o[1] * L.h, L.x + o[2] * L.w, L.y + o[3] * L.h]; };
const cutAt = p => { const [a, b, c, d] = objBox(), M = MODELS[V.m]; return V.m ? [mix(a, c, M.knife[0]) + p * (c - a) * .10, mix(b, d, mix(M.knife[1], M.knife[2], clamp(p * 1.6)))] : [mix(a, c, mix(.86, .32, p)), mix(b, d, p)]; };
let run = 0;
async function cutTo(to, ms) {
  const id = ++run, from = V.p; if (from === to) return; if (V.a) await turnTo(0); if (to > from) showKnife(true); let n = 0;
  await tween(ms || (to ? (V.m ? 1000 : 760) : 480) * Math.max(.35, Math.abs(to - from)), t => { if (id !== run) return; setP(mix(from, to, t)); if (to > from) { const [x, y] = cutAt(V.p); knife(x, y, mix(-70, -46, V.p)); if (++n % 3 === 0 && V.p < .9) crumbs(x, y, 3, .4, V.m === 'hat' ? [5, 1, 5] : V.m ? [0, 1, 2, 4] : [3, 1, 3]); } }, to ? thick : soft);
  if (id !== run) return; if (V.m) { S.cut[V.m] = to === 1; mark(V.m); } if (!fine) showKnife(false);
}
const turnTo = async a => { const id = ++run, a0 = V.a, r0 = Q.ry; if (V.m && V.p) await cutBack(); await tween(360, t => { if (V.m) { V.a = mix(a0, a, t); draw(); } else { Q.ry = mix(r0, a * 38 + 26 * (a === 0), t); pose(); } }, soft); if (V.m) V.a = a; else V.a = a; };
const cutBack = async () => { const p = V.p; await tween(360, t => setP(mix(p, 0, t)), soft); S.cut[V.m] = false; mark(V.m); };
function zoomTo(z) { const z0 = V.z; V.zt = z; $('#zoomb span').textContent = z > 1 ? 'Step back' : 'Look closer'; $('#zoomb').className = 'ic ' + (z > 1 ? 'i4' : 'i3'); tween(380, t => { V.z = mix(z0, z, t); V.m ? draw() : pose(); }, soft); }
$('#tools').onclick = e => { const d = e.target.closest('button')?.dataset.do; if (d === 'cut') cutTo(V.p > .5 ? 0 : 1); if (d === 'left') turnTo(clamp(Math.round(V.a * 2) / 2 - .5, -1)); if (d === 'right') turnTo(clamp(Math.round(V.a * 2) / 2 + .5, -1)); if (d === 'zoom') zoomTo(V.zt > 1 ? 1 : V.m ? 1.55 : 1.3); };
let C = null; const closeEl = $('#close');
closeEl.addEventListener('pointerdown', e => { if (e.target.closest('#info,#tools')) return; const [a, b, c, d] = objBox(), hit = e.clientX > a && e.clientX < c && e.clientY > b && e.clientY < d; run++; C = { x: e.clientX, y: e.clientY, p: V.p, a: V.a, ry: Q.ry, hit, h: d - b, id: e.pointerId }; closeEl.setPointerCapture(e.pointerId); if (hit) { showKnife(true); knife(e.clientX, e.clientY, -62); } });
closeEl.addEventListener('pointermove', e => {
  if (e.pointerType === 'mouse') showKnife(!e.target.closest('#info,#tools')); if (!C) return;
  if (C.hit) { if (V.a) { V.a = 0; } const p = clamp(C.p + (e.clientY - C.y) / (C.h * .62)); if (p > V.p + .012 && Math.random() < .6) crumbs(e.clientX, e.clientY, 2, .3); setP(p); }
  else { const dx = e.clientX - C.x; if (V.m) { if (V.p) setP(0), S.cut[V.m] = false, mark(V.m); V.a = clamp(C.a + dx / 260, -1); draw(); } else { Q.ry = clamp(C.ry + dx / 4, -48, 48); pose(); } }
});
const endC = () => { if (!C) return; const hit = C.hit, moved = Math.abs(V.p - C.p); C = null; if (!fine) showKnife(false); if (!hit && V.m && V.a) turnTo(Math.round(V.a * 2) / 2); if (hit && V.p > 0 && V.p < 1) cutTo(V.p > C0(moved) ? 1 : 0); else if (hit && V.m) { S.cut[V.m] = V.p === 1; mark(V.m); } }, C0 = () => .38;
closeEl.addEventListener('pointerup', endC); closeEl.addEventListener('pointercancel', endC);

function info(c) {
  const i = CAKES.indexOf(c), made = c.model ? `<div class="own">${frame(c, i)}<span>This is her photo of the real cake. The cake you can cut is a computer model, and its filling is a stand-in.</span></div>` : `<p>The photo sits on a computer-made cake, so the filling is a stand-in.</p>`;
  $('#info').innerHTML = `<div class="in"><h2>${c.name}</h2><p class="when">${c.when}</p><p>${c.text}</p>${made}<button class="btn sm" data-go="order">Order one like this</button></div>`; cv.setAttribute('aria-label', `${c.name}, a computer model you can cut`);
}
async function openCake(c, from) {
  const m = c.model, room = from === 'room'; info(c); run++; Object.assign(V, { m, p: 0, a: 0, z: 1 }); zoomTo(1); closeEl.classList.toggle('photo', !m); setP(0);
  if (m) {
    const f = files(m), M = MODELS[m], first = load(f.base), rest = async () => { for (let i = 1; i <= M.cuts; i++) load(f.cut(i)); for (let i = 1; i <= M.turns; i++) { load(f.turn(i)); load(f.turn(-i)); } }; const wasCut = S.cut[m] && !S.play;
    if (room) { const r = rect(MAP[m]), L = lay(), o = M.obj, s = L.h * (o[3] - o[1]) / r.h, tx = L.x + L.w * (o[0] + o[2]) / 2 - innerWidth / 2, ty = L.y + L.h * (o[1] + o[3]) / 2 - innerHeight / 2, X = tx + (800 - r.x - r.w / 2) * s, Y = ty + (500 - r.y - r.h / 2) * s; $('#sign').style.opacity = 0; await Promise.all([first, tween(620, t => camera(mix(P.x, X, t), mix(P.y, Y, t), mix(P.s, s, t)))]); }
    else { const b = items[CAKES.indexOf(c)], r = b.getBoundingClientRect(); await Promise.all([first, from ? tween(420, t => { $('#cabinet').style.transformOrigin = `${r.left + r.width / 2}px ${r.top + r.height / 2}px`; $('#cabinet').style.transform = `scale(${mix(1, 1.9, t)})`; }, soft) : 0]); }
    draw(); show('cake'); rest(); $('#cabinet').style.transform = $('#cabinet').style.transformOrigin = '';
    if (S.play || wasCut) { await Promise.all(Array.from({ length: M.cuts }, (_, i) => load(f.cut(i + 1)))); if (wasCut) setP(1); else setTimeout(() => cutTo(1), 240); } S.play = 0;
  } else {
    const i = CAKES.indexOf(c), src = from === 'gallery' && items[i].getBoundingClientRect(); show('cake'); buildSlab(c, i); Q.ry = 26;
    if (src && src.width) { const d = slab.getBoundingClientRect(), w = slab.clientWidth, dx = src.left + src.width / 2 - (d.left + d.width / 2), dy = src.top + src.width / 2 - (d.top + d.height / 2); tween(560, t => { slab.style.transform = `translate(${dx * (1 - t)}px,${dy * (1 - t)}px) scale(${mix(src.width / w, 1, t)}) rotateX(${-7 * t}deg) rotateY(${mix(0, 26, t)}deg)`; }).then(pose); }
  }
}

/* ---- list and order ---- */
$('#rows').innerHTML = ['w', 'b', 's', 'c'].map(k => `<h3>${GROUPS[k]}</h3><ul>${CAKES.filter(c => c.occ === k).map(c => `<li><button data-id="${c.id}"><img src="photos/${c.id}.webp" alt="" loading="lazy" width="52" height="52"><span>${c.name}<small>${c.when}</small></span></button></li>`).join('')}</ul>`).join('');
$('#rows').onclick = e => { const b = e.target.closest('button'); if (b) location.hash = 'cake/' + b.dataset.id; };

/* ---- moving between places ---- */
const secs = { room: '#room', gallery: '#cabinet', cake: '#close', list: '#list' };
function show(v) {
  S.view = v; document.body.dataset.v = v; for (const k in secs) $(secs[k]).classList.toggle('on', k === v); $('#order').classList.remove('on'); showKnife(fine && K.used && (v === 'room' || v === 'cake'));
  for (const [b, k] of [['#b-room', 'room'], ['#b-gal', 'gallery'], ['#b-list', 'list']]) $(b).toggleAttribute('aria-current', k === v), k === v && $(b).setAttribute('aria-current', 'true');
  if (v === 'room') { place(); $('#sign').style.opacity = 1; } if (v === 'gallery') { arrange(); const c = $('#cabinet'); c.classList.toggle('sb', c.offsetWidth - c.clientWidth > 4); }
}
let busy = Promise.resolve(), depth = 0;
async function route() {
  const [a, b] = location.hash.slice(1).split('/'), was = S.view; $('#line').classList.remove('on');
  if (a === 'cake' && byId[b]) { if (was && was !== 'cake') S.from = was; await openCake(byId[b], was); return focus('#close', was); }
  if (a === 'list') { show('list'); return focus('#list', was); }
  if (a === 'gallery' || a === 'order') {
    const k = GROUPS[b] ? b : a === 'order' ? S.group : 'all', o = a === 'order';
    if (was === 'cake' && o) { $('#order').classList.add('on'); return $('#order .btn').focus({ preventScroll: true }); }
    if (was === 'room') { S.group = k; const l = S.line; S.line = null; if (o) requestAnimationFrame(() => {}); const cab = $('#cabinet'); cab.scrollTop = 0; if (!still) $('#halves').classList.add('on'); const p = wall(true, l); show('gallery'); if (o) cab.scrollTop = 1e6; await p; }
    else { if (was !== 'gallery') { S.group = k; show('gallery'); } else filter(k); if (o) $('#cabinet').scrollTo({ top: 1e6, behavior: still ? 'auto' : 'smooth' }); else if (was === 'gallery') $('#cabinet').scrollTo({ top: 0, behavior: still ? 'auto' : 'smooth' }); }
    if (o) { $('#order').classList.add('on'); return $('#order .btn').focus({ preventScroll: true }); } $('#order').classList.remove('on'); return focus('#cabinet', was);
  }
  if (was === 'gallery') { place(); $('#sign').style.opacity = 1; await wall(false); show('room'); } else show('room');
}
const focus = (q, was) => was && document.activeElement?.closest('#bar') == null && $(q).focus({ preventScroll: true });
addEventListener('hashchange', () => { depth++; skipB.onclick(); busy = busy.then(route).catch(e => console.error(e)); });
const back = () => { if (depth > 0) { depth -= 2; history.back(); } else location.hash = S.view === 'cake' && S.from !== 'cake' ? S.from : 'room'; };
document.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (!b) return; const t = b.dataset.go; t === 'back' ? back() : location.hash = t; });
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (live.size && skips) return skipB.onclick(); if (S.view !== 'room' || $('#order').classList.contains('on')) back(); }
  if (S.view === 'cake' && !$('#order').classList.contains('on')) { const k = { ArrowLeft: 'left', ArrowRight: 'right', c: 'cut', z: 'zoom' }[e.key]; if (k) $(`[data-do=${k}]`).click(); }
  if (S.view === 'room' && e.key.startsWith('Arrow') && innerWidth < innerHeight) place(P.x + (e.key === 'ArrowLeft' ? 160 : -160));
});
pan.addEventListener('focusin', e => { const r = e.target.getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth) place(P.x + innerWidth / 2 - (r.left + r.width / 2)); });
addEventListener('resize', () => { fit(); if (S.view === 'room') place(); if (S.view === 'gallery') arrange(); if (S.view === 'cake') { draw(); if (!V.m) { const id = location.hash.split('/')[1]; buildSlab(byId[id], CAKES.indexOf(byId[id])); } } });

/* ---- arrival: the lamp comes on, the knife finds the gramophone ---- */
async function arrive() {
  const h = location.hash.slice(1); if (h && h !== 'room') { $('#dark').classList.add('off'); place(); return route(); }
  show('room'); const G = rect(MAP.gramophone); if (innerWidth < innerHeight) place((800 - G.x - G.w / 2) * P.s); showKnife(false);
  await Promise.race([load('img/room.webp'), new Promise(r => setTimeout(r, 1500))]); requestAnimationFrame(() => $('#dark').classList.add('off')); $('#line').classList.add('on');
  if (still) return; const r = $('[data-m=gramophone]').getBoundingClientRect(), x = r.left + r.width * .72, y = r.top + r.height * .42; showKnife(true);
  await skippable(tween(1500, t => knife(mix(innerWidth * 1.02, x, t), mix(-40, y, t), mix(-8, -56, t)), thick, 350)); if (S.view !== 'room') return;
  for (let i = 0; i < 2 && !D; i++) { await tween(170, t => { if (!D) { knife(x, y + 26 * t, -60); } }, soft); crumbs(x, y + 24, 5); await tween(260, t => { if (!D) knife(x, y + 26 * (1 - t), -56); }, soft); }
  if (!fine) setTimeout(() => showKnife(false), 900); for (const m in MODELS) load(files(m).base);
}
window.__go = (h, o = {}) => { if (o.p !== undefined) { run++; return setP(o.p); } if (o.a !== undefined) { V.a = o.a; Q.ry = o.a * 38; return V.m ? draw() : pose(); } location.hash = h; };
window.__s = { S, V, load, files, MODELS, live };
arrive();
