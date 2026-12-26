/* Baked: small behaviours. Everything stays readable if this file never loads. */
(() => {
  const $ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)");

  // Lettering: grows a biscuit round live text, then rounds and lights the icing on top.
  const iced = (id, spread, icing) => `
    <filter id="${id}" x="-4%" y="-14%" width="108%" height="136%" color-interpolation-filters="sRGB">
      <feMorphology in="SourceAlpha" operator="dilate" radius="${spread}" result="fat"/>
      <feGaussianBlur in="fat" stdDeviation="${spread * .7}"/>
      <feComponentTransfer result="base"><feFuncA type="linear" slope="9" intercept="-3.4"/></feComponentTransfer>
      <feGaussianBlur in="base" stdDeviation="${spread * .55}" result="baseH"/>
      <feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="4" result="grain"/>
      <feColorMatrix in="grain" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .5 0 0 0 -.12" result="grainA"/>
      <feComposite in="baseH" in2="grainA" operator="arithmetic" k2="1" k3=".16" result="baseN"/>
      <feDiffuseLighting in="baseN" surfaceScale="${spread * 1.1}" diffuseConstant="1.12" lighting-color="#f1b866" result="bake"><feDistantLight azimuth="235" elevation="52"/></feDiffuseLighting>
      <feComposite in="bake" in2="base" operator="in" result="biscuit"/>
      <feGaussianBlur in="base" stdDeviation="${spread * .5}"/>
      <feComponentTransfer result="mid"><feFuncA type="linear" slope="3" intercept="-1.9"/></feComponentTransfer>
      <feFlood flood-color="#8c4212" result="brown"/>
      <feComposite in="brown" in2="mid" operator="out" result="ring0"/><feComposite in="ring0" in2="base" operator="in" result="ring"/>
      <feComponentTransfer in="ring" result="rim"><feFuncA type="linear" slope=".6"/></feComponentTransfer>
      <feGaussianBlur in="SourceAlpha" stdDeviation="${icing}" result="h"/>
      <feSpecularLighting in="h" surfaceScale="${icing * 2.4}" specularConstant=".85" specularExponent="26" lighting-color="#fff" result="sp"><feDistantLight azimuth="235" elevation="48"/></feSpecularLighting>
      <feComposite in="sp" in2="SourceAlpha" operator="in" result="gloss"/>
      <feDiffuseLighting in="h" surfaceScale="${icing * 1.5}" diffuseConstant="1.25" lighting-color="#fff" result="df"><feDistantLight azimuth="235" elevation="58"/></feDiffuseLighting>
      <feComposite in="SourceGraphic" in2="df" operator="arithmetic" k1="1" result="lit0"/><feComposite in="lit0" in2="SourceAlpha" operator="in" result="lit"/>
      <feOffset in="SourceAlpha" dx="${icing * .5}" dy="${icing * .9}"/><feGaussianBlur stdDeviation="${icing * .6}"/>
      <feColorMatrix values="0 0 0 0 .3  0 0 0 0 .1  0 0 0 0 .02  0 0 0 .7 0" result="under"/><feComposite in="under" in2="base" operator="in" result="underIn"/>
      <feOffset in="base" dx="${spread * .4}" dy="${spread * .8}"/><feGaussianBlur stdDeviation="${spread * .6}"/>
      <feColorMatrix values="0 0 0 0 .2  0 0 0 0 .05  0 0 0 0 .03  0 0 0 .5 0" result="cast"/>
      <feMerge><feMergeNode in="cast"/><feMergeNode in="biscuit"/><feMergeNode in="rim"/><feMergeNode in="underIn"/><feMergeNode in="lit"/><feMergeNode in="gloss"/></feMerge>
    </filter>`;
  document.body.insertAdjacentHTML("beforeend", `<svg width="0" height="0" style="position:absolute" aria-hidden="true">${iced("ck-iced-lg", 7, 2.6)}${iced("ck-iced", 5, 1.8)}${iced("ck-iced-sm", 3, 1.1)}</svg>`);

  const tween = (from, to, ms, step, done) => {
    if (calm.matches) { step(to); done && done(); return () => {}; }
    let raf, t0; const run = t => { t0 ??= t; const k = Math.min(1, (t - t0) / ms); step(from + (to - from) * (k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2)); k < 1 ? raf = requestAnimationFrame(run) : done && done(); };
    raf = requestAnimationFrame(run); return () => cancelAnimationFrame(raf);
  };

  // The cut: a scrubbed run of frames. Drag the knife, use the slider, or press the button.
  class Cutter extends HTMLElement {
    connectedCallback() {
      this.stage = this.querySelector(".ck-stage"); this.cv = this.querySelector("canvas"); this.range = this.querySelector("input"); this.btn = this.querySelector("button");
      this.nums = this.getAttribute("frames").split(" ").map(Number); this.last = this.nums.at(-1); this.im = {}; this.p = 0; this.stop = () => {};
      const src = n => `${this.getAttribute("src")}/${String(n).padStart(2, "0")}.webp`;
      const load = n => new Promise(r => { const i = new Image(); i.onload = () => { this.im[n] = i; this.draw(); r(); }; i.onerror = r; i.src = src(n); });
      // first and last, then the rest from coarse to fine
      const order = [...this.nums].sort((a, b) => (a % 5 ? 1 : 0) - (b % 5 ? 1 : 0) || a - b);
      load(this.nums[0]).then(() => load(this.last)).then(() => Promise.all(order.map(n => this.im[n] ? 0 : load(n)))).then(() => this.dataset.ready = "");
      let from;
      this.stage.addEventListener("pointerdown", e => { if (e.button) return; this.stop(); from = { x: e.clientX, y: e.clientY, p: this.p, moved: 0 }; this.stage.setPointerCapture(e.pointerId); this.stage.classList.add("is-cutting"); });
      this.stage.addEventListener("pointermove", e => { if (!from) return; const dx = e.clientX - from.x, dy = e.clientY - from.y, h = this.stage.clientHeight; from.moved = Math.max(from.moved, Math.hypot(dx, dy)); this.set(from.p + (dy + (from.p > .5 ? dx * .8 : Math.abs(dx) * .25)) / h * 1.05); });
      const up = () => { if (!from) return; const f = from; from = null; this.stage.classList.remove("is-cutting"); if (f.moved < 6) return this.go(f.p > .5 ? 0 : 1); this.go(this.p > (f.p > .5 ? .8 : .28) ? 1 : 0); };
      this.stage.addEventListener("pointerup", up); this.stage.addEventListener("pointercancel", up);
      this.range.addEventListener("input", () => { this.stop(); this.set(this.range.value / 100); });
      this.btn.addEventListener("click", () => this.go(this.p > .5 ? 0 : 1));
      this.set(0);
    }
    go(to) { this.stop(); this.stop = tween(this.p, to, 400 + 2300 * Math.abs(to - this.p), v => this.set(v)); }
    set(p) {
      this.p = p = Math.min(1, Math.max(0, p)); this.range.value = Math.round(p * 100); this.range.parentNode.style.setProperty("--ck-v", p);
      this.range.setAttribute("aria-valuetext", p === 0 ? "Whole cake" : p < .54 ? "The knife is in the cake" : p < 1 ? "The slice is coming out" : "The slice is out");
      this.btn.textContent = p > .5 ? "Put it back" : "Cut the cake"; this.stage.classList.toggle("is-cut", p > .02); this.draw();
    }
    draw() {
      // blend the two nearest frames, so a short run still moves smoothly
      const want = this.p * this.last, have = Object.keys(this.im).map(Number).sort((a, b) => a - b); if (!have.length) return;
      const a = have.filter(n => n <= want).at(-1) ?? have[0], b = have.find(n => n > want) ?? a, c = this.cv, i = this.im[a];
      if (c.width !== i.naturalWidth) { c.width = i.naturalWidth; c.height = i.naturalHeight; }
      const g = c.getContext("2d"); g.globalAlpha = 1; g.drawImage(i, 0, 0);
      let k = b > a ? (want - a) / (b - a) : 0; k = Math.min(1, Math.max(0, (k - .2) / .6)); if (k) { g.globalAlpha = k; g.drawImage(this.im[b], 0, 0); g.globalAlpha = 1; }
    }
  }
  customElements.define("ck-cutter", Cutter);

  // Catalog cards: the same cut, six frames on one sheet.
  class Slice extends HTMLElement {
    connectedCallback() {
      const pic = this.querySelector("i"), r = this.querySelector("input"), set = v => { r.value = v; r.parentNode.style.setProperty("--ck-v", v / 5); pic.style.setProperty("--ck-f", Math.round(v)); r.setAttribute("aria-valuetext", v < 1 ? "Whole cake" : v < 4.5 ? "The slice is coming out" : "The slice is out"); };
      let x, v0, m; pic.addEventListener("pointerdown", e => { x = e.clientX; v0 = +r.value; m = 0; pic.setPointerCapture(e.pointerId); });
      pic.addEventListener("pointermove", e => { if (x == null) return; m = Math.max(m, Math.abs(e.clientX - x)); set(Math.min(5, Math.max(0, v0 + (e.clientX - x) / pic.clientWidth * 8))); });
      pic.addEventListener("pointerup", () => { if (m < 5) tween(v0, v0 > 2 ? 0 : 5, 700, set); x = null; }); pic.addEventListener("pointercancel", () => x = null);
      r.addEventListener("input", () => set(+r.value)); set(+r.value);
    }
  }
  customElements.define("ck-slice", Slice);
  customElements.define("ck-divider", class extends HTMLElement { connectedCallback() { this.setAttribute("aria-hidden", "true"); } });

  $(".ck-slider input").forEach(i => { if (i.closest("ck-cutter, ck-slice")) return; const s = () => { i.parentNode.style.setProperty("--ck-v", (i.value - i.min) / (i.max - i.min)); const o = document.getElementById(i.dataset.out); if (o) o.textContent = `${i.value} ${i.dataset.unit}`; }; i.addEventListener("input", s); s(); });

  $("[role=tablist]").forEach(l => {
    const t = $("[role=tab]", l), pick = (k, f) => { t.forEach((b, i) => { b.setAttribute("aria-selected", i === k); b.tabIndex = i === k ? 0 : -1; document.getElementById(b.getAttribute("aria-controls")).hidden = i !== k; }); f && t[k].focus(); };
    t.forEach((b, i) => { b.addEventListener("click", () => pick(i)); b.addEventListener("keydown", e => { const k = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: t.length - 1 }[e.key]; if (k != null) { e.preventDefault(); pick((k + t.length) % t.length, 1); } }); });
  });
  $(".ck-acc__head").forEach(b => b.addEventListener("click", () => { const o = b.getAttribute("aria-expanded") !== "true"; b.setAttribute("aria-expanded", o); document.getElementById(b.getAttribute("aria-controls")).classList.toggle("is-open", o); }));
  $(".ck-menu").forEach(b => b.addEventListener("click", () => { const o = b.getAttribute("aria-expanded") !== "true"; b.setAttribute("aria-expanded", o); b.textContent = o ? "Close menu" : "Open menu"; document.getElementById(b.getAttribute("aria-controls")).classList.toggle("is-open", o); }));
  $("[data-filter]").forEach(b => b.addEventListener("click", () => { $("[data-filter]", b.parentNode).forEach(x => x.setAttribute("aria-pressed", x === b)); $(".ck-photo", document.getElementById(b.parentNode.dataset.for)).forEach(p => p.hidden = b.dataset.filter !== "all" && !p.dataset.kind.includes(b.dataset.filter)); }));

  $("form").forEach(f => {
    const need = $("[required]", f), say = f.querySelector("[role=status]");
    const check = i => { const w = i.closest(".ck-field"), bad = !i.value.trim(); w.classList.toggle("is-wrong", bad); i.setAttribute("aria-invalid", bad); const n = w.querySelector(".ck-field__note"); n.dataset.tip ??= n.textContent; n.textContent = bad ? i.dataset.wrong : n.dataset.tip; return !bad; };
    need.forEach(i => i.addEventListener("input", () => i.hasAttribute("aria-invalid") && check(i)));
    f.addEventListener("submit", e => { e.preventDefault(); const bad = need.filter(i => !check(i)); if (say) say.textContent = bad.length ? "" : "This is a demo form, so nothing was sent."; bad[0] && bad[0].focus(); });
  });
  $("[data-more]").forEach(b => b.addEventListener("click", () => { const p = document.getElementById(b.dataset.more), v = Math.min(4, +p.dataset.v % 4 + 1); p.dataset.v = v; p.style.setProperty("--ck-v", v / 4); const m = p.querySelector("[role=progressbar]"); m.setAttribute("aria-valuenow", v); m.setAttribute("aria-valuetext", `${v} of 4 layers baked`); p.querySelector("span").textContent = `${v} of 4 layers baked`; }));
})();
