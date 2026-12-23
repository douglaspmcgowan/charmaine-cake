// Real-time showpiece cakes that can be cut. Units: about 1 = one cake width. +Y up, base at y=0.
//   const cake = makeCake('lambeth', { seed: 1 });  scene.add(cake)
//   cake.setCut(0..1)   slides a slice out toward +Z (the viewer) and shows the inside
//   makeCake(style, { detail: 'low' })  for crowds and phones, about a sixth of the triangles
//   cake.userData       { name, style, height, radius }
import * as T from './three.module.min.js';
import { RoomEnvironment } from './RoomEnvironment.js';

const TAU = Math.PI * 2, V = (x, y, z) => new T.Vector3(x, y, z);
export const STYLES = {
  lambeth:  { name: 'Vintage piped',  tiers: [[.62, .42], [.44, .38], [.27, .34]], wall: '#f3a3b5', trim: '#fff1df', accent: '#b3122b', sponge: '#e9b75c', fill: ['#fff3e0', '#c21f3f'] },
  ruffle:   { name: 'Ruffled gown',   tiers: [[.60, .50], [.42, .46], [.26, .40]], wall: '#fbf3e8', trim: '#fdf7ee', accent: '#d9b45b', sponge: '#8b2331', fill: ['#fff6ea', '#fff6ea'] },
  garden:   { name: 'Sugar garden',   tiers: [[.56, .40], [.42, .52], [.27, .36]], wall: '#cfdcc2', trim: '#fff8ee', accent: '#ef8f7a', sponge: '#b9c26a', fill: ['#fff3e0', '#d9385a'] },
  sails:    { name: 'Wafer sails',    tiers: [[.50, .62], [.34, .70]],              wall: '#24344f', trim: '#f4eee2', accent: '#c9a14a', sponge: '#4a2416', fill: ['#e8c9a0', '#2a120b'] },
  drip:     { name: 'Midnight drip',  tiers: [[.56, .52], [.36, .44]],              wall: '#f4c25b', trim: '#3a170d', accent: '#c21f3f', sponge: '#5a2b19', fill: ['#f6dfbe', '#e07a1f'] },
  pearl:    { name: 'Pearl tower',    tiers: [[.52, .30], [.43, .30], [.34, .30], [.25, .30], [.16, .28]], wall: '#e9e3f0', trim: '#fffdf8', accent: '#d8c08a', sponge: '#f0d08a', fill: ['#fff6ea', '#8f6bb0'] },
};
const SLICE = .72;                       // slice width in radians, centred on +Z
const inSlice = a => { a = ((a % TAU) + TAU) % TAU; if (a > Math.PI) a -= TAU; return Math.abs(a) < SLICE / 2; };
const rng = s => () => ((s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0) >>> 0) / 4294967296;

// ---------- textures ----------
const cache = new Map(), memo = (k, f) => (cache.has(k) || cache.set(k, f()), cache.get(k));
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
function creamBump() {
  return memo('bump', () => {
    const r = rng(7), t = new T.CanvasTexture(canvas(512, 512, (g, w, h) => {
      g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 260; i++) {
        const y = r() * h, l = 60 + r() * 300, x = r() * w, v = r() < .5 ? 255 : 0;
        g.strokeStyle = `rgba(${v},${v},${v},${.03 + r() * .05})`; g.lineWidth = 1 + r() * 7;
        for (const o of [-w, 0, w]) { g.beginPath(); g.moveTo(x + o, y); g.bezierCurveTo(x + o + l * .3, y + r() * 6 - 3, x + o + l * .6, y + r() * 6 - 3, x + o + l, y); g.stroke(); }
      }
    }));
    t.wrapS = t.wrapT = T.RepeatWrapping; return t;
  });
}
function crumb(st) {                      // cut face: sponge with pores, cream and jam between
  return memo('crumb' + st.sponge + st.fill, () => {
    const make = bump => { const r = rng(11); const t = new T.CanvasTexture(canvas(512, 512, (g, w, h) => {
      const base = new T.Color(st.sponge), n = 3, lay = h / n;
      g.fillStyle = bump ? '#a0a0a0' : st.sponge; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 9000; i++) {
        const x = r() * w, y = r() * h, s = .6 + r() ** 5 * 6, k = r();
        if (bump) g.fillStyle = `rgba(0,0,0,${.15 + k * .5})`;
        else { const c = base.clone().offsetHSL(0, .02, (k < .72 ? -.05 - k * .14 : .08)); g.fillStyle = '#' + c.getHexString(); g.globalAlpha = .55; }
        g.beginPath(); g.ellipse(x, y, s * (1 + r() * .8), s * (.7 + r() * .4), r() * 3, 0, TAU); g.fill();
      }
      g.globalAlpha = 1;
      for (let i = 1; i < n; i++) for (const [o, t2, c] of [[-9, 22, st.fill[0]], [2, 9, st.fill[1]]]) {
        g.fillStyle = bump ? '#e8e8e8' : c; g.beginPath();
        const y = i * lay + o; g.moveTo(0, y);
        for (let x = 0; x <= w; x += 8) g.lineTo(x, y + Math.sin(x * .045 + i) * 2 + (r() - .5) * 2.4);
        for (let x = w; x >= 0; x -= 8) g.lineTo(x, y + t2 + Math.sin(x * .06 + i * 2) * 2 + (r() - .5) * 2.4);
        g.fill();
      }
    })); if (!bump) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
    return new T.MeshPhysicalMaterial({ map: make(false), bumpMap: make(true), bumpScale: 2.2, roughness: .88, sheen: .4, sheenColor: new T.Color(st.sponge), side: T.DoubleSide });
  });
}
export const frosting = (color, o = {}) => new T.MeshPhysicalMaterial({
  color, roughness: .46, sheen: .5, sheenRoughness: .5, sheenColor: new T.Color(color).lerp(new T.Color('#fff'), .4),
  clearcoat: .12, clearcoatRoughness: .5, bumpMap: creamBump(), bumpScale: .8, ...o });
export const glaze = (color, o = {}) => new T.MeshPhysicalMaterial({ color, roughness: .12, clearcoat: 1, clearcoatRoughness: .04, ...o });
const gold = () => memo('gold', () => new T.MeshPhysicalMaterial({ color: '#e0b04f', metalness: 1, roughness: .24 }));

// ---------- geometry ----------
export function sweep(pts, radius, { lobes = 0, depth = .3, twist = 0, seg = lobes ? lobes * (LOW ? 3 : 6) : N(14, 7), up = V(0, 1, 0) } = {}) {
  const n = pts.length, pos = [], idx = [], A = V(), B = V(), t = V(), a = up.clone();
  for (let i = 0; i < n; i++) {
    t.subVectors(pts[Math.min(i + 1, n - 1)], pts[Math.max(i - 1, 0)]).normalize();
    a.addScaledVector(t, -a.dot(t)); if (a.lengthSq() < 1e-6) a.set(1, 0, 0).addScaledVector(t, -t.x);
    a.normalize(); A.copy(a); B.crossVectors(t, A);
    const u = i / (n - 1), r = typeof radius === 'function' ? radius(u) : radius;
    for (let j = 0; j <= seg; j++) {
      const p = j / seg * TAU, k = r * (lobes ? 1 - depth * Math.abs(Math.sin(lobes * p / 2 - twist * u)) ** 2.4 : 1), c = Math.cos(p) * k, s = Math.sin(p) * k;
      pos.push(pts[i].x + A.x * c + B.x * s, pts[i].y + A.y * c + B.y * s, pts[i].z + A.z * c + B.z * s);
      if (i < n - 1 && j < seg) { const q = i * (seg + 1) + j; idx.push(q, q + seg + 1, q + 1, q + 1, q + seg + 1, q + seg + 2); }
    }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const steps = (n, f) => Array.from({ length: n }, (_, i) => f(i / (n - 1)));
// all pieces are modelled lying on a wall whose outside is +Z
let LOW = false;                          // set while a low-detail cake is being built
const N = (hi, lo) => LOW ? lo : hi;
const G = {
  shell: () => sweep(steps(N(26, 10), t => V(.55 - 1.15 * t, 0, .26 + .34 * Math.sin(Math.PI * Math.min(1, t * 1.05) ** .6) - .16 * t)), t => .015 + .44 * Math.sin(Math.PI * t ** .5) ** .7 * (1 - .35 * t), { lobes: 8, depth: .36, up: V(0, 0, 1) }),
  kiss: () => sweep(steps(N(110, 34), t => { const a = t * 2.7 * TAU, r = .27 * (1 - t) ** .8; return V(r * Math.cos(a), r * Math.sin(a), .16 + .74 * t ** 1.1); }), t => .01 + .24 * (.25 + .75 * (1 - t) ** .8) * Math.min(1, (1 - t) * 9) ** .6, { lobes: 6, depth: .4, twist: 9, up: V(0, 0, 1) }),
  rosette: () => sweep(steps(N(110, 34), t => { const a = -t * 2.1 * TAU, r = .02 + .33 * t; return V(r * Math.cos(a), r * Math.sin(a), .2 + .16 * (1 - t)); }), t => .19 * (.7 + .3 * t) * Math.min(1, (1 - t) * 8 + .02) ** .6, { lobes: 6, depth: .42, twist: 8, up: V(0, 0, 1) }),
  pearl: () => new T.SphereGeometry(.5, N(18, 8), N(12, 6)),
  petal: () => { const g = new T.PlaneGeometry(1, 1, N(12, 5), N(10, 5)), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) * 2, y = p.getY(i) + .5, w = Math.sin(Math.PI * Math.min(1, y * .82 + .1)) ** .55; p.setXYZ(i, x * .5 * w, y - .04 * Math.abs(x) * y, .32 * y * y - .28 * x * x * (1 - y * .7) + .035 * Math.sin(x * 9) * y); } g.computeVertexNormals(); return g; },
};
const geo = k => memo((LOW ? 'l' : 'g') + k, G[k]);

function lathe(r, h, a0, len, open) {     // rounded tier wall and top
  const b = Math.min(.05, h * .16), pr = [];
  pr.push(new T.Vector2(r, 0)); for (let i = 1; i < 6; i++) pr.push(new T.Vector2(r, (h - b) * i / 5));
  for (let i = 1; i <= 7; i++) { const q = i / 7 * Math.PI / 2; pr.push(new T.Vector2(r - b + b * Math.cos(q), h - b + b * Math.sin(q))); }
  pr.push(new T.Vector2(.0001, h)); return new T.LatheGeometry(pr, Math.max(10, Math.round(110 * len / TAU)), a0, len);
}
function face(r, h, a) {                  // cut face from the axis out to the wall, at angle a (0 = +Z)
  const g = new T.PlaneGeometry(r - .012, h - .012); g.translate((r - .012) / 2, (h - .012) / 2, 0); g.rotateY(a - Math.PI / 2); return g;
}

export function makeCake(style = 'lambeth', { seed = 1, scale = 1, colors = {}, detail = 'high' } = {}) {
  LOW = detail === 'low';
  const st = { ...STYLES[style], ...colors }, R = rng(seed * 977 + 5), root = new T.Group(), body = new T.Group(), slice = new T.Group();
  root.add(body, slice);
  const wall = frosting(st.wall), trim = frosting(st.trim, { bumpScale: .3 }), acc = glaze(st.accent), leaf = frosting('#5f7f45', { side: T.DoubleSide });
  const paper = frosting(st.trim, { side: T.DoubleSide, transparent: false, roughness: .6 });
  const bins = new Map(), M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler();
  const add = (kind, mat, a, pos, rot, s) => {       // rot is applied on the wall, then turned to angle a
    const k = kind + mat.uuid + inSlice(a); if (!bins.has(k)) bins.set(k, { kind, mat, to: inSlice(a) ? slice : body, m: [] });
    Q.setFromEuler(E.set(0, a, 0)); const q2 = new T.Quaternion().setFromEuler(new T.Euler(...rot)); Q.multiply(q2);
    bins.get(k).m.push(new T.Matrix4().compose(pos, Q, typeof s === 'number' ? V(s, s, s) : s));
  };
  const at = (r, a, y) => V(Math.sin(a) * r, y, Math.cos(a) * r);
  const ring = (kind, mat, r, y, size, gap, rot = [0, 0, 0], f) => { const n = Math.max(6, Math.round(TAU * r / (size * gap))); for (let i = 0; i < n; i++) { const a = (i + .5) / n * TAU; const o = f ? f(a, i, n) : {}; add(kind, mat, a, at(r + (o.r || 0), a, y + (o.y || 0)), o.rot || rot, size * (o.s || 1)); } };
  const swags = (r, y, n, drop, size, mat, kind = 'shell') => { const per = 9; for (let i = 0; i < n; i++) for (let j = 0; j < per; j++) { const u = (j + .5) / per, a = (i + u) / n * TAU, sl = drop * 4 * (2 * u - 1) / (TAU * r / n); add(kind, mat, a, at(r, a, y - drop * (1 - (2 * u - 1) ** 2)), [0, 0, Math.atan(sl)], size); } };
  const flower = (a, r, y, s, mat, tilt = 0) => { for (let l = 0; l < 3; l++) { const n = 7 - l; for (let i = 0; i < n; i++) { const p = i / n * TAU + l * .5; const q = new T.Quaternion().setFromEuler(new T.Euler(0, a, 0)).multiply(new T.Quaternion().setFromEuler(new T.Euler(-tilt, 0, 0))).multiply(new T.Quaternion().setFromEuler(new T.Euler(0, 0, p))).multiply(new T.Quaternion().setFromEuler(new T.Euler(.25 + l * .38, 0, 0))); const k = 'petal' + mat.uuid + inSlice(a); if (!bins.has(k)) bins.set(k, { kind: 'petal', mat, to: inSlice(a) ? slice : body, m: [] }); bins.get(k).m.push(new T.Matrix4().compose(at(r + .01, a, y), q, V(1, 1, 1).multiplyScalar(s * (1 - l * .22)))); } } add('pearl', gold(), a, at(r + s * .16, a, y + Math.sin(tilt) * s * .1), [0, 0, 0], s * .2); };

  let y = 0;
  const tiers = st.tiers;
  tiers.forEach(([r, h], t) => {
    const next = tiers[t + 1]?.[0] ?? 0, tier = (g, to, m) => { const o = new T.Mesh(g, m); o.position.y = y; o.castShadow = o.receiveShadow = true; to.add(o); };
    const s2 = SLICE / 2, cm = crumb(st);
    tier(lathe(r, h, s2, TAU - SLICE), body, wall); tier(lathe(r, h, -s2, SLICE), slice, wall);
    for (const a of [-s2, s2]) { tier(face(r, h, a), body, cm); tier(face(r, h, a), slice, cm); }
    const top = y + h;
    if (style === 'lambeth') {
      ring('shell', trim, r + .005, y + .045, .085, .92); ring('shell', trim, r + .005, y + .115, .05, .9);
      ring('shell', trim, r - .02, top - .005, .075, .92, [-.6, 0, 0]);
      const n = Math.max(6, Math.round(r * 16));
      swags(r + .004, top - .06, n, h * .30, .052, trim); swags(r + .012, top - .06, n, h * .20, .036, wall); swags(r + .004, top - .06, n, h * .40, .026, trim, 'pearl');
      for (let i = 0; i < n; i++) { const a = i / n * TAU; add('rosette', trim, a, at(r + .01, a, top - .06), [0, 0, 0], .10); add('pearl', acc, a, at(r + .055, a, top - .06), [0, 0, 0], .034); const b = (i + .5) / n * TAU; add('kiss', trim, b, at(r, b, top - h * .30 - .075), [0, 0, 0], .05); }
      if (!next) { const m = 7; for (let i = 0; i < m; i++) { const a = i / m * TAU; add('kiss', trim, a, at(r * .68, a, top), [-Math.PI / 2, 0, 0], .16); add('pearl', acc, a, at(r * .68, a, top + .15), [0, 0, 0], .085); } }
    } else if (style === 'ruffle') {
      const rows = Math.round(h / .055); for (let k = 0; k < rows; k++) { const n = Math.round(r * 62); for (let i = 0; i < n; i++) { const a = (i + (k % 2) * .5) / n * TAU; add('petal', trim, a, at(r - .012, a, y + k * (h / rows) - .012), [.10 + R() * .30, 0, (R() - .5) * .5], .135 + R() * .03); } }
      ring('pearl', gold(), r - .01, top, .02, 1.05);
    } else if (style === 'garden') {
      ring('pearl', trim, r + .005, y + .014, .03, 1); ring('pearl', trim, r - .012, top - .008, .016, 1);
    } else if (style === 'sails') {
      ring('pearl', gold(), r + .002, y + .01, .02, 1);
      const n = 26; for (let i = 0; i < n; i++) { const u = i / n, a = -2.2 + u * 3.6 + t * 1.4 + .9; const s = .26 + .34 * Math.sin(u * Math.PI); add('petal', paper, a, at(r - .01, a, y + h * (.05 + .72 * u) - .05), [.35 + R() * .5, (R() - .5) * .9, .5 - u * .9 + (R() - .5) * .4], V(s * .62, s * 1.15, s)); }
    } else if (style === 'drip') {
      const ch = memo('choc' + st.trim, () => glaze(st.trim, { side: T.DoubleSide })); const n = Math.round(r * 44);
      tier(lathe(r + .006, .05, s2, TAU - SLICE).translate(0, h - .042, 0), body, ch); tier(lathe(r + .006, .05, -s2, SLICE).translate(0, h - .042, 0), slice, ch);
      for (let i = 0; i < n; i++) { const a = (i + .5) / n * TAU, l = h * (.10 + .5 * R() ** 1.6), w = .017 + R() * .008; const g = sweep(steps(18, q => V(0, -q * l, Math.sin(Math.min(1, q * 6) * 1.57) * .006)), q => (q < .75 ? w * (.82 + .2 * q) : w * 1.22 * Math.sqrt(Math.max(0, 1 - ((q - .8) / .2) ** 2)) + .0005), { up: V(0, 0, 1) }); const o = new T.Mesh(g, ch); o.position.copy(at(r + .004, a, top - .03)); o.rotation.y = a; o.castShadow = true; (inSlice(a) ? slice : body).add(o); }
      const k = next ? 0 : 6; for (let i = 0; i < k; i++) { const a = i / k * TAU; add('kiss', trim, a, at(r * .66, a, top), [-Math.PI / 2, 0, 0], .19); add('pearl', gold(), a, at(r * .66, a, top + .17), [0, 0, 0], .05); }
      ring('kiss', frosting(st.wall), r + .03, y, .075, 1.0, [-Math.PI / 2, 0, 0]);
    } else if (style === 'pearl') {
      const rows = 7; for (let k = 0; k < rows; k++) ring('pearl', k % 3 === 1 ? gold() : trim, r + .001, y + h * (k + .5) / rows, k % 2 ? .022 : .034, k % 2 ? 1.5 : 1.02);
      ring('shell', trim, r - .012, top - .004, .055, .9, [-.6, 0, 0]);
    }
    y += h;
  });
  const H = y;
  if (style === 'garden' || style === 'sails' || style === 'pearl') {
    const pal = (style === 'garden' ? ['#f2a08c', '#f7d9c8', '#e0607a', '#fff4e6', '#f4c063'] : style === 'sails' ? ['#f4eee2'] : ['#fffaf2', '#d9c7ea']).map(c => frosting(c, { side: T.DoubleSide, roughness: .55 }));
    const n = style === 'garden' ? 46 : style === 'sails' ? 7 : 16;
    for (let i = 0; i < n; i++) { const u = i / n, a = -.5 + (style === 'garden' ? u * 5.2 + (R() - .5) * .5 : u * TAU), yy = style === 'garden' ? .05 + u * (H - .06) : style === 'sails' ? .16 + u * .5 : H + .01; let acc2 = 0, rr = tiers.at(-1)[0]; for (const [r, h] of tiers) { if (yy < acc2 + h) { rr = r; break; } acc2 += h; } const topper = yy >= H - .02; flower(a, topper ? rr * .45 : rr, yy, style === 'garden' ? .10 + R() * .09 : .12, pal[i % pal.length], topper ? 1.0 : .25); if (style === 'garden') for (let l = 0; l < 2; l++) { const b = a + (R() - .5) * .35; add('petal', leaf, b, at(rr, b, yy + (R() - .5) * .1), [.5, 0, R() * TAU], V(.05, .13, .1)); } }
  }
  for (const { kind, mat, to, m } of bins.values()) { const o = new T.InstancedMesh(geo(kind), mat, m.length); m.forEach((x, i) => o.setMatrixAt(i, x)); o.castShadow = o.receiveShadow = true; o.computeBoundingSphere(); to.add(o); }
  root.scale.setScalar(scale);
  root.setCut = t => { slice.position.set(0, 0, t * .95); slice.rotation.y = t * .55; root.userData.cut = t; };
  root.userData = { name: st.name, style, height: H * scale, radius: tiers[0][0] * scale, cut: 0 };
  root.body = body; root.slice = slice; return root;
}

export function makeStand(radius = .7, height = .3, color = '#fbf7f0') {
  const p = [[.0001, 0], [.55, 0], [.56, .03], [.3, .08], [.12, .2], [.1, .5], [.14, .8], [.3, .9], [.96, .92], [1.02, .97], [1, 1], [.0001, 1]].map(([x, y]) => new T.Vector2(x * radius, y * height));
  const o = new T.Mesh(new T.LatheGeometry(p, 96), new T.MeshPhysicalMaterial({ color, roughness: .18, clearcoat: 1, clearcoatRoughness: .06 })); o.castShadow = o.receiveShadow = true; return o;
}
// jewel-box lighting: warm key from the upper left, cool rim, soft room reflections
export function studio(renderer, scene, { env = .35, key = 3.2, rim = 2 } = {}) {
  renderer.toneMapping = T.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  const pm = new T.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = env; pm.dispose();
  const k = new T.DirectionalLight('#ffe9cf', key); k.position.set(-3, 4.5, 3.2); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, far: 14 }); k.shadow.bias = -.0004; k.shadow.normalBias = .012;
  const r = new T.DirectionalLight('#bcd0ff', rim); r.position.set(3, 2.5, -3.5); scene.add(k, r); return { key: k, rim: r };
}
export { T };
