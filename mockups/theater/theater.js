(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const el = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; if (p) p.append(e); return e; };
const calm = matchMedia("(prefers-reduced-motion: reduce)"), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wait = ms => new Promise(r => setTimeout(r, ms));
const root = document.documentElement, body = document.body, cam = $("#cam"), prog = $("#prog"), stage = $("#stage"), actsKeys = Object.keys(ACTS);
const u = v => `calc(var(--u)*${(+v).toFixed(3)})`, byId = Object.fromEntries(CAKES.map(c => [c.id, c]));
let U = 96, vw = 0, vh = 0, XC = 5.35, B = 150, view = "stage", cur = -1, target = 0, running = false, actor = null, cutter = null, cutTo = null, skip = null, small = false;

// ---------- measuring the house ----------
function size() {
  vw = innerWidth; vh = innerHeight; small = vw < 560 || vw <= 720 && vh > 560 || vw <= 1000 && vh > vw; const low = vh <= 560 && vw >= 560;
  B = small ? 206 : low ? 74 : Math.max(148, vh * .185);
  const head = small ? 104 : 0;                                      // on a phone the cornice is deeper, to hold two rows
  U = small ? Math.min(vw / 4.4, (vh - B - 134) / 5.45) : Math.min((vh - B) / 6.55, 150, vw / 7);
  U = Math.floor(U * 8) / 8; const V = small ? vw < 560 ? 56 : 74 : Math.round(clamp(U * .88, 40, 124)), H = head || V * .8;
  if (small) B = Math.max(B, vh - H - V * .42 - U * 5.5);
  XC = Math.min(5.35, vw / U / 2 - (small ? .10 : .66));
  for (const [k, v] of Object.entries({ u: U + "px", v: V + "px", b: B + "px", head: H + "px", xc: XC, tk: Math.min(1, vw / U / 6.6) })) root.style.setProperty("--" + k, v);
  placeFlats(); if (view === "close") aim(true); pad();
}

// ---------- the curtain: twenty rendered frames, five to a picture ----------
const cv = $("#curtain"), cx = cv.getContext("2d"), FW = 1060, FH = 575, NF = 20;
const reels = [0, 1, 2, 3].map(i => { const m = new Image(); m.src = ["assets/curtain-0.webp", "assets/curtain-1.webp", "assets/curtain-2.webp", "assets/curtain-3.webp"][i]; m.ok = m.decode().then(() => true, () => false); return m; });
let open = 0, shown = -1;
function drape(t) { open = t; const n = Math.round(t * (NF - 1)); if (n === shown) return; const r = reels[Math.floor(n / 5)]; if (!r.naturalWidth) return; shown = n; cx.clearRect(0, 0, FW, FH); cx.drawImage(r, 0, (n % 5) * FH, FW, FH, 0, 0, FW, FH); body.classList.toggle("shut", n < 4); }
const heavy = q => q < .5 ? 4 * q * q * q : 1 - Math.pow(-2 * q + 2, 3) / 2, part = q => 1 - Math.pow(1 - q, 2.6);
function curtain(to, ms) {
  if (calm.matches) { drape(to); return stage.animate([{ opacity: .2 }, { opacity: 1 }], 240).finished.catch(() => {}); }
  return new Promise(done => { const from = open, t0 = performance.now(); const go = t => { const q = clamp((t - t0) / ms, 0, 1), e = to > from ? q * q * (3 - 2 * q) * .35 + part(q) * .65 : heavy(q); drape(from + (to - from) * e); sides(open); q < 1 ? requestAnimationFrame(go) : done(); }; requestAnimationFrame(go); });
}

// ---------- scenery ----------
const back = $("#back"), flatsBox = $("#flats"); let flats = [], act = "";
const pic = (parent, [f, x0, x1, y0, y1], src) => { const i = el("img", "", parent); i.src = src || `assets/${f}.webp`; i.alt = ""; i.style.cssText = `left:${u(x0)};bottom:${u(y0)};width:${u(x1 - x0)};height:${u(y1 - y0)}`; return i; };
function dress(k) {                      // put up the set for an act
  act = k; body.dataset.act = k; $$("#acts .ticket").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === k)); if (!FLATS[k]) return;
  back.replaceChildren(); const i = el("img", "", back); i.alt = ""; i.src = `assets/back-${k}.webp`; flatsBox.replaceChildren(); flats = FLATS[k].map((f, n) => { const e = el("div", "flat", flatsBox); pic(e, f); return { e, side: n ? 1 : -1 }; }); placeFlats();
  return Promise.race([Promise.all($$("img", back).concat($$("img", flatsBox)).map(m => m.decode().catch(() => {}))), wait(2500)]);
}
function placeFlats() { sides(open); }
function sides(t) {                      // the scenery slides in from the wings as the curtain parts
  const wide = XC > 3.2, x = wide ? Math.min(3.55, XC - 1.55) : XC - .55, k = wide ? .92 : .74, y = (wide ? .62 : 1.0), q = calm.matches ? 1 : clamp(t * 1.25, 0, 1), o = (1 - q * q * (3 - 2 * q)) * 1.9;
  for (const f of flats) f.e.style.transform = `translate3d(${(f.side * (x + o) * U + px * 5).toFixed(1)}px,${(-y * U).toFixed(1)}px,0) scale(${k})`;
}
let px = 0, pxTo = 0;                    // a little depth when the pointer moves
if (matchMedia("(hover:hover)").matches) addEventListener("pointermove", e => { if (calm.matches || view !== "stage") return; pxTo = (e.clientX / vw - .5) * -2; if (!nudge) nudge = requestAnimationFrame(lean); }, { passive: true });
let nudge = 0; function lean() { px += (pxTo - px) * .08; back.style.transform = `translate3d(${(px * 2.5).toFixed(2)}px,0,0)`; sides(open); nudge = Math.abs(pxTo - px) > .01 ? requestAnimationFrame(lean) : 0; }

// ---------- actors ----------
const col = i => `${(i % 6) * 20}% ${Math.floor(i / 6) * 20}%`, at = id => col(CAKES.findIndex(c => c.id === id));
function frameOf(c, tag = "button") {
  const b = el(tag, "frame"); b.dataset.mat = c.occ; if (tag === "button") b.type = "button"; const g = el("img", "gilt", b); g.src = "assets/frame.webp"; g.alt = ""; const p = el("span", "pic", b); p.style.setProperty("--at", at(c.id)); const n = el("span", "name", b); n.textContent = c.name; const l = c.name.length; if (l > 17) n.style.setProperty("--fs", (.21 * 17.5 / l).toFixed(3)); return b;
}
function hit(parent, label, w, h, fn) { const b = el("button", "hit", parent); b.type = "button"; b.setAttribute("aria-label", label); b.style.cssText = `left:${u(-w)};bottom:${u(-.4)};width:${u(2 * w)};height:${u(h + .4)}`; b.onclick = () => moved || fn(); return b; }
const S0 = 26 * Math.PI / 180, DX = Math.sin(S0), DY = -Math.cos(S0), PV = .85, SIN = .2756, COS = .9613;      // the slice points 26 degrees right of the viewer
function cast(s) {
  const e = el("div", "a"); cutter = null;
  if (!s.star) { e.classList.add("hung"); el("i", "ropes", e); const b = frameOf(s); b.setAttribute("aria-label", `${s.name}, ${s.when}. Open the programme`); b.onclick = () => moved || close(); e.append(b); return e; }
  const whole = pic(e, s.pic);
  if (s.act === "birthday") {
    const cut = pic(e, s.pic, "assets/cut-cake.webp"), sl = el("div", "slice", e), kn = el("img", "knife", e); cut.style.opacity = 0; kn.src = "assets/knife.webp"; kn.alt = "";
    sl.style.cssText = `left:${u(DX * PV - 1.25)};bottom:${u(DY * PV * SIN - .62)};width:${u(2.5)};height:${u(3.57)};background:url(assets/slices.webp) 0 0/800% 100% no-repeat;opacity:0`; kn.style.cssText = `left:${u(DX * .95 - .3)};bottom:${u(.3)};width:${u(.6)};height:${u(3.9)}`;
    cutter = { e, whole, cut, sl, kn, t: 0 }; for (const [x, y] of FLAMES) { const f = el("i", "flame", e); f.style.cssText = `left:${u(x)};bottom:${u(y)};font-size:var(--u)`; }
  }
  hit(e, s.act === "birthday" ? `${s.name}. Open the programme and cut it` : `${s.name}. Open the programme`, 1.7, 3.5, close); return e;
}
const rest = s => s.star ? `translate3d(0,${-(s.act === "wedding" ? .70 : .94) * SIN * 3.4 * U}px,0) scale(${s.act === "wedding" ? .97 : 1.04})` : "translate3d(0,0,0)";
const seat = () => { if (actor) actor.e.style.transform = rest(actor.s); };
function enter(s, dir) {
  const e = cast(s), box = s.act === "other" ? $("#encore") : $("#actors"); box.append(e); actor = { e, s }; const r = rest(s); e.style.transform = r; e.style.transformOrigin = "0 0"; if (calm.matches) return e.animate([{ opacity: 0 }, { opacity: 1 }], 220).finished;
  if (s.star) return e.animate([{ transform: `translate3d(${dir * (XC + 2.2) * U}px,0,0) ${r}` }, { transform: `${r} skewX(${dir * 2.2}deg) scale(1.015,.985)`, offset: .72 }, { transform: `${r} skewX(${dir * -.8}deg) scale(.995,1.005)`, offset: .87 }, { transform: r }], { duration: 620, easing: "cubic-bezier(.2,.7,.25,1)" }).finished;
  const h = 5.8 * U; return e.animate([{ transform: `translate3d(0,${-h}px,0) rotate(${dir * 1.6}deg)` }, { transform: `translate3d(0,${.13 * U}px,0) rotate(${dir * -.7}deg)`, offset: .62, easing: "ease-in-out" }, { transform: `translate3d(0,${-.05 * U}px,0) rotate(${dir * .35}deg)`, offset: .82, easing: "ease-in-out" }, { transform: r }], { duration: 760, easing: "cubic-bezier(.3,.6,.35,1)" }).finished;
}
async function leave(dir) {
  if (!actor) return; const { e, s } = actor; actor = null; const r = rest(s); e.inert = true;
  if (calm.matches) await e.animate([{ opacity: 1 }, { opacity: 0 }], 160).finished;
  else await e.animate(s.star ? [{ transform: r }, { transform: `translate3d(${-dir * (XC + 2.4) * U}px,0,0) ${r}` }] : [{ transform: r }, { transform: `translate3d(0,${.10 * U}px,0)`, offset: .25 }, { transform: `translate3d(0,${-6 * U}px,0)` }], { duration: s.star ? 420 : 400, easing: "cubic-bezier(.5,0,.8,.5)", fill: "forwards" }).finished.catch(() => {});
  e.remove();
}

// ---------- changing scenes ----------
const plaque = $("#title");
async function announce(k) {
  if (calm.matches) return; plaque.src = `assets/title-${k}.webp`; await plaque.decode().catch(() => {}); plaque.hidden = false;
  await plaque.animate([{ transform: `translateY(${-4.4 * U}px) rotate(-2deg)` }, { transform: `translateY(${.10 * U}px) rotate(.7deg)`, offset: .62, easing: "ease-in-out" }, { transform: `translateY(${-.03 * U}px) rotate(-.3deg)`, offset: .83, easing: "ease-in-out" }, { transform: "none" }], { duration: 560, easing: "cubic-bezier(.3,.6,.35,1)" }).finished;
  await Promise.race([wait(620), new Promise(r => skip = r)]); skip = null;
  plaque.animate([{ transform: "none" }, { transform: `translateY(${-4.6 * U}px)` }], { duration: 340, easing: "cubic-bezier(.5,0,.9,.5)", fill: "forwards" }).finished.then(a => { plaque.hidden = true; a.cancel(); });
}
async function play(i, dir) {            // the newest request wins, so quick presses never queue up
  target = (i + SCENES.length) % SCENES.length; skip?.(); if (running) return; running = true;
  while (cur !== target) {
    const n = target, s = SCENES[n], d = dir || (n > cur ? 1 : -1), first = cur < 0;
    if (s.act !== act || first) {
      const encore = s.act === "other"; if (!first) await Promise.all([(act === "other") ? leave(d) : null, open > 0 ? curtain(0, 720) : null]); if (act !== "other") { actor?.e.remove(); actor = null; }
      const ready = dress(s.act); label(s); await announce(s.act); await ready; if (n !== target && SCENES[target].act !== s.act) { cur = n; continue; }
      if (encore) await enter(s, d); else { const e = enter(s, d); $$("#actors .a").forEach(a => a.getAnimations().forEach(x => x.finish())); await e.catch(() => {}); await curtain(1, 1250); }
    } else { label(s); await leave(d); await enter(s, d).catch(() => {}); }
    cur = n;
  }
  running = false; seat();
}
function label(s) { $("#say").textContent = `${s.name}, ${ACTS[s.act].many.toLowerCase()}`; $("#read").textContent = s.id === "star-birthday" ? "Cut the cake" : "Open the programme"; }
const step = d => { if (view === "close") { shut(false); } play((running ? target : cur) + d, d); };
$("#prev").onclick = () => step(-1); $("#next").onclick = () => step(1); $("#read").onclick = () => close();
actsKeys.forEach(k => { const b = el("button", "ticket", $("#acts")); b.type = "button"; b.dataset.k = k; b.textContent = ACTS[k].name; b.onclick = () => { const i = SCENES.findIndex(s => s.act === k); play(i, i >= cur ? 1 : -1); }; });

let rolled = 0, quiet = 0;
stage.addEventListener("wheel", e => { e.preventDefault(); const t = performance.now(), d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY; if (t - quiet < 520) return; rolled = clamp(rolled + d * (e.deltaMode ? 30 : 1), -200, 200); if (Math.abs(rolled) > 40 && view === "stage") { step(Math.sign(rolled)); rolled = 0; quiet = t; } }, { passive: false });
let held = null, moved = false;
stage.addEventListener("pointerdown", e => { if (e.button) return; moved = false; skip?.(); held = { id: e.pointerId, x: e.clientX, y: e.clientY, t: cutter?.t || 0 }; });
addEventListener("pointermove", e => { if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x; if (Math.abs(dx) > 8) moved = true; if (view === "close" && cutter && moved) { cutTo = null; setCut(clamp(held.t + dx / (U * zoom.k * 1.8), 0, 1)); } });
addEventListener("pointerup", e => { if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x; held = null; if (view === "stage" && Math.abs(dx) > 45) step(dx < 0 ? 1 : -1); setTimeout(() => moved = false, 0); }); addEventListener("pointercancel", () => { held = null; moved = false; });
stage.addEventListener("dragstart", e => e.preventDefault());
addEventListener("keydown", e => {
  if (e.key === "Escape") return goBack(); if (view === "gallery" || view === "order" || e.target.matches("input,select,textarea") || e.altKey || e.metaKey || e.ctrlKey) return;
  const d = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key]; if (d) { e.preventDefault(); step(d); } else if (e.key === "Home") play(0, -1); else if (e.key === "End") play(SCENES.length - 1, 1);
});

// ---------- stepping closer, and the programme ----------
let zoom = { k: 1, x: 0, y: 0 };
function push(z, ms = 720) { const a = `translate3d(${zoom.x}px,${zoom.y}px,0) scale(${zoom.k})`, b = `translate3d(${z.x}px,${z.y}px,0) scale(${z.k})`; zoom = z; cam.style.transform = b; if (!calm.matches && ms) cam.animate([{ transform: a }, { transform: b }], { duration: ms, easing: "cubic-bezier(.4,.05,.2,1)" }); }
function aim(now) {
  const s = SCENES[cur], her = !s.star, topY = her ? 4.6 : s.act === "wedding" ? 4.6 : 4.2, y0 = her ? .55 : 0, H = parseFloat(getComputedStyle(root).getPropertyValue("--head")), V = parseFloat(getComputedStyle(root).getPropertyValue("--v"));
  if (small) { const h = prog.offsetHeight, room = vh - h - 6 - H - V * 1.05, k = clamp(room / U / (topY - y0 + .1), .42, 1.1), base = vh - h - 6; return push({ k, x: 0, y: base - (vh - B) + y0 * U * k - .05 * U * k }, now ? 0 : 720); }
  const k = Math.min(her ? 240 / (2.02 * U) : 1.16, (vh - H - V * .5) / U / (topY - y0 + .5)); const left = vw - (parseFloat(getComputedStyle(prog).right) || 40) - prog.offsetWidth, mid = (left + 10) / 2; push({ k: Math.max(.6, k), x: Math.max(mid - vw / 2, -XC * U * .62), y: B - vh * .06 + y0 * U * k * .7 }, now ? 0 : 720);
}
function close() {
  if (view !== "stage" || running || cur < 0) return; const s = SCENES[cur]; view = "close"; body.classList.add("away"); $("#ph").textContent = s.name; $(".when", prog).textContent = s.when; $(".txt", prog).textContent = s.text;
  $("#made").hidden = !s.star; $("#knife").hidden = $("#docut").hidden = !cutter; $("#like").hidden = !!cutter; prog.hidden = false; aim(); $("#ph").focus({ preventScroll: true }); if (cutter && !calm.matches) setTimeout(() => view === "close" && cutter && cutter.t === 0 && !held && cutBy(.1), 900);
}
function shut(focus = true) { if (view !== "close") return; view = "stage"; body.classList.remove("away"); if (cutter) cutBy(0); push({ k: 1, x: 0, y: 0 }, 560); prog.hidden = true; if (focus) $("#read").focus({ preventScroll: true }); }

// ---------- the cut ----------
function setCut(t) {
  const c = cutter; if (!c) return; c.t = t; const on = clamp(t / .05, 0, 1); c.whole.style.opacity = 1 - on; c.cut.style.opacity = t > 0 ? 1 : 0; c.sl.style.opacity = t > 0 ? 1 : 0;
  const s = t * t * (3 - 2 * t), out = 1.45 * s, lift = .16 * Math.sin(Math.PI * Math.min(1, t * 1.02)), turn = clamp((t - .28) / .72, 0, 1), n = Math.round(turn * turn * (3 - 2 * turn) * 7);
  c.sl.style.transform = `translate(${((DX * out + (small ? 0 : .35) * turn) * U).toFixed(1)}px,${(-(DY * out * SIN + lift * COS) * U).toFixed(1)}px)`; c.sl.style.backgroundPositionX = `${n / 7 * 100}%`;
  const kd = clamp(t / .2, 0, 1), ku = clamp((t - .24) / .2, 0, 1); c.kn.style.opacity = t <= 0 || t >= .46 ? 0 : Math.min(1, t * 40, (.46 - t) * 12); c.kn.style.transform = `translateY(${((-1.7 * (1 - kd * kd) + .8 * kd - 2.4 * ku * ku) * U).toFixed(1)}px) rotate(${(3 * (1 - kd)).toFixed(2)}deg)`;
  $("#cut").value = Math.round(t * 100); $("#docut").textContent = t > .5 ? "Put the slice back" : "Cut the cake";
}
function cutBy(b) { const c = cutter; if (!c) return; if (calm.matches) return setCut(b); const a = c.t, ms = 350 + Math.abs(b - a) * 2000, t0 = performance.now(), me = cutTo = {}; const go = t => { if (cutTo !== me || cutter !== c) return; const q = clamp((t - t0) / ms, 0, 1); setCut(a + (b - a) * heavy(q)); q < 1 && requestAnimationFrame(go); }; requestAnimationFrame(go); }
$("#docut").onclick = () => cutBy(cutter?.t > .5 ? 0 : 1); $("#cut").oninput = e => { cutTo = null; setCut(e.target.value / 100); };

// ---------- gallery: balconies of biscuit frames ----------
const grid = $("#grid"), rows = CAKES.map(c => { const li = el("li", "", grid), b = frameOf(c); b.setAttribute("aria-label", `${c.name}, ${c.when}. Show it on the stage`); li.append(b); b.onclick = () => perform(c.id); return { c, li }; });
let spare = [], filter = "all"; const gp = $("#gallery .tickets");
[["all", "All cakes"], ...actsKeys.map(k => [k, ACTS[k].name])].forEach(([k, n]) => { const b = el("button", "ticket", gp); b.type = "button"; b.textContent = n; b.dataset.k = k; b.setAttribute("aria-pressed", k === "all"); b.onclick = () => sift(k); });
function pad() {                         // empty boxes on both sides finish the last balcony
  if ($("#gallery").hidden) return; spare.forEach(s => s.remove()); spare = []; const n = rows.filter(r => !r.li.hidden).length, c = getComputedStyle(grid).gridTemplateColumns.split(" ").length, need = Math.max(0, Math.ceil(n / c) * c - n); const live = rows.filter(r => !r.li.hidden), first = live[Math.floor((n - 1) / c) * c]?.li; for (let i = 0; i < need; i++) { const l = el("li", "", grid); l.setAttribute("aria-hidden", "true"); if (i < need >> 1) grid.insertBefore(l, first); spare.push(l); }
  const lift = need % 2 ? grid.clientWidth / c / 2 + "px" : ""; live.forEach((r, i) => r.li.firstChild.style.translate = i >= Math.floor((n - 1) / c) * c ? lift : "");
}
function sift(k) {
  if (k === filter) return; filter = k; $$(".ticket", gp).forEach(b => b.setAttribute("aria-pressed", b.dataset.k === k)); const was = new Map(rows.filter(r => !r.li.hidden).map(r => [r, r.li.firstChild.getBoundingClientRect()]));
  rows.forEach(r => r.li.hidden = !(k === "all" || r.c.occ === k)); pad(); const n = rows.filter(r => !r.li.hidden).length; $("#count").textContent = `${n} ${n === 1 ? "cake" : "cakes"} shown`;
  let j = 0; rows.forEach(r => { if (r.li.hidden) return; const f = r.li.firstChild; f.getAnimations().forEach(a => a.cancel()); const b = f.getBoundingClientRect(), a = was.get(r); if (b.top > vh * 1.3 && (!a || a.top > vh * 1.3)) return;
    if (calm.matches) return f.animate([{ opacity: 0 }, { opacity: 1 }], 200);
    if (a) f.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px)` }, { transform: "none" }], { duration: 390, easing: "cubic-bezier(.3,.9,.3,1.04)" }); else f.animate([{ transform: "translateY(60%) scale(.9)", opacity: 0 }, { transform: "translateY(-3%)", opacity: 1, offset: .7 }, { transform: "none" }], { duration: 390, delay: Math.min(120, j++ * 25), fill: "backwards", easing: "cubic-bezier(.2,.9,.3,1)" }); });
}
async function perform(id) { const i = SCENES.findIndex(s => s.id === id); const p = go("stage", true); if (SCENES[i].act !== act) dress(SCENES[i].act); await p; play(i, 1); }

// ---------- moving between stage, gallery and order: the curtain shuts and a cloth drops in front ----------
const drop = (e, inn) => { const f = calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ transform: "translateY(calc(-100% - 130px))" }, { transform: "translateY(10px)", offset: .70, easing: "ease-in-out" }, { transform: "translateY(-5px)", offset: .86, easing: "ease-in-out" }, { transform: "none" }]; return e.animate(inn ? f : f.length > 2 ? [f[3], f[0]] : [f[1], f[0]], { duration: calm.matches ? 200 : inn ? 820 : 560, easing: inn ? "cubic-bezier(.45,.05,.55,1)" : "cubic-bezier(.6,0,.85,.6)", fill: inn ? "none" : "forwards" }); };
async function go(v, opening) {
  if (v === view) { if (v === "stage") play(0, -1); return; } if (v === "stage" && view === "close") { shut(); return; }
  if (view === "close") shut(false); const from = view; view = v; $$("#top nav button").forEach(b => b.dataset.go === v ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")); body.classList.toggle("away", v !== "stage"); $("#house").inert = v !== "stage";
  const old = from !== "stage" && $("#" + from), now = v !== "stage" && $("#" + v);
  if (now) { now.hidden = false; now.style.zIndex = 17; if (old) old.style.zIndex = 16; $(".roll", now).scrollTop = 0; if (v === "gallery") pad(); else invite(); if (!old && !running && act !== "other") curtain(0, 520); $("h2", now).focus({ preventScroll: true }); await drop(now, true).finished.catch(() => {}); if (old) old.hidden = true; return; }
  const a = drop(old, false); if (opening) { cur = -1; await leave(1); actor?.e.remove(); actor = null; } await a.finished.catch(() => {}); old.hidden = true; a.cancel(); if (!opening && view === "stage" && !running && act !== "other") curtain(1, 1050); if (!opening) $("#read").focus({ preventScroll: true });
}
function goBack() { if (view === "close") shut(); else if (view !== "stage") go("stage"); }
$$("[data-go]").forEach(b => b.onclick = () => go(b.dataset.go)); document.addEventListener("click", e => { if (e.target.closest("[data-close]")) goBack(); });

// ---------- the invitation ----------
const form = $("#order form"), rad = $(".radios", form); actsKeys.forEach((k, i) => { const l = el("label", "ticket", rad), r = el("input", "", l); r.type = "radio"; r.name = "occ"; r.value = k; r.checked = !i; l.append(ACTS[k].name); });
form.like.append(new Option("A new idea", "")); CAKES.forEach(c => form.like.append(new Option(c.name, c.id)));
$("#like").onclick = () => { const s = SCENES[cur]; form.like.value = s.star ? "" : s.id; const r = $$("[name=occ]", form).find(r => r.value === s.act); if (r) r.checked = true; go("order"); };
let set = "";
function invite() {
  const k = form.occ.value, n = +form.guests.value, d = form.date.value && new Date(form.date.value + "T12:00"), like = byId[form.like.value];
  $("#line").textContent = `A ${ACTS[k].name.toLowerCase()} cake` + (n > 0 ? ` for ${n} ${n === 1 ? "guest" : "guests"}` : "") + (d && !isNaN(d) ? ` on ${d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}` : "") + (like ? `, based on ${like.name}` : "") + ".";
  if (k !== set) { set = k; const q = STARS[k] ? k : "birthday", [, x0, x1, y0, y1] = STARS[q].pic, m = v => `calc(var(--m)*${v})`; $(".mini .set").src = `assets/back-${q}.webp`; const c = $(".mini .ck"); c.src = `assets/cake-${q}.webp`; c.style.cssText = `left:calc(50% + ${m(x0)});bottom:${m(1.62 + y0)};width:${m(x1 - x0)};height:${m(y1 - y0)}`; if (!calm.matches) c.animate([{ transform: "translateX(120%)" }, { transform: "skewX(3deg)", offset: .7 }, { transform: "none" }], { duration: 390, easing: "cubic-bezier(.2,.7,.25,1)" }); }
}
form.addEventListener("input", invite);
form.addEventListener("submit", e => { e.preventDefault(); invite(); $("#line").animate(calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: calm.matches ? 200 : 900, easing: "cubic-bezier(.4,0,.3,1)" }); $("#line").scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" }); $("#sent").textContent = "The invitation is iced. Ordering opens later, so it hasn’t been sent or saved."; });

// ---------- arrival ----------
size(); addEventListener("resize", () => { size(); seat(); });
(async () => { await reels[0].ok; drape(0); await Promise.race([Promise.all(reels.map(r => r.ok)), wait(3500)]); body.classList.remove("loading"); if (calm.matches) { play(0, 1); } else play(0, 1); })();
// jump anywhere while testing: __go(scene number or cake id), __go("gallery"), __go("order"), __cut(0..1), __open(0..1)
window.__go = v => typeof v === "string" && $("#" + v) ? go(v) : play(typeof v === "number" ? v : SCENES.findIndex(s => s.id === v), 1); window.__close = close; window.__cut = t => { cutTo = null; setCut(t); }; window.__open = drape; window.__busy = () => running;
})();
