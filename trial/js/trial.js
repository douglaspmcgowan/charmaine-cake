// trial.js: the same two screens made three ways. live: drawn by this device from the icing's shape. film: only pictures rendered ahead. mix: those pictures, with the spreading and the dents live on top.
import * as T from 'three'
import { W, H, quad, pass, draw, target, unpack, Icing, COMMON } from './icing.js'
const $ = q => document.querySelector(q), cv = $('#c'), go = $('#go'), say = $('#say'), still = matchMedia('(prefers-reduced-motion:reduce)').matches
let R; try { R = new T.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' }) } catch (e) { say.textContent = 'This phone or browser can’t draw 3D, so the trials can’t run here.'; throw e }
const N = 36, LOADS = 28, S = { way: 'mix', kind: 'frosting', place: 'home', t: 0, land: 0, turn: 0, spin: 1, press: 0, want: 0, ready: false }
{ const [a, b] = location.hash.slice(1).split('-'); if (['live', 'film', 'mix'].includes(a)) S.way = a; if (['fondant', 'frosting'].includes(b)) S.kind = b }
R.outputColorSpace = T.SRGBColorSpace; R.toneMapping = T.NeutralToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap
const V2 = (x, y) => new T.Vector2(x, y), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }

// ---- files
const tex = {}, blank = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true
// The pictures travel in bundles, so a phone asks for a few files and not two hundred.
const bundles = {}, bundle = b => bundles[b] ||= fetch(b + '.bin').then(r => { if (!r.ok) throw new Error('missing ' + b); return r.arrayBuffer() }).then(a => { const n = new DataView(a).getUint32(0, true); return { a, from: 4 + n, list: JSON.parse(new TextDecoder().decode(new Uint8Array(a, 4, n))) } }).catch(e => { delete bundles[b]; throw e })
const urls = {}, find = async f => { const [k, n] = f.split('/'); if (k === 'cake') return f; if (urls[f]) return urls[f]; const m = n.slice(0, -5), b = await bundle(`${k}-${m.includes('-load') ? 'load' : m.startsWith('turn') ? 'turn' : m.startsWith('gallery') ? 'gallery' : 'home'}`), q = b.list[m]; if (!q) throw new Error('missing ' + f); return urls[f] ||= URL.createObjectURL(new Blob([new Uint8Array(b.a, b.from + q[0], q[1])], { type: 'image/webp' })) }
const load = (f, raw) => tex[f] ||= new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); t.colorSpace = T.NoColorSpace; t.generateMipmaps = false; t.minFilter = raw ? T.NearestFilter : T.LinearFilter; t.magFilter = raw ? T.NearestFilter : T.LinearFilter; t.needsUpdate = true; ok(t) }; i.onerror = () => { delete tex[f]; no(new Error('missing ' + f)) }; find(f).then(u => { i.src = u }, i.onerror) })
const forms = {}, form = async (k, p, n) => forms[k + p + n] ||= unpack(R, await load(`${k}/${p}-form${n}.webp`, 1), n ? null : await load(`${k}/${p}-when.webp`, 1)).texture
const pics = {}, pic = f => { if (!pics[f]) { const i = new Image(); pics[f] = i; i.ok = false; i.done = find(f).then(u => { i.src = u; return i.decode() }).then(() => { i.ok = true }); i.done.catch(() => { delete pics[f] }) } return pics[f] }           // turning pictures stay compressed until they're due
class Slot { constructor() { this.t = null; this.f = '' } set(f) { if (f === this.f) return this.t; const i = pic(f); if (!i.ok) return this.t; this.t?.dispose(); this.t = new T.Texture(i); this.t.generateMipmaps = false; this.t.minFilter = T.LinearFilter; this.t.needsUpdate = true; this.f = f; return this.t } }

// ---- where the screen's pixels fall on the page
const view = { k: 1, x: 0, y: 0, w: 1, h: 1 }
function size() { const w = innerWidth, h = innerHeight, bar = 40; R.setPixelRatio(Math.min(devicePixelRatio || 1, S.way === 'live' ? 2 : 2.5)); R.setSize(w, h, false); const k = Math.min(w / W, (h - bar) / (.872 * H) / .88), ky = Math.min(k, (h - bar) / (.872 * H)); Object.assign(view, { k, ky, w, h, x: w / 2, y: bar + (h - bar) / 2 - (.530 - .5) * H * ky })
  const b = [-1.33, -2.78, 2.66, .74]; Object.assign(go.style, { left: view.x + b[0] * k + 'px', top: view.y - b[1] * ky + 'px', width: b[2] * k + 'px', height: b[3] * ky + 'px' })
  snap.setSize(Math.round(w * R.getPixelRatio()), Math.round(h * R.getPixelRatio())); camera() }
const at = e => [(e.clientX - view.x) / view.k + W / 2, H / 2 - (e.clientY - view.y) / view.ky]
const snap = new T.WebGLRenderTarget(4, 4, { depthBuffer: false }), icing = new Icing(R)

// ---- pictures (film and mix)
const L = `vec3 lit(vec2 g){vec3 n=normalize(vec3(-g,1.));float a=max(0.,dot(n,normalize(vec3(-6.,8.,6.6)))),b=max(0.,dot(n,normalize(vec3(7.,-3.,8.)))),c=max(0.,dot(n,normalize(vec3(0.,9.,9.))));return .30+a*vec3(.62,.58,.55)+b*.16+c*.18;}
float shine(vec2 g){vec3 n=normalize(vec3(-g,1.)),h=normalize(normalize(vec3(-6.,8.,6.6))+vec3(0.,0.,1.));return pow(max(0.,dot(n,h)),46.);}`
const U = {}; for (const k of ['hA', 'hB', 'sim', 'plain', 'words', 'full', 'mask', 'prev', 'fa', 'fb', 'ahead', 'behind', 'l0', 'l1', 'pr0', 'pr1']) U[k] = { value: blank }
Object.assign(U, { t: { value: 0 }, fr: { value: 1 }, land: { value: 0 }, turnf: { value: 0 }, cell: { value: V2(0, 0) }, turning: { value: 0 }, film: { value: 0 }, lf: { value: 0 }, lon: { value: 0 }, pf: { value: 0 }, pon: { value: 0 }, old: { value: 0 }, map: { value: new T.Vector4() } })
const picture = pass(`precision highp float;varying vec2 v;${COMMON}${L}
uniform sampler2D plain,words,full,mask,prev,fa,fb,ahead,behind,l0,l1,pr0,pr1;uniform float land,turnf,turning,film,lf,lon,pf,pon,old;uniform vec2 cell;uniform vec4 map;
float box(vec2 q,vec2 f){vec2 a=smoothstep(vec2(0.),f,q)*smoothstep(vec2(0.),f,1.-q);return a.x*a.y;}
vec2 flow(sampler2D s,float i,vec2 q){float n=36.;i=mod(i,n);vec2 c=vec2(mod(i,6.),floor(i/6.));q=clamp(q,.006,.994);return (texture2D(s,vec2((c.x+q.x)/6.,1.-(c.y+q.y)/6.)).rg-.5)*.6;}
vec3 cakes(vec2 u,vec3 c){vec2 q=vec2(u.x,(1.-u.y-.335)/.48);if(inside(q)<.5)return c;vec2 s=vec2(1./P.x,-1./(P.y*.48));vec2 A=q-turnf*flow(ahead,cell.x,q)*s,B=q-(1.-turnf)*flow(behind,cell.y,q)*s;
 vec3 a=texture2D(fa,vec2(A.x,1.-A.y)).rgb,b=texture2D(fb,vec2(B.x,1.-B.y)).rgb;return mix(c,mix(a,b,turnf),box(q,vec2(.0001,.05)));}
void main(){vec2 raw=vec2(gl_FragCoord.x*map.x+map.z,gl_FragCoord.y*map.y+map.w);float in_=inside(raw);vec3 under=mix(vec3(.984,.945,.886),texture2D(prev,v).rgb,old);
 if(film>.5){vec2 f=mix(fold(raw),raw,in_);vec3 c=mix(texture2D(plain,f).rgb,texture2D(full,f).rgb,in_);if(turning>.5&&in_>.5)c=cakes(raw,c);if(pon>0.&&in_>.5){vec2 q=vec2(raw.x,(1.-raw.y-.79)/.17);if(inside(q)>.5){vec2 z=vec2(q.x,1.-q.y);c=mix(c,mix(texture2D(pr0,z).rgb,texture2D(pr1,z).rgb,pf),box(q,vec2(.0001,.12))*pon);}}
  if(lon>0.)c=mix(c,mix(texture2D(l0,f).rgb,texture2D(l1,f).rgb,lf),lon);gl_FragColor=vec4(c,1.);return;}
 Spot s=spot(raw);vec3 c0=texture2D(plain,s.u).rgb,c1=texture2D(words,s.u).rgb;vec3 c=mix(c0,c1,s.b);float still_=in_*land;vec4 home=vec4(0.);
 float mk=texture2D(mask,raw).r;vec3 whole=texture2D(full,s.u).rgb;
 if(pon>0.&&in_>.5){vec2 q=vec2(s.u.x,(1.-s.u.y-.79)/.17);if(inside(q)>.5){vec2 z=vec2(q.x,1.-q.y);whole=mix(whole,mix(texture2D(pr0,z).rgb,texture2D(pr1,z).rgb,pf),box(q,vec2(.0001,.12))*pon);}}
 {vec2 o=vec2(.004,.002);float near=max(max(texture2D(mask,s.u).r,texture2D(mask,s.u+o).r),max(texture2D(mask,s.u-o).r,texture2D(mask,s.u+vec2(o.x,-o.y)).r));whole=mix(whole,c,smoothstep(.0,.25,near)*(1.-mk)*step(.0004,distance(s.u,raw)));whole=mix(whole,texture2D(full,raw).rgb,mk);}float sh=ease_(land);c=mix(c,whole,in_*sh*(1.-mk*step(land,.999)));
 vec2 push=s.g-s.g0*s.a;s.g=s.g0*s.a+push/(1.+.9*length(push));vec3 g=lit(s.g)/lit(s.g0*s.a);float bare_=1.-s.a;c=mix(under,c,s.c);
 g=mix(g,lit(s.g),bare_*step(.004,heap(s.u)));float gl=(shine(s.g)-shine(s.g0*s.a))*mix(.10,.13,fr);float cover=mk*step(.999,land);if(turning>.5&&land>.999)cover=smoothstep(1.,.8,length((vec2(raw.x,1.-raw.y)-vec2(.5,.52))/vec2(.45,.17)));
 vec3 e=c*pow(clamp(g,vec3(.25),vec3(1.7)),mix(vec3(.62),vec3(.24,.60,.50),step(g,vec3(1.)))*mix(.45,1.,s.c))*(1.+clamp(s.d,-.12,0.)*1.1)+max(gl,-.05)*vec3(1.,.97,.95);e=mix(e,c,cover);
 if(in_>.5&&land>.0&&land<1.){float up=pow(1.-land,2.);float k=1.+up*.35;vec2 o=(raw-vec2(.5,.5+up*.42))/k+vec2(.5,.5);float m=texture2D(mask,o).r*inside(o)*smoothstep(0.,.12,land);e=mix(e,texture2D(full,o).rgb,m);}
 if(turning>.5&&land>.999&&in_>.5){vec3 z=cakes(raw,e);float keep=smoothstep(.0,.05,abs(s.d)+length(s.g-s.g0)*.12)*(1.-cover);e=mix(z,e,keep);}
 gl_FragColor=vec4(e,1.);}`.replace('float box(', 'float ease_(float x){return smoothstep(.8,1.,x);}float box('), U)

// ---- live
const world = new T.Scene(), eye = new T.PerspectiveCamera(20, 1, 5, 40), rig = { }
function camera() { const { w, h, k, ky, x, y } = view, d = 24; eye.position.set(0, 0, d); const l = -x / k, t = y / ky, n = 5 / d; eye.near = 5; eye.far = 40; eye.projectionMatrix.makePerspective(l * n, (l + w / k) * n, t * n, (t - h / ky) * n, 5, 40); eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert() }
const live = { U: { hA: { value: blank }, hB: { value: blank }, sim: { value: blank }, t: U.t, fr: U.fr, ink0: { value: blank }, ink1: { value: blank }, hP: { value: blank }, inkP: { value: blank }, old: { value: 0 } } }
function stage() {
  const g = new T.PlaneGeometry(W * 2, H * 1.3, innerWidth > 700 ? 420 : 340, 480), m = new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: .42, sheen: .0, clearcoat: .3, clearcoatRoughness: .38 })
  const decl = COMMON + 'uniform sampler2D ink0,ink1,hP,inkP;uniform float old;', put = 'vec2 raw=position.xy/P+.5;Spot s=spot(raw);transformed.z+=s.h+texture2D(hP,s.u).x*old*(1.-s.a)*inside(raw);vRaw=raw;'
  m.onBeforeCompile = s => { Object.assign(s.uniforms, live.U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRaw;' + decl).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + put)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRaw;vec3 tone(vec3 c){return pow(c,vec3(2.2));}' + decl)
      .replace('#include <map_fragment>', 'Spot s=spot(vRaw);vec3 ink=mix(tone(texture2D(ink0,s.u).rgb),tone(texture2D(ink1,s.u).rgb),s.b);vec3 under=mix(vec3(.96,.87,.75),tone(texture2D(inkP,s.u).rgb),old);diffuseColor.rgb=mix(under,ink,s.c);')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nvec2 gr=s.g+texture2D(hP,s.u).yz*old*(1.-s.a);normal=normalize(vec3(-gr,1.));')
      .replace('#include <opaque_fragment>', 'outgoingLight*=mix(vec3(.62,.50,.52),vec3(1.),shade_(vRaw,top_(vRaw)));outgoingLight+=diffuseColor.rgb*vec3(.10,.035,.03)*(1.-clamp(luminance_(reflectedLight.directDiffuse),0.,1.));\n#include <opaque_fragment>').replace('void main() {', `float top_(vec2 r){vec2 u=clamp(r,.001,.999);return mix(texture2D(hA,u).x,texture2D(hB,u).x,piped(u))*laid(u)+texture2D(sim,u).r;}
float shade_(vec2 r,float h){float o=0.;for(int i=1;i<9;i++){float d=float(i*i)*.0042+.004;o=max(o,(top_(r+vec2(-.579,.815)*d/P)-h-d*.80)/(.018+d*.35));}return 1.-clamp(o,0.,1.)*.62;}
float luminance_(vec3 c){return dot(c,vec3(.3,.6,.1));}\nvoid main() {`) }
  const cast = put.replace('s.h+', '(texture2D(hA,s.u).x*s.a)+'); const dm = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); dm.onBeforeCompile = s => { Object.assign(s.uniforms, live.U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRaw;' + decl).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + cast) }
  const page = new T.Mesh(g, m); page.customDepthMaterial = dm; page.castShadow = page.receiveShadow = true; page.frustumCulled = false; world.add(page); rig.page = page
  const key = new T.DirectionalLight(0xfff0dc, 2.5); key.position.set(-5.4, 7.6, 9); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); Object.assign(key.shadow.camera, { left: -5.2, right: 5.2, top: 5.2, bottom: -5.2, near: 2, far: 24 }); key.shadow.radius = 4.5; key.shadow.bias = -.0012; key.shadow.normalBias = .02
  const fill = new T.DirectionalLight(0xe4ebff, .5); fill.position.set(7, -3, 8); const top = new T.DirectionalLight(0xfffaf4, .45); top.position.set(0, 9, 9); world.add(key, fill, top)
  const env = new T.Scene(); env.background = new T.Color(.62, .56, .55); const lamp = (x, y, z, s, b) => { const q = new T.Mesh(new T.SphereGeometry(s, 24, 16), new T.MeshBasicMaterial({ color: new T.Color(b, b * .96, b * .9) })); q.position.set(x, y, z); env.add(q) }; lamp(-6, 8, 7, 2.6, 7); lamp(8, -3, 8, 3.5, 1.6); lamp(0, 9, 5, 3, 2.2); const floor = new T.Mesh(new T.BoxGeometry(40, 40, 1), new T.MeshBasicMaterial({ color: new T.Color(.62, .26, .30) })); floor.position.z = -7; env.add(floor); const pm = new T.PMREMGenerator(R); world.environment = pm.fromScene(env, .03).texture; world.environmentIntensity = .62 }
async function mesh() { if (rig.cake) return; const [j, b] = await Promise.all([fetch('cake/cake.json').then(r => r.json()), fetch('cake/cake.bin').then(r => r.arrayBuffer())]); if (rig.cake) return
  const g = new T.BufferGeometry(), p = new T.BufferAttribute(new Int16Array(b, 0, j.verts * 3), 3, true), n = new Int8Array(b, j.verts * 6, j.verts * 3); g.setAttribute('position', p); g.setAttribute('normal', new T.BufferAttribute(n, 3, true)); g.setIndex(new T.BufferAttribute(new Uint32Array(b.slice(b.byteLength - j.index * 4)), 1)); const mats = []
  j.parts.forEach((q, i) => { g.addGroup(q.start, q.count, i); mats.push(new T.MeshPhysicalMaterial({ color: new T.Color(...q.color), roughness: q.metal ? .36 : .44, metalness: q.metal, side: T.DoubleSide, envMapIntensity: q.metal ? 1.7 : 1 })) }); rig.board = mats[j.parts.findIndex(q => q.name === 'board')]
  const m = new T.Mesh(g, mats); m.scale.setScalar(j.scale); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.rotation.order = 'XYZ'; rig.spin = new T.Group(); rig.spin.add(m); rig.cake = new T.Group(); rig.cake.add(rig.spin); rig.foot = j.foot; world.add(rig.cake) }
function pose() { if (!rig.cake) return; const home = S.place === 'home', s = S.land, up = 2.6 * (1 - s) ** 2; rig.cake.visible = s > .001; rig.board.visible = !home; const tip = home ? 33 : 24; rig.cake.rotation.x = (tip - 90) * Math.PI / 180; rig.spin.rotation.z = home ? 0 : S.turn * Math.PI / 180
  if (home) { rig.spin.position.z = -rig.foot * 1.0377 - .12; rig.spin.scale.setScalar(1.0377); rig.cake.position.set(0, -.62 + up * .9, .30 + up) } else { rig.spin.position.z = 0; rig.spin.scale.setScalar(1); rig.cake.position.set(0, .10 + up * .9 + Math.sin(now / 900) * .02, 1.25 + up) } }

// ---- the run of things
let now = 0, last = 0, run = 0, need = 0, got = 0
async function enter(first) {
  const id = ++run, { kind: k, place: p, way } = S; S.ready = false; document.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-pressed', b.dataset.way ? b.dataset.way === way : b.dataset.kind === k)); go.textContent = p === 'home' ? 'See the cakes' : 'Back home'; say.textContent = ''
  if (!first && way !== 'live') { size.last = 1; paint(snap) }
  const jobs = []; need = got = 0; const want = q => { need++; const j = q.then(x => { got++; return x }); jobs.push(j); return j }
  try {
    if (way === 'live') { if (!rig.page) stage(); const u = live.U, prev = first ? null : [u.hB.value, u.ink1.value]; want(mesh()); const q = [form(k, p, 0), form(k, p, 1), load(`${k}/${p}-ink0.webp`), load(`${k}/${p}-ink1.webp`)].map(want); const r = await Promise.all(q); await Promise.all(jobs); if (id !== run) return; if (!first && S.land > 0) { await lift(id); if (id !== run) return } u.old.value = prev ? 1 : 0; if (prev) { u.hP.value = prev[0]; u.inkP.value = prev[1] } [u.hA.value, u.hB.value, u.ink0.value, u.ink1.value] = r }
    else { const f = n => want(load(`${k}/${p}${n}.webp`)), base = [f('-plain'), f('-words'), f(''), f('-cake')]; let frm = []; if (way === 'mix') frm = [want(form(k, p, 0)), want(form(k, p, 1))]; else for (let i = 0; i < LOADS; i++) want(pic(`${k}/${p}-load${String(i).padStart(2, '0')}.webp`).done)
      const fl = p === 'gallery' ? [want(load('cake/ahead.webp')), want(load('cake/behind.webp'))] : []; const r = await Promise.all(base), q = await Promise.all(frm), z = await Promise.all(fl); await Promise.all(jobs); if (id !== run) return;[U.plain.value, U.words.value, U.full.value, U.mask.value] = r; if (q[0])[U.hA.value, U.hB.value] = q; if (z[0])[U.ahead.value, U.behind.value] = z; U.old.value = first || way === 'film' ? 0 : 1; if (p === 'gallery') for (let i = 0; i < N; i++) pic(name(i)); else for (const i of [1, 2, 3]) pic(`${k}/press${i}.webp`) }
  } catch (e) { if (id === run) say.textContent = 'Some of this version didn’t load. Check the connection, then press its name to try again.'; console.error(e); return }
  icing.kind = U.fr.value = k === 'frosting' ? 1 : 0; icing.clear(); S.t = still ? 1 : 0; S.land = still ? 1 : 0; S.turn = 0; S.press = S.want = 0; S.ready = true }
const lift = id => new Promise(ok => { const f = () => { S.land = Math.max(0, S.land - .05); if (S.land <= 0 || id !== run) ok(); else requestAnimationFrame(f) }; f() })
const name = i => `${S.kind}/turn${String((i % N + N) % N).padStart(2, '0')}.webp`, A = new Slot(), B = new Slot(), LA = new Slot(), LB = new Slot(), PA = new Slot(), PB = new Slot()
function paint(to) {
  const r = to ? 1 : 1, pr = R.getPixelRatio(), h = view.h * pr; U.map.value.set(1 / (pr * view.k * W), 1 / (pr * view.ky * H), .5 - view.x / (view.k * W), .5 - (view.h - view.y) / (view.ky * H)); U.t.value = S.t; U.land.value = S.land; U.film.value = S.way === 'film' ? 1 : 0; U.sim.value = icing.a.texture; U.prev.value = to ? blank : snap.texture
  const g = S.place === 'gallery'; U.turning.value = 0; if (g) { const a = S.turn / 360 * N, i = Math.floor(a); if (pic(name(i)).ok && pic(name(i + 1)).ok) { U.fa.value = A.set(name(i)); U.fb.value = B.set(name(i + 1)); U.cell.value.set(((i % N) + N) % N, (((i + 1) % N) + N) % N); U.turnf.value = a - i; U.turning.value = 1 } }
  U.pon.value = 0; if (!g && S.press > .01) { const q = S.press * 3, i = Math.min(2, Math.floor(q)), f = n => `${S.kind}/press${n}.webp`; if (pic(f(1)).ok && pic(f(3)).ok && pic(f(2)).ok) { U.pr1.value = PB.set(f(Math.max(1, i + 1))); U.pr0.value = i ? PA.set(f(i)) : U.pr1.value; U.pf.value = q - i; U.pon.value = i ? 1 : q } }
  U.lon.value = 0; if (S.way === 'film' && S.t < 1.12) { const q = clamp(S.t * LOADS - .6, 0, LOADS - 1), i = Math.min(LOADS - 1, Math.floor(q)), f = n => `${S.kind}/${S.place}-load${String(n).padStart(2, '0')}.webp`; const x = LA.set(f(i)), y = LB.set(f(Math.min(LOADS - 1, i + 1))); if (x && y) { U.l0.value = x; U.l1.value = y; U.lf.value = 0; U.lon.value = 1 - ease(1, 1.12, S.t) } }
  if (to) draw(R, picture, to); else { R.setRenderTarget(null); draw(R, picture, null) } }
function tick(ms, one) { if (!one) requestAnimationFrame(tick); if (TRIAL.hold && !one) return; now = ms; const dt = Math.min(.05, (ms - last) / 1000 || .016); last = ms; if (!S.ready) { if (S.way === 'live' && rig.page && live.U.hB.value !== blank) { pose(); R.render(world, eye) } return }
  if (S.t < 1.2) S.t += dt / (S.place === 'home' ? 3.6 : 2.6); if (S.t > .93 || still) S.land = Math.min(1, S.land + dt / 1.0)
  S.press += (S.want - S.press) * Math.min(1, dt * 16); if (S.place === 'gallery' && !hand.cake && S.land >= 1) { S.turn += dt * ((still ? 0 : 16) + S.spin); S.spin *= Math.exp(-dt * 2.2) }
  if (S.way !== 'film') icing.step(dt)
  if (S.way === 'live') { live.U.sim.value = icing.a.texture; U.t.value = S.t; if (S.press > .02) icing.busy = 2; pose(); R.render(world, eye) } else paint() }

// ---- hands
const hand = { p: null, cake: false }, over = q => S.place === 'gallery' ? Math.hypot((q[0] - W / 2) / 1.7, (q[1] - H / 2 - .1) / 1.55) < 1 : Math.hypot((q[0] - W / 2) / 1.35, (q[1] - H / 2 - .25) / 1.35) < 1
const dab = (a, b, on = 1) => icing.kind ? icing.push(a, b, .17, on, .075) : icing.push(a, b, .34, on, .32)
cv.addEventListener('pointerdown', e => { if (!S.ready) return; const q = at(e); hand.p = q; hand.x = e.clientX; hand.cake = S.place === 'gallery' && over(q); hand.no = !hand.cake && over(q); cv.setPointerCapture(e.pointerId); if (!hand.cake && !hand.no && S.way !== 'film') dab(q, q) })
cv.addEventListener('pointermove', e => { if (!hand.p) return; const q = at(e); if (hand.cake) { const d = (e.clientX - hand.x) / view.k * 38; S.turn += d; S.spin = d * 22; hand.x = e.clientX } else if (!hand.no && S.way !== 'film' && Math.hypot(q[0] - hand.p[0], q[1] - hand.p[1]) > .02) dab(hand.p, q); hand.p = q })
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => { hand.p = null; hand.cake = false })
const down = () => { S.want = 1; if (S.ready && S.way !== 'film' && (S.way === 'live' || S.place === 'gallery')) { const y = H / 2 - 3.15; for (let i = 0; i < 5; i++) icing.push([W / 2 - .9, y], [W / 2 + .9, y], .36, .45, icing.kind ? .0 : .10) } }, up = () => { S.want = 0 }
go.addEventListener('pointerdown', down); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) go.addEventListener(n, up)
go.addEventListener('click', () => { if (!S.ready) return; S.want = 1; if (!S.press) down(); setTimeout(() => { S.want = 0; S.next = S.place === 'home' ? 'gallery' : 'home'; if (S.way !== 'live') { size.last = 1; paint(snap) } swap() }, 190) })
async function swap() { if (S.way === 'live') { const u = live.U; S.ready = false; const id = ++run; await lift(id); if (id !== run) return; run-- } S.place = S.next; enter(false) }
document.querySelectorAll('nav button').forEach(b => b.addEventListener('click', () => { if (b.dataset.way) S.way = b.dataset.way; else S.kind = b.dataset.kind; try { history.replaceState(null, '', '#' + S.way + '-' + S.kind) } catch { } A.f = B.f = ''; size(); enter(true) }))
addEventListener('resize', size); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); say.textContent = 'The phone ran out of drawing memory. Reload the page to carry on.' })
window.TRIAL = { S, icing, R, rig, live, tick, dab, hold: false }; size(); enter(true); requestAnimationFrame(tick)
