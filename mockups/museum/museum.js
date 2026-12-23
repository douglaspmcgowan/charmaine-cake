(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const el = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; if (p) p.append(e); return e; };
const calm = matchMedia("(prefers-reduced-motion: reduce)"), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, soft = t => t * t * (3 - 2 * t);
const body = document.body, stage = $("#stage"), hits = $("#hits"), label = $("#label"), byId = Object.fromEntries(CAKES.map(c => [c.id, c])), occKeys = Object.keys(OCC);

// ---------- the building, in the units src/museum.py was rendered in ----------
const W2 = 5.8, D = 11, P = 11.8, HT = 6.5, DOOR = 1.35, SPRING = 2.75, EYE = 2.1, TANH = .8, CAMS = [-3.4, 3.8], FRAMES = [-4.85, -3.12, 3.12, 4.85], FZ = 2.86;
const SHOT = { x0: -1.45, x1: 1.45, z0: -.8, z1: 4.35 }, ROPE = { x0: -1.5, x1: 1.5, z0: -.25, z1: 1.28 }, FRAME = { x0: -.92, x1: .92, z0: -1.04, z1: 1.04 };
const TONE = { foyer: [241, 223, 189], birthday: [226, 170, 62], christening: [140, 178, 208], wedding: [170, 192, 145], shower: [182, 155, 210], order: [84, 46, 28] };
const stops = [];
ROOMS.forEach((r, i) => {
  r.i = i; if (!r.shows) r.shows = [[r.side * 2.75, 5.4]]; const add = o => { o.i = stops.length; o.room = i; stops.push(o); return o; };
  if (r.key === "order") { r.stop = add({ kind: "order" }); return; }
  r.stop = add({ kind: "room" }); if (!r.piece) return;
  add({ kind: "piece" }); const spots = r.side < 0 ? [0, 1, 2, 3] : [3, 2, 1, 0], used = r.hang.length === 2 ? [spots[1], spots[2]] : spots;
  r.frames = r.hang.map((id, n) => { const o = add({ kind: "frame", id, x: FRAMES[used[n]] }); if (id) byId[id].stop = o; return o; });
});
const VASE = ROOMS[1], S0 = 26 * Math.PI / 180, DN = [Math.sin(S0), -Math.cos(S0)];

// ---------- pictures ----------
let budget = 3; const cv = $("#gl"), gl = cv.getContext("webgl2", { alpha: false, antialias: false, powerPreference: "high-performance" }), T = {};
if (!gl) body.classList.add("nogl");
function tex(name, tone) {
  const t = T[name] = { ok: false, name }, i = t.img = new Image(); i.decoding = "async"; t.done = new Promise(r => { const ok = () => { t.ok = true; dirty = true; r(); }; i.onload = () => i.decode().then(ok, ok); i.onerror = r; });
  if (gl) { t.id = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t.id); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(tone ? [...tone, 255] : [0, 0, 0, 0])); t.size = 1; }
  i.src = `assets/${name}.webp`; return t;
}
function bind(name, unit = 0) {
  const t = T[name]; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t.id);
  if (t.ok && !t.up && !budget) dirty = true; else if (t.ok && !t.up) { budget--; t.up = true; gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, t.img); gl.generateMipmap(gl.TEXTURE_2D); t.size = t.img.naturalWidth;
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
  if (!t.up) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); }
  return t;
}

// ---------- drawing: each picture is thrown back onto the box it was taken in ----------
const HEAD = `#version 300 es
precision highp float; uniform vec3 uCam; uniform vec4 uLens; uniform float uY; `;
const VERT = HEAD + `in vec3 a; in vec2 b; out vec3 p; out vec2 q;
void main(){ p=a; q=b; float d=a.y+uY-uCam.y; gl_Position=vec4(((a.x-uCam.x)-uLens.x*d)/uLens.z, ((a.z-uCam.z)-uLens.y*d)/uLens.w, (d*80.05-8.)/79.95, d); }`;
const LIGHT = `in vec3 p; in vec2 q; out vec4 o; uniform vec4 uSpot; uniform vec2 uAmb; uniform float uBlur;
float lit(vec3 p){ vec3 v=(p-uSpot.xyz)*vec3(1.,1.,.62); return uAmb.y*(1.-smoothstep(.42,1.3,length(v)/uSpot.w)); }
vec3 shade(vec3 c,vec3 p){ return c*mix(uAmb.x*mix(vec3(1.0,.88,.84),vec3(1.),smoothstep(.6,1.,uAmb.x)),vec3(1.06,1.045,1.0),lit(p)); }
vec4 tap(sampler2D s,vec2 u){ if(uBlur<.05) return texture(s,u); vec2 e=uBlur*vec2(.0022); return .25*texture(s,u,uBlur)+.1875*(texture(s,u+e,uBlur)+texture(s,u-e,uBlur)+texture(s,u+vec2(e.x,-e.y),uBlur)+texture(s,u+vec2(-e.x,e.y),uBlur)); }
`;
const SHELL = HEAD + LIGHT + `uniform sampler2D s0,s1; uniform float uMix;
vec3 at(float y){ float d=p.y-y; vec2 t=(p.xz-vec2(0.,${EYE.toFixed(2)}))/max(d,.01)/${TANH.toFixed(2)}; vec2 e=1.-abs(t); return vec3(.5+.5*t.x,.5-.5*t.y,d<.1?0.:smoothstep(.0,.10,min(e.x,e.y))); }
void main(){ vec3 a=at(${CAMS[0].toFixed(1)}), b=at(${CAMS[1].toFixed(1)}); float w=uMix*b.z; if(a.z<=0.) w=b.z>0.?1.:w; vec4 c=mix(tap(s0,clamp(a.xy,.001,.999)),tap(s1,clamp(b.xy,.001,.999)),w); o=vec4(shade(c.rgb,p),c.a); }`;
const CARD = HEAD + LIGHT + `uniform sampler2D s0; uniform vec2 uFade; void main(){ vec4 c=tap(s0,q); c.rgb=uFade.y>.5?c.rgb*mix(uAmb.x,1.,lit(p)):shade(c.rgb,p); o=c*uFade.x; }`;
let prog = {}, room, card, cam;
function program(vs, fs) {
  const p = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(k); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
  gl.bindAttribLocation(p, 0, "a"); gl.bindAttribLocation(p, 1, "b"); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u };
}
function boxMesh() {
  const v = [], quad = (a, b, c, d) => v.push(...a, ...b, ...c, ...a, ...c, ...d), B = D + .8, F = D - .04, Y0 = -4.2;
  const arc = []; for (let i = 0; i <= 28; i++) { const t = Math.PI * (1 - i / 28); arc.push([DOOR * Math.cos(t), SPRING + DOOR * Math.sin(t)]); }
  const ring = [[-DOOR, 0], ...arc, [DOOR, 0]]; for (let i = 0; i < ring.length - 1; i++) { const [x, z] = ring[i], [X, Z] = ring[i + 1]; quad([x, F, z], [X, F, Z], [X, B, Z], [x, B, z]); }
  quad([-DOOR, F, 0], [DOOR, F, 0], [DOOR, B, 0], [-DOOR, B, 0]); quad([-W2, Y0, 0], [W2, Y0, 0], [W2, F, 0], [-W2, F, 0]); quad([-W2, Y0, HT], [W2, Y0, HT], [W2, F, HT], [-W2, F, HT]); quad([-W2, Y0, 0], [-W2, F, 0], [-W2, F, HT], [-W2, Y0, HT]); quad([W2, Y0, 0], [W2, F, 0], [W2, F, HT], [W2, Y0, HT]);
  quad([-W2, F, 0], [-DOOR, F, 0], [-DOOR, F, HT], [-W2, F, HT]); quad([DOOR, F, 0], [W2, F, 0], [W2, F, HT], [DOOR, F, HT]); for (let i = 0; i < 28; i++) quad([arc[i][0], F, arc[i][1]], [arc[i + 1][0], F, arc[i + 1][1]], [arc[i + 1][0], F, HT], [arc[i][0], F, HT]);
  quad([-DOOR, B, 0], [DOOR, B, 0], [DOOR, B, SPRING + DOOR], [-DOOR, B, SPRING + DOOR]);        // the last room has no way out
  return new Float32Array(v);
}
function setup() {
  prog.shell = program(VERT, SHELL); prog.card = program(VERT, CARD); const mesh = boxMesh(); room = { vao: gl.createVertexArray(), n: mesh.length / 3 - 6 }; gl.bindVertexArray(room.vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, mesh, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
  card = { vao: gl.createVertexArray(), buf: gl.createBuffer(), d: new Float32Array(20) }; gl.bindVertexArray(card.vao); gl.bindBuffer(gl.ARRAY_BUFFER, card.buf); gl.bufferData(gl.ARRAY_BUFFER, 80, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}
function common(u, i) { const s = cam.spot; gl.uniform3f(u.uCam, cam.x, cam.Y, cam.z); gl.uniform4f(u.uLens, cam.sx, cam.sy, view.th, view.tv); gl.uniform1f(u.uY, i * P); gl.uniform4f(u.uSpot, s[0], s[1] - i * P, s[2], s[3]); gl.uniform2f(u.uAmb, cam.amb, cam.str); }
function sprite(name, i, x, y, z, b, o = {}) {
  const d = y + i * P - cam.Y; if (d < .2) return; const fade = clamp((d - .35) / 1.1, 0, 1) * (o.a ?? 1); if (fade <= 0) return;
  const { p, u } = prog.card; gl.useProgram(p); bind(name); gl.uniform1i(u.s0, 0); common(u, i); gl.uniform1f(u.uBlur, o.blur || 0); gl.uniform2f(u.uFade, fade, o.photo ? 1 : 0); const k = o.k || 1, m = o.flip ? -1 : 1, x0 = x + b.x0 * k * m, x1 = x + b.x1 * k * m, z0 = z + b.z0 * k, z1 = z + b.z1 * k, [u0, v0, u1, v1] = o.uv || [0, 0, 1, 1];
  card.d.set([x0, y, z0, u0, v1, x1, y, z0, u1, v1, x0, y, z1, u0, v0, x1, y, z1, u1, v0]); gl.bindVertexArray(card.vao); gl.bindBuffer(gl.ARRAY_BUFFER, card.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, card.d); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
function drawRoom(i) {
  const r = ROOMS[i], { p, u } = prog.shell, near = cam.Y - i * P, bl = cam.blur * (near > -2.5 && near < D ? 1 : 1.2);
  gl.useProgram(p); bind(`room-${r.key}-0`, 0); if (near > -7) bind(`room-${r.key}-1`, 1); else gl.activeTexture(gl.TEXTURE1), gl.bindTexture(gl.TEXTURE_2D, T[`room-${r.key}-0`].id); gl.uniform1i(u.s0, 0); gl.uniform1i(u.s1, 1); const ready = T[`room-${r.key}-1`].up; gl.uniform1f(u.uMix, ready ? soft(clamp((near + 1.2) / 4.2, 0, 1)) : 0); gl.uniform1f(u.uBlur, bl); common(u, i); gl.bindVertexArray(room.vao); gl.drawArrays(gl.TRIANGLES, 0, room.n + (r.key === "order" ? 6 : 0));
  if (r.frames) for (const x of FRAMES) sprite(`frame-${r.key}`, i, x, D - .12, FZ, FRAME, { blur: cam.blur });
  for (const f of r.frames || []) { if (f.id) { const t = T["her/" + f.id], w = t.img.naturalWidth || 1, h = t.img.naturalHeight || 1, q = .545 / Math.max(w, h); sprite("her/" + f.id, i, f.x, D - .13, FZ, { x0: -w * q, x1: w * q, z0: -h * q, z1: h * q }, { photo: 1, blur: cam.blur }); } }
  if (r.frames) for (const s of [-1, 1]) sprite("rope", i, s * 3.98, D - 1.5, 0, ROPE, { k: 1.26, blur: cam.blur });
  for (const [n, [x, y]] of r.shows.entries()) {
    if (r === VASE && cut.t > 0) drawCut(i, x, y);
    else if (r.key === "order") { if (!order.from && order.p < 1 || !order.to) sprite("cake-order", i, x, y, 0, SHOT, { a: order.to ? 1 - order.p : 1 }); if (order.from) sprite("cake-" + order.from, i, x, y, 0, SHOT, { a: 1 - order.p }); if (order.to) sprite("cake-" + order.to, i, x, y, 0, SHOT, { a: order.p }); }
    else sprite("cake-" + r.key, i, x, y, 0, SHOT, { flip: n % 2 });
    if (r.key !== "foyer") sprite("rope", i, x, y - 1.55, 0, ROPE, { a: 1 - clamp(cut.zoom * 2, 0, 1) });
  }
}
// The slice is eight pictures of it turning; between them the picture itself keeps sliding, so it never jumps.
const cut = { t: 0, zoom: 0 };
function drawCut(i, x, y) {
  const t = cut.t, s = soft(t), n = Math.round(s * 7), u = n / 7, dx = (s - u) * .7 * DN[0] + .42 * s, dz = (s - u) * DN[1] * .1, cx = DN[0] * (.5 + .7 * u);
  sprite("cake-birthday", i, x, y, 0, SHOT, { a: t < .04 ? 1 : 0 }); if (t >= .04) sprite("urn-cut", i, x, y, 0, SHOT);
  if (t >= .04) sprite("urn-slices", i, x + cx + dx, y, dz, { x0: -.85, x1: 1.25, z0: .70, z1: 4.80 }, { uv: [n % 4 / 4, (n >> 2) / 2, (n % 4 + 1) / 4, ((n >> 2) + 1) / 2] });
  const kd = clamp(t / .2, 0, 1), ku = clamp((t - .22) / .2, 0, 1), a = t <= 0 || t >= .44 ? 0 : Math.min(1, t * 30, (.44 - t) * 12); if (a > 0) sprite("knife", i, x + DN[0] * .62, y - .02, 1.15 + 1.5 * (1 - kd * kd) - .6 * kd + 2.3 * ku * ku + .55, { x0: -.27, x1: .27, z0: 0, z1: 3.3 }, { a });
}

// ---------- where to stand ----------
const view = { w: 0, h: 0, tv: .4, th: .64, tall: false }; let poses = [], segs = [];
function stand(tx, Y, tz, d, ax, ay, z) { const nx = ax * 2 - 1, ny = 1 - ay * 2; return { x: tx, Y: Y - d, z, sx: -nx * view.th, sy: (tz - z) / d - ny * view.tv }; }
function pose(s, close) {
  const r = ROOMS[s.room], Y = s.room * P, k = view.h / 2 / view.tv, tall = view.tall;
  if (s.kind === "room") return { x: 0, Y: Y + (s.room ? -1.9 : -.7), z: 2.1, sx: 0, sy: tall ? -.13 : .035, amb: 1, str: 0, spot: [0, Y + 6, 2, 3], blur: 0 };
  if (s.kind === "frame") { const w = Math.min(228, view.w * .47, view.h * .29), d = Math.max(2.5, k * 1.1 / w); return { ...stand(s.x, Y + D, FZ, d, tall ? .5 : .30, tall ? .355 : .50, FZ - .15), amb: .56, str: 1, spot: [s.x, Y + D - .1, FZ, 1.35], blur: 0 }; }
  const [x, y] = r.shows[0], top = tall ? 124 : 138, room_ = view.h * (tall ? (s.kind === "order" ? .56 : .60) : .97) - top, u = Math.min(room_ / 3.4, view.w * (tall ? .84 : .42) / 2.6), d = clamp(k / u, close ? 3.9 : 4.6, 6.2), z = 2.35, px = k / d;
  return { ...stand(x, Y + y, r.top || 4.33, d, tall ? .5 : close ? .27 : .29, (top + 14) / view.h, z), amb: .58, str: 1, spot: [x, Y + y, 2.5, 2.5], blur: 1.1 };
}
function path(a, ra, b, rb) {
  const pts = [[a.x, a.Y]]; const dir = Math.sign(rb - ra); for (let r = ra; r !== rb; r += dir) { const g = (dir > 0 ? r + 1 : r) * P; pts.push(...(dir > 0 ? [[0, g - 2.6], [0, g - .3]] : [[0, g - .3], [0, g - 2.6]])); }
  pts.push([b.x, b.Y]); const q = pts.filter((p, i) => !i || i === pts.length - 1 || ((p[1] - a.Y) * (b.Y - p[1]) > .3)), c = [q[0], ...q, q[q.length - 1]], out = [];
  for (let i = 1; i < c.length - 2; i++) for (let j = 0; j < 24; j++) { const t = j / 24, [A, B, C, E] = [c[i - 1], c[i], c[i + 1], c[i + 2]]; out.push([0, 1].map(k => .5 * (2 * B[k] + (C[k] - A[k]) * t + (2 * A[k] - 5 * B[k] + 4 * C[k] - E[k]) * t * t + (3 * B[k] - A[k] - 3 * C[k] + E[k]) * t ** 3))); }
  out.push(q[q.length - 1]); const L = [0]; for (let i = 1; i < out.length; i++) L.push(L[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]) + 1e-5); return { a, b, ra, rb, out, L, len: L[L.length - 1] };
}
function along(s, t) {
  t = clamp(t, 0, 1); const v = t * s.len; let i = s.L.findIndex(l => l >= v); if (i < 1) i = 1; const f = (v - s.L[i - 1]) / (s.L[i] - s.L[i - 1]), [p, q] = [s.out[i - 1], s.out[i]], { a, b } = s, far = Math.abs(s.b.spot[1] - s.a.spot[1]) > 9 || !a.str || !b.str, e = soft(t);
  const o = { x: mix(p[0], q[0], f), Y: mix(p[1], q[1], f) }; for (const k of ["z", "sx", "sy", "amb", "blur"]) o[k] = mix(a[k], b[k], e);
  if (s.len > P) o.amb = Math.max(o.amb, Math.min(1, Math.min(t, 1 - t) * 5)), o.blur *= Math.abs(2 * t - 1); o.str = far ? (t < .5 ? a.str * (1 - t * 2) : b.str * (t * 2 - 1)) : mix(a.str, b.str, e); const S = far ? (t < .5 ? a.spot : b.spot) : a.spot.map((v, k) => mix(v, b.spot[k], e)); o.spot = S; return o;
}
let U = 0, aim = 0, trip = null, dirty = true, state = "walk", now = stops[0], last = 0, shown = -1, wheelAt = 0, held = null, moved = false;
const poseAt = u => { const i = clamp(Math.floor(u), 0, stops.length - 2); return along(segs[i], u - i); };
function size() {
  const v = view; v.w = innerWidth; v.h = innerHeight; v.tall = v.w <= 720 || v.w / v.h < .9; const a = v.w / v.h; v.tv = clamp(.4 + (1 / a - .625) * .208, .35, .74); v.th = v.tv * a; const r = Math.min(2, devicePixelRatio || 1); cv.width = Math.round(v.w * r); cv.height = Math.round(v.h * r);
  poses = stops.map(s => pose(s)); segs = poses.slice(1).map((b, i) => path(poses[i], stops[i].room, b, stops[i + 1].room)); if (trip) { trip = null; U = aim; } if (cut.on) cut.near = pose(stops[2], true); dirty = true;
}
function project(x, Y, z) { const d = Y - cam.Y; return d < .3 ? null : [((x - cam.x) / d - cam.sx) / view.th * view.w / 2 + view.w / 2, view.h / 2 - ((z - cam.z) / d - cam.sy) / view.tv * view.h / 2, view.h / 2 / view.tv / d]; }

// ---------- things to press inside the rooms ----------
const targets = [];
stops.forEach(s => { const r = ROOMS[s.room]; if (s.kind === "room" || s.kind === "order") return; const c = byId[s.id], b = el("button", "", hits); b.type = "button"; b.setAttribute("aria-label", s.kind === "piece" ? `${r.piece[0]}, on the plinth` : c ? `${c.name}, ${c.when}` : "Empty frame"); b.onclick = () => { if (moved) return; if (now === s && !trip) { if (r === VASE && s.kind === "piece") openCut(); return; } go(s.i); };
  targets.push({ b, room: s.room, x: s.kind === "piece" ? r.shows[0][0] : s.x, Y: s.room * P + (s.kind === "piece" ? r.shows[0][1] : D), z: s.kind === "piece" ? 2.1 : FZ, w: s.kind === "piece" ? 2.1 : 1.62, h: s.kind === "piece" ? 4 : 1.86 }); b.addEventListener("focus", () => b.matches(":focus-visible") && now !== s && !trip && go(s.i)); });
ROOMS.slice(0, -1).forEach((r, i) => { const b = el("button", "", hits); b.type = "button"; b.setAttribute("aria-label", `Walk through to ${ROOMS[i + 1].name}`); b.onclick = () => moved || go(ROOMS[i + 1].stop.i); targets.push({ b, room: i, x: 0, Y: i * P + D, z: 2, w: 2.7, h: 4 }); });
const flames = [[-.17, -.03, 0], [-.03, .13, 1], [.17, .17, 0]].map(([x, y, k]) => { const f = el("i", "flame", hits); return { f, x: VASE.shows[0][0] + x, Y: P + VASE.shows[0][1] + y, z: 1.22 + 2.46 + .46 + .04 * k + .085 }; });
function place() {
  for (const t of targets) { const q = t.room === now.room && project(t.x, t.Y, t.z), on = !!q && !cut.on; if (on !== t.on) { t.on = on; t.b.style.display = on ? "" : "none"; } if (on) { const w = t.w * q[2], h = t.h * q[2]; t.b.style.width = w.toFixed(0) + "px"; t.b.style.height = h.toFixed(0) + "px"; t.b.style.transform = `translate(${(q[0] - w / 2).toFixed(1)}px,${(q[1] - h / 2).toFixed(1)}px)`; } }
  for (const f of flames) { const q = cam.Y > P - 2 && project(f.x, f.Y, f.z), on = !!q && f.Y - cam.Y > .8 && f.Y - cam.Y < 12; f.f.style.display = on ? "" : "none"; if (on) { f.f.style.fontSize = q[2] + "px"; f.f.style.transform = `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px)`; } }
}

// ---------- the walk ----------
function draw() {
  budget = 3;
  cam = trip?.seg ? along(trip.seg, trip.e) : poseAt(U); if (cut.zoom > 0) { const e = soft(cut.zoom); for (const k of ["x", "Y", "z", "sx", "sy"]) cam[k] = mix(cam[k], cut.near[k], e); }
  if (sway.x || sway.y) { cam.x += sway.x * .16; cam.sx += sway.x * .012; cam.z += sway.y * .05; }
  if (gl) { gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(.2, .1, .06, 1); gl.clear(gl.COLOR_BUFFER_BIT); const r = clamp(Math.floor(cam.Y / P), 0, ROOMS.length - 1); for (let i = ROOMS.length - 1; i >= r; i--) drawRoom(i); }
  place();
}
const sway = { x: 0, y: 0, tx: 0, ty: 0 }, order = { from: null, to: null, p: 1 };
function frame(t) {
  const dt = Math.min(.09, (t - last) / 1000 || .016); last = t;
  if (trip) { trip.p = Math.min(1, trip.p + dt / trip.d); const q = trip.p; trip.e = q < .5 ? 4 * q ** 3 * .5 + q * q : 1 - (4 * (1 - q) ** 3 * .5 + (1 - q) ** 2); if (!trip.seg) U = mix(trip.a, trip.b, trip.e); dirty = true; if (q >= 1) { U = aim = trip.b; trip = null; } }
  else if (state === "walk" && !cut.on) { if (!held && t - wheelAt > 170 && aim !== Math.round(aim)) aim = snapTo(aim); const g = aim - U; if (Math.abs(g) > .0004) { U += g * (1 - Math.exp(-7.5 * dt)); dirty = true; } else if (g) { U = aim; dirty = true; } }
  if (!calm.matches && !view.tall) { const a = 1 - Math.exp(-3 * dt), X = sway.x, Y = sway.y; sway.x += (sway.tx - X) * a; sway.y += (sway.ty - Y) * a; if (Math.abs(sway.x - X) + Math.abs(sway.y - Y) > .0004) dirty = true; }
  const zt = cut.on ? 1 : 0; if (cut.zoom !== zt) { cut.zoom = calm.matches ? zt : clamp(cut.zoom + Math.sign(zt - cut.zoom) * dt / .7, 0, 1); dirty = true; }
  if (cut.go) { const c = cut.go; c.p = Math.min(1, c.p + dt / c.d); setCut(mix(c.a, c.b, soft(c.p))); if (c.p >= 1) cut.go = null; }
  if (order.p < 1) { order.p = calm.matches ? 1 : Math.min(1, order.p + dt / .45); dirty = true; }
  const near = trip ? trip.b : Math.round(U), rest = !trip && Math.abs(U - near) < .05 && Math.abs(aim - near) < .05, s = stops[near]; if (s !== now) { now = s; rail(); dirty = true; } if (state === "walk") { if (rest && shown !== near) tell(near); else if (!rest && !label.classList.contains("off")) hush(); }
  const sk = !(trip && trip.d > 1.2); if ($("#skip").hidden !== sk) $("#skip").hidden = sk;
  if (dirty) { dirty = false; draw(); }
  requestAnimationFrame(frame);
}
const hurry = () => { if (trip) { trip.d = Math.min(trip.d, .4); } }; $("#skip").onclick = hurry;
const snapTo = v => { const f = v - Math.floor(v), up = snapTo.dir > 0 ? f > .12 : f > .88; return clamp(Math.floor(v) + (up ? 1 : 0), 0, stops.length - 1); }; snapTo.dir = 1;
function push(d) { if (cut.on || state !== "walk") return; if (trip) return hurry(); snapTo.dir = Math.sign(d) || 1; aim = clamp(aim + d, Math.max(0, Math.round(U) - 1), Math.min(stops.length - 1, Math.round(U) + 1)); }
function blink(f) { if (!gl) { f(); return; } stage.classList.add("blink"); setTimeout(() => { f(); dirty = true; stage.classList.remove("blink"); }, 170); }
function go(i) {
  i = clamp(i, 0, stops.length - 1); if (cut.on) endCut(); const from = trip ? trip.b : Math.round(aim); if (i === from && !trip && Math.abs(U - i) < .01) return; hush();
  if (calm.matches) { aim = i; trip = null; return blink(() => { U = i; }); }
  if (Math.abs(i - U) <= 1.001 && !trip?.seg) { const len = segs[clamp(Math.floor(Math.min(U, i)), 0, segs.length - 1)].len; trip = { a: U, b: i, p: 0, e: 0, d: clamp(.75 + len * .11, .9, 1.9) }; }
  else { const c = { ...cam, spot: cam.spot.slice(), x: cam.x - sway.x * .16 }, r = clamp(Math.floor((cam.Y + 1.2) / P), 0, ROOMS.length - 1), seg = path(c, r, poses[i], stops[i].room); trip = { seg, a: U, b: i, p: 0, e: 0, d: clamp(.9 + seg.len * .065, 1.1, 3) }; }
  aim = i;
}
const step = d => go((trip ? trip.b : Math.round(aim)) + d);
$("#prev").onclick = () => step(-1); $("#next").onclick = () => step(1);
const rp = $("#rail .pills"); ROOMS.filter(r => r.piece).forEach(r => { const b = el("button", "pill", rp); b.type = "button"; b.textContent = OCC[r.key]; b.dataset.k = r.key; b.onclick = () => go(r.stop.i); });
function rail() { const r = ROOMS[now.room]; $$(".pill", rp).forEach(b => b.setAttribute("aria-pressed", b.dataset.k === r.key)); $("#prev").disabled = false; $("#prev").style.opacity = now.i ? 1 : .55; if (!gl) $("#flat").style.backgroundImage = `url("assets/flat-${r.key}.webp")`; }
stage.addEventListener("wheel", e => { if (e.ctrlKey) return; e.preventDefault(); const d = (Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY) * (e.deltaMode ? 30 : 1); if (calm.matches) { if (last - wheelAt > 450 && Math.abs(d) > 3) { step(Math.sign(d)); wheelAt = last; } return; } wheelAt = last; push(clamp(d, -160, 160) / 420); }, { passive: false });
stage.addEventListener("pointerdown", e => { if (e.button) return; if (!e.target.closest("button")) hurry(); moved = false; held = { id: e.pointerId, x: e.clientX, y: e.clientY, u: aim, t: cut.t, at: last }; });
addEventListener("pointermove", e => {
  if (e.pointerType === "mouse" && !held) { sway.tx = cut.on || state !== "walk" ? 0 : e.clientX / view.w * 2 - 1; sway.ty = cut.on ? 0 : 1 - e.clientY / view.h * 2; }
  if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x, dy = e.clientY - held.y; if (!moved && Math.hypot(dx, dy) > 8) { moved = true; stage.classList.add("drag"); try { stage.setPointerCapture(e.pointerId); } catch {} } if (!moved) return;
  if (cut.on) { cut.go = null; setCut(clamp(held.t + dx / (view.w * (view.tall ? .55 : .26)), 0, 1)); return; } if (calm.matches || state !== "walk") return;
  const d = -(Math.abs(dy) > Math.abs(dx) ? dy / view.h : dx / view.w) * 1.7; if (trip) return; snapTo.dir = Math.sign(d) || 1; aim = clamp(held.u + d, Math.max(0, held.u - 1), Math.min(stops.length - 1, held.u + 1));
});
const drop = e => { if (!held || e.pointerId !== held.id) return; if (moved && calm.matches && !cut.on && state === "walk") { const d = -(Math.abs(e.clientY - held.y) > Math.abs(e.clientX - held.x) ? e.clientY - held.y : e.clientX - held.x); if (Math.abs(d) > 40) step(Math.sign(d)); } held = null; stage.classList.remove("drag"); setTimeout(() => moved = false, 0); };
addEventListener("pointerup", drop); addEventListener("pointercancel", drop); stage.addEventListener("dragstart", e => e.preventDefault());
addEventListener("keydown", e => {
  if (e.key === "Escape") { back(); return; } if (state !== "walk" || cut.on || e.target.matches("input,select,textarea") || e.altKey || e.metaKey || e.ctrlKey) return; const onb = e.target.closest?.("button");
  if (["ArrowRight", "ArrowUp", "PageDown"].includes(e.key) || (e.key === " " && !onb)) { e.preventDefault(); step(1); } else if (["ArrowLeft", "ArrowDown", "PageUp"].includes(e.key)) { e.preventDefault(); step(-1); } else if (e.key === "Home") go(0); else if (e.key === "End") go(ROOMS[4].stop.i);
});

// ---------- labels ----------
const L = { h: $("h2", label), occ: $(".occ", label), txt: $(".txt", label), fine: $(".fine", label), acts: $(".acts", label) };
const button = (text, main, fn) => { const b = el("button", "btn" + (main ? " main" : ""), L.acts); b.type = "button"; b.textContent = text; b.onclick = fn; return b; };
function hush() { label.classList.add("off"); shown = -1; }
function tell(i) {
  const s = stops[i], r = ROOMS[s.room], c = byId[s.id]; shown = i; if (s.kind === "order") { if (state === "walk") show("order"); return; } L.acts.textContent = ""; L.occ.textContent = L.txt.textContent = L.fine.textContent = ""; label.classList.toggle("wide", s.kind === "room"); label.classList.toggle("left", s.kind === "room" && r.side > 0); label.classList.toggle("mid", !r.side);
  if (s.kind === "room") { L.h.textContent = r.key === "foyer" ? "The Cake Museum" : r.name; L.txt.textContent = r.text; if (r.key === "foyer") button("Walk in", true, () => step(1)); }
  else if (s.kind === "piece") { L.h.textContent = r.piece[0]; L.txt.textContent = r.piece[1]; L.fine.textContent = "A computer-made cake. Charmaine’s own cakes hang in the frames."; if (r === VASE) button("Cut the vase", true, openCut); }
  else if (c) { L.h.textContent = c.name; L.occ.textContent = c.when; L.txt.textContent = c.text; button("Order one like this", true, () => orderLike(c.id)); }
  else { L.h.textContent = "Empty frame"; L.txt.textContent = "There’s one wedding cake on Charmaine’s feed so far. The empty frames are kept for the next ones."; button("Order a wedding cake", true, () => { pick("wedding"); show("order"); }); }
  label.classList.remove("off");
}

// ---------- cutting the vase ----------
function setCut(t) { cut.t = t; dirty = true; $("#cut").value = Math.round(t * 100); const b = $("#docut"); if (b) b.textContent = t > .5 ? "Put the slice back" : "Cut the vase"; }
const cutBy = b => { if (calm.matches) return setCut(b); cut.go = { a: cut.t, b, p: 0, d: .35 + Math.abs(b - cut.t) * 2.1 }; };
function openCut() {
  if (cut.on) return; cut.on = true; cut.near = pose(stops[2], true); body.classList.add("away", "cutting"); $("#cutter").hidden = false; L.txt.textContent = view.tall ? "Drag across the vase, or use the slider." : "Vanilla sponge, raspberry jam and buttercream. Drag across the vase, or use the slider."; L.fine.textContent = view.tall ? "" : "A computer-made cake, standing in until there’s film of one of Charmaine’s being cut."; L.acts.textContent = "";
  const b = button("Cut the vase", true, () => cutBy(cut.t > .5 ? 0 : 1)); b.id = "docut"; button("Go back", false, endCut); b.focus({ preventScroll: true }); sway.tx = sway.ty = 0; if (!calm.matches) setTimeout(() => cut.on && !cut.t && !held && cutBy(.12), 800);
}
function endCut() { cut.on = false; $("#cutter").hidden = true; body.classList.remove("away", "cutting"); cutBy(0); shown = -1; if (state === "walk") tell(now.i); $(".btn", label)?.focus({ preventScroll: true }); }
$("#cut").oninput = e => { cut.go = null; setCut(e.target.value / 100); };

// ---------- gallery ----------
function frameCard(c) { const b = el("button", "card"); b.type = "button"; b.setAttribute("aria-label", `${c.name}, ${c.when}`); const p = el("img", "plate", b); p.src = `assets/frame-${c.occ === "other" ? "birthday" : c.occ}.webp`; p.alt = ""; const i = el("img", "pic", b); i.src = `assets/her/${c.id}.webp`; i.alt = ""; i.loading = "lazy"; el("span", "name", b).textContent = c.name; return b; }
const grid = $("#grid"), gal = $("#gallery"), rows = CAKES.map(c => { const li = el("li", "", grid), b = frameCard(c); li.append(b); b.onclick = () => open(c.id, b); return { c, li }; });
const gp = $("#gallery .pills"); let filter = "all";
[["all", "All cakes"], ...occKeys.map(k => [k, OCC[k]]), ["other", "Other"]].forEach(([k, n]) => { const b = el("button", "pill", gp); b.type = "button"; b.textContent = n; b.dataset.k = k; b.setAttribute("aria-pressed", k === "all"); b.onclick = () => sift(k); });
function sift(k) {
  if (k === filter) return; filter = k; gal.dataset.k = k; $$(".pill", gp).forEach(b => b.setAttribute("aria-pressed", b.dataset.k === k)); const was = new Map(rows.filter(r => !r.li.hidden).map(r => [r, r.li.getBoundingClientRect()]));
  rows.forEach(r => r.li.hidden = !(k === "all" || r.c.occ === k)); const n = rows.filter(r => !r.li.hidden).length; $("#count").textContent = `${n} ${n === 1 ? "cake" : "cakes"} shown`;
  rows.forEach(r => { if (r.li.hidden) return; r.li.getAnimations().forEach(a => a.cancel()); const b = r.li.getBoundingClientRect(), a = was.get(r); if (b.top > view.h * 1.4 && (!a || a.top > view.h * 1.4)) return; if (calm.matches) return r.li.animate([{ opacity: 0 }, { opacity: 1 }], 200);
    if (a) r.li.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px)` }, { transform: "none" }], { duration: 390, easing: "cubic-bezier(.3,.9,.3,1.04)" }); else r.li.animate([{ transform: "translateY(-18px) rotate(-5deg)", transformOrigin: "50% 0", opacity: 0 }, { transform: "rotate(2deg)", transformOrigin: "50% 0", opacity: 1, offset: .6 }, { transform: "none", transformOrigin: "50% 0" }], { duration: 390, easing: "ease-out" }); });
}

// ---------- the three views ----------
const navs = () => $$("#top nav button").forEach(b => b.dataset.go === state ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")); let busy = null;
function slide(e, inn) {            // the gallery wall runs in on a rail, like a picture store; the order form is pushed up like a tray
  const g = e === gal, f = calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : g ? [{ transform: "perspective(1400px) translateX(104%) rotateY(-24deg)" }, { transform: "perspective(1400px) translateX(-1.2%) rotateY(1.5deg)", offset: .8 }, { transform: "none" }] : [{ transform: "translateY(60%)", opacity: 0 }, { opacity: 1, offset: .5 }, { transform: "none", opacity: 1 }];
  busy?.finish(); busy = e.animate(inn ? f : f.slice().reverse().map(k => ({ ...k, offset: undefined })), { duration: calm.matches ? 170 : g ? (inn ? 820 : 480) : inn ? 520 : 260, easing: "cubic-bezier(.4,.05,.2,1)" }); return busy.finished.catch(() => {});
}
async function show(v) {
  if (v === state) { if (v === "walk") go(0); return; } if (!$("#detail").hidden) await shut(); if (cut.on) endCut(); const from = state; state = v; navs(); hush(); body.classList.toggle("away", v !== "walk"); sway.tx = sway.ty = 0; const O = $("#order"), last_ = ROOMS[5].stop.i;
  if (v === "order") { invite(); if (from === "gallery") { aim = U = last_; trip = null; dirty = true; await slide(gal, false); gal.hidden = true; } else if (Math.abs(U - last_) > .01) { go(last_); await new Promise(r => { const w = () => trip || stage.classList.contains("blink") ? requestAnimationFrame(w) : r(); w(); }); } if (state !== "order") return; O.hidden = false; O.scrollTop = 0; slide(O, true); $("#oh").focus({ preventScroll: true }); return; }
  if (v === "gallery") { gal.hidden = false; gal.scrollTop = 0; await slide(gal, true); O.hidden = true; $("#gh").focus({ preventScroll: true }); return; }
  if (from === "gallery") { if (now.kind === "order") { U = aim = stops.length - 2; } dirty = true; await slide(gal, false); gal.hidden = true; } if (from === "order") { if (stops[Math.round(aim)].kind === "order") step(-1); await slide(O, false); O.hidden = true; } shown = -1;
}
function back() { if (!$("#detail").hidden) return shut(); if (cut.on) return endCut(); if (state !== "walk") show("walk"); }
$$("[data-go]").forEach(b => b.onclick = () => show(b.dataset.go)); document.addEventListener("click", e => { if (e.target.closest("[data-close]")) back(); });

// ---------- one cake from the gallery ----------
let opened = null; const detail = $("#detail"), big = $(".big", detail), under = [$("main"), gal, $("#top")];
function fly(from, inn) {
  if (calm.matches) return big.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 170, direction: inn ? "normal" : "reverse" }).finished; const a = $(".plate", from).getBoundingClientRect(), b = big.getBoundingClientRect(), k = a.width / b.width; big.style.transformOrigin = "0 0"; const s = { transform: `translate(${a.left - b.left}px,${a.top - b.top}px) scale(${k})` };
  return big.animate(inn ? [s, { transform: `translate(${(a.left - b.left) * .3}px,${(a.top - b.top) * .3 - 40}px) scale(${1 + (k - 1) * .3}) rotate(-2.5deg)` }, { transform: "none" }] : [{ transform: "none" }, s], { duration: inn ? 600 : 330, easing: "cubic-bezier(.3,.7,.25,1)" }).finished;
}
function open(id, src) { const c = byId[id]; opened = { id, src }; $(".plate", big).src = $(".plate", src).src; $(".pic", big).src = `assets/her/${id}.webp`; $(".pic", big).alt = `Photograph of the ${c.name} cake`; $("#dh").textContent = c.name; $(".occ", detail).textContent = c.when; $(".txt", detail).textContent = c.text; $("#visit").hidden = !c.stop || !gl; detail.hidden = false; detail.scrollTop = 0; src.style.visibility = "hidden"; fly(src, true); under.forEach(e => e.inert = true); $("#dh").focus({ preventScroll: true }); }
async function shut() { if (!opened) return; const { src } = opened; opened = null; const s = $(".biscuit", detail).animate([{ opacity: 1 }, { opacity: 0, transform: "translateY(30px)" }], { duration: 190, fill: "forwards" }); await fly(src, false).catch(() => {}); detail.hidden = true; s.cancel(); src.style.visibility = ""; under.forEach(e => e.inert = false); src.focus({ preventScroll: true }); }
detail.addEventListener("click", e => { if (e.target === detail) shut(); });
$("#like").onclick = async () => { const id = opened.id; await shut(); orderLike(id); };
$("#visit").onclick = async () => { const s = byId[opened.id].stop; await shut(); U = aim = s.i; trip = null; now = s; rail(); dirty = true; show("walk"); };

// ---------- the invitation ----------
const form = $("#order form"), rad = $(".radios", form); occKeys.forEach((k, i) => { const l = el("label", "pill", rad), r = el("input", "", l); r.type = "radio"; r.name = "occ"; r.value = k; r.checked = !i; l.append(OCC[k]); });
form.like.append(new Option("A new idea", "")); CAKES.forEach(c => form.like.append(new Option(c.name, c.id)));
function pick(k) { const r = $$("[name=occ]", form).find(r => r.value === k); if (r) r.checked = true; }
function orderLike(id) { form.like.value = id; pick(byId[id].occ); show("order"); }
function invite() {
  const k = form.occ.value, n = +form.guests.value, d = form.date.value && new Date(form.date.value + "T12:00"), like = byId[form.like.value]; if (order.to !== k) { order.from = order.to; order.to = k; order.p = 0; dirty = true; }
  $("#line").textContent = `A ${OCC[k].toLowerCase()} cake` + (n > 0 ? ` for ${n} ${n === 1 ? "guest" : "guests"}` : "") + (d && !isNaN(d) ? ` on ${d.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}` : "") + (like ? `, based on ${like.name}` : "") + ".";
}
form.addEventListener("input", invite);
form.addEventListener("submit", e => { e.preventDefault(); invite(); $("#line").animate(calm.matches ? [{ opacity: 0 }, { opacity: 1 }] : [{ clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: calm.matches ? 200 : 900, easing: "cubic-bezier(.4,0,.3,1)" }); form.scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : "smooth" }); $("#sent").textContent = "The invitation is iced. Ordering opens later, so it hasn’t been sent or saved."; });

// ---------- arrival ----------
if (gl) setup(); size(); addEventListener("resize", size); hush(); rail();
const first = []; for (const r of ROOMS) { const a = [tex(`room-${r.key}-0`, TONE[r.key]), tex(`room-${r.key}-1`, TONE[r.key]), tex("cake-" + r.key)]; if (r.frames) a.push(tex("frame-" + r.key), ...r.hang.filter(Boolean).map(i => tex("her/" + i))); if (r.i < 2) first.push(...a.slice(0, r.i ? 1 : 3)); } tex("rope"); tex("urn-cut"); tex("urn-slices"); tex("knife");
if (!calm.matches) { const a = { ...poses[0], Y: -2.6, spot: poses[0].spot.slice() }; trip = { seg: path(a, 0, poses[0], 0), a: 0, b: 0, p: 0, e: 0, d: 2.2, wait: true }; }
const wait = trip; trip = null; cam = poses[0]; if (wait) { const keep = segs; draw.hold = true; cam = wait.seg.a; }
Promise.race([Promise.all(first.map(t => t.done)), new Promise(r => setTimeout(r, 1800))]).then(() => { if (wait) trip = wait; body.classList.remove("loading"); last = performance.now(); if (gl) requestAnimationFrame(frame); else { requestAnimationFrame(frame); show("gallery"); } });
window.__go = (i, v) => { trip = null; U = aim = i ?? U; dirty = true; if (v) show(v); }; window.__cut = t => { if (!cut.on) { U = aim = 2; now = stops[2]; tell(2); openCut(); } setTimeout(() => { cut.go = null; cut.zoom = 1; setCut(t); }, 900); }; window.__stops = stops;
})();
