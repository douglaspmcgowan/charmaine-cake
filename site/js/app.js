/* app.js: the shell. Reads the address, lays each page down as a sheet of icing, and runs the frame loop. */
(() => {
  const $ = s => document.querySelector(s), main = $('#page'), top = $('.top'), nav = $('#nav'), live = $('#announce'), menu = $('.menu'), knife = $('#spatula'), bag = $('#bag'), calm = matchMedia('(prefers-reduced-motion: reduce)'), wait = ms => new Promise(r => setTimeout(r, ms));
  let I, page, head, wipe = null, last = 0, sy = scrollY, press = null, views = [], busy = true, soon = 0, afloat = false;
  try { if (!matchMedia('(forced-colors: active)').matches) { I = new CC.Icing($('#icing')); document.documentElement.classList.add('is-iced'); } } catch (e) { console.warn('Flat colours, because the icing could not start:', e.message); $('#icing').remove(); }

  /* ------------ icing the page ------------ */
  const look = () => { page = I.adopt(page, I.read(afloat ? [main] : [main, top])); if (afloat) head = I.adopt(head, I.read([top], true)); else if (head) { I.drop(head); head = null; } };
  // the header is written on the icing at the top of the page; once that has gone by, one button stays in reach
  const float = () => { const on = nav.classList.contains('is-open') || scrollY > 420; if (on === afloat) return; afloat = on; top.classList.toggle('is-afloat', on); CC.reice(); };
  addEventListener('scroll', float, { passive: true });
  const readAll = () => { look(); I.dirty = true; };
  CC.reice = () => { if (I && !wipe) { soon ||= requestAnimationFrame(() => { soon = 0; if (!wipe) readAll(); }); } };          // call after changing what is on the page
  const pipe = (dt, now) => {                                                                                                     // headings come out of the bag when they are first seen
    let tip = null; if (!wipe) for (const L of [page, head]) for (const r of L?.ropes || []) { if (r.fixed || r.on >= r.segs.length) continue; const b = r.e.getBoundingClientRect(); if (b.bottom < 40 || b.top > innerHeight * .9) continue; r.f = Math.max(r.f || r.on, r.on) + dt * Math.max(170, r.segs.length / 1.5); I.more(L, r, Math.round(r.f)); const s = r.segs[r.on - 1]; if (!tip && s && r.on < r.segs.length) tip = [s[2], s[3] - (L.fixed ? 0 : sy), s[5]]; }
    if (tip) { bag.style.visibility = 'visible'; const k = Math.max(.55, Math.min(1.25, tip[2] / 9)); bag.style.transform = `translate(${tip[0] - 64}px,${tip[1] - 128 * 713 / 300 + 3}px) rotate(${24 + 3 * Math.sin(now / 210)}deg) scale(${k})`; } else bag.style.visibility = 'hidden';
  };
  const sweep = now => {                                                                                                          // the new page goes down behind the blade
    const w = wipe, lane = w.lanes, k = Math.min(1, (now - w.t0) / w.ms), all = k * lane, i = Math.min(lane - 1, Math.floor(all)), f = all - i, e = f * f * (3 - 2 * f) * .75 + f * .25; w.lane = i; w.t = e; w.dir = i % 2 ? -1 : 1;
    const lh = I.h / lane, run = e * (I.w + lh * 1.4) - lh * .35, x = w.dir > 0 ? run : I.w - run, H = lh * 1.72, W = H * 94 / 853; knife.style.visibility = 'visible'; knife.style.height = H + 'px'; const lift = Math.sin(Math.PI * Math.min(1, f * 1.02)); knife.style.transform = `translate(${x - W / 2}px,${(i + .5) * lh - H * .34}px) rotate(${9 * w.dir}deg) scale(${1.05 - .05 * lift})`; if (k >= 1) { knife.style.visibility = 'hidden'; w.end(); }
  };
  const frame = now => {
    requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; if (document.hidden) return; const was = sy; if (!wipe) sy = Math.max(0, scrollY); if (sy !== was && I) I.dirty = true;
    if (I) {
      const to = I.lampTo || [I.w * .24, -I.h * .12]; for (const j of [0, 1]) { const d = to[j] - I.lamp[j]; if (Math.abs(d) > .5) { I.lamp[j] += d * Math.min(1, dt * 3.2); I.dirty = true; } }
      const hk = I.hotTo || 0; if (Math.abs(hk - I.hotk) > .01) { I.hotk += (hk - I.hotk) * Math.min(1, dt * 12); I.dirty = true; }
      if (press) { I.finger(press.a, press.b, press.k, sy - was); press.a = press.b; if (!press.held) press = null; } else if (I.dents) I.finger([-99, -99], [-99, -99], 0, sy - was);
      if (wipe) sweep(now); if (page) pipe(dt, now); if (I.turning && !wipe && page) for (const b of page.slabs) if (b.kind === 5) {      // every cake turns slowly on its stand, faster under the pointer
        const e = b.el; if (e.hold) continue; const to = calm.matches ? 0 : e.matches(':hover,a:hover *,a:focus-visible *') ? 1.1 : .28; e.vel = (e.vel || 0) + (to - (e.vel || 0)) * Math.min(1, dt * 2.2); if (Math.abs(e.vel) > .002) { e.spin = (e.spin || 0) + e.vel * dt; I.dirty = true; } }
      if (I.dirty && (page || wipe)) { I.dirty = false; I.clear(); if (wipe) { I.layer(wipe.old, wipe.sy); I.layer(page, 0, wipe); I.dirty = true; } else I.layer(page, sy); if (head) I.layer(head, 0); } if (page && !wipe && !busy) I.ahead(page, sy);
    }
    for (const v of views) v.step(now, dt);
  };

  /* ------------ 3D cakes: a canvas follows its place on the page, moved in the same frame as the icing ------------ */
  let kit; const load3d = () => kit ??= import('./js/cake3d.js'.replace('./js/', window.CC3D || new URL('js/', document.baseURI).href)).catch(e => { console.warn('No 3D cakes:', e.message); });
  const SAMPLE = { tiers: 3, finish: 'strokes', colour: 'marigold' in CC.COLOURS ? 'marigold' : 'butter', second: 'chalk', flowers: 'cornflower', message: 'Happy birthday', sponge: 'vanilla', filling: 'raspberry' };
    const mount = async (el, odd = 0) => {
    const kind = el.dataset.cake, made = kind === 'stages', reel = made || kind === 'striped'; if (!reel) { await load3d(); if (!CC.View || !el.isConnected) return; } const cv = document.createElement('canvas'); cv.className = 'view3d'; cv.setAttribute('aria-hidden', 'true'); let V; try { V = made ? new CC.Turn(cv, { dir: 'make', n: 49, loop: false }) : reel ? new CC.Turn(cv) : new CC.View(cv, { ground: true }); } catch { return; } el.append(cv); el.classList.add('is-live');
    const S = { el, V, kind, seen: false, step(now) {
      let at = el, n = 0; if (kind === 'stages') {                                                                                 // wide screens: one cake stays put while the steps go by. Phones: a cake in every step, drawn by two canvases in turn
        if (true) { if (!odd && !S.two) { S.two = true; mount(el, 1); } let best = 1e9; el.closest('.make').querySelectorAll('.make__step').forEach((s, i) => { if (i % 2 !== odd) return; const q = s.getBoundingClientRect(), d = Math.abs(q.top + q.height / 2 - innerHeight / 2); if (d < best) { best = d; at = s; n = i; } }); }
        }
      const r = at.getBoundingClientRect(); if (r.bottom < -40 || r.top > innerHeight + 40) { cv.classList.remove('is-on'); cv.style.visibility = 'hidden'; return; } cv.style.visibility = '';
      if (!S.built) { if (busy) return; S.built = true; S.build(); } if (wipe) return; cv.style.width = r.width + 'px'; cv.style.height = r.height + 'px'; cv.style.transform = `translate(${r.left}px,${r.top}px)`; V.size(Math.round(r.width), Math.round(r.height));
      if (kind === 'stages') { const e = Math.min(1, Math.max(0, (innerHeight * 1.02 - r.top) / (innerHeight * .74))), t = n ? n - 1 + e * (n === 4 ? 2 : 1) : 0; if (S.n !== n) { S.n = n; S.t = undefined; } S.t = S.t === undefined || calm.matches ? t : S.t + (t - S.t) * .14; V.pos = S.t / 5 * (V.n - 1); }
      else if (S.cut) { const t = (now - S.cut.t0) / 1000; S.cut.c.at(Math.min(t, S.cut.c.dur)); V.dirty = true; if (t >= S.cut.c.dur) { S.cut.end(); S.cut = null; } }
      else if (kind === 'striped' && !calm.matches && now - S.t0 < 2600) { const k = (now - S.t0) / 2600; V.spin = -1.9 * (1 - k) ** 3; V.dirty = true; }
      if (V.tick()) S.seen = true; if (S.seen) cv.classList.add('is-on');
    }, build() {
      S.t0 = performance.now(); if (reel) { V.load(); return; }
      const o = kind === 'sample' ? SAMPLE : kind === 'slice' ? { ...CC.order.get(), tiers: 1, flowers: 'none', message: '' } : { ...CC.order.get() }; V.zoom(0); V.show(CC.orderCake(o)); if (kind === 'slice') { const c = CC.cutCake(V.cake, V); c.at(c.dur); }
    } }; if (kind !== 'stages') V.drag(el); views.push(S);
  };
  const TAU = Math.PI * 2; let late; CC.rebuild = (ms = 40) => { clearTimeout(late); late = setTimeout(() => views.forEach(v => { if (v.built && ['order', 'slice'].includes(v.kind)) { v.cut = null; v.build(); } }), ms); };
  CC.cut = () => new Promise(r => { const v = views.find(v => v.kind === 'order'); if (!v?.V.cake) return r(); clearTimeout(late); v.build(); const c = CC.cutCake(v.V.cake, v.V); if (calm.matches) { c.at(c.dur); v.V.dirty = true; return r(); } v.cut = { c, t0: performance.now(), end: r }; setTimeout(r, c.dur * 1000 + 4000); });

  /* ------------ moving between pages ------------ */
  const read = () => { const [, a = '', b] = (location.hash || '#/').split('/'); return !b && a !== 'lost' && a !== 'cake' && Object.hasOwn(CC.PAGES, a) ? CC.PAGES[a]() : a === 'cakes' && b ? CC.PAGES.cake(decodeURIComponent(b)) : CC.PAGES.lost(); };
  const paint = p => {
    views.forEach(v => v.V.end()); views = []; main.innerHTML = p.html; try { p.after?.(main); } catch (e) { console.error(e); } document.title = p.title === CC.NAME ? CC.NAME : `${p.title}, ${CC.NAME}`; const at = '#/' + (location.hash.split('/')[1] || ''); nav.querySelectorAll('a').forEach(a => a.getAttribute('href') === at ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); openMenu(false); scrollTo({ top: 0, behavior: 'instant' }); live.textContent = p.title; const S = main.querySelector('[data-ice]'); top.style.setProperty('--ink', S.style.getPropertyValue('--ink')); top.style.setProperty('--p', S.style.getPropertyValue('--p')); $('.brand').dataset.c = S.style.getPropertyValue('--p');
    main.querySelectorAll('img').forEach(i => { if (!i.complete) i.addEventListener('load', () => { clearTimeout(i.ownerDocument.late); i.ownerDocument.late = setTimeout(CC.reice, 90); }, { once: true }); }); main.querySelectorAll('[data-turn]').forEach(turnable); main.querySelectorAll('[data-cake]').forEach(el => { if (I) mount(el); });
  };
  const turnable = e => {                                                                                                       // take hold of a cake and turn it
    let x = null, t = 0; const up = () => { x = null; e.hold = false; e.classList.remove('is-held'); }; e.draggable = false; e.addEventListener('pointerdown', v => { x = v.clientX; t = v.timeStamp; e.hold = true; e.vel = 0; e.setPointerCapture(v.pointerId); e.classList.add('is-held'); }); e.addEventListener('pointermove', v => { if (x === null) return; const d = -(v.clientX - x) * 5 / e.offsetWidth; e.spin = (e.spin || 0) + d; e.vel = e.vel * .5 + .5 * Math.max(-9, Math.min(9, d / Math.max(.008, (v.timeStamp - t) / 1000))); t = v.timeStamp; x = v.clientX; if (I) I.dirty = true; }); e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up);
    e.addEventListener('keydown', v => { const d = { ArrowLeft: 1, ArrowRight: -1 }[v.key]; if (d) { v.preventDefault(); e.spin = (e.spin || 0) + d * .26; if (I) I.dirty = true; } });
  };
  const near = () => Promise.race([wait(1500), Promise.all([...main.querySelectorAll('img[data-slab]')].filter(i => i.getBoundingClientRect().top < innerHeight).map(i => i.decode().catch(() => { })))]);
  const blank = () => { const L = { fixed: false, h: 1e4, tiles: new Map(), slabs: [], words: [], ropes: [], ground: [{ y: 0, w: 100, c1: [.99, .96, .90], c2: [.95, .89, .80] }] }; return L; };
  let turn = 0;
  const go = async first => {
    const me = ++turn, p = read(); busy = true; if (wipe) wipe.end(); if (!I) { paint(p); await near(); busy = false; if (!first) main.querySelector('h1')?.focus({ preventScroll: true }); return; }
    const old = first ? blank() : page, from = first ? 0 : sy; views.forEach(v => v.V.cv.classList.remove('is-on')); if (!first && !calm.matches) await wait(200); if (me !== turn) return;
    page = null; paint(p); await near(); if (me !== turn) { page ??= old; return; } I.dents = null; sy = 0; float(); page = null; look(); I.pace(page); for (let k = 0; k * 480 < I.h; k++) I.build(page, k);
    if (!calm.matches) await new Promise(r => { const lanes = I.w < 700 ? 4 : 3; wipe = { old, sy: from, lanes, ms: lanes * 430, t0: performance.now() + 40, c: page.ground[0].c1, end: () => { wipe = null; r(); } }; I.dirty = true; });
    knife.style.visibility = 'hidden'; if (old !== page) I.drop(old); I.dirty = true; busy = false; readAll(); if (me === turn && !first) main.querySelector('h1')?.focus({ preventScroll: true });
  };
  CC.still = () => !busy && !wipe && (!I || (page && page.ropes.every(r => r.on >= r.segs.length || r.e.getBoundingClientRect().top > innerHeight * .9)));      // for the tests
  addEventListener('hashchange', () => go());

  /* ------------ hands ------------ */
  const openMenu = on => { menu.setAttribute('aria-expanded', on); menu.textContent = on ? 'Close' : 'Menu'; nav.classList.toggle('is-open', on); document.documentElement.classList.toggle('has-menu', on); float(); CC.reice(); };
  menu.addEventListener('click', () => openMenu(menu.getAttribute('aria-expanded') !== 'true')); document.addEventListener('keydown', e => { if (e.key === 'Escape') openMenu(false); });
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#/"]'); if (a && a.getAttribute('href') === (location.hash || '#/')) { e.preventDefault(); openMenu(false); scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); } }); $('.skip').addEventListener('click', e => { e.preventDefault(); main.focus(); });
  if (I) {
    addEventListener('resize', () => { I.size(); CC.reice(); }); addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !calm.matches) I.lampTo = [I.w * (.12 + .30 * e.clientX / I.w), -I.h * .22 + e.clientY * .25]; if (press) press.b = [e.clientX, e.clientY]; }, { passive: true });
    const over = e => { const t = e.target.closest?.('a,button,.choice'); if (!t) { I.hotTo = 0; return; } const s = t.matches('[data-slab]') ? t : t.querySelector('[data-slab]') || t, r = s.getBoundingClientRect(), f = afloat && top.contains(t); I.hot = { x: r.left, y: r.top + (f ? 0 : scrollY), w: r.width, h: r.height, fixed: f }; I.hotTo = 1; };
    document.addEventListener('pointerover', e => e.pointerType === 'mouse' && over(e));
    // a fingertip leaves a mark, and the icing closes over it again
    addEventListener('pointerdown', e => { if (e.target.closest('.slot,input,textarea')) return; if (e.target.closest('a,button,.choice')) { over(e); I.hotTo = -1.1; if (!calm.matches && !wipe && !top.contains(e.target)) { const p = [e.clientX, e.clientY]; press = { a: p, b: p, k: .8, held: false }; } return; } if (!calm.matches && !wipe) { const p = [e.clientX, e.clientY]; press = { a: p, b: p, k: 1, held: e.pointerType === 'mouse' }; } }); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => { press = null; if (I.hotTo < 0) I.hotTo = e.pointerType === 'mouse' ? 1 : 0; });
    const field = 'input:not([type=radio]),textarea'; document.addEventListener('focusin', e => { if (e.target.matches(field)) { e.target.classList.add('is-live'); CC.reice(); } }); document.addEventListener('focusout', e => { if (e.target.matches(field)) { e.target.classList.remove('is-live'); CC.reice(); } });
    $('#icing').addEventListener('webglcontextlost', () => { document.documentElement.classList.remove('is-iced'); $('#icing').hidden = true; I = null; views.forEach(v => v.V.end()); views = []; });
  }
  (async () => { await Promise.race([wait(4000), Promise.all(['20px Pacifico', '600 20px Playpen', '750 20px Playpen'].map(f => document.fonts.load(f)))]); requestAnimationFrame(frame); go(true); })();
})();
