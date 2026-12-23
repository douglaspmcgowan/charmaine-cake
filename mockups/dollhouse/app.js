// The Dollhouse Cake. Path-traced pictures draped over their own depth, so the camera can really move through them.
import * as T from '../shared/three.module.min.js';
import CAKES from './cakes.js';

T.ColorManagement.enabled = false;
const $ = s => document.querySelector(s), B = document.body, byId = Object.fromEntries(CAKES.map(c => [c.id, c]));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => (x = clamp((x - a) / (b - a)), x * x * (3 - 2 * x));
const heavy = t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2;                       // cake is heavy: slow to start, slow to stop

// ---------- the house, in its own units (must match src/house.py)
const FL = [.16, 1.27, 2.38, 3.49], RX = .6375, HW = 1.35, SLOPE = (4.75 - 3.49) / 1.35;
const ROOMS = [
  { x: 0, z: 3.49, tag: 'Weddings', name: 'Weddings and celebrations', text: 'The attic holds a wedding cake, a First Communion cake and a Christmas ornament. Tap a picture to take it off the wall.', cakes: ['035', '032', '015'] },
  { x: -RX, z: FL[2], tag: 'Made of cake', name: 'Objects made of cake', text: 'The gramophone, the hat, and the crown with its pillow are all cake. Tap a picture to take it off the wall.', cakes: ['005', '036', '003'] },
  { x: RX, z: FL[2], tag: 'Birthdays', name: 'Birthday cakes', text: 'These three are a masked ball, a big top and a pile of tie-dye daisies. The plain list has the rest.', cakes: ['009', '023', '031'] },
  { x: -RX, z: FL[1], tag: 'Babies', name: 'Baby showers and christenings', text: 'A carousel for a christening hangs between two baby shower cakes.', cakes: ['002', '043', '016'] },
  { x: RX, z: FL[1], tag: 'Flavours', name: 'Flavours', text: "Charmaine's own flavours will go on this shelf once she's sent the list. The slices here are samples: vanilla with jam, chocolate with caramel, and red velvet.", cakes: [] },
  { x: -RX, z: FL[0], tag: 'About', name: 'About Charmaine', text: "Charmaine makes decorated cakes under the name Crafty Cakes. She posted 56 of them on Instagram between September 2013 and September 2015, and many are objects made of cake. The striped one on the wall was for a 30th birthday.", cakes: ['025'] },
  { x: RX, z: FL[0], tag: 'Order a cake', name: 'Order a cake', text: "Ordering isn't open yet. This room is being kept for it: you'll pick the occasion, size and flavour here, and your cake will be built on the stand while you choose.", cakes: [] },
];
const framePos = (k, i) => { const r = ROOMS[k]; if (k === 5) return [r.x + .28, r.z + .60]; const s = k === 0 ? .40 : .365; return [r.x + (i - 1) * s, r.z + (k === 0 ? (i === 1 ? .66 : .46) : .565)]; };
const PICS = []; ROOMS.forEach((r, k) => r.cakes.forEach((id, i) => { const [x, z] = framePos(k, i); PICS.push({ id, k, x, z, iced: 0, goal: 0 }); }));

// ---------- state
const st = { mode: 'closed', room: -1, cake: null, filter: 'all', door: .085, doorV: 0, doorGoal: .085, cam: null, from: 'house' };
let W, H, dirty = 9, gl, anim = null, frozen = location.hash === '#shot', drawn = 0;
const need = n => { dirty = Math.max(dirty, n || 2); if (!raf && !frozen) raf = requestAnimationFrame(loop); }; let raf = 0, last = 0;

// ---------- loading
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = 'img/' + src; });
const tex = (i, mip = true) => { const t = new T.Texture(i); t.colorSpace = T.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? T.LinearMipmapLinearFilter : T.LinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t; };
async function depth(name) {                         // 16 bits packed in red and green, range in depth.json
  const i = await img(name + '-depth.png'), c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0);
  const p = g.getImageData(0, 0, i.width, i.height).data, [a, b] = RANGE[name], d = new Float32Array(i.width * i.height); for (let q = 0; q < d.length; q++) d[q] = a + (b - a) * (p[q * 4] * 256 + p[q * 4 + 1]) / 65535; return { w: i.width, h: i.height, d };
}
let RANGE;
// picture + depth + the camera that took it = a relief you can fly into
function relief({ w, h, d }, fn, mat) {
  const pos = new Float32Array(w * h * 3), uv = new Float32Array(w * h * 2), idx = new Uint32Array((w - 1) * (h - 1) * 6); let q = 0;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = j * w + i, u = (i + .5) / w, v = 1 - (j + .5) / h; fn(u, v, d[k], pos, k * 3); uv[k * 2] = u; uv[k * 2 + 1] = v; }
  for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i, b = a + w; idx[q++] = a; idx[q++] = b; idx[q++] = a + 1; idx[q++] = a + 1; idx[q++] = b; idx[q++] = b + 1; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(new T.BufferAttribute(idx, 1)); const m = new T.Mesh(g, mat); m.frustumCulled = false; return m;
}
const persp = (cx, cy, cz, vw, dist, asp) => (u, v, d, o, i) => { o[i] = cx + (u - .5) * vw * d / dist; o[i + 1] = cy + (v - .5) * vw / asp * d / dist; o[i + 2] = cz - d; };

const LIT = `uniform float lit[7]; uniform float shade;
float lamp(vec3 p){ if(p.z>.02||p.z<-.85) return 0.; vec2 q=p.xy; float m;
  if(q.y>3.47){ m=min(4.57-abs(q.x)*${SLOPE.toFixed(3)}-q.y,min(.95-abs(q.x),q.y-3.48)); return smoothstep(-.02,.05,m)*(1.-lit[0]); }
  int row=q.y>2.33?0:q.y>1.22?1:2; float z0=row==0?2.38:row==1?1.27:.16; vec2 b=abs(q-vec2(q.x>0.?.6375:-.6375,z0+.47)); m=min(.5725-b.x,.47-b.y); int k=1+row*2+(q.x>0.?1:0); float r=1.; for(int i=1;i<7;i++) if(i==k) r=lit[i]; return smoothstep(-.02,.05,m)*(1.-r); }`;
const uni = { lit: { value: [1, 1, 1, 1, 1, 1, 1] }, shade: { value: 1 }, blur: { value: 0 }, dim: { value: 1 } };
const picMat = (map, extra) => new T.ShaderMaterial({ transparent: true, side: T.DoubleSide, uniforms: { map: { value: map }, a: { value: 1 }, edge: { value: 0 }, ...uni, ...extra },
  vertexShader: `varying vec2 u; varying vec3 p; void main(){ u=uv; p=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 u; varying vec3 p; uniform sampler2D map; uniform float a,edge,blur,dim; ${LIT}
  void main(){ vec3 c=texture2D(map,u).rgb;
    if(blur>.01){ c=vec3(0.); float n=0.; for(int i=0;i<14;i++){ float f=float(i); vec2 o=vec2(cos(f*2.4),sin(f*2.4))*sqrt(f+.5)*.0052*blur; c+=texture2D(map,u+o*vec2(1.,1.6),2.4*blur).rgb; n+=1.; } c/=n; }
    float inside=smoothstep(1.36,1.33,abs(p.x))*step(-.80,p.z)*step(p.z,.03)*step(.02,p.y)*step(p.y,4.75-abs(p.x)*${SLOPE.toFixed(3)}); c*=mix(1.,shade,inside)*dim; c=mix(c,c*vec3(.40,.24,.26),lamp(p));
    float e=edge>.5?smoothstep(0.,.045,min(u.x,1.-u.x))*smoothstep(0.,.07,min(u.y,1.-u.y)):1.;
    if(edge<.5){ vec2 v=abs(u-.5)*2.; c=mix(c,vec3(.427,.129,.212)*dim,max(smoothstep(.72,1.,v.x),(u.y<.5?smoothstep(.86,1.,v.y):smoothstep(.975,1.,v.y)))); }
    gl_FragColor=vec4(c,a*e); }` });
// a photograph printed on the baked sheet of sugar paper; icing pours over it when the filter leaves it out
const photoMat = map => new T.ShaderMaterial({ transparent: true, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor, depthWrite: false, uniforms: { map: { value: map }, iced: { value: 0 }, a: { value: 1 }, blur: uni.blur },
  vertexShader: `varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 u; uniform sampler2D map; uniform float iced,a,blur;
  void main(){ vec3 c=texture2D(map,u,blur*3.).rgb; c=mix(vec3(1.),c*1.08+.02,a); float x=u.x*6.283; float l=1.15-iced*1.5+.10*sin(x*2.+1.)+.05*sin(x*5.)+.03*sin(x*9.+2.); float d=u.y-l; float ic=smoothstep(0.,.012,d);
    vec3 cr=vec3(.99,.955,.90)*(1.-.22*exp(-d*28.)*step(0.,d)); c*=mix(1.,1.-.35*exp(d*30.),step(d,0.)*step(.01,iced)); gl_FragColor=vec4(mix(c,cr,ic),1.); }` });

let scene, cam, tile = {}, tileScene, rooms = [], master, door, bits;
const pivot = [];
async function build() {
  const canvas = $('#gl'); gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!window.__keep || location.hash === '#shot' });
  gl.setPixelRatio(Math.min(2, devicePixelRatio)); gl.autoClear = false; gl.outputColorSpace = T.LinearSRGBColorSpace; gl.setClearColor('#6d2136');
  scene = new T.Scene(); cam = new T.PerspectiveCamera(30, 1, .05, 60); tileScene = new T.Scene();
  RANGE = await (await fetch('img/depth.json')).json();
  const load = src => img(src).then(tex);
  const [mt, md, ft, fd, bt] = await Promise.all([load('master.webp'), depth('master'), load('front.webp'), depth('front'), load('back.webp')]);
  const asp = mt.image.width / mt.image.height; master = relief(md, persp(0, 2.38, 11, 5.75 * asp, 11, asp), picMat(mt)); scene.add(master);
  // the front: flat view with depth, hinged on the left
  door = new T.Group(); door.position.set(-HW, 0, 0); scene.add(door);
  const fw = 4.9 * ft.image.width / ft.image.height, fmat = m => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { map: { value: m }, l: { value: 1 }, dim: uni.dim, blur: uni.blur }, vertexShader: `varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 u; uniform sampler2D map; uniform float l,dim,blur; void main(){ vec4 c=texture2D(map,u,2.*blur); if(c.a<.5) discard; gl_FragColor=vec4(c.rgb*l*dim,1.); }` });
  const front = relief(fd, (u, v, d, o, i) => { o[i] = (u - .5) * fw + HW; o[i + 1] = 2.36 + (v - .5) * 4.9; o[i + 2] = d < 1 ? .16 : clamp(8 - d, .06, .42); }, fmat(ft));
  const bw = 4.9 * bt.image.width / bt.image.height, back = new T.Mesh(new T.PlaneGeometry(bw, 4.9), fmat(bt)); back.rotation.y = Math.PI; back.position.set(HW, 2.36, .012);
  const P = [[0, 0], [2 * HW, 0], [2 * HW, 3.49], [HW, 4.75], [0, 3.49]], ep = [], ec = [], ei = [];
  P.forEach((p, i) => { const q = P[(i + 1) % 5], n = ep.length / 3, lum = i === 1 ? .92 : .78; for (const [a, z, k] of [[p, .012, .86], [q, .012, .86], [q, .165, 1], [p, .165, 1]]) { ep.push(a[0], a[1], z); ec.push(.68 * lum * k, .83 * lum * k, .77 * lum * k); } ei.push(n, n + 1, n + 2, n, n + 2, n + 3); });
  const eg = new T.BufferGeometry(); eg.setAttribute('position', new T.Float32BufferAttribute(ep, 3)); eg.setAttribute('color', new T.Float32BufferAttribute(ec, 3)); eg.setIndex(ei);
  door.add(front, back, new T.Mesh(eg, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide }))); door.front = front; door.back = back;
  // her photographs, on every wall
  const pg = new T.PlaneGeometry(.25, .25);
  PICS.forEach(p => { p.m = new T.Mesh(pg, photoMat(null)); p.m.position.set(p.x, p.z, -.655); p.m.renderOrder = 5; p.m.visible = false; scene.add(p.m); photo(p.id).then(t => { p.m.material.uniforms.map.value = t; p.m.visible = true; need(); }); });
  crumbs(); size(); layout(); need(); B.classList.add('ready');
  // rooms and the picture tile arrive while the front is still shut
  await Promise.all([...ROOMS.keys()].map(async k => { const [t, d] = await Promise.all([load(`room${k}.webp`), depth('room' + k)]), r = ROOMS[k], m = relief(d, persp(r.x, r.z + .47, 2.2, 1.76, 2.2, d.w / d.h), picMat(t)); m.material.uniforms.edge.value = 1; m.visible = false; m.scene = new T.Scene(); m.scene.add(m); rooms[k] = m; need(); }));
  await buildTile(load);
}
const photos = {}; function photo(id) { return photos[id] ||= new Promise(ok => { const i = new Image(); i.onload = () => ok(tex(i)); i.src = `photos/${id}.jpg`; }); }

// ---------- the picture as a tile of cake: turn it, lean in, cut it
const TD = .46;
async function buildTile(load) {
  const [f, d, s, c] = await Promise.all([load('tile.webp'), depth('tile'), load('side.webp'), load('cut.webp')]);
  const g = tile.g = new T.Group(); tileScene.add(g); tile.halves = [];
  const mk = (map, side) => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { map: { value: map }, pic: { value: null }, isF: { value: side === 0 ? 1 : 0 }, x: { value: 9 }, sg: { value: 1 }, fade: { value: 1 } },
    vertexShader: `varying vec2 u; varying vec3 p,n; attribute vec3 nrm; void main(){ u=uv; p=position; n=normalize(mat3(modelMatrix)*nrm); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 u; varying vec3 p,n; uniform sampler2D map,pic; uniform float isF,x,sg,fade; void main(){ if((p.x-x)*sg<0.) discard; vec4 c=texture2D(map,u); if(isF>.5&&c.a<.5) discard;
      vec3 k=c.rgb; if(isF>.5){ vec2 q=p.xy/.76+.5; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.&&p.z<.022){ vec3 h=texture2D(pic,q).rgb; k*=h*1.06+.02; } }
      float l=.50+.62*max(0.,dot(n,normalize(vec3(-.42,.45,.80)))); gl_FragColor=vec4(k*l*fade,1.); }` });
  const quad = (ps, uvs, nr) => { const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(ps.flat(), 3)); q.setAttribute('uv', new T.Float32BufferAttribute(uvs.flat(), 2)); q.setAttribute('nrm', new T.Float32BufferAttribute([...nr, ...nr, ...nr, ...nr], 3)); q.setIndex([0, 1, 2, 0, 2, 3]); return q; };
  const UV = [[0, 0], [1, 0], [1, 1], [0, 1]], e = .492;
  const fm = relief(d, (u, v, z, o, i) => { o[i] = (u - .5) * 1.12; o[i + 1] = (v - .5) * 1.12; o[i + 2] = z < 1 ? -.05 : 60 - z; }, null).geometry; fm.setAttribute('nrm', new T.BufferAttribute(new Float32Array(fm.attributes.position.count * 3).map((_, i) => i % 3 === 2 ? 1 : 0), 3));
  for (const sg of [-1, 1]) {
    const h = new T.Group(); h.sg = sg; const mF = mk(f, 0), mS = mk(s, 1), mC = mk(c, 2); mF.uniforms.sg.value = mS.uniforms.sg.value = sg; h.mF = mF; h.mS = mS; h.mC = mC;
    h.add(new T.Mesh(fm, mF));
    h.add(new T.Mesh(quad([[-e, -e, -TD], [e, -e, -TD], [e, -e, -.01], [-e, -e, -.01]], UV, [0, -1, 0]), mS), new T.Mesh(quad([[e, e, -TD], [-e, e, -TD], [-e, e, -.01], [e, e, -.01]], UV, [0, 1, 0]), mS));
    h.add(new T.Mesh(quad([[sg * e, -sg * e, -TD], [sg * e, sg * e, -TD], [sg * e, sg * e, -.01], [sg * e, -sg * e, -.01]], UV, [sg, 0, 0]), mS), new T.Mesh(quad([[e, -e, -TD], [-e, -e, -TD], [-e, e, -TD], [e, e, -TD]], [[0, .4], [1, .4], [1, 1], [0, 1]], [0, 0, -1]), mS));
    h.face = new T.Mesh(quad([[0, -e, -TD], [0, e, -TD], [0, e, -.008], [0, -e, -.008]], UV, [-sg, 0, 0]), mC); mC.uniforms.x.value = -9; mC.uniforms.sg.value = 1; h.face.visible = false; h.add(h.face); g.add(h); tile.halves.push(h);
  }
  const sc = document.createElement('canvas'); sc.width = sc.height = 128; const x = sc.getContext('2d'), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, '#1a0309cc'); gr.addColorStop(.55, '#1a030966'); gr.addColorStop(1, '#1a030900'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128);
  tile.shadow = new T.Mesh(new T.PlaneGeometry(1.9, .55), new T.MeshBasicMaterial({ map: tex(sc), transparent: true, depthWrite: false })); tileScene.add(tile.shadow);
  Object.assign(tile, { rx: 0, ry: 0, gx: 0, gy: 0, zoom: 1, gz: 1, cut: 0, cutV: 0, cutGoal: 0, press: 0, at: 0, ready: true });
}
function tilePose(dt) {                                    // springs: sponge gives, then settles
  const t = tile; if (!t.ready) return false; const s = 1 - Math.exp(-dt * 9); t.rx += (t.gx - t.rx) * s; t.ry += (t.gy - t.ry) * s; t.zoom += (t.gz - t.zoom) * s;
  if (calm) { t.cut = t.cutGoal; t.cutV = 0; } else { t.cutV += ((t.cutGoal - t.cut) * 70 - t.cutV * 11) * dt; t.cut += t.cutV * dt; }
  const c = Math.max(0, t.cut), open = c > .002, x0 = t.at;
  t.halves.forEach(h => { const g = h.sg; h.mF.uniforms.x.value = h.mS.uniforms.x.value = open || st.knife ? x0 : (g < 0 ? 9 : 9); h.visible = open || g < 0; if (!open && g < 0) h.mF.uniforms.x.value = h.mS.uniforms.x.value = 9;
    h.face.visible = open; h.face.position.x = x0; const turn = g > 0 ? c * 1.0 : c * -.16, px = x0 + g * .10; h.rotation.y = turn; h.position.set(px - px * Math.cos(turn) + g * c * (g > 0 ? .30 : .17), 0, px * Math.sin(turn) + (g > 0 ? c * .10 : 0)); });
  t.g.scale.set(1 + t.press * .04, 1 - t.press * .07, 1); t.shadow.visible = st.fly > .9;
  return Math.abs(t.gx - t.rx) + Math.abs(t.gy - t.ry) + Math.abs(t.gz - t.zoom) + Math.abs(t.cutGoal - t.cut) + Math.abs(t.cutV) > .002;
}

// ---------- crumbs that fall when something is opened or cut
function crumbs() {
  const n = 70, c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'); x.fillStyle = '#b87a35'; x.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, r = 10 + 4 * Math.sin(i * 5.1); x.lineTo(16 + r * Math.cos(a), 16 + r * Math.sin(a)); } x.fill(); x.fillStyle = '#efc277'; x.beginPath(); x.arc(13, 12, 6, 0, 7); x.fill();
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3).fill(-99), 3)); const m = () => new T.PointsMaterial({ map: tex(c), size: 5, sizeAttenuation: false, alphaTest: .4, transparent: true });
  bits = { n, v: new Float32Array(n * 3), life: 0, a: new T.Points(g, m()) }; bits.a.frustumCulled = false; bits.a.visible = false;
}
function burst(sc, f, size) { if (calm || !bits) return; sc.add(bits.a); bits.a.material.size = size * gl.getPixelRatio(); const p = bits.a.geometry.attributes.position; for (let i = 0; i < bits.n; i++) { const [x, y, z, s] = f(i / bits.n); p.setXYZ(i, x, y, z); bits.v.set([(Math.random() - .5) * s, Math.random() * s * .6, Math.random() * s * .5], i * 3); bits.s = s; } p.needsUpdate = true; bits.life = 1.3; bits.a.visible = true; need(); }
function fall(dt) { if (!bits || bits.life <= 0) return false; bits.life -= dt; const p = bits.a.geometry.attributes.position.array, v = bits.v; for (let i = 0; i < bits.n; i++) { v[i * 3 + 1] -= bits.s * 5 * dt; for (let k = 0; k < 3; k++) p[i * 3 + k] += v[i * 3 + k] * dt; } bits.a.geometry.attributes.position.needsUpdate = true; if (bits.life <= 0) bits.a.visible = false; return true; }

// ---------- camera: always square to the house. d = distance, w = width of the house plane it sees, y shift keeps room for the card
const narrow = () => W < 761;
function view(mode, k) {
  const a = W / H;
  if (k >= 0 && mode !== 'house') { const r = ROOMS[k], w = narrow() ? Math.max(1.17, 1.02 * a) : clamp(1.16 * a, 1.5, 2.3); return { x: r.x, y: r.z + .47, d: 2.2, w, sy: narrow() ? .13 : .045, sx: 0 }; }
  const open = mode !== 'closed', foot = open ? 96 : 84, hh = Math.max(5.62 * H / (H - foot), 3.06 / a), wide = open && a > 1.05; return { x: wide ? -.55 : 0, y: 2.38, d: 11, w: hh * a, sy: foot / 2 / H - (wide || a > 1 ? 0 : .0), sx: wide ? .055 : 0 };
}
function apply(c) { cam.position.set(c.x, c.y, c.d); const hw = c.w / 2 / c.d * cam.near, hh = hw * H / W; cam.projectionMatrix.makePerspective(-hw * (1 + 2 * c.sx), hw * (1 - 2 * c.sx), hh * (1 - 2 * c.sy), -hh * (1 + 2 * c.sy), cam.near, cam.far); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(); }
const toPx = (x, y, z, v = vec) => { v.set(x, y, z).applyMatrix4(cam.matrixWorldInverse).applyMatrix4(cam.projectionMatrix); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; }, vec = new T.Vector3();
function between(a, b, t, hop) {                           // straight to the target on screen, evenly in scale
  const L = (p, q) => p * (q / p) ** t, c = { w: L(a.w, b.w), d: L(a.d, b.d) }; if (hop) { const q = Math.sin(Math.PI * t) * .55; c.w *= 1 + q; c.d *= 1 + q * 1.3; }
  const s = Math.abs(a.w - b.w) < .3 ? t : (c.w - a.w) / (b.w - a.w); return { ...c, x: mix(a.x, b.x, s), y: mix(a.y, b.y, s), sx: mix(a.sx, b.sx, t), sy: mix(a.sy, b.sy, t) };
}
function roomAlpha() { const c = st.cam; rooms.forEach((m, k) => { if (!m) return; const r = ROOMS[k], near = Math.hypot(c.x - r.x, c.y - r.z - .47), a = (1 - ss(2.9, 6.2, c.d)) * (1 - ss(.42, .95, near)); m.visible = a > .004; m.material.uniforms.a.value = a; }); }

// ---------- time
function play(ms, step, done) { anim?.stop?.(); if (calm) { ms = 1; $('#gl').animate([{ opacity: .15 }, { opacity: 1 }], { duration: 360, easing: 'ease-out' }); } let t = 0; const A = anim = { tick(dt) { t = Math.min(1, t + dt * 1000 / ms); step(t); if (t >= 1) { if (anim === A) anim = null; $('#skip').classList.remove('on'); done?.(); } }, skip() { t = 1; A.tick(0); } }; $('#skip').classList.toggle('on', ms > 1000); need(); return A; }
function fly(to, ms, done, hop) { const a = { ...st.cam }; play(ms, t => { st.cam = between(a, to, heavy(t), hop && t < 1 ? 1 : 0); }, () => { st.cam = to; done?.(); }); }
let clock = 0;
function step(dt) {
  clock += dt; let busy = !!anim; anim?.tick(dt);
  if (st.mode === 'closed' && !st.grab && !calm) { st.doorGoal = .085 + .022 * Math.sin(clock * 1.3); busy = busy || clock < 9; }
  if (calm) { st.door = st.doorGoal; } else { st.doorV += ((st.doorGoal - st.door) * (st.mode === 'closed' ? 26 : 7.5) - st.doorV * (st.mode === 'closed' ? 9 : 4.3)) * dt; st.door += st.doorV * dt; busy ||= Math.abs(st.doorV) > .002 || Math.abs(st.doorGoal - st.door) > .002; }
  PICS.forEach(p => { if (Math.abs(p.goal - p.iced) > .002) { p.iced += (p.goal - p.iced) * (calm ? 1 : 1 - Math.exp(-dt * 7)); busy = true; } p.m && (p.m.material.uniforms.iced.value = p.iced); });
  const L = uni.lit.value; ROOMS.forEach((r, k) => { const g = st.room >= 0 && k !== st.room ? .4 : r.goal ?? 1; if (Math.abs(g - L[k]) > .002) { L[k] += (g - L[k]) * (calm ? 1 : 1 - Math.exp(-dt * 8)); busy = true; } });
  if (st.cake) busy = tilePose(dt) || busy; busy = fall(dt) || busy; if (st.knifeAuto) busy = true; return busy;
}
function draw() {
  apply(st.cam); door.rotation.y = -st.door; const o = ss(.1, 1.6, st.door), f = st.fly || 0; uni.shade.value = mix(.62, 1, o); uni.blur.value = f; uni.dim.value = 1 - .38 * f;
  door.front.material.uniforms.l.value = mix(1, .62, ss(0, 1.3, st.door)); door.back.material.uniforms.l.value = mix(.42, 1.02, ss(1.1, 2.5, st.door)); door.visible = st.cam.d > 3.4; roomAlpha(); PICS.forEach(p => { p.m.material.uniforms.a.value = st.cake?.pic === p && f > .02 ? 0 : 1; });
  gl.clear(); gl.render(scene, cam); drawn = gl.info.render.triangles; let calls = gl.info.render.calls;
  rooms.forEach((m, k) => { if (!m?.visible) return; gl.clearDepth(); PICS.forEach(p => m.scene.add(p.m)); gl.render(m.scene, cam); drawn += gl.info.render.triangles; calls += gl.info.render.calls; PICS.forEach(p => scene.add(p.m)); });
  if (st.cake && tile.ready) { placeTile(f); gl.clearDepth(); gl.render(tileScene, tcam); drawn += gl.info.render.triangles; calls += gl.info.render.calls; }
  draw.calls = calls; layout();
}
const tcam = new T.PerspectiveCamera(24, 1, .1, 60);
function tileSpot() { return narrow() ? { x: W / 2, y: Math.max(200, (H - cardH) * .53), s: Math.min(W * .80, 316, (H - cardH) * .66) } : { x: W > 1000 ? W * .60 : W * .64, y: H * .46, s: Math.min(316, H * .48) }; }
let cardH = 300;
function placeTile(f) {                                    // from its nail on the wall to your hands, without a cut
  const c = st.cake, to = tileSpot(); let a; if (c.pic) { const p = c.pic, [x0, y0] = toPx(p.x, p.z, -.67), [x1] = toPx(p.x + .164, p.z, -.67); a = { x: x0, y: y0, s: (x1 - x0) * 2 }; } else a = { x: to.x, y: H + 260, s: to.s * .8 };
  const e = f, x = mix(a.x, to.x, e), y = mix(a.y, to.y, e) - Math.sin(Math.PI * e) * 24, s = mix(a.s, to.s, e) * tile.zoom, D = 8, hh = Math.tan(12 * Math.PI / 180) * D, k = 2 * hh / H; tcam.aspect = W / H; tcam.position.z = D; tcam.updateProjectionMatrix();
  tile.g.position.set((x - W / 2) * k, (H / 2 - y) * k, 0); const q = s * k; tile.g.scale.multiplyScalar(q); const w = Math.sin(Math.PI * e); tile.g.rotation.set(tile.rx - w * .10, tile.ry + w * .42, 0, 'XYZ'); tile.shadow.position.set((to.x - W / 2) * k, (H / 2 - to.y - to.s * .60) * k, -.6); tile.shadow.scale.setScalar(q);
}
function loop(now) { raf = 0; const dt = Math.min(.25, last ? (now - last) / 1000 : .016), n = Math.max(1, Math.ceil(dt / .034)); last = now; for (let i = 0; i < n; i++) if (step(dt / n)) dirty = 2; draw(); dirty--; if (raf) return; if (anim || dirty > 0) raf = requestAnimationFrame(loop); else last = 0; }

// ---------- real buttons, pinned over the picture
const stage = $('#stage'); ROOMS.forEach((r, k) => { const b = r.b = document.createElement('button'); b.className = 'room'; b.innerHTML = `<span class="tag">${r.tag}</span>`; b.onclick = () => enter(k); stage.append(b); });
PICS.forEach(p => { const b = p.b = document.createElement('button'); b.className = 'pic'; b.setAttribute('aria-label', `Take down ${byId[p.id].name}`); b.onclick = () => take(p.id, p); stage.append(b); });
const pin = (b, x0, y0, x1, y1, z) => { const [a, c] = toPx(x0, y1, z), [d, e] = toPx(x1, y0, z); b.style.transform = `translate(${a}px,${c}px)`; b.style.width = d - a + 'px'; b.style.height = e - c + 'px'; };
function layout() {
  const h = st.mode === 'house' && !anim && st.door > 1.2, r = st.mode === 'room' && !anim; stage.style.visibility = h || r ? '' : 'hidden';
  ROOMS.forEach((q, k) => { q.b.hidden = !h; if (h) k ? pin(q.b, q.x - .57, q.z, q.x + .57, q.z + .94, 0) : pin(q.b, -.62, q.z, .62, q.z + .95, 0); });
  PICS.forEach(p => { const on = r && p.k === st.room && p.goal < .5; p.b.hidden = !on; if (on) pin(p.b, p.x - .165, p.z - .165, p.x + .165, p.z + .165, -.67); });
}
function card(html) { const c = $('#card'); c.classList.add('swap'); clearTimeout(card.t); const had = c.contains(document.activeElement), go = () => { c.innerHTML = html; if (had) $('#cutit')?.focus({ preventScroll: true }); c.classList.remove('swap'); cardH = c.offsetHeight + 16; need(); }; calm || !c.innerHTML ? go() : card.t = setTimeout(go, 160); }
const FQ = { preventScroll: true, focusVisible: false }, foc = b => { layout(); b?.focus(FQ); };
const cls = m => { B.classList.remove('closed', 'open', 'inroom', 'cake'); B.classList.add({ closed: 'closed', house: 'open', room: 'inroom', cake: 'cake' }[m]); };
const say = t => $('#say').textContent = t;

function openHouse() {
  if (st.mode !== 'closed') return; st.mode = 'house'; cls('house'); st.doorGoal = 2.62; if (calm) st.door = 2.62;
  burst(scene, u => [mix(-1.3, 1.3, Math.random()), [.1, 1.2, 2.3, 3.4][u * 4 | 0], .05, .9], 4); fly(view('house'), 1900, () => { foc(ROOMS[1].b); }); say('The house is open. It has seven rooms.');
}
function shut() { st.mode = 'closed'; cls('closed'); st.doorGoal = .085; clock = 0; st.grab = 0; fly(view('closed'), 1200); $('#open').focus({ focusVisible: false }); }
function enter(k, done) {
  if (!rooms[k]) return; const hop = st.room >= 0 && st.mode === 'room' && st.room !== k; st.mode = 'room'; st.room = k; const r = ROOMS[k]; cls('room'); st.door = Math.max(st.door, 2.4); st.doorGoal = 2.62;
  card(`<h2>${r.name}</h2><p>${r.text}</p>`); fly(view('room', k), hop ? 950 : 1250, () => { if (done) done(); else foc(PICS.find(p => p.k === k && p.goal < .5)?.b || $('#next')); }, hop); say(r.name + '. ' + r.text);
}
function leave() { const k = st.room; st.mode = 'house'; st.room = -1; cls('house'); fly(view('house'), 1100, () => foc(ROOMS[k]?.b)); }
async function take(id, pic) {
  if (!tile.ready) return; const c = byId[id]; st.cake = { id, pic }; st.back = st.mode === 'cake' ? st.back : st.mode; st.mode = 'cake'; Object.assign(tile, { gx: 0, gy: 0, rx: 0, ry: 0, gz: 1, zoom: 1, cut: 0, cutGoal: 0, cutV: 0, press: 0 }); knife(false); cls('cake');
  const t = await photo(id); tile.halves.forEach(h => h.mF.uniforms.pic.value = t); cakeCard(); const f0 = st.fly || 0; play(820, t => st.fly = mix(f0, 1, heavy(t)), () => { st.fly = 1; foc($('#cutit')); }); say(c.name + '. ' + c.text);
}
function cakeCard() { const c = byId[st.cake.id], cut = tile.cutGoal > 0; card(`<h2>${c.name}</h2><p>${c.text}</p><p class="small">${cut ? 'The slice is a drawing, since there\'s no photo of this cake cut open yet.' : 'Drag the cake to turn it, or pinch to get closer.'}</p><div class="acts"><button class="bis rasp" id="cutit">${cut ? 'Close the cut' : 'Cut the cake'}</button><button class="bis" id="like">Order one like this</button></div>`); }
function putBack(then) { knife(false); tile.gx = tile.gy = 0; tile.gz = 1; tile.cutGoal = 0; const c = st.cake, m = st.back; play(620, t => { st.fly = 1 - heavy(t); }, () => { st.fly = 0; st.cake = null; st.mode = m; cls(m); if (then) return then(); if (m === 'room') { const r = ROOMS[st.room]; card(`<h2>${r.name}</h2><p>${r.text}</p>`); c.pic?.b && setTimeout(() => foc(c.pic.b), 30); } if (st.toList) { st.toList = 0; showList(); } need(); }); }

// ---------- the knife
const K = $('#knife'); let kp = null;
function knife(on) { st.knife = on; st.knifeAuto = 0; K.style.opacity = on ? 1 : 0; if (on) { tile.gx = tile.gy = 0; tile.gz = 1; const s = tileSpot(); kp = { x: s.x + s.s * .1, y: s.y - s.s * .62 }; moveKnife(); } else tile.press = 0; need(); }
function moveKnife() { K.style.transform = `translate(${kp.x - 27}px,${kp.y - 300}px)`; }
function knifeTo(x, y) {                                    // tip follows the finger; the sponge gives a little before it parts
  const s = tileSpot(); kp = { x: clamp(x, s.x - s.s * .3, s.x + s.s * .3), y }; const u = (y - (s.y - s.s * .5)) / s.s; tile.at = clamp((kp.x - s.x) / s.s, -.3, .3); tile.press = u > 0 && u < 1 ? Math.sin(Math.min(1, u * 1.2) * Math.PI) : 0; moveKnife(); if (u >= .96) cutDone(); need();
}
function cutDone() { const s = tile.at; knife(false); tile.cutGoal = 1; tile.gz = narrow() ? .80 : 1; burst(tileScene, u => { const p = tile.g.position, k = tile.g.scale.x; return [p.x + s * k + (Math.random() - .5) * .1, p.y + (u - .5) * k, .1, 1.1]; }, 6); cakeCard(); say('The cake is cut. Inside there are three layers of sponge with cream and jam.'); }
function autoCut() { const s = tileSpot(), x = kp.x; st.knifeAuto = 1; play(700, t => { if (st.knife) knifeTo(x + (s.x + s.s * .1 - x) * t, mix(s.y - s.s * .62, s.y + s.s * .52, heavy(t))); }); }

// ---------- pointers
const cv = $('#gl'), pts = new Map(); let p0;
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); p0 = { x: e.clientX, y: e.clientY, gx: tile.gx, gy: tile.gy, door: st.door, z: tile.gz, moved: 0 }; if (anim && st.mode !== 'cake') anim.skip(); });
cv.addEventListener('pointermove', e => {
  if (st.knife && !st.knifeAuto && (pts.size || e.pointerType === 'mouse')) { if (pts.size) knifeTo(e.clientX, e.clientY); else { const s = tileSpot(); kp = { x: e.clientX, y: Math.min(e.clientY, s.y - s.s * .5) }; moveKnife(); } return; }
  if (!pts.has(e.pointerId)) return; if (pts.size === 2) { const [a, b] = [...pts.values()], d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); pts.set(e.pointerId, [e.clientX, e.clientY]); const [c, d] = [...pts.values()]; if (st.cake) { tile.gz = clamp(tile.gz * Math.hypot(c[0] - d[0], c[1] - d[1]) / d0, .8, 1.9); need(); } return; }
  pts.set(e.pointerId, [e.clientX, e.clientY]); const dx = e.clientX - p0.x, dy = e.clientY - p0.y; p0.moved = Math.max(p0.moved, Math.hypot(dx, dy));
  if (st.mode === 'closed' && p0.moved > 6) { st.grab = 1; st.doorGoal = clamp(p0.door - dx / Math.min(W, 520) * 2.6, .02, 2.62); need(); if (st.doorGoal > 1.1) openHouse(); }
  if (st.mode === 'cake') { tile.gy = p0.gy + dx * .011; tile.gx = clamp(p0.gx + dy * .009, -1.1, 1.1); need(); }
});
const up = e => { if (!pts.delete(e.pointerId)) return; if (st.mode === 'closed') { if (p0.moved < 7) openHouse(); else { st.grab = 0; clock = 0; need(); } } if (st.knife && !st.knifeAuto) { tile.press = 0; const s = tileSpot(); if (kp.y > s.y - s.s * .5) kp.y = s.y - s.s * .62; moveKnife(); need(); } };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
addEventListener('wheel', e => { if (B.classList.contains('listing')) return; if (st.mode === 'closed' && e.deltaY > 8) openHouse(); if (st.mode === 'cake') { tile.gz = clamp(tile.gz * Math.exp(-e.deltaY * .0012), .8, 1.9); need(); } }, { passive: true });

// ---------- controls
$('#open').onclick = openHouse; $('#skip').onclick = () => { anim?.skip(); st.door = st.doorGoal; need(); };
const goBack = () => { if (B.classList.contains('listing')) return hideList(); if (st.knife) { knife(false); return; } if (st.mode === 'cake') putBack(); else if (st.mode === 'room') leave(); else if (st.mode === 'house') shut(); };
$('#back').onclick = goBack; const turn = d => enter((st.room + d + 7) % 7); $('#prev').onclick = () => turn(-1); $('#next').onclick = () => turn(1);
$('#card').onclick = e => { const id = e.target.id; if (id === 'cutit') { if (tile.cutGoal > 0) { tile.cutGoal = 0; tile.gz = 1; cakeCard(); need(); } else if (st.knife) autoCut(); else { knife(true); e.target.textContent = 'Cut it for me'; $('#card .small').textContent = 'Drag the knife down through the cake.'; say('Drag the knife down through the cake, or press the button again.'); } } if (id === 'like') { st.toList = 0; putBack(() => enter(6)); } };
addEventListener('keydown', e => {
  if (e.key === 'Escape') { e.preventDefault(); return goBack(); } if (B.classList.contains('listing')) return; const a = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!a) return;
  if (st.mode === 'cake') { e.preventDefault(); tile.gy += a[0] * .3; tile.gx = clamp(tile.gx + a[1] * .2, -1.1, 1.1); need(); } else if (st.mode === 'room' && a[0]) { e.preventDefault(); turn(a[0]); } else if (st.mode === 'house') { e.preventDefault(); const f = ROOMS.findIndex(r => r.b === document.activeElement), k = f < 0 ? 1 : a[1] ? (f === 0 ? (a[1] > 0 ? 1 : 0) : f + a[1] * 2 < 1 ? 0 : Math.min(6, f + a[1] * 2)) : clamp(f + a[0], 0, 6); ROOMS[k].b.focus(); }
});
$('#tray').onclick = e => { const f = e.target.dataset.f; if (!f) return; st.filter = f; document.querySelectorAll('#tray button').forEach(b => b.setAttribute('aria-pressed', b === e.target)); let n = 0; PICS.forEach(p => { const on = f === 'all' || byId[p.id].occ === f; p.goal = on ? 0 : 1; n += on; }); ROOMS.forEach((r, k) => r.goal = f === 'all' || PICS.some(p => p.k === k && p.goal === 0) ? 1 : 0); say(`${n} pictures in the house match.`); rowsFor(); need(); };

// ---------- the plain list
const rows = $('#rows'); CAKES.forEach(c => { const li = document.createElement('li'); li.innerHTML = `<button data-id="${c.id}"><img src="photos/${c.id}.jpg" alt="" loading="lazy" width="84" height="84"><span><b>${c.name}</b><span>${c.label || 'Occasion not recorded'}</span></span></button>`; li.c = c; rows.append(li); });
const rowsFor = () => { const q = $('#q').value.trim().toLowerCase(); [...rows.children].forEach(li => { const c = li.c; li.hidden = !(`${c.name} ${c.label} ${c.text} ${c.occ}`.toLowerCase().includes(q)); }); }; $('#q').oninput = rowsFor;
function showList() { $('#list').hidden = false; B.classList.add('listing'); $('#unlist').focus({ focusVisible: false }); }
function hideList() { $('#list').hidden = true; B.classList.remove('listing'); $('#tolist').focus({ focusVisible: false }); need(); }
$('#tolist').onclick = showList; $('#unlist').onclick = hideList;
rows.onclick = e => { const b = e.target.closest('button'); if (!b || !gl) return; hideList(); if (st.mode === 'closed') { st.mode = 'house'; cls('house'); st.door = st.doorGoal = 2.62; st.cam = view('house'); } const go = () => { st.toList = 1; take(b.dataset.id, st.mode === 'room' ? PICS.find(p => p.id === b.dataset.id && p.k === st.room) : null); }; if (st.cake) { st.toList = 0; putBack(go); } else go(); };

function size() { W = innerWidth; H = innerHeight; gl.setSize(W, H, false); st.cam = view(st.mode === 'cake' ? st.back : st.mode, st.room); cardH = $('#card').offsetHeight + 16; need(); }
addEventListener('resize', () => gl && size());
// for checking: jump to a state and hold the clock
window.__go = async (s, a, t) => { frozen = true; const run = n => { for (let i = 0; i < n; i++) step(1 / 60); }; if (s === 'open') openHouse(); if (s === 'room') enter(a); if (s === 'cake') await take(a, PICS.find(p => p.id === a && p.k === st.room)); if (s === 'cut') { tile.at = a || 0; cutDone(); } if (s === 'filter') $(`[data-f=${a}]`).click(); if (s === 'back') goBack(); if (s === 'door') { st.door = st.doorGoal = +a; } run(Math.round((t ?? 4) * 60)); draw(); return { tris: drawn, calls: draw.calls, mode: st.mode, tile: !!tile.ready, rooms: rooms.filter(Boolean).length, u: [uni.dim.value, uni.blur.value, uni.shade.value, ...uni.lit.value], err: gl.getContext().getError(), lost: gl.getContext().isContextLost() }; };
window.__st = () => ({ mode: st.mode, room: st.room, cake: st.cake?.id, cut: +tile.cut?.toFixed(2), goal: tile.cutGoal, door: +st.door.toFixed(2), anim: !!anim, knife: st.knife, raf: !!raf, spot: st.cake && tileSpot(), turn: [tile.gx, tile.gy], focus: document.activeElement?.id || document.activeElement?.innerText || document.activeElement?.getAttribute('aria-label') });
window.__play = () => { frozen = false; need(); };
build().catch(e => { console.error(e); B.classList.add('flat'); B.classList.remove('closed'); $('#hello').hidden = true; $('#unlist').hidden = true; rows.querySelectorAll('button').forEach(b => { b.querySelector('span span').textContent = byId[b.dataset.id].text; }); showList(); });
