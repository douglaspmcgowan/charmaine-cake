/* turn.js: cakes that were rendered as a run of pictures.
   new CC.Turn(canvas)                                     her striped cake from all sides; dragging turns it
   new CC.Turn(canvas, { dir: 'make', n: 96, loop: false })   the same cake being made; set .pos from 0 to n - 1 */
window.CC = window.CC || {};
(() => {
  const TAU = Math.PI * 2, base = () => window.CC_ASSETS || 'assets/';
  CC.Turn = class {
    constructor(cv, { dir = 'turn', n = 60, loop = true } = {}) { this.cv = cv; this.c = cv.getContext('2d'); if (!this.c) throw Error('no canvas'); Object.assign(this, { dir, n, loop, im: [], spin: 0, v: 0, pos: 0, dirty: true }); }
    get(i) { return this.im[i] ? null : new Promise(r => { const m = new Image(); m.onload = () => m.decode().catch(() => { }).then(() => { this.im[i] = m; this.dirty = true; r(); }); m.onerror = r; m.src = `${base()}${this.dir}/${String(i).padStart(2, '0')}.webp`; }); }
    async load() {                                                               // the picture on show first, then every eighth, then the gaps, nearest first
      if (this.busy) return; this.busy = true; await this.get(this.want()); for (const s of [8, 4, 2, 1]) { let q = []; for (let i = 0; i < this.n; i += s) if (!this.im[i]) q.push(i); while (q.length && !this.gone) { const w = this.want(); q.sort((a, b) => Math.abs(a - w) - Math.abs(b - w)); await Promise.all(q.splice(0, 6).map(i => this.get(i))); } }
    }
    want() { const { n } = this; return this.loop ? ((Math.round(-this.spin / TAU * n) % n) + n) % n : Math.min(n - 1, Math.max(0, Math.round(this.pos))); }
    size(w, h) { const s = window.CC_SCALE || Math.min(2, Math.max(1, devicePixelRatio || 1)); if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.cv.width = w * s; this.cv.height = h * s; this.dirty = true; }
    tick() {
      if (Math.abs(this.v) > .0004) { this.spin += this.v; this.v *= .94; this.dirty = true; } const w = this.want(); if (w !== this.was) this.dirty = true; if (!this.dirty || !this.w) return false;
      const { n, loop, im } = this; let m; for (let d = 0; d < n && !m; d++) m = im[loop ? (w + d) % n : w - d] || im[loop ? (w - d + n) % n : w + d]; if (!m) return false; this.dirty = false; this.was = w;
      const { width: W, height: H } = this.cv, k = Math.min(W * 1.12, H); this.c.clearRect(0, 0, W, H); this.c.imageSmoothingQuality = 'high'; this.c.drawImage(m, (W - k) / 2, (H - k) * .6, k, k); return true;
    }
    drag(el) { let x = null; const up = () => { x = null; el.classList.remove('is-held'); }; el.addEventListener('pointerdown', e => { x = e.clientX; el.setPointerCapture(e.pointerId); el.classList.add('is-held'); }); el.addEventListener('pointermove', e => { if (x === null) return; this.v = (e.clientX - x) * .0062; x = e.clientX; }); el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); this.v = d * .035; } }); }
    end() { this.gone = true; this.im = []; }
  };
})();
