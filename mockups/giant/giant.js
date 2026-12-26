(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], B = window.BAKED, C = window.CAKES, body = document.body;
const calm = matchMedia('(prefers-reduced-motion: reduce)'), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const smooth = t => (t = clamp(t)) * t * (3 - 2 * t), heavy = t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2;   // thick cream: slow to start, slow to settle
const say = t => $('#say').textContent = t;
// icing relief for live text
document.body.insertAdjacentHTML('beforeend', `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="ice" x="-5%" y="-10%" width="110%" height="130%" color-interpolation-filters="sRGB">
<feMorphology in="SourceAlpha" operator="dilate" radius=".6" result="fat"/><feGaussianBlur in="fat" stdDeviation="2.2" result="h"/><feFlood flood-color="#fff"/><feComposite in2="fat" operator="in" result="w"/>
<feDiffuseLighting in="h" surfaceScale="4.5" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="232" elevation="48"/></feDiffuseLighting>
<feMorphology in="SourceGraphic" operator="dilate" radius=".6" result="col"/><feComposite in="d" in2="col" operator="arithmetic" k1="1" k2="0" k3=".3" k4="0" result="lit"/><feComposite in="lit" in2="fat" operator="in" result="lit2"/>
<feSpecularLighting in="h" surfaceScale="4" specularConstant=".7" specularExponent="26" lighting-color="#fff6ea" result="s"><feDistantLight azimuth="232" elevation="52"/></feSpecularLighting><feComposite in="s" in2="fat" operator="in" result="s2"/>
<feOffset in="fat" dx="3" dy="4"/><feGaussianBlur stdDeviation="2.4"/><feComponentTransfer result="sh"><feFuncR type="linear" slope="0" intercept=".22"/><feFuncG type="linear" slope="0" intercept=".05"/><feFuncB type="linear" slope="0" intercept=".07"/><feFuncA type="linear" slope=".42"/></feComponentTransfer>
<feMerge><feMergeNode in="sh"/><feMergeNode in="lit2"/><feMergeNode in="s2"/></feMerge></filter></svg><div class="flood"></div>`);

{ const a = $('#ice'), b = a.cloneNode(true); b.id = 'ice2'; b.querySelectorAll('[stdDeviation]').forEach(n => n.setAttribute('stdDeviation', n.getAttribute('stdDeviation') * .55)); b.querySelectorAll('feMorphology').forEach(n => n.setAttribute('radius', .3)); b.querySelectorAll('feOffset').forEach(n => { n.setAttribute('dx', 1.6); n.setAttribute('dy', 2.2); }); a.after(b); }   // smaller nozzle for small headings
// ---------- cakes in their frames ----------
const byId = Object.fromEntries(C.map(c => [c.id, c]));
const frame = (c, k) => `<span class="pic f${k}"><img class="ph" src="cakes/${c.id}.webp" alt="" loading="lazy"><img class="edge" src="assets/frame${k}.webp" alt=""></span>`;
const rnd = i => Math.sin(i * 12.9898) * 43758.5453 % 1;
$$('.tier .row').forEach((row, k) => row.innerHTML = C.filter(c => c.tier === k).map((c, i) => `<button class="fr" data-id="${c.id}" data-cat="${c.cat}" style="--r:${(rnd(i + k * 7) * 1.6).toFixed(2)}deg">${frame(c, k)}${[0, 1, 2].map(() => `<i class="sm" style="background-image:url(assets/smear${k}.webp)"></i>`).join('')}<span class="nm">${c.name}</span></button>`).join(''));
const blank = () => $('.orderpic').innerHTML = `<div class="fr"><span class="pic f3"><span class="blank">Your cake</span><img class="edge" src="assets/frame3.webp" alt=""></span></div>`; blank();
$('#list ul').innerHTML = C.map(c => `<li><button data-id="${c.id}"><img src="cakes/${c.id}.webp" alt="" loading="lazy"><span><b>${c.name}</b>${[c.occ, c.occ ? c.size.toLowerCase() : c.size].filter(Boolean).join(', ')}</span></button></li>`).join('');
function sag() {                                 // frames follow the curve of the tier
  $$('.tier .row').forEach((row, k) => { const R = row.parentNode.offsetWidth / 2.4 * [.62, .76, .88, 1][k], mid = row.offsetWidth / 2;
    $$('.fr', row).forEach(f => { const x = clamp((f.offsetLeft + f.offsetWidth / 2 - mid) / R, -1, 1); f.style.setProperty('--sag', (-(1 - Math.sqrt(1 - x * x)) * R * .225 * .8).toFixed(1) + 'px'); }); });
}

// ---------- the cut: opens behind the knife, closes again on the way up ----------
const cut = $('.cut'), hole = $('.hole'), rim = $('.rim'), sponge = $('.sponge'), knife = $('.cut .knife');
let cutKey = '', busy = false;
function drawCut() {
  if (body.classList.contains('at-map') || busy) return;
  const r = cut.getBoundingClientRect(), vh = innerHeight; if (r.bottom < -200 || r.top > vh + 600) return;
  const W = r.width, H = r.height, ky = calm.matches ? H + 900 : clamp((vh * .62 - r.top) * 1.12, -60, H + 60), key = ky.toFixed(0) + W; if (key === cutKey) return; cutKey = key;
  const half = Math.min(W * .455, innerWidth * .60), pts = [[], []], N = 72;
  const width = (y, g) => { const end = Math.min(1, y / 300, (H - y) / 260), a = Math.sqrt(clamp(1 - (1 - clamp(end)) ** 2)), z = smooth((ky - y) / (vh * .62)); return Math.max(0, half * a * z + (z > 0 && end > 0 ? g * Math.min(1, z * 9) * a : 0)) * (1 + .006 * Math.sin(y * .043) + .004 * Math.sin(y * .017 + 2)); };
  for (const [q, g] of [[0, 0], [1, 19]]) { const L = [], Rr = []; for (let i = 0; i <= N; i++) { const y = i / N * H, w = width(y, g); L.push(`${(W / 2 - w - (q ? 7 : 0) * Math.sign(w)).toFixed(1)}px ${y.toFixed(0)}px`); Rr.unshift(`${(W / 2 + w).toFixed(1)}px ${y.toFixed(0)}px`); } pts[q] = `polygon(${L.concat(Rr).join()})`; }
  sponge.style.clipPath = pts[0]; rim.style.clipPath = pts[1];
  const kv = ky > 0 && ky < H; knife.style.transform = `translateY(${ky + 14}px) rotate(${(Math.sin(ky * .03) * 1.6).toFixed(2)}deg)`; knife.style.opacity = calm.matches ? 0 : clamp(Math.min((ky + 60) / 60, (H + 40 - ky) / 90));
  $$('.cut .plq').forEach(p => p.classList.toggle('on', ky - (p.offsetTop + p.offsetHeight) > vh * .12));
}

// ---------- whole cake <-> close up ----------
const map = $('#map'), cam = $('.mapcam'), world = $('#cake'), H = B.hero, tiers = $$('.tier'), LABEL = ['Objects', 'Birthdays', 'Baby showers', 'Celebrations'], IDS = ['objects', 'birthdays', 'showers', 'celebrations'];
$('.tags').innerHTML = LABEL.map((l, i) => `<button class="tag" data-go="${i}" style="--i:${i + 1};left:50%;top:${H.tiers[i].y * 100}%"><span>${l}</span></button>`).join('');
let fit = {}, state = 'map';
function fitMap() {
  const w = innerWidth, h = innerHeight, need = Math.max(h / H.h, w / H.w), wide = H.tiers[3].w * 1.17 * H.w, s = Math.min(need, Math.max(need, 0) && Math.max(h / H.h, Math.min(need, (w * 1.02) / wide))), W = H.w * s, hh = H.h * s;
  cam.style.width = W + 'px'; cam.style.height = hh + 'px'; fit = { W, h: hh, x: -W / 2, y: -hh / 2 }; if (state === 'map') setMap(0, 1);
}
const setMap = (k, z, dx = 0, dy = 0) => cam.style.transform = `translate(${dx}px,${dy}px) scale(${z}) translate(${fit.x}px,${fit.y}px)`;
const tierAt = () => { const y = innerHeight / 2; let b = 0; tiers.slice(0, 4).forEach((t, i) => { if (t.getBoundingClientRect().top - innerHeight * .3 < y) b = i; }); return b; };
function tween(ms, f, done) { const t0 = performance.now(); const go = n => { const t = window.__t ?? clamp((n - t0) / ms); f(t); if (t < 1) requestAnimationFrame(go); else done && done(); }; requestAnimationFrame(go); }
function dive(k, dir, done) {                    // dir 1: whole cake to tier k. dir -1: pull back
  if (busy) return; body.classList.remove('at-map'); cutKey = ''; drawCut(); busy = true; const w = innerWidth, h = innerHeight, T = H.tiers[k];
  body.classList.add('moving'); body.classList.remove('at-map'); tray(false);
  const pageW = $('.j1').offsetWidth / 1.2 * [.62, .76, .88, 1][k], sy = scrollY, z1 = pageW / (T.w * fit.W);          // both pictures agree on the width of the tier
  const J = $('.j' + k).getBoundingClientRect(), yp = J.top + J.height * B.joints[k][2] - h / 2, ry = T.rim * fit.h + fit.y, ox = w / 2, oy = sy + h / 2 + yp;   // the piped rim is the shared landmark
  world.style.willChange = 'transform'; map.style.visibility = 'visible';
  const ms = calm.matches ? 260 : 1350;
  tween(ms, t => {
    const p = dir > 0 ? t : 1 - t;
    if (calm.matches) { setMap(k, 1); map.style.opacity = 1 - p; return; }
    const q = heavy(p), z = Math.exp(mix(0, Math.log(z1), q)), s = z / z1, at = mix(ry, yp, (z - 1) / (z1 - 1));
    setMap(k, z, 0, at - ry * z);                                                          
    world.style.transform = `translate(${ox - ox * s}px,${oy - oy * s + at}px) scale(${s})`; map.style.opacity = 1 - smooth((q - .52) / .4);
  }, () => { world.style.transform = world.style.willChange = ''; map.style.opacity = ''; body.classList.remove('moving'); state = dir > 0 ? 'cake' : 'map'; body.classList.toggle('at-map', dir < 0); if (dir < 0) setMap(0, 1); busy = false; cutKey = ''; drawCut(); done && done(); });
}
function goTier(k, el) {
  if (busy) return; const fresh = state === 'map', to = el || (k === 0 ? null : tiers[k].querySelector('h2')); 
  const land = () => to ? to.getBoundingClientRect().top + scrollY - (el ? 60 : innerHeight * .22) : 0;
  if (state === 'map') { body.classList.remove('at-map'); scrollTo({ top: land(), behavior: 'instant' }); dive(k, 1); } else travel(land());
  history[fresh ? 'pushState' : 'replaceState']({ cake: 1 }, '', '#' + (el ? el.id : IDS[k]));
}
function travel(y, done) { const a = scrollY, d = y - a; if (calm.matches) { scrollTo(0, y); return done && done(); } tween(clamp(Math.abs(d) * .45, 350, 1300), t => scrollTo({ top: a + d * heavy(t), behavior: 'instant' }), done); }
function pullBack() { if (state === 'open') return close(() => pullBack()); if (state !== 'map') { scrollTo({ top: scrollY, behavior: 'instant' }); dive(tierAt(), -1, () => say('The whole cake')); history.replaceState(null, '', location.pathname + location.search); } }
addEventListener('wheel', e => { if (state === 'map' && !busy && !$('#list').open && e.deltaY > 8) goTier(0); }, { passive: true });
let ty0 = 0; map.addEventListener('touchstart', e => ty0 = e.touches[0].clientY, { passive: true }); map.addEventListener('touchmove', e => { if (ty0 - e.touches[0].clientY > 40 && state === 'map' && !busy) goTier(0); }, { passive: true });

// ---------- occasions ----------
const OCC = [['all', 'All cakes'], ['birthday', 'Birthdays'], ['shower', 'Baby showers'], ['wedding', 'Weddings'], ['other', 'Other occasions']]; let occ = 'all';
$('#tray').innerHTML = OCC.map(([v, l], i) => `<button class="bis" role="radio" aria-checked="${v === 'all'}" tabindex="${i ? -1 : 0}" data-occ="${v}" style="--i:${i}">${l}</button>`).join('');
function tray(on) { const t = $('#tray'); t.hidden = !on; $('[data-act=filter]').setAttribute('aria-expanded', on); if (on) $('[aria-checked=true]', t).focus({ preventScroll: true }); }
function filter(v) {
  occ = v; $$('#tray .bis').forEach(b => { const on = b.dataset.occ === v; b.setAttribute('aria-checked', on); b.tabIndex = on ? 0 : -1; });
  let n = 0; const fs = $$('.tier .row .fr'); fs.forEach(f => { const hit = v === 'all' || f.dataset.cat === v; n += hit; f.classList.toggle('gone', !hit); f.inert = !hit; });
  say(`${n} cakes on the big cake, ${OCC.find(o => o[0] === v)[1]}`);
  const seen = fs.find(f => { const r = f.getBoundingClientRect(); return !f.inert && r.top > -40 && r.bottom < innerHeight + 60; });
  if (!seen && v !== 'all') setTimeout(() => { const f = fs.find(f => !f.inert); if (f) travel(f.getBoundingClientRect().top + scrollY - innerHeight * .25); }, 420);
}
$('#tray').addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); const i = (OCC.findIndex(o => o[0] === occ) + d + OCC.length) % OCC.length; filter(OCC[i][0]); $$('#tray .bis')[i].focus({ preventScroll: true }); });

// ---------- one cake opened: the camera moves into its frame ----------
const stage = $('#stage'), flood = $('.flood'); let star = null, from = null, held = '', keepY = 0;
function open(id) {
  if (busy || state === 'open') return; const c = byId[id], f = $(`.tier .row .fr[data-id="${id}"]`);
  if (state === 'map') { history.pushState({ cake: 1 }, '', '#' + IDS[Math.max(0, c.tier)]); if (f) { body.classList.remove('at-map'); scrollTo({ top: f.getBoundingClientRect().top + scrollY - innerHeight * .3, behavior: 'instant' }); return dive(c.tier, 1, () => open(id)); } state = 'cake'; body.classList.remove('at-map'); }
  if (f && f.inert) filter('all');
  state = 'open'; keepY = scrollY; history.pushState({ open: 1 }, ''); held = id; from = document.activeElement; star = f; const k = c.tier < 0 ? 0 : c.tier;
  $('#st-name').textContent = c.name; $('.st-meta').textContent = [c.occ, c.occ ? c.size.toLowerCase() : c.size].filter(Boolean).join(', ') + '.'; $('.st-det').textContent = 'The cake has these details: ' + c.detail + '.';
  $('.photo').innerHTML = `<div class="fr" style="--s:100%;transform:none">${frame(c, k)}</div>`; $('.photo .ph').loading = 'eager'; $('.photo .ph').alt = 'Photograph of ' + c.name;
  flood.style.backgroundImage = `url(assets/wall${k}.webp)`; stage.hidden = false; stage.classList.add('in'); body.classList.add('opened'); reset();
  const pf = $('.photo .fr'), pic = $('.photo .pic').getBoundingClientRect();
  const end = () => { $('#st-name').focus({ preventScroll: true }); };
  if (star && !calm.matches) {
    const a = $('.pic', star).getBoundingClientRect(), s = a.width / pic.width, row = star.closest('.row'); row.classList.add('host'); star.classList.add('star'); star.style.visibility = 'hidden';
    pf.animate([{ transform: `translate(${a.left - pic.left}px,${a.top - pic.top}px) scale(${s})`, transformOrigin: '0 0' }, { transform: 'none', transformOrigin: '0 0' }], { duration: 850, easing: 'cubic-bezier(.6,.02,.15,1)' });
    const S = 1 / s, ox = a.left + a.width / 2, oy = a.top + a.height / 2; world.style.transformOrigin = `${ox}px ${oy + scrollY}px`;                                // the whole wall comes nearer with it
    world.animate([{ transform: 'none' }, { transform: `translate(${pic.left + pic.width / 2 - ox}px,${pic.top + pic.height / 2 - oy}px) scale(${S})` }], { duration: 850, easing: 'cubic-bezier(.6,.02,.15,1)' });
  }
  $('.photo').style.opacity = 1; setTimeout(() => stage.classList.remove('in'), calm.matches ? 0 : 380); end();
}
function close(then) {
  if (state !== 'open') return; const done = () => { stage.hidden = true; if (star) { star.style.visibility = ''; star.classList.remove('star'); star.closest('.row').classList.remove('host'); star = null; } world.style.transformOrigin = ''; state = 'cake'; scrollTo({ top: keepY, behavior: 'instant' }); if (history.state && history.state.open) history.back(); (from && from.isConnected && from !== body ? from : $('#dock button')).focus({ preventScroll: true }); then && then(); };
  stage.classList.add('in'); body.classList.remove('opened');
  if (star && !calm.matches) { const pic = $('.photo .pic').getBoundingClientRect(), a = $('.pic', star).getBoundingClientRect(); $('.photo .fr').animate([{ transform: 'none', transformOrigin: '0 0' }, { transform: `translate(${a.left - pic.left}px,${a.top - pic.top}px) scale(${a.width / pic.width})`, transformOrigin: '0 0' }], { duration: 480, easing: 'cubic-bezier(.4,0,.1,1)', fill: 'forwards' }).onfinish = done; }
  else setTimeout(done, 200);
}

// ---------- the cake on the table: turn it, cut it, close it ----------
const cv = $('#spin'), g = cv.getContext('2d'), table = $('.table'), img = {}; let ang = 0, vel = 0, cutT = 0, cutTo = 0, mode = 'turn', live = false;
const pre = (n, k) => Array.from({ length: k }, (_, i) => { const im = new Image(); im.onload = () => state === 'open' && wake(); im.src = `assets/${n}${String(i).padStart(2, '0')}.webp`; return im; });
function load() { if (!img.spin) { img.spin = pre('spin', B.spin); img.cut = pre('cut', B.cut); } }
function paint() {
  const w = cv.width, h = cv.height; g.clearRect(0, 0, w, h); if (!img.spin || !img.spin.length) return;
  const put = (im, a) => { if (im && im.complete && im.naturalWidth && a > 0) { g.globalAlpha = a; g.drawImage(im, 0, 0, w, h); } };
  if (cutT > .002) { const x = cutT * B.cut, i = Math.floor(x), f = x - i, seq = j => j <= 0 ? img.spin[0] : img.cut[Math.min(B.cut, j) - 1]; put(seq(i), 1); put(seq(i + 1), f); }
  else { const n = B.spin, x = ((ang / 4) % n + n) % n, i = Math.floor(x), f = x - i; put(img.spin[i], 1); put(img.spin[(i + 1) % n], f); }
}
function wake() { if (!live) { live = true; requestAnimationFrame(step); } }
function step() {
  if (mode === 'cut' || cutT > .002) { const near = Math.round(ang / 40) * 40; ang += (near - ang) * .22; if (Math.abs(ang - near) < .15) ang = near; vel = 0; } else if (!drag) { ang += vel; vel *= .93; }
  const d = cutTo - cutT; cutT += d * (drag ? .4 : .12); if (Math.abs(d) < .002) cutT = cutTo; if (Math.abs(ang - Math.round(ang / 40) * 40) > 2 && cutTo > 0) cutT = 0;
  paint(); $('.blade').style.transform = `translateY(${bladeY * table.offsetHeight * .62}px)`;
  if (Math.abs(vel) > .02 || Math.abs(cutTo - cutT) > .001 || drag || (mode === 'cut' && ang % 40)) requestAnimationFrame(step); else live = false;
}
let drag = null, bladeY = 0;
const hint = t => $('.hint').textContent = t, btn = $('[data-act=cut]');
function reset() { load(); mode = 'turn'; cutT = cutTo = vel = ang = bladeY = 0; stage.classList.remove('cutting', 'near'); btn.textContent = 'Cut the cake'; $('[data-act=near]').textContent = 'Look closer'; hint('Drag sideways to turn this drawn cake.'); wake(); }
function cutMode() {
  if (cutTo > 0) { cutTo = 0; mode = 'turn'; bladeY = 0; stage.classList.remove('cutting'); btn.textContent = 'Cut the cake'; hint('The slice is back in the cake.'); }
  else if (mode === 'cut') finish(); else { mode = 'cut'; stage.classList.add('cutting'); btn.textContent = 'Push the knife down'; hint('Drag the knife down through the cake.'); }
  wake();
}
function finish() { cutTo = 1; bladeY = 1; mode = 'turn'; setTimeout(() => stage.classList.remove('cutting'), 350); btn.textContent = 'Put the slice back'; hint('Drag up, or press the button, to put the slice back.'); wake(); }
table.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, a: ang, c: cutTo, b: bladeY, lx: e.clientX }; vel = 0; table.setPointerCapture(e.pointerId); wake(); });
table.addEventListener('pointermove', e => {
  if (!drag) return; const dy = (e.clientY - drag.y) / table.offsetHeight;
  if (mode === 'cut') { bladeY = clamp(drag.b + dy * 1.6); cutTo = clamp((bladeY - .45) / .55) * .8; if (bladeY >= 1) { drag = null; finish(); } }
  else if (drag.c > 0) cutTo = clamp(drag.c + dy * 1.8);
  else { ang = drag.a + (e.clientX - drag.x) * .32; vel = (e.clientX - drag.lx) * .32; drag.lx = e.clientX; }
});
const lift = () => { if (!drag) return; const was = drag; drag = null; if (mode === 'cut') { if (bladeY > .6) finish(); else { bladeY = 0; cutTo = 0; } } else if (was.c > 0) { if (cutTo < .55) { cutTo = 1; cutMode(); } else cutTo = 1; } wake(); };
table.addEventListener('pointerup', lift); table.addEventListener('pointercancel', lift);
cv.addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { vel = e.key === 'ArrowLeft' ? -3 : 3; wake(); e.preventDefault(); } if (e.key === 'ArrowDown') { mode === 'cut' ? finish() : cutTo ? 0 : cutMode(); e.preventDefault(); } if (e.key === 'ArrowUp' && cutTo) { cutMode(); e.preventDefault(); } });

// ---------- actions ----------
const list = $('#list'), acts = {
  map: () => state === 'map' ? goTier(0) : pullBack(), filter: () => { const on = $('#tray').hidden; if (state === 'map') { goTier(0); setTimeout(() => tray(true), calm.matches ? 300 : 1450); } else tray(on); },
  list: () => { tray(false); list.showModal(); $('.slab').scrollTop = 0; }, unlist: () => list.close(), close: () => close(), cut: cutMode,
  near: () => { const n = stage.classList.toggle('near'); $('[data-act=near]').textContent = n ? 'Step back' : 'Look closer'; },
  like: () => { const c = byId[held]; close(() => { $('.orderpic').innerHTML = `<div class="fr">${frame(c, 3)}</div>`; $('.orderline').textContent = `This is where you’ll be able to order a cake like ${c.name}. You’ll give the occasion, the date and the number of tiers, once ordering opens.`; travel($('#order').getBoundingClientRect().top + scrollY - innerHeight * .2); }); },
};
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) { if (!e.target.closest('#tray')) tray(false); return; } const d = b.dataset;
  if (d.act) acts[d.act](); else if (d.occ) filter(d.occ); else if (d.go) goTier(+d.go); else if (d.id) { if (list.open) { list.close(); const f = $(`.tier .row .fr[data-id="${d.id}"]`); if (f && state === 'cake') scrollTo({ top: f.getBoundingClientRect().top + scrollY - innerHeight * .3, behavior: 'instant' }); } open(d.id); }
});
addEventListener('keydown', e => {
  if (e.key === 'Escape' && !list.open) { if (state === 'open') close(); else if (!$('#tray').hidden) { tray(false); $('[data-act=filter]').focus(); } else if (state === 'cake') pullBack(); }
  if (state === 'map' && !list.open && ['ArrowDown', 'PageDown'].includes(e.key)) { e.preventDefault(); goTier(0); }
});
stage.addEventListener('keydown', e => { if (e.key !== 'Tab') return; const q = $$('button,canvas', stage), i = q.indexOf(document.activeElement); if (e.shiftKey ? i <= 0 : i === q.length - 1) { e.preventDefault(); q[e.shiftKey ? q.length - 1 : 0].focus(); } });

addEventListener('popstate', e => { if (state === 'open') close(); else if (state === 'cake' && !(e.state && e.state.cake)) pullBack(); });

// ---------- arrival: icing sugar settles, then the labels stick on ----------
const dust = $('.dust'), dg = dust.getContext('2d');
function sugar() {
  if (calm.matches) return; const w = dust.width = innerWidth, h = dust.height = innerHeight, P = Array.from({ length: 90 }, () => ({ x: Math.random() * w, y: -Math.random() * h * .9, r: .6 + Math.random() ** 3 * 2.6, v: 60 + Math.random() * 90, p: Math.random() * 6 })); let last = performance.now();
  const go = n => { const dt = Math.min(.05, (n - last) / 1000); last = n; dg.clearRect(0, 0, w, h); let up = 0; for (const p of P) { p.y += p.v * dt; p.x += Math.sin(p.y * .012 + p.p) * 16 * dt; if (p.y < h) up++; dg.globalAlpha = clamp((h - p.y) / 200) * .75; dg.fillStyle = '#fff3e2'; dg.beginPath(); dg.arc(p.x, p.y, p.r, 0, 7); dg.fill(); } if (up && state === 'map') requestAnimationFrame(go); else dg.clearRect(0, 0, w, h); }; requestAnimationFrame(go);
}
let tick = false; addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(() => { tick = false; drawCut(); }); } }, { passive: true });
const lay = () => { fitMap(); sag(); cutKey = ''; drawCut(); }; addEventListener('resize', lay); addEventListener('load', lay);
history.scrollRestoration = 'manual'; lay();
const want = location.hash.slice(1), wk = IDS.indexOf(want);
if (wk >= 0 || ['inside', 'order', 'board'].includes(want)) { state = 'cake'; history.replaceState({ cake: 1 }, ''); body.classList.remove('at-map'); body.classList.add('ready'); const at = () => { lay(); const el = document.getElementById(want); if (wk) scrollTo({ top: el.getBoundingClientRect().top + scrollY - 60, behavior: 'instant' }); }; at(); addEventListener('load', at); }
else { scrollTo(0, 0); sugar(); if (!calm.matches) tween(1900, t => { if (state === 'map' && !busy) setMap(0, mix(1.16, 1, 1 - (1 - t) ** 4), 0, mix(innerHeight * .09, 0, 1 - (1 - t) ** 4)); }); setTimeout(() => body.classList.add('ready'), calm.matches ? 0 : 1100); }
window.__go = { map: pullBack, tier: goTier, open, close, filter, tray, cut: v => { cutTo = cutT = v; paint(); }, state: () => state, travel, cutMode, finish };
})();
