/* Piped: small behaviours, no build step. Load assets/letters.js first. */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const el = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; if (p) p.append(e); return e; };

  /* <ck-lettering>Any text</ck-lettering>: each letter is a piece of piping; the words stay readable to machines */
  customElements.define('ck-lettering', class extends HTMLElement {
    connectedCallback() {
      if (this.done) return; this.done = true;
      const A = window.CK_LETTERS, text = this.textContent.trim().replace(/\s+/g, ' ');
      if (!A || [...text].some(c => c !== ' ' && !A.g[c])) return;          // falls back to the plain script font
      const sr = el('span', 'ck-sr'), art = el('span'); sr.textContent = text; art.setAttribute('aria-hidden', 'true');
      text.split(' ').forEach((word, i) => {
        if (i) art.append(' ');
        const w = el('span', 'w', art);
        for (const c of word) {
          const [x, y, wd, left, adv] = A.g[c], g = el('span', 'g', w), s = el('i', '', g).style;
          g.style.width = adv + 'em'; s.left = left + 'em'; s.top = (1.02 - A.base) + 'em'; s.width = wd + 'em'; s.height = (A.row + .07) + 'em';
          s.backgroundSize = `${A.w}em ${A.h}em`; s.backgroundPosition = `${-x}em ${-y}em`;
        }
      });
      this.replaceChildren(sr, art);
    }
  });

  /* <ck-turntable spin="24" cut="1,2,3,4,5,6,9,12" path="assets/" still="assets/hero.webp">: drag to spin; .cut() slides the slice out */
  customElements.define('ck-turntable', class extends HTMLElement {
    connectedCallback() {
      if (this.c) return;
      this.n = +this.getAttribute('spin'); this.cuts = this.getAttribute('cut').split(',').map(Number); this.k = this.cuts.at(-1); this.path = this.getAttribute('path') || 'assets/';
      this.a = 0; this.v = 0; this.t = 0; this.img = {}; this.busy = false;
      this.c = el('canvas', '', this); this.c.width = 1040; this.c.height = 1240; this.c.setAttribute('aria-hidden', 'true'); this.g = this.c.getContext('2d');
      const grab = el('div', 'ck-stage__grab', this); let x0 = null, last = 0;
      grab.addEventListener('pointerdown', e => { if (this.busy || this.t) return; x0 = e.clientX; last = e.timeStamp; this.v = 0; try { grab.setPointerCapture(e.pointerId); } catch {} });
      grab.addEventListener('pointermove', e => {
        if (x0 === null) return; const d = (e.clientX - x0) * 300 / this.clientWidth, dt = Math.max(8, e.timeStamp - last);
        this.v = this.v * .6 + d / dt * .4 * 16; x0 = e.clientX; last = e.timeStamp; this.turn(this.a + d);
      });
      const drop = () => { if (x0 === null) return; x0 = null; if (!calm.matches && Math.abs(this.v) > .4) this.coast(); };
      grab.addEventListener('pointerup', drop); grab.addEventListener('pointercancel', drop);
      const order = []; for (const s of [this.n / 3, this.n / 6, this.n / 12, 1].map(v => Math.max(1, Math.round(v)))) for (let i = 0; i < this.n; i += s) if (!order.includes(i)) order.push(i);
      if (this.getAttribute('still')) { const h = this.still = new Image(); h.src = this.getAttribute('still'); h.decode().then(() => { h.ok = true; this.draw(); }, () => {}); }
      this.load('spin', 0).then(() => { this.draw(); this.classList.add('is-ready'); this.querySelector('img')?.remove();
        const go = async list => { for (const i of list) await this.load('spin', i); };
        const rest = order.slice(1), lanes = [0, 1, 2, 3].map(l => rest.filter((_, i) => i % 4 === l)); Promise.all(lanes.map(go)).then(() => { this.cuts.forEach(i => this.load('cut', i)); }); });
    }
    load(kind, i) {
      const id = `${kind}_${String(i).padStart(2, '0')}`, im = this.img[id] ||= new Image();
      if (!im.src) { im.src = `${this.path}${id}.webp`; im.ready = im.decode().then(() => { im.ok = true; if (kind === 'spin') this.draw(); }, () => {}); }
      return im.ready;
    }
    draw() {
      const g = this.g, W = this.c.width, H = this.c.height, id = (k, i) => this.img[`${k}_${String(i).padStart(2, '0')}`];
      const put = (im, alpha, mode, dx = 0) => { g.globalAlpha = alpha; g.globalCompositeOperation = mode; g.drawImage(im, dx, 0, W, H); };
      if (this.t > 0) {                                   // cross-fade between frames of the slice
        const p = this.t * this.k, i = this.cuts.filter(c => c <= p).at(-1) || 0, j = this.cuts.find(c => c > p) || this.k, f = j > i ? (p - i) / (j - i) : 0, pan = c => { const t = c / this.k; return .055 * t * t * (3 - 2 * t) * H; }, k = Math.min(1, Math.max(0, f * 2 - .5)), a = i ? id('cut', i) : id('spin', 0), b = id('cut', j);
        if (!a?.ok || !b?.ok) return; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H); put(a, 1 - k, 'source-over', pan(i) - pan(p)); if (k) put(b, k, 'lighter', pan(j) - pan(p));      // pan: the camera slides aside as the slice comes out (see pull in cakes.py)
        this.shown = null; return;
      }
      let im; const at = Math.round(this.a / 360 * this.n) % this.n;
      if (!at && this.still?.ok) im = this.still;
      else for (let d = 0; d < this.n && !im; d++) for (const s of [1, -1]) { const q = id('spin', ((at + d * s) % this.n + this.n) % this.n); if (q?.ok) { im = q; break; } }   // nearest frame that has arrived
      if (im && im !== this.shown) { g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H); put(im, 1, 'source-over'); this.shown = im; }
    }
    turn(a) { this.a = ((a % 360) + 360) % 360; this.draw(); this.dispatchEvent(new CustomEvent('turn', { detail: this.a })); }
    coast() { const f = () => { if (this.busy || Math.abs(this.v) < .15) return; this.v *= .9; this.turn(this.a + this.v); requestAnimationFrame(f); }; requestAnimationFrame(f); }
    async run(ms, f) { if (calm.matches || ms <= 0) return f(1); const t0 = performance.now(); await new Promise(r => { const s = n => { const t = Math.min(1, Math.max(0, (n - t0) / ms)); f(t); t < 1 ? requestAnimationFrame(s) : r(); }; requestAnimationFrame(s); }); }
    async cut(out) {
      if (this.busy) return; this.busy = true; this.v = 0;
      await Promise.all(this.cuts.map(i => this.load('cut', i)));
      if (out) { const a = this.a > 180 ? this.a - 360 : this.a; await this.run(Math.abs(a) * 5, t => this.turn(a * (1 - t * t * (3 - 2 * t)))); }
      await this.run(1300, t => { this.t = out ? Math.max(.01, t) : 1 - t; this.draw(); });
      this.busy = false;
    }
  });

  const ready = () => {
    document.querySelectorAll('.ck-hero').forEach(h => {
      const tt = h.querySelector('ck-turntable'), r = h.querySelector('[data-turn]'), b = h.querySelector('[data-cut]'); if (!tt) return;
      const say = a => r.setAttribute('aria-valuetext', `${Math.round(a)} degrees`);
      tt.addEventListener('turn', e => { r.value = Math.round(e.detail); say(e.detail); });
      r.addEventListener('input', () => { if (!tt.t && !tt.busy) tt.turn(+r.value); }); say(0);
      b.addEventListener('click', async () => { if (tt.busy) return; const out = !tt.t; b.textContent = out ? 'Put the slice back' : 'Cut the cake'; if (out) r.disabled = true; await tt.cut(out); r.disabled = out; });
    });
    document.querySelectorAll('.ck-nav').forEach(n => {
      const b = n.querySelector('.ck-nav__menu'), u = n.querySelector('ul'); if (!b) return; n.dataset.ready = '';
      const set = o => { u.classList.toggle('is-open', o); b.setAttribute('aria-expanded', o); b.textContent = o ? 'Close menu' : 'Open menu'; };
      b.addEventListener('click', () => set(!u.classList.contains('is-open')));
      n.addEventListener('keydown', e => { if (e.key === 'Escape' && u.classList.contains('is-open')) { set(false); b.focus(); } });
      u.addEventListener('click', e => { if (e.target.closest('a')) set(false); }); set(false);
    });
    document.querySelectorAll('[data-filter]').forEach(f => f.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return; f.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
      document.querySelectorAll(`#${f.dataset.filter} > *`).forEach(c => { c.hidden = b.value !== 'all' && c.dataset.kind !== b.value; });
    }));
    document.querySelectorAll('[role="tablist"]').forEach(l => {
      const t = [...l.querySelectorAll('[role="tab"]')], pick = (b, focus) => { t.forEach(x => { const on = x === b; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; document.getElementById(x.getAttribute('aria-controls')).hidden = !on; }); if (focus) b.focus(); };
      l.addEventListener('click', e => { const b = e.target.closest('[role="tab"]'); if (b) pick(b); });
      l.addEventListener('keydown', e => { const i = t.indexOf(document.activeElement), k = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: t.length - 1 }[e.key]; if (k === undefined) return; e.preventDefault(); pick(t[(k + t.length) % t.length], true); });
      pick(t.find(x => x.getAttribute('aria-selected') === 'true') || t[0]);
    });
    document.querySelectorAll('[data-output]').forEach(r => { const o = document.getElementById(r.dataset.output), f = () => { o.textContent = r.value + (r.dataset.unit || ''); }; r.addEventListener('input', f); f(); });
    document.querySelectorAll('[data-pipe]').forEach(b => { const p = document.getElementById(b.dataset.pipe); let v = +p.getAttribute('aria-valuenow'); const set = () => { p.style.setProperty('--v', v / 100); p.setAttribute('aria-valuenow', v); }; set(); b.addEventListener('click', () => { v = v >= 100 ? 0 : Math.min(100, v + 20); set(); b.textContent = v >= 100 ? 'Scrape it off' : 'Pipe more shells'; }); });
    document.querySelectorAll('[name="flavour"]').forEach(r => r.addEventListener('change', () => { document.documentElement.dataset.flavour = r.value; }));
    document.querySelectorAll('form').forEach(f => f.addEventListener('submit', e => {
      e.preventDefault(); let bad;
      f.querySelectorAll('[data-need]').forEach(i => { const miss = !i.value.trim(), m = document.getElementById(i.getAttribute('aria-describedby')); i.setAttribute('aria-invalid', miss); m.hidden = !miss; if (miss) bad ||= i; });
      const s = f.querySelector('[role="status"]'); if (bad) { s.textContent = ''; bad.focus(); } else s.textContent = 'Your order is filled in. This is a sample form, so it hasn\u2019t been sent.';
    }));
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', ready) : ready();
})();
