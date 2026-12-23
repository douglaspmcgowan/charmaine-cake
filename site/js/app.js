/* app.js: the shell. Reads the address, covers the page in cream, swaps the content, scrapes the cream off. */
(() => {
  const main = document.getElementById('page'), nav = document.getElementById('nav'), live = document.getElementById('announce'), menu = document.querySelector('.menu'), calm = matchMedia('(prefers-reduced-motion: reduce)');
  const loader = new CC.Spread(); CC.spread = loader; loader.up = true; loader.first = true;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const read = () => { const [, a = '', b] = (location.hash || '#/').split('/'); return !b && a !== 'lost' && Object.hasOwn(CC.PAGES, a) && a !== 'cake' ? CC.PAGES[a]() : a === 'cakes' && b ? CC.PAGES.cake(decodeURIComponent(b)) : CC.PAGES.lost(); };
  const spreadPics = root => root.querySelectorAll('.smear img').forEach(i => { const s = i.parentElement, on = () => s.classList.add('is-on'); s.parentElement.closest('.ck-frame') && i.addEventListener('error', () => s.classList.add('is-lost')); i.complete && i.naturalWidth ? on() : i.addEventListener('load', on, { once: true }); });
  const ready = root => Promise.race([wait(2600), Promise.all([document.fonts?.ready, ...[...root.querySelectorAll('img')].filter(i => i.loading !== 'lazy').slice(0, 4).map(i => i.decode?.().catch(() => { }))])]);
  // a fault in one page must not leave the cream over it, hence the try
  const paint = page => {
    main.innerHTML = page.html; try { page.after?.(main); } catch (e) { console.error(e); } document.title = page.title === CC.NAME ? CC.NAME : `${page.title}, ${CC.NAME}`; CC.letter(main); spreadPics(main);
    const at = '#/' + ((location.hash.split('/')[1]) || ''); nav.querySelectorAll('a').forEach(a => a.getAttribute('href') === at && at !== '#/' ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); menu.setAttribute('aria-expanded', false); nav.classList.remove('is-open');
    scrollTo({ top: 0, behavior: 'instant' }); live.textContent = page.title;
  };
  let turn = 0;
  const go = async () => { const me = ++turn, page = read(); await loader.cover({ cream: page.cream, quick: true }); if (me !== turn) return; paint(page); await ready(main); if (me !== turn) return; await loader.clear(); if (me === turn) main.querySelector('h1')?.focus({ preventScroll: true }); };
  addEventListener('hashchange', go);
  addEventListener('resize', () => { if (loader.up && loader.mode === 'gl') try { loader.size(); } catch { loader.mode = 'css'; } });
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#/"]'); if (a && a.getAttribute('href') === (location.hash || '#/')) { e.preventDefault(); scrollTo({ top: 0, behavior: calm.matches ? 'auto' : 'smooth' }); } });
  document.querySelector('.ck-skip').addEventListener('click', e => { e.preventDefault(); main.focus(); });
  menu.addEventListener('click', () => { const on = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', on); nav.classList.toggle('is-open', on); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { menu.setAttribute('aria-expanded', false); nav.classList.remove('is-open'); } });
  // first visit: the wall is already iced; the name is spread on it, then the wall is scraped away
  (async () => { const page = read(); paint(page); await Promise.all([ready(main), wait(calm.matches ? 0 : 1250)]); document.documentElement.classList.add('is-in'); await loader.clear(); })();

  /* the cake being cut: a filmed sequence, one picture per step */
  const N = 18, frames = [], src = i => `assets/loaders/cut/${String(i).padStart(2, '0')}.webp`; let asked;
  const load = () => asked ??= Promise.all(Array.from({ length: N }, (_, i) => { const im = new Image(); im.src = src(i); frames[i] = im; return im.decode(); }));
  CC.cut = async (el, order) => {
    el.innerHTML = '<canvas width="720" height="720" role="img" aria-label="A cake being cut with a knife"></canvas>'; const x = el.firstChild.getContext('2d'); try { await Promise.race([load(), wait(5000).then(() => { throw Error('slow'); })]); } catch { el.innerHTML = CC.slice(order); return; }
    // each picture melts into the next, which softens the jumps a knife makes in 18 steps
    const put = k => { const i = Math.floor(k), f = k - i; x.clearRect(0, 0, 720, 720); x.globalCompositeOperation = 'lighter'; x.globalAlpha = 1 - f; x.drawImage(frames[i], 0, 0); if (f > .001) { x.globalAlpha = f; x.drawImage(frames[i + 1], 0, 0); } }; if (calm.matches) return put(N - 1);
    const step = 125, hold = .45, t0 = performance.now(), end = (N - 1) * step;
    await new Promise(r => { const s = t => { const k = Math.min(N - 1, Math.max(0, t - t0) / step), i = Math.floor(k), f = k - i; put(Math.min(N - 1, i + (f < hold ? 0 : (f - hold) / (1 - hold)))); t - t0 < end + 250 ? requestAnimationFrame(s) : r(); }; requestAnimationFrame(s); });
  };
})();
