(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const el = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; if (p) p.append(e); return e; };
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const mod = (a, n) => ((a % n) + n) % n, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), near = (x, c) => mod(x - c + LOOP / 2, LOOP) - LOOP / 2;
const body = document.body, stage = $("#stage"), cam = $("#cam"), rear = $("#rear"), cloths = $("#cloths"), itemsBox = $("#items");
const byId = Object.fromEntries(CAKES.map(c => [c.id, c])), occKeys = Object.keys(OCC);
let U = 100, vw = 0, vh = 0, x = -5, vel = 0, goal = null, zoom = { k: 1, x: 0, y: 0 }, view = "table", dirty = true, last = 0, occ = "";

const S0 = 26 * Math.PI / 180, DX = Math.sin(S0), DY = -Math.cos(S0), PV = .85;      // the slice points 26 degrees right of the viewer

// ---------- walls ----------
const walls = occKeys.map(k => { const i = el("i", "", $("#walls")); i.style.backgroundImage = `url(assets/wall-${k}.webp)`; return i; });

// ---------- build the table ----------
const all = [];
function pic(parent, key, suffix = "") {
  const [f, x0, x1, y0, y1] = PICS[key], i = el("img", "", parent); i.src = `assets/${f}${suffix}.webp`; i.alt = ""; i.decoding = "async";
  i.style.cssText = `left:calc(var(--u)*${x0});bottom:calc(var(--u)*${y0});width:calc(var(--u)*${(x1 - x0).toFixed(3)});height:calc(var(--u)*${(y1 - y0).toFixed(3)});max-width:none`; return i;
}
function add(box, px, y, f = 1) { const e = el("div", "it", box), o = { e, x: px, y: y * SIN, f, half: 2.6 }; all.push(o); return o; }
function flames(e, key) { for (const [fx, fy] of FLAMES[key] || []) { const f = el("i", "flame", e); f.style.cssText = `left:calc(var(--u)*${fx.toFixed(3)});bottom:calc(var(--u)*${fy.toFixed(3)});font-size:var(--u)`; } }
occKeys.forEach(k => { for (let i = 0; i < OCC[k].w / 8; i++) { const o = add(cloths, OCC[k].x + i * 8, 0); o.half = 8.1; o.e.classList.add("cloth"); const g = el("img", "", o.e); g.src = `assets/table-${k}.webp`; g.alt = ""; g.style.cssText = "left:0;bottom:calc(var(--u)*-3.25);width:calc(var(--u)*8 + 1px);height:calc(var(--u)*4.87);max-width:none"; } });
occKeys.forEach(k => { const o = add(cloths, OCC[k].x, 0), r = el("i", "seam", o.e); pic(o.e, "joint").style.filter = "drop-shadow(calc(var(--u)*.05) calc(var(--u)*.04) calc(var(--u)*.04) #3a08166b)"; });
for (const [k, px] of REAR) { const o = add(rear, px, 4.25, .88); pic(o.e, k); flames(o.e, k); }
function card(c, tag = "button") {
  const b = el(tag, "card"); b.dataset.mat = c.occ; if (tag === "button") { b.type = "button"; b.dataset.id = c.id; b.setAttribute("aria-label", `${c.name}, ${c.when}`); }
  const p = el("img", "plate", b); p.src = `assets/card-${c.occ === "other" ? "shower" : c.occ}.webp`; p.alt = ""; const i = el("img", "pic", b); i.src = `assets/her/${c.id}.webp`; i.alt = ""; i.loading = "lazy"; el("span", "veil", b); el("span", "name", b).textContent = c.name; return b;
}
const stops = []; let cutter;
TABLE.slice().forEach(([k, px, y, a]) => {
  const o = add(itemsBox, px, y); o.kind = k; o.z = Math.round((5 - y) * 10); o.e.style.zIndex = o.z; stops.push(o);
  if (k === "card") { const b = card(byId[a]); o.e.append(b); o.id = a; b.addEventListener("click", () => moved || open(a, b)); return; }
  if (k === "sign") { o.sign = true; pic(o.e, "sign", "-" + a); const h = el("h2", "sr", o.e); h.textContent = OCC[a].many; return; }
  if (k === "birthday") {
    const s = el("div", "stack", o.e), whole = pic(s, "birthday"), cut = pic(s, "birthday"); cut.src = "assets/cut-cake.webp";
    const sl = el("div", "slice", s), kn = el("img", "knife", s); kn.src = "assets/knife.webp"; kn.alt = ""; kn.style.cssText = `left:calc(var(--u)*${(DX * .95 - .3).toFixed(3)});bottom:calc(var(--u)*.3);width:calc(var(--u)*.6);height:calc(var(--u)*3.9)`; o.e.classList.add("cake"); cutter = { o, whole, cut, sl, kn, t: 0 }; hit(o, "Cut the birthday cake", 1.75, 2.9, openCut);
  } else pic(o.e, k);
  flames(o.e, k);
  if (k === "striped") { o.e.style.filter = "drop-shadow(calc(var(--u)*.12) calc(var(--u)*.05) calc(var(--u)*.09) #5a10205c)"; hit(o, "Stripes and sugar flowers", 1.6, 3.4, () => open("025", $("button", o.e))); }
  if (k === "empty") { hit(o, "Order a cake for this empty stand", 1.6, 1.4, () => go("order")); const t = card({ id: "", occ: "shower", name: "Reserved" }, "div"); t.remove(); }
});
function hit(o, label, w, h, fn) { const b = el("button", "hit", o.e); b.setAttribute("aria-label", label); b.style.cssText = `left:calc(var(--u)*${-w});bottom:calc(var(--u)*-.4);width:calc(var(--u)*${2 * w});height:calc(var(--u)*${h + .4})`; b.addEventListener("click", () => moved || fn()); }

// ---------- moving along it ----------
function size() {
  vw = innerWidth; vh = innerHeight; U = clamp(Math.min(vh / 8.15, vw / 3.55), 40, 150); document.documentElement.style.setProperty("--u", U + "px"); dirty = true;
}
function draw() {
  const span = vw / U / 2 / Math.min(1, zoom.k) + .5;
  for (const o of all) {
    const W = LOOP * o.f; let d = mod(o.x * o.f - x * o.f + W / 2, W) - W / 2;
    if (o.half > 8) { d = mod(o.x - x + 40, LOOP) - 40; }
    const k = o.f < 1 ? .82 : o.kind === "wedding" ? .93 : o.sign ? Math.min(1, vw / U / 4.75) : 1, on = Math.abs(d) < span + o.half; if (on !== o.on) { o.on = on; o.e.classList.toggle("off", !on); }
    o.e.style.transform = on ? `translate3d(${(d * U).toFixed(2)}px,${(-o.y * U).toFixed(2)}px,0)${k < 1 ? ` scale(${k.toFixed(3)})` : ""}` : `translate3d(${(d * U).toFixed(0)}px,${(-o.y * U).toFixed(0)}px,0)`;
  }
  cam.style.transform = `translate3d(${(zoom.x * U).toFixed(2)}px,${(zoom.y * U).toFixed(2)}px,0) scale(${zoom.k.toFixed(4)})`;
  const here = mod(x, LOOP), k = occKeys.find(k => here < OCC[k].x + OCC[k].w && here >= OCC[k].x) || "birthday";
  walls.forEach((w, i) => { w.style.backgroundPositionX = `${(-x * U * .45).toFixed(1)}px`; });
  if (k !== occ) { occ = k; body.dataset.occ = k; walls.forEach((w, i) => w.style.opacity = occKeys[i] === k ? 1 : 0); $$("#rail .pill").forEach(p => p.setAttribute("aria-pressed", p.dataset.k === k)); }
}
function frame(t) {
  const dt = Math.min(.05, (t - last) / 1000 || .016); last = t;
  if (goal) { goal.p = Math.min(1, goal.p + dt / goal.d); const e = 1 - Math.pow(1 - goal.p, 3.2); x = goal.a + (goal.b - goal.a) * e; dirty = true; if (goal.p >= 1) goal = null; }
  else if (Math.abs(vel) > .01 && !held) { x += vel * dt; vel *= Math.exp(-3.4 * dt); dirty = true; }
  if (zoomTo) { zoomTo.p = Math.min(1, zoomTo.p + dt / zoomTo.d); const q = zoomTo.p, e = q * q * (3 - 2 * q); for (const k of ["k", "x", "y"]) zoom[k] = zoomTo.a[k] + (zoomTo.b[k] - zoomTo.a[k]) * e; dirty = true; if (q >= 1) zoomTo = null; }
  if (cutTo) { cutTo.p = Math.min(1, cutTo.p + dt / cutTo.d); const q = cutTo.p, e = q < .5 ? 4 * q * q * q : 1 - Math.pow(-2 * q + 2, 3) / 2; setCut(cutTo.a + (cutTo.b - cutTo.a) * e); if (q >= 1) cutTo = null; }
  if (dirty) { dirty = false; draw(); }
  requestAnimationFrame(frame);
}
let zoomTo = null, cutTo = null;
function glide(px, d = 1) { const b = x + near(px, x); vel = 0; if (calm.matches) { goal = null; x = b; dirty = true; return; } goal = { a: x, b, p: 0, d: d * clamp(.55 + Math.abs(b - x) * .05, .55, 1.9) }; }
function zoomIn(b, d = 1) { if (calm.matches) { zoom = { ...b }; dirty = true; return; } zoomTo = { a: { ...zoom }, b, p: 0, d }; }
function step(dir) {
  const from = goal ? goal.b : x, min = Math.max(1, vw / U * .30), ahead = stops.map(s => near(s.x, from) * dir).filter(d => d > min).sort((a, b) => a - b)[0]; glide(from + dir * ahead, .9);
}
$("#prev").onclick = () => step(-1); $("#next").onclick = () => step(1);
const railPills = $("#rail .pills"); occKeys.forEach(k => { const b = el("button", "pill", railPills); b.type = "button"; b.textContent = OCC[k].name; b.dataset.k = k; b.onclick = () => glide(OCC[k].x + lead(k)); });
const lead = (k = "birthday") => vw / U > 9 ? 5.4 : stops.filter(s => !s.sign && s.x > OCC[k].x)[0].x - OCC[k].x;      // a narrow window opens on the cake

addEventListener("wheel", e => { if (view !== "table" || e.ctrlKey) return; e.preventDefault(); goal = null; const d = (Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY) * (e.deltaMode ? 30 : 1); if (calm.matches) { x += d / U; dirty = true; } else vel = clamp(vel + d / U * 3.4, -26, 26); }, { passive: false });
let held = null, moved = false;
stage.addEventListener("pointerdown", e => { if (e.button) return; moved = false; if (view === "cut") { held = { id: e.pointerId, x: e.clientX, t: cutter.t, cut: true }; stage.setPointerCapture?.(e.pointerId); return; } if (view !== "table") return; held = { id: e.pointerId, x: e.clientX, y: e.clientY, w: x, px: e.clientX, pt: performance.now(), v: 0 }; vel = 0; goal = null; });
addEventListener("pointermove", e => {
  if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x;
  if (held.cut) { cutTo = null; if (Math.abs(dx) > 4) moved = true; setCut(clamp(held.t + dx / (U * zoom.k * 1.8), 0, 1)); return; }
  if (!moved && Math.abs(dx) > 7) { moved = true; stage.classList.add("drag"); try { stage.setPointerCapture(e.pointerId); } catch {} } if (!moved) return;
  x = held.w - dx / U; dirty = true; const n = performance.now(); held.v = .7 * held.v + .3 * (-(e.clientX - held.px) / U / Math.max(.004, (n - held.pt) / 1000)); held.px = e.clientX; held.pt = n;
});
const drop = e => { if (!held || e.pointerId !== held.id) return; if (!held.cut && moved && !calm.matches && performance.now() - held.pt < 80) vel = clamp(held.v, -22, 22); held = null; stage.classList.remove("drag"); setTimeout(() => moved = false, 0); };
addEventListener("pointerup", drop); addEventListener("pointercancel", drop);
stage.addEventListener("dragstart", e => e.preventDefault());
itemsBox.addEventListener("focusin", e => { if (!e.target.matches(":focus-visible")) return; const o = all.find(o => o.e.contains(e.target)); if (o && view === "table") glide(o.x, .7); stage.scrollLeft = 0; });
addEventListener("keydown", e => {
  if (e.key === "Escape") { back(); return; } if (view !== "table" || e.target.matches("input,select,textarea") || e.altKey || e.metaKey || e.ctrlKey) return;
  if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); step(1); } else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); step(-1); } else if (e.key === "Home") { glide(lead()); }
});

// ---------- the cut ----------
(function () { const c = cutter; if (!c) return; c.sl.style.cssText = `left:calc(var(--u)*${DX * PV - 1.25});bottom:calc(var(--u)*${DY * PV * SIN - .62});width:calc(var(--u)*2.5);height:calc(var(--u)*3.57);background:url(assets/slices.webp) 0 0/800% 100% no-repeat;opacity:0`; c.cut.style.opacity = 0; })();
function setCut(t) {
  const c = cutter; c.t = t; const on = clamp(t / .05, 0, 1); c.whole.style.opacity = 1 - on; c.cut.style.opacity = t > 0 ? 1 : 0; c.sl.style.opacity = t > 0 ? 1 : 0;
  const s = t * t * (3 - 2 * t), out = 1.55 * s, lift = .16 * Math.sin(Math.PI * Math.min(1, t * 1.02)), turn = clamp((t - .28) / .72, 0, 1), n = Math.round(turn * turn * (3 - 2 * turn) * 7), wide = vw / U > 9 ? .55 : -.05;
  c.sl.style.transform = `translate(${((DX * out + wide * turn) * U).toFixed(1)}px,${(-(DY * out * SIN + lift * COS) * U).toFixed(1)}px)`; c.sl.style.backgroundPositionX = `${n / 7 * 100}%`;
  const kd = clamp(t / .2, 0, 1), ku = clamp((t - .24) / .2, 0, 1); c.kn.style.opacity = t <= 0 || t >= .46 ? 0 : Math.min(1, t * 40, (.46 - t) * 12); c.kn.style.transform = `translateY(${((-1.7 * (1 - kd * kd) + .8 * kd - 2.4 * ku * ku) * U).toFixed(1)}px) rotate(${(3 * (1 - kd)).toFixed(2)}deg)`;
  $("#cut").value = Math.round(t * 100); $("#docut").textContent = t > .5 ? "Put the slice back" : "Cut the cake";
}
function openCut() {
  if (view === "cut") return; view = "cut"; body.classList.add("away", "cutting"); $("#cutter").hidden = false; glide(cutter.o.x); const wide = vw / U > 9, tall = (vh * .5 - 150) / U; zoomIn(wide ? { k: 1.24, x: -2.3, y: .35 } : { k: clamp(tall / 3.3, .5, 1), x: -.12, y: -.95 }, .9);
  $("#docut").focus({ preventScroll: true }); if (!calm.matches) setTimeout(() => view === "cut" && cutter.t === 0 && !held && cutBy(.1), 950);
}
const cutBy = b => { if (calm.matches) return setCut(b); cutTo = { a: cutter.t, b, p: 0, d: .35 + Math.abs(b - cutter.t) * 2 }; };
$("#docut").onclick = () => cutBy(cutter.t > .5 ? 0 : 1); $("#cut").oninput = e => { cutTo = null; setCut(e.target.value / 100); };

// ---------- gallery ----------
const grid = $("#grid"), rows = CAKES.map(c => { const li = el("li", "", grid), b = card(c); li.append(b); b.addEventListener("click", () => open(c.id, b)); return { c, li }; });
const filters = [["all", "All cakes"], ...occKeys.map(k => [k, OCC[k].name]), ["other", "Other"]], gp = $("#gallery .pills"); let filter = "all";
filters.forEach(([k, n]) => { const b = el("button", "pill", gp); b.type = "button"; b.textContent = n; b.dataset.k = k; b.setAttribute("aria-pressed", k === "all"); b.onclick = () => sift(k); });
function sift(k) {
  if (k === filter) return; filter = k; $$(".pill", gp).forEach(b => b.setAttribute("aria-pressed", b.dataset.k === k)); const was = new Map(rows.filter(r => !r.li.hidden).map(r => [r, r.li.getBoundingClientRect()]));
  rows.forEach(r => r.li.hidden = !(k === "all" || r.c.occ === k)); const n = rows.filter(r => !r.li.hidden).length; $("#count").textContent = `${n} ${n === 1 ? "cake" : "cakes"} shown`;
  rows.forEach((r, i) => { if (r.li.hidden) return; r.li.getAnimations().forEach(a => a.cancel()); const b = r.li.getBoundingClientRect(), a = was.get(r); if (b.top > vh * 1.4 && (!a || a.top > vh * 1.4)) return;
    if (calm.matches) return r.li.animate([{ opacity: 0 }, { opacity: 1 }], 200);
    if (a) r.li.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px)` }, { transform: "none" }], { duration: 380, easing: "cubic-bezier(.3,.9,.3,1.04)" }); else r.li.animate([{ transform: "translateY(26px) scale(.7) rotate(-3deg)", opacity: 0 }, { transform: "none", opacity: 1 }], { duration: 360, easing: "cubic-bezier(.2,.9,.3,1.15)" }); });
}

// ---------- views ----------
const navs = () => $$("#top nav button").forEach(b => b.dataset.go === (view === "gallery" || view === "order" ? view : "table") ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"));
let busy = null;
function tip3(sheet, inn) {               // the table top tips up to face you, hinged on its front edge
  const f = calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ transform: `perspective(1500px) translateY(${-U * 2.7}px) rotateX(76deg)`, opacity: 0 }, { opacity: 1, offset: .22 }, { transform: "perspective(1500px) translateY(0) rotateX(-3deg)", offset: .82 }, { transform: "none", opacity: 1 }];
  busy?.finish(); busy = sheet.animate(inn ? f : f.slice().reverse().map(k => ({ ...k, offset: undefined })), { duration: calm.matches ? 180 : inn ? 760 : 460, easing: "cubic-bezier(.4,.05,.2,1)" }); return busy.finished.catch(() => {});
}
async function go(v) {
  if (v === view) { if (v === "table") glide(lead()); return; }
  if (!$("#detail").hidden) shut(); if (view === "cut") endCut();
  const from = view; view = v; navs(); body.classList.toggle("away", v !== "table"); vel = 0;
  if (from === "gallery" || from === "order") { const s = $("#" + from); if (v === "table") { await tip3(s, false); } s.hidden = true; }
  if (v === "gallery" || v === "order") { const s = $("#" + v); s.hidden = false; s.scrollTop = 0; if (v === "order") invite(); if (!calm.matches) zoomIn({ k: 1.12, x: 0, y: .5 }, .6); tip3(s, true); $("h2", s).focus({ preventScroll: true }); }
  else zoomIn({ k: 1, x: 0, y: 0 }, .5);
}
function endCut() { $("#cutter").hidden = true; cutBy(0); zoomIn({ k: 1, x: 0, y: 0 }, .7); view = "table"; body.classList.remove("away", "cutting"); $("button", cutter.o.e).focus({ preventScroll: true }); }
function back() { if (!$("#detail").hidden) return shut(); if (view === "cut") return endCut(); if (view !== "table") go("table"); }
$$("[data-go]").forEach(b => b.onclick = () => go(b.dataset.go)); document.addEventListener("click", e => { if (e.target.closest("[data-close]")) back(); });

// ---------- one cake ----------
let opened = null; const detail = $("#detail"), big = $(".big", detail); el("span", "veil", big); el("span", "name", big);
function fly(from, inn) {
  if (calm.matches || !from) return big.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, direction: inn ? "normal" : "reverse" }).finished;
  const a = from.getBoundingClientRect(), b = big.getBoundingClientRect(), k = a.width / b.width; big.style.transformOrigin = "0 0";
  const s = { transform: `translate(${a.left - b.left}px,${a.top - b.top}px) scale(${k})` }, m = { transform: `translate(${(a.left - b.left) * .35}px,${(a.top - b.top) * .35 - 50}px) scale(${1 + (k - 1) * .3}) rotate(-2.5deg)` };
  return big.animate(inn ? [s, m, { transform: "none" }] : [{ transform: "none" }, s], { duration: inn ? 620 : 340, easing: "cubic-bezier(.3,.7,.25,1)" }).finished;
}
function open(id, src) {
  const c = byId[id]; opened = { id, src }; big.dataset.mat = c.occ; $(".plate", big).src = ($(".plate", src) || { src: `assets/card-${c.occ}.webp` }).src; $(".pic", big).src = `assets/her/${id}.webp`; $(".pic", big).alt = `Photograph of the ${c.name} cake`; $(".name", big).textContent = c.name;
  $("#dh").textContent = c.name; $(".occ", detail).textContent = c.when; $(".txt", detail).textContent = c.text; detail.hidden = false; detail.scrollTop = 0; src.style.opacity = 0; vel = 0; fly(src, true); for (const e of [$("main"), $("#gallery"), $("#top")]) e.inert = true; $("#dh").focus({ preventScroll: true });
}
async function shut() {
  if (!opened) return; const { src } = opened; opened = null; detail.style.pointerEvents = "none"; const s = $(".slab", detail).animate([{ opacity: 1 }, { opacity: 0, transform: "translateY(30px)" }], { duration: 200, fill: "forwards" }); await fly(src, false).catch(() => {});
  detail.hidden = true; s.cancel(); detail.style.pointerEvents = ""; src.style.opacity = ""; for (const e of [$("main"), $("#gallery"), $("#top")]) e.inert = false; src.focus({ preventScroll: true });
}
detail.addEventListener("click", e => { if (e.target === detail) shut(); });
$("#like").onclick = async () => { const id = opened.id; await shut(); form.like.value = id; const o = byId[id].occ; const r = $$("[name=occ]", form).find(r => r.value === o); if (r) r.checked = true; go("order"); };

// ---------- the invitation ----------
const form = $("#order form"), rad = $(".radios", form); occKeys.forEach((k, i) => { const l = el("label", "pill", rad), r = el("input", "", l); r.type = "radio"; r.name = "occ"; r.value = k; r.checked = !i; l.append(OCC[k].name); });
form.like.append(new Option("A new idea", "")); CAKES.forEach(c => form.like.append(new Option(c.name, c.id)));
function invite() {
  const k = form.occ.value, n = +form.guests.value, d = form.date.value && new Date(form.date.value + "T12:00"), like = byId[form.like.value]; const a = `A ${OCC[k].name.toLowerCase()} cake`;
  $("#line").textContent = a + (n > 0 ? ` for ${n} ${n === 1 ? "guest" : "guests"}` : "") + (d && !isNaN(d) ? ` on ${d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}` : "") + (like ? `, based on ${like.name}` : "") + ".";
}
form.addEventListener("input", invite);
form.addEventListener("submit", e => { e.preventDefault(); invite(); $("#line").animate(calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: calm.matches ? 200 : 900, easing: "cubic-bezier(.4,0,.3,1)" }); $("#order").scrollTo({ top: 0, behavior: calm.matches ? "auto" : "smooth" }); $("#sent").textContent = "The invitation is iced. Ordering opens later, so it hasn’t been sent or saved."; });

// ---------- arrival ----------
size(); addEventListener("resize", size); requestAnimationFrame(frame);
x = calm.matches ? lead() : lead() - 7; setTimeout(() => { body.classList.remove("loading"); glide(lead(), 1.5); }, 120);
window.__go = (px, v) => { goal = zoomTo = null; vel = 0; if (px != null) x = px; dirty = true; if (v) go(v); }; window.__cut = t => { openCut(); setTimeout(() => { cutTo = null; setCut(t); }, 1100); };
})();
