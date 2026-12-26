/* Glaze: the live half. One WebGL2 context draws everything; each place on the page
   that shows it is a plain 2D canvas, so no component ever owns a context. */
(() => {
'use strict';
const { COMMON, RENDER, HERO } = window.GlazeGLSL;
const here = (document.currentScript && document.currentScript.src || location.href).replace(/[^/]*$/, '');
const asset = (n) => here + 'assets/' + n;
const query = new URLSearchParams(location.search);
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = (t) => t * t * (3 - 2 * t);
const C = { cassis: [.058, .004, .011], cassis2: [.27, .006, .030], rasp: [.40, .005, .040], rasp2: [.10, .002, .022], milk: [.68, .585, .47], milk2: [.72, .47, .28],
  passion: [.84, .30, .008], passion2: [.92, .40, .02], pist: [.085, .20, .035], pist2: [.36, .50, .13], cocoa: [.050, .014, .006], cocoa2: [.20, .07, .025] };

/* ---------- the one context ---------- */
const VS = `#version 300 es
in vec2 a; void main(){ gl_Position=vec4(a,0,1); }`;
const E = {
  gl: null, cv: null, views: new Set(), light: [0, 0], want: [0, 0], raf: 0, software: false,
  start() {
    if (this.gl || this.dead) return !!this.gl;
    if (query.has('nogl')) { this.dead = true; return false; }
    const cv = document.createElement('canvas');
    const gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' });
    if (!gl) { this.dead = true; return false; }
    const hp = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
    if (!hp || hp.precision < 23) { this.dead = true; return false; }
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const name = String(info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
    this.software = /swiftshader|llvmpipe|softpipe|software|basic render/i.test(name) && !query.has('live');
    this.par = gl.getExtension('KHR_parallel_shader_compile');
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.dead = true; this.gl = null; for (const v of this.views) v.lost && v.lost(); this.views.clear(); });
    this.cv = cv; this.gl = gl; return true;
  },
  /* Links without blocking where the browser can; resolves to a {p,u} pair. */
  program(fs) {
    const gl = this.gl, p = gl.createProgram(), sh = [];
    for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); sh.push(o); }
    gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
    return new Promise((ok, no) => {
      const done = () => {
        if (this.dead) return no(new Error('context lost'));
        if (this.par && !gl.getProgramParameter(p, this.par.COMPLETION_STATUS_KHR)) return setTimeout(done, 30);
        if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return no(new Error(sh.map((o) => gl.getShaderInfoLog(o)).join('\n') + gl.getProgramInfoLog(p)));
        const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
        for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); }
        ok({ p, u });
      };
      setTimeout(done, 0);
    });
  },
  /* Draws a program at w x h and copies it to a 2D canvas. */
  paint(ctx, w, h, prog, set, alpha = 1) {
    const { gl, cv } = this;
    if (cv.width < w || cv.height < h) { cv.width = Math.max(cv.width, w); cv.height = Math.max(cv.height, h); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.useProgram(prog.p); set(gl, prog.u);
    gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, w, h); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.SCISSOR_TEST);
    const c = ctx.canvas;
    if (alpha === 1) ctx.clearRect(0, 0, c.width, c.height);
    ctx.globalAlpha = alpha; ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(cv, 0, cv.height - h, w, h, 0, 0, c.width, c.height); ctx.globalAlpha = 1;
  },
  add(v) { this.views.add(v); io.observe(v.el); this.wake(); },
  wake() { if (!this.raf && this.gl && !document.hidden) this.raf = requestAnimationFrame((t) => this.tick(t)); },
  tick(t) {
    this.raf = 0; if (!this.gl) return;
    const dt = Math.min(.1, (t - (this.t || t)) / 1000); this.t = t;
    let moving = false;
    for (const i of [0, 1]) { const d = this.want[i] - this.light[i]; if (Math.abs(d) > .002) { this.light[i] += d * (1 - Math.exp(-dt * 7)); moving = true; } }
    let again = moving;
    for (const v of this.views) if (v.seen) again = v.frame(dt, moving) || again;
    if (again) this.wake(); else this.t = 0;
  },
};
const io = new IntersectionObserver((es) => { for (const e of es) for (const v of E.views) if (v.el === e.target) { v.seen = e.isIntersecting; if (v.seen) { v.dirty = true; E.wake(); } } }, { rootMargin: '80px' });
document.addEventListener('visibilitychange', () => { E.t = 0; E.wake(); });
/* The studio light leans with the pointer, or with the scroll on a phone. */
const lean = (x, y) => { if (calm.matches) return; E.want = [x, y]; E.wake(); };
addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') lean((e.clientX / innerWidth - .5) * -.8, (e.clientY / innerHeight - .5) * .3); }, { passive: true });
addEventListener('scroll', () => { if (!calm.matches && E.gl) { for (const v of E.views) if (v.sweeps) v.dirty = true; E.wake(); } }, { passive: true });

const flat = (l) => new Float32Array(l.flat());
const canvas = (cls) => { const c = document.createElement('canvas'); c.className = cls; c.setAttribute('aria-hidden', 'true'); return c; };
const image = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
const texture = (img) => { const gl = E.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); params(gl.LINEAR); return t; };
const params = (f) => { const gl = E.gl; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); };

/* ---------- <ck-stage>: the hero cake, raymarched ---------- */
/* elevation, distance, look height, turn. Keep in step with src/jobs.js. */
const VIEWS = [[.12, 10.6, 1.78, .35], [.30, 4.3, 1.18, .9], [.42, 4.4, 2.75, 2.2]];
const POURS = { milk: [C.milk, C.milk2], passion: [C.passion, C.passion2], pist: [C.pist2, C.pist] };
class Stage extends HTMLElement {
  connectedCallback() {
    this.el = this; this.pour = 3.6; this.t = 0; this.orbit = [0, 0]; this.vel = 0; this.at = 0; this.color = 'milk'; this.budget = innerWidth < 700 ? 2.4e5 : 4.5e5; this.pass = 0; this.slow = 0; this.spin = 0; this.view = 0;
    this.stills = [...this.querySelectorAll('picture')];
    this.track = this.closest('[data-track]') || this;
    this.show(0);
    if (!E.start() || E.software || calm.matches || query.has('still')) return this.still();
    const fs = COMMON + `uniform ivec4 uN; uniform bool uFine; uniform vec2 uRes,uJit; uniform float uZoom;
#define STN uN.x
#define SHN uN.y
#define RFN uN.z
#define AON uN.w
#define NEPS .0032
#define SELFREF uFine
#define CLEAR
` + HERO + RENDER + `out vec4 o; void main(){ o=render((gl_FragCoord.xy+uJit-.5*uRes)/(.5*uRes.y),0); }`;
    E.program(fs).then((p) => {
      this.prog = p; this.cv = canvas('ck-stage__live'); this.append(this.cv); this.ctx = this.cv.getContext('2d', { alpha: false });
      this.pour = query.has('poured') ? 3.6 : .3; this.classList.add('is-live'); this.track.classList.add('is-live'); this.bind(); E.add(this);
    }).catch((e) => { console.warn('Glaze hero stays still:', e.message); this.still(); });
  }
  bind() {
    let last = null;
    this.addEventListener('pointerdown', (e) => { if (e.target.closest('a,button')) return; last = [e.clientX, e.clientY]; this.setPointerCapture(e.pointerId); this.classList.add('is-held'); });
    this.addEventListener('pointermove', (e) => { if (!last) return; const dx = e.clientX - last[0], dy = e.clientY - last[1]; last = [e.clientX, e.clientY];
      this.orbit[0] -= dx * .008; this.vel = -dx * .008; if (e.pointerType === 'mouse') this.orbit[1] = clamp(this.orbit[1] + dy * .003, -.08, .6); this.poke(); });
    const up = () => { last = null; this.classList.remove('is-held'); };
    this.addEventListener('pointerup', up); this.addEventListener('pointercancel', up);
    addEventListener('scroll', () => this.poke(), { passive: true }); addEventListener('resize', () => this.poke());
  }
  turnBy(a) { this.spin += a; this.poke(); }
  poke() { this.pass = 0; E.wake(); }
  again(color) { this.color = color || this.color; if (this.prog) { this.pour = .3; this.poke(); } }
  progress() { const r = this.track.getBoundingClientRect(); const run = r.height - innerHeight; return run > 40 ? clamp(-r.top / run, 0, 1) : this.view / 2; }
  go(i) { if (this.prog) { const r = this.track.getBoundingClientRect(); const run = r.height - innerHeight; scrollTo({ top: scrollY + r.top + run * i / 2, behavior: 'smooth' }); } else this.show(i); }
  show(i) { this.view = i; this.stills.forEach((p, k) => { p.hidden = k !== i; }); this.dispatchEvent(new CustomEvent('view', { detail: i })); }
  still() { this.classList.remove('is-live'); this.track.classList.remove('is-live'); this.classList.add('is-still'); if (this.cv) this.cv.remove(); this.prog = null; E.views.delete(this); }
  lost() { this.still(); }
  frame(dt, lightMoved) {
    if (!this.prog) return false;
    const goal = this.progress(); let busy = lightMoved;
    if (Math.abs(goal - this.at) > .0008) { this.at += (goal - this.at) * (1 - Math.exp(-dt * 6)); busy = true; } else this.at = goal;
    if (this.pour < 3.6) { this.pour = Math.min(3.6, this.pour + dt * .62); busy = true; }
    if (Math.abs(this.spin) > .001) { const s = this.spin * (1 - Math.exp(-dt * 5)); this.spin -= s; this.orbit[0] += s; busy = true; }
    if (!this.classList.contains('is-held') && Math.abs(this.vel) > .0006) { this.vel *= Math.exp(-dt * 3); this.orbit[0] += this.vel; busy = true; }
    if (busy) { this.pass = 0; this.t += dt; }
    if (!busy && this.pass >= 6) return false;
    /* frame pacing: spend fewer pixels when frames run long, give up below a floor */
    if (busy && dt > 0) { this.avg = (this.avg || 1 / 60) * .9 + dt * .1; 
      if (this.avg > .030) this.budget = Math.max(7e4, this.budget * .965); else if (this.avg < .019) this.budget = Math.min(innerWidth < 700 ? 5e5 : 1.1e6, this.budget * 1.015);
      if (this.budget <= 7.1e4 && this.avg > .075) { if (++this.slow > 24 && !query.has('live')) { this.still(); return false; } } else this.slow = 0; }
    const r = this.getBoundingClientRect(); const dpr = Math.min(devicePixelRatio || 1, 2);
    const W = Math.round(r.width * dpr), H = Math.round(r.height * dpr); if (!W || !H) return false;
    if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; }
    const fine = !busy; const k = Math.min(1, Math.sqrt((fine ? Math.min(this.budget * 2.2, 1.3e6) : this.budget) / (W * H)));
    const w = Math.max(2, Math.round(W * k)), h = Math.max(2, Math.round(H * k));
    this.draw(this.ctx, w, h, fine, W / H, fine ? 1 / (this.pass + 1) : 1);
    if (fine) this.pass++;
    const v = Math.round(this.at * 2); if (v !== this.view) { this.view = v; this.dispatchEvent(new CustomEvent('view', { detail: v })); }
    return true;
  }
  camera(aspect) {
    const x = this.at * 2, i = Math.min(1, Math.floor(x)), f = ease(x - i), a = VIEWS[i], b = VIEWS[i + 1], m = a.map((v, n) => v + (b[n] - v) * f);
    const wide = clamp(.66 / aspect, 1, 1.42), near = clamp(x, 0, 1), pull = 1 + (wide - 1) * (1 - .4 * near), side = clamp((aspect - .9) / .6, 0, 1);
    return { cam: [clamp(m[0] + this.orbit[1], .05, 1.1), m[1] * pull, m[2], 0], turn: m[3] + this.orbit[0], sh: [side * (.50 - .14 * near), .22 * (1 - side)] };
  }
  draw(ctx, w, h, fine, aspect, alpha) {
    const { cam, turn, sh } = this.camera(aspect), P = POURS[this.color], j = this.pass;
    const jit = fine ? [[0, 0], [.25, -.25], [-.25, .25], [.37, .37], [-.37, -.12], [.1, -.4]][j] : [0, 0];
    E.paint(ctx, w, h, this.prog, (gl, u) => {
      gl.uniform2fv(u.uL, E.light); gl.uniform3f(u.uFloorC, .020, .004, .006); gl.uniform3f(u.uWall, .075, .026, .020); gl.uniform1f(u.uAmb, .30);
      gl.uniform3fv(u.uCol, flat([C.rasp, C.rasp2, ...P, C.passion, C.passion2])); gl.uniform1f(u.uTurn, turn); gl.uniform1f(u.uPour, this.pour); gl.uniform1f(u.uT, this.t);
      gl.uniform4fv(u.uCam, cam); gl.uniform2fv(u.uSh, sh); gl.uniform2f(u.uRes, w, h); gl.uniform2fv(u.uJit, jit); gl.uniform1i(u.uFine, fine ? 1 : 0);
      if (fine) gl.uniform4i(u.uN, 150, 30, 56, 4); else gl.uniform4i(u.uN, 84, 14, 26, 3);
    }, alpha);
  }
}

/* ---------- <ck-cake>: a baked cake whose reflections move ---------- */
const CAM = { gyre: [.16, 9, 1.85, 0], cairn: [.14, 9, 1.75, 0], point: [.15, 9, 1.8, 0], drift: [.12, 9.6, 1.95, 0] };
const ROOM = { gyre: [.06, .012, .004], cairn: [.010, .022, .010], point: [.03, .003, .007], drift: [.022, .010, .006] };
let relight;
class Cake extends HTMLElement {
  connectedCallback() {
    this.el = this; this.sweeps = true; const n = this.getAttribute('name');
    if (!CAM[n] || calm.matches || query.has('still') || !E.start()) return;
    const go = new IntersectionObserver((es) => { if (!es[0].isIntersecting) return; go.disconnect(); this.load(n).catch(() => {}); }, { rootMargin: '300px' }); go.observe(this);
  }
  async load(n) {
    relight = relight || E.program(COMMON + `uniform sampler2D uB,uNm; uniform vec4 uCam; uniform vec2 uRes; out vec4 o;
void main(){ vec2 t=gl_FragCoord.xy/uRes; vec3 b=texture(uB,t).rgb; vec2 e=.8/vec2(textureSize(uNm,0)); vec3 m=texture(uNm,t).rgb;
 vec3 s1=texture(uNm,t+e).rgb,s2=texture(uNm,t-e).rgb,s3=texture(uNm,t+vec2(e.x,-e.y)).rgb,s4=texture(uNm,t+vec2(-e.x,e.y)).rgb,s=(m*2.+s1+s2+s3+s4)/6.; float cut=1.-smoothstep(.35,.8,length(s1-s2)+length(s3-s4)); if(m.b>.02&&s.b>m.b*.8) m=s;
 vec2 xy=m.xy*2.-1.; float z=sqrt(max(1.-dot(xy,xy),0.)); float el=uCam.x,D=uCam.y; vec3 w=normalize(-vec3(0,sin(el),cos(el))),u=normalize(cross(w,vec3(0,1,0))),v=cross(u,w);
 vec2 uv=(gl_FragCoord.xy-.5*uRes)/(.5*uRes.y); vec3 rd=normalize(w*3.6+u*uv.x+v*uv.y); vec3 n=normalize(u*xy.x+v*xy.y-w*z); vec3 R=reflect(rd,n);
 vec3 en=env(R,.012); if(R.y<0.) en=mix(en,uFloorC*.5,.5); vec3 c=pow(b,vec3(2.2))+fres(max(dot(n,-rd),0.))*en*m.b*smoothstep(0.,.1,m.b)*cut;
 float p=max(c.r,max(c.g,c.b)); if(p>.76){ float np=1.-.0576/(p-.52); c*=np/p; c=mix(c,vec3(np),1.-1./(.15*(p-np)+1.)); } o=vec4(pow(c,vec3(1./2.2)),1.); }`);
    const [prog, a, b] = await Promise.all([relight, image(asset(n + '-base.webp')), image(asset(n + '-normal.webp'))]);
    this.prog = prog; this.tex = [texture(a), texture(b)]; this.n = n; this.cv = canvas('ck-cake__live'); this.append(this.cv); this.ctx = this.cv.getContext('2d', { alpha: false }); this.dirty = true; this.frame(0, true); E.add(this);
  }
  lost() { if (this.cv) this.cv.remove(); }
  frame(dt, moved) {
    if (!(this.dirty || moved) || this.off) return false; this.dirty = false;
    const r = this.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2); const w = Math.min(720, Math.round(r.width * dpr)), h = Math.round(w * 1.25); if (w < 2) return false;
    if (this.cv.width !== w) { this.cv.width = w; this.cv.height = h; }
    const mid = (r.top + r.height / 2) / innerHeight - .5, t0 = performance.now();
    E.paint(this.ctx, w, h, this.prog, (gl, u) => {
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex[0]); gl.uniform1i(u.uB, 0); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.tex[1]); gl.uniform1i(u.uNm, 1); gl.activeTexture(gl.TEXTURE0);
      gl.uniform2f(u.uL, clamp(E.light[0] + mid * .9, -.8, .8), clamp(E.light[1] - mid * .22, -.35, .35)); gl.uniform3fv(u.uFloorC, ROOM[this.n]); gl.uniform1f(u.uAmb, .42); gl.uniform4fv(u.uCam, CAM[this.n]); gl.uniform2f(u.uRes, w, h);
    });
    /* on a machine that draws in software, one lit frame is enough */
    if (performance.now() - t0 > 40 && ++this.slow > 2) this.off = true; return false;
  }
}
Cake.prototype.slow = 0;

/* ---------- <ck-letters>: glaze poured in the shape of live text ---------- */
let letterProg;
const box = (a, w, h, r) => { /* two-pass box blur */
  const b = new Float32Array(a.length), n = 2 * r + 1;
  for (let y = 0; y < h; y++) { let s = 0, o = y * w; for (let x = -r; x <= r; x++) s += x >= 0 && x < w ? a[o + x] : 0; for (let x = 0; x < w; x++) { b[o + x] = s / n; s += (x + r + 1 < w ? a[o + x + r + 1] : 0) - (x - r >= 0 ? a[o + x - r] : 0); } }
  const c = new Float32Array(a.length);
  for (let x = 0; x < w; x++) { let s = 0; for (let y = -r; y <= r; y++) s += y >= 0 && y < h ? b[y * w + x] : 0; for (let y = 0; y < h; y++) { c[y * w + x] = s / n; s += (y + r + 1 < h ? b[(y + r + 1) * w + x] : 0) - (y - r >= 0 ? b[(y - r) * w + x] : 0); } }
  return c; };
class Letters extends HTMLElement {
  connectedCallback() {
    this.el = this; if (query.has('nogl') || !E.start()) return;
    const ro = new ResizeObserver(() => { const w = this.offsetWidth; if (w && w !== this.w) { this.w = w; clearTimeout(this.tm); this.tm = setTimeout(() => this.build().catch((e) => console.warn(e.message)), 60); } });
    const st = getComputedStyle(this); document.fonts.load(`${st.fontWeight} 40px ${st.fontFamily}`, 'Aa').catch(() => {}).then(() => document.fonts.ready).then(() => ro.observe(this));
  }
  async build() {
    letterProg = letterProg || E.program(COMMON + `uniform sampler2D uH; uniform vec3 uCol[3]; uniform vec2 uRes; uniform float uEm,uShade; out vec4 o;
vec4 T(ivec2 p){ return texelFetch(uH,clamp(p,ivec2(0),textureSize(uH,0)-1),0); }
void main(){ ivec2 p=ivec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y); vec4 t=T(p); float a=t.g;
 vec2 g=vec2(0); for(int i=-1;i<2;i++){ g.x+=(T(p+ivec2(1,i)).r-T(p+ivec2(-1,i)).r)*(i==0?2.:1.); g.y+=(T(p+ivec2(i,1)).r-T(p+ivec2(i,-1)).r)*(i==0?2.:1.); } g/=8.;
 vec3 n=normalize(vec3(-g.x*uEm*.16,g.y*uEm*.16,1.)); vec3 V=vec3(0,0,1),R=reflect(-V,n);
 vec3 alb=marble(vec3(vec2(p)/uEm*1.1,2.),uCol[0],uCol[1],mix(uCol[1],uCol[2],.5),.5);
 vec3 c=glazeBase(n,V,alb,1.,mix(.55,1.,t.r)); c+=fres(n.z)*(env(R,.02)+vec3(1.,.96,.9)*15.*soft(toStudio(R),normalize(vec3(.0,.66,.62)),vec2(2.2,.085),.05));
 vec2 so=vec2(-.045,-.07)*uEm; float s=T(p+ivec2(so)).b*uShade; vec3 k=tone(c); float A=a+s*(1.-a); o=vec4(k*a+vec3(.13,.035,.03)*s*(1.-a),A); }`);
    const prog = await letterProg; const st = getComputedStyle(this), em = parseFloat(st.fontSize), me = this.getBoundingClientRect(); if (!me.width) return;
    const px = Math.round(em * .22), pb = Math.round(em * (this.hasAttribute('plain') ? .25 : .62)); const cw = me.width + px * 2, ch = me.height + px + pb;
    let s = Math.min(devicePixelRatio || 1, 2); s = Math.max(1, Math.min(Math.max(s, em < 60 ? 2 : 1.4), Math.sqrt(1.5e6 / (cw * ch)))); const w = Math.round(cw * s), h = Math.round(ch * s), e = em * s;
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true });
    x.font = `${st.fontWeight} ${e}px ${st.fontFamily}`; x.textBaseline = 'alphabetic'; x.fillStyle = '#fff'; const m = x.measureText('Hg'), asc = m.fontBoundingBoxAscent, base = [];
    const tw = document.createTreeWalker(this, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) { const n = tw.currentNode, re = /\S+/g; let k; while ((k = re.exec(n.data))) { const ra = document.createRange(); ra.setStart(n, k.index); ra.setEnd(n, k.index + k[0].length); const r = ra.getClientRects()[0]; if (!r) continue;
      const y = (r.top - me.top + px) * s + asc; x.fillText(k[0], (r.left - me.left + px) * s, y); base.push(y); } }
    let d = x.getImageData(0, 0, w, h).data; let a = new Float32Array(w * h);
    /* drips: find ink sitting on a baseline and let it run */
    if (!this.hasAttribute('plain')) { x.strokeStyle = '#fff'; x.lineCap = 'round'; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const ys = [...new Set(base.map(Math.round))].slice(-1);
      for (const y of ys) { let next = e * .15; for (let X = 0; X < w; X++) { const yy = Math.min(h - 1, Math.round(y - e * .05)); const wd = Math.round(e * .05); if (X < next || X < wd || X > w - wd) continue; const at = (q) => d[(yy * w + q) * 4 + 3] > 200; if (!at(X) || !at(X - wd) || !at(X + wd)) continue;
        const L = e * (.10 + .34 * Math.pow(rnd(), 1.6)); const r = e * (.030 + .014 * rnd()); const y1 = Math.min(y + L, h - r * 2.4); x.lineWidth = r * 1.7; x.beginPath(); x.moveTo(X, y - e * .06); x.lineTo(X, y1); x.stroke(); x.beginPath(); x.ellipse(X, y1, r * 1.35, r * 1.6, 0, 0, 7); x.fill(); next = X + e * (.42 + .75 * rnd()); } }
      d = x.getImageData(0, 0, w, h).data; }
    for (let i = 0; i < a.length; i++) a[i] = d[i * 4 + 3] / 255;
    /* melt the corners, then swell */
    const r0 = Math.max(1, Math.round(e * .012)); let q = box(box(a, w, h, r0), w, h, r0); for (let i = 0; i < a.length; i++) a[i] = clamp((q[i] - .5) * r0 * 1.6 + .5, 0, 1);
    const H = new Float32Array(w * h); for (const [f, k] of [[.02, .30], [.045, .40], [.08, .30]]) { const r = Math.max(1, Math.round(e * f)); const b = box(box(a, w, h, r), w, h, r); for (let i = 0; i < H.length; i++) H[i] += k * Math.max(0, b[i] * 2 - .98); }
    for (let i = 0; i < H.length; i++) H[i] = Math.sqrt(Math.min(1, H[i])); const Hs = box(H, w, h, Math.max(1, Math.round(e * .013)));
    const S = box(box(a, w, h, Math.round(e * .035)), w, h, Math.round(e * .035)); const o = new Float32Array(w * h * 4); for (let i = 0; i < a.length; i++) { o[i * 4] = Hs[i]; o[i * 4 + 1] = a[i]; o[i * 4 + 2] = S[i]; }
    const gl = E.gl; if (!gl) return; if (this.tex) gl.deleteTexture(this.tex); this.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, w, h, 0, gl.RGBA, gl.FLOAT, o); params(gl.NEAREST);
    if (!this.cv) { this.cv = canvas('ck-letters__ink'); this.prepend(this.cv); this.ctx = this.cv.getContext('2d'); }
    this.cv.width = w; this.cv.height = h; Object.assign(this.cv.style, { left: -px + 'px', top: -px + 'px', width: cw + 'px', height: ch + 'px' });
    this.em = e; this.prog = prog; this.dirty = true; this.seen = true; this.frame(0, true); this.classList.add('is-poured'); if (!E.views.has(this)) E.add(this);
  }
  lost() { this.classList.remove('is-poured'); if (this.cv) this.cv.remove(); this.cv = null; }
  frame(dt, moved) {
    if (!(this.dirty || moved) || this.off) return false; this.dirty = false; const g = this.getAttribute('glaze') || 'cassis', t0 = performance.now();
    E.paint(this.ctx, this.cv.width, this.cv.height, this.prog, (gl, u) => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.uniform1i(u.uH, 0); gl.uniform3fv(u.uCol, flat([C[g], C[g + '2'], C[g === 'milk' ? 'passion2' : 'milk']])); gl.uniform2f(u.uRes, this.cv.width, this.cv.height); gl.uniform1f(u.uEm, this.em); gl.uniform1f(u.uShade, .55); gl.uniform2fv(u.uL, E.light); gl.uniform1f(u.uAmb, 1); gl.uniform3f(u.uFloorC, .55, .45, .36); });
    if (performance.now() - t0 > 40 && ++this.slow > 2) this.off = true; return false;
  }
}
Letters.prototype.slow = 0;

/* ---------- <ck-smear>: wet glaze you can push about ---------- */
class Smear extends HTMLElement {
  connectedCallback() {
    this.el = this; this.glaze = 'passion'; if (query.has('nogl') || !E.start() || !E.gl.getExtension('EXT_color_buffer_float') && !E.gl.getExtension('EXT_color_buffer_half_float')) return; this.setup().catch((e) => console.warn(e.message));
  }
  async setup() {
    const head = `#version 300 es
precision highp float; uniform sampler2D uS; uniform vec2 uRes; out vec4 o;`;
    const [sim, show] = await Promise.all([E.program(COMMON + `uniform sampler2D uS; uniform vec2 uRes; out vec4 o; uniform vec4 uK; uniform vec3 uPig; uniform float uDrop,uInit,uR,uAsp;
void main(){ vec2 t=gl_FragCoord.xy/uRes, e=1./uRes; vec2 P=vec2(t.x*uAsp,t.y);
 if(uInit>.5){ vec3 q=vec3(P*1.5,4.); vec3 w=vec3(fbm(q),fbm(q+5.2),fbm(q+9.7)); float f=fbm(q*.8+2.9*w)*8.+w.x*3.; float d0=smoothstep(.30,.62,fbm(q*.7+1.6*w.zxy+3.)); vec3 g=vec3(d0,1.-d0,0.); float vm=pow(1.-abs(sin(f*1.15)),9.)*smoothstep(.36,.55,w.y), vp=pow(1.-abs(sin(f*1.15+.35)),7.)*smoothstep(.40,.58,w.z);
  g=mix(g,vec3(0.,0.,1.),vp); g=mix(g,vec3(0.),vm); o=vec4(g,.62+.9*(fbm(q*.75+1.5*w)-.46)+.03*sin(f*1.15)); return; }
 vec2 B=vec2(uK.x*uAsp,uK.y), V=uK.zw; float d=length(P-B)/uR; float fall=exp(-d*d*1.6); vec2 back=t-V*fall*.92; vec4 s=texture(uS,back);
 vec4 l=(texture(uS,back+vec2(e.x,0.))+texture(uS,back-vec2(e.x,0.))+texture(uS,back+vec2(0.,e.y))+texture(uS,back-vec2(0.,e.y)))*.25;
 s.a=mix(s.a,l.a,.42); s.rgb=mix(s.rgb,l.rgb,.006); float sp=length(V*vec2(uAsp,1.));
 s.a+=(-.55*exp(-d*d*2.6)+.42*exp(-pow(d-1.05,2.)*7.))*min(sp*14.,.30);
 if(uDrop>0.){ float k=uDrop*smoothstep(.75,.35,d); s.rgb=mix(s.rgb,uPig,min(1.,k*1.6)); s.a+=k*.16*(1.-d); }
 s.a+=(.55-s.a)*.0035; s.a=clamp(s.a,.12,1.5); o=s; }`), E.program(COMMON + `uniform sampler2D uS; uniform vec2 uRes,uGrid; out vec4 o; uniform vec3 uCol[4];
void main(){ vec2 t=gl_FragCoord.xy/uRes,e=1.5/uGrid; vec4 s=texture(uS,t); float hx=texture(uS,t+vec2(e.x,0.)).a-texture(uS,t-vec2(e.x,0.)).a, hy=texture(uS,t+vec2(0.,e.y)).a-texture(uS,t-vec2(0.,e.y)).a;
 vec3 n=normalize(vec3(-hx*8.5,-hy*8.5,1.)); vec3 V=vec3(0,0,1),R=reflect(-V,n); vec3 g=clamp(s.rgb,0.,1.); float m=max(1.-g.r-g.g-g.b,0.); vec3 alb=(uCol[0]*g.r+uCol[1]*g.g+uCol[2]*g.b+uCol[3]*m)/max(g.r+g.g+g.b+m,.01);
 alb=mix(alb,pow(alb,vec3(.8)),smoothstep(.45,.15,s.a)*.6); vec3 c=glazeBase(n,V,alb,1.,clamp(.75+(s.a-.5)*.8,.45,1.)); c+=fres(n.z)*(env(R,.02)+vec3(1.,.96,.9)*12.*soft(toStudio(R),normalize(vec3(.0,.70,.70)),vec2(2.2,.10),.05)); o=vec4(tone(c),1.); }`)]);
    this.sim = sim; this.show = show; const r = this.getBoundingClientRect(); this.asp = r.width / r.height; this.gh = 300; this.gw = Math.round(this.gh * Math.min(this.asp, 2.4)); const gl = E.gl;
    this.t = [0, 1].map(() => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, this.gw, this.gh); params(gl.LINEAR); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f }; });
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return;
    this.cv = canvas('ck-smear__live'); this.append(this.cv); this.ctx = this.cv.getContext('2d', { alpha: false }); this.knife = [.5, .5]; this.life = 0; this.step([.5, .5, 0, 0], 0, 1); this.dirty = true; this.frame(0, true); this.classList.add('is-live');
    const at = (e) => { const b = this.getBoundingClientRect(); return [(e.clientX - b.left) / b.width, 1 - (e.clientY - b.top) / b.height]; };
    this.addEventListener('pointerdown', (e) => { this.down = this.last = at(e); this.held = 0; this.setPointerCapture(e.pointerId); this.stir(); });
    this.addEventListener('pointermove', (e) => { if (this.down) { this.down = at(e); this.stir(); } });
    const up = () => { this.down = null; }; this.addEventListener('pointerup', up); this.addEventListener('pointercancel', up); this.addEventListener('blur', () => this.classList.remove('has-knife'));
    this.addEventListener('keydown', (e) => { const k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key]; if (!k && e.key !== ' ' && e.key !== 'Enter') return; e.preventDefault(); this.classList.add('has-knife'); this.stir();
      if (!k) { for (let i = 0; i < 8; i++) this.step([...this.knife, 0, 0], .35, 0); } else { const st = .05; for (let i = 0; i < 4; i++) { const n = [clamp(this.knife[0] + k[0] * st / 4 / (this.asp || 1) * 1.6, .03, .97), clamp(this.knife[1] + k[1] * st / 4, .05, .95)]; this.step([...n, n[0] - this.knife[0], n[1] - this.knife[1]], 0, 0); this.knife = n; } }
      this.style.setProperty('--kx', this.knife[0]); this.style.setProperty('--ky', 1 - this.knife[1]); });
    E.add(this);
  }
  stir() { this.life = 2.2; E.wake(); }
  reset() { if (this.sim) { this.step([.5, .5, 0, 0], 0, 1); this.stir(); } }
  step(k, drop, init) {
    const gl = E.gl, [a, b] = this.t; gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.viewport(0, 0, this.gw, this.gh); gl.useProgram(this.sim.p); const u = this.sim.u; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a.t); gl.uniform1i(u.uS, 0);
    gl.uniform2f(u.uRes, this.gw, this.gh); gl.uniform4fv(u.uK, k); gl.uniform3fv(u.uPig, { cassis: [1, 0, 0], rasp: [0, 1, 0], passion: [0, 0, 1], milk: [0, 0, 0] }[this.glaze]); gl.uniform1f(u.uDrop, drop); gl.uniform1f(u.uInit, init); gl.uniform1f(u.uR, .16); gl.uniform1f(u.uAsp, this.asp); gl.drawArrays(gl.TRIANGLES, 0, 3); this.t.reverse();
  }
  lost() { if (this.cv) this.cv.remove(); this.classList.remove('is-live'); }
  frame(dt, moved) {
    if (this.life > 0) { this.life -= dt || .016; let K = [.5, .5, 0, 0], drop = 0;
      if (this.down) { const dx = this.down[0] - this.last[0], dy = this.down[1] - this.last[1], len = Math.hypot(dx * this.asp, dy), n = clamp(Math.ceil(len / .035), 1, 12); this.held += dt; drop = this.held < .35 ? .5 : 0;
        for (let i = 1; i <= n; i++) this.step([this.last[0] + dx * i / n, this.last[1] + dy * i / n, dx / n, dy / n], drop, 0); this.last = this.down; this.life = 2.2; }
      else { K[0] = -9; this.step(K, 0, 0); } this.dirty = true; }
    if (this.dirty || moved) { this.dirty = false; const r = this.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 1.75), W = Math.min(1400, Math.round(r.width * d)), H = Math.round(W * r.height / r.width); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; }
      E.paint(this.ctx, W, H, this.show, (gl, u) => { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.t[0].t); gl.uniform1i(u.uS, 0); gl.uniform2f(u.uRes, W, H); gl.uniform2f(u.uGrid, this.gw, this.gh); gl.uniform3fv(u.uCol, flat([C.cassis, C.rasp, C.passion, C.milk])); gl.uniform2fv(u.uL, E.light); gl.uniform1f(u.uAmb, .9); gl.uniform3f(u.uFloorC, .55, .45, .36); }); }
    return this.life > 0;
  }
}

/* ---------- small behaviours ---------- */
class Tabs extends HTMLElement {
  connectedCallback() {
    const tabs = [...this.querySelectorAll('[role=tab]')], pick = (t, f) => { tabs.forEach((x) => { const on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = !on; }); if (f) t.focus(); };
    this.addEventListener('click', (e) => { const t = e.target.closest('[role=tab]'); if (t) pick(t); });
    this.addEventListener('keydown', (e) => { const i = tabs.indexOf(document.activeElement); if (i < 0) return; const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key]; if (n === undefined) return; e.preventDefault(); pick(tabs[(n + tabs.length) % tabs.length], true); });
  }
}
const ready = () => {
  const def = (n, c) => customElements.get(n) || customElements.define(n, c);
  def('ck-stage', Stage); def('ck-cake', Cake); def('ck-letters', Letters); def('ck-smear', Smear); def('ck-tabs', Tabs);
  const range = (r) => r.style.setProperty('--v', (r.value - r.min) / (r.max - r.min));
  document.querySelectorAll('.ck-slider').forEach(range);
  document.addEventListener('input', (e) => { const t = e.target; if (t.matches('.ck-slider')) { range(t); const o = document.querySelector(`output[for="${t.id}"]`); if (o) o.textContent = t.dataset.unit ? t.value + ' ' + t.dataset.unit : t.value; } });
  document.addEventListener('submit', (e) => e.preventDefault());
};
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
window.Glaze = { engine: E, colors: C };
})();
