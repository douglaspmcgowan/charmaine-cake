/* cake.js: Palette knife. <ck-relief> plus a few small behaviours. No dependencies. */
(() => {
  const here = new URL('.', document.currentScript.src).href;
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- the lettering filters: real text, spread and lit like cream ---------- */
  const spread = (id, freq, scale, r1, r2, elev, seed, shadow, k = 1.5) => `
  <filter id="${id}" x="-6%" y="-20%" width="112%" height="145%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="${freq}" numOctaves="3" seed="${seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="${scale}" xChannelSelector="R" yChannelSelector="G" result="g"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.5 1.1 0 0 -.75" result="drag"/>
    <feGaussianBlur in="g" stdDeviation="${r1}" result="b1"/><feGaussianBlur in="g" stdDeviation="${r2}" result="b2"/>
    <feComposite in="b1" in2="b2" operator="arithmetic" k2=".45" k3=".55" result="b"/>
    <feComposite in="b" in2="drag" operator="arithmetic" k1=".16" k2=".88" result="h"/>
    <feDiffuseLighting in="h" surfaceScale="${r2 * k}" diffuseConstant="1.24" lighting-color="#fffaf0" result="d0"><feDistantLight azimuth="228" elevation="${elev}"/></feDiffuseLighting>
    <feComponentTransfer in="d0" result="d"><feFuncR type="linear" slope=".66" intercept=".34"/><feFuncG type="linear" slope=".68" intercept=".32"/><feFuncB type="linear" slope=".66" intercept=".34"/></feComponentTransfer>
    <feBlend in="g" in2="d" mode="multiply" result="lit"/>
    <feSpecularLighting in="h" surfaceScale="${r2 * 2}" specularConstant=".5" specularExponent="16" lighting-color="#fff" result="s"><feDistantLight azimuth="228" elevation="46"/></feSpecularLighting>
    <feComposite in="lit" in2="s" operator="arithmetic" k2="1" k3=".55" result="ls"/>
    <feComposite in="ls" in2="g" operator="in" result="cream"/>
    <feGaussianBlur in="g" stdDeviation="${shadow}" result="sb"/><feOffset in="sb" dx="${shadow}" dy="${shadow * 1.3}" result="so"/>
    <feColorMatrix in="so" type="matrix" values="0 0 0 0 .10  0 0 0 0 .06  0 0 0 0 .20  0 0 0 .5 0" result="sh"/>
    <feMerge><feMergeNode in="sh"/><feMergeNode in="cream"/></feMerge>
  </filter>`;
  const defs = document.createElement('div');
  defs.innerHTML = `<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">${
    spread('ck-spread', '.007 .11', 4.5, .8, 2.8, 54, 4, 2)}${spread('ck-spread-sm', '.012 .19', 2.4, .5, 1.5, 54, 6, 1.1, 1.3)}${spread('ck-spread-lg', '.004 .06', 8, 1.2, 5.5, 54, 9, 4)}</svg>`;
  (document.body || document.documentElement).prepend(defs.firstChild);

  /* ---------- <ck-relief>: a relief you can light and add to ---------- */
  const VS = `#version 300 es
  in vec2 a; out vec2 q; void main(){ q=a*.5+.5; gl_Position=vec4(a,0,1); }`;
  const HEAD = `#version 300 es
  precision highp float; precision highp sampler2D; in vec2 q;`;
  // height arrives as two 8-bit channels; unpack to half float so it filters and mips
  const FS_H = HEAD + `
  uniform sampler2D raw, st; uniform vec2 rng; uniform float hasSt; out vec4 o;
  void main(){ vec2 u=vec2(q.x,1.-q.y); ivec2 s=textureSize(raw,0); vec3 t=texelFetch(raw,ivec2(u*vec2(s)),0).rgb*255.;
    float z=(floor(t.r+.5)*16.+floor(t.g/16.))/4095.*(rng.y-rng.x)+rng.x; vec4 k=texture(st,u)*hasSt;
    o=vec4(z+k.r*k.g,t.b/255.,0,1); }`;
  // one short length of a knife stroke
  const FS_K = HEAD + `
  uniform vec2 size,p0,p1; uniform float w,u0,seed,run; uniform vec3 c1,c2; layout(location=0) out vec4 o; layout(location=1) out vec4 c;
  float h1(float n){return fract(sin(n*127.1+seed*3.7)*43758.5453);}
  float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f)*2.-1.;}
  float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+seed*1.3)*43758.5453);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y)*2.-1.;}
  void main(){ vec2 p=q*size, d=p1-p0; float l=length(d); d/=max(l,1e-3); vec2 r=p-p0; float t=dot(r,d); float s=clamp(t,0.,l);
    float side=dot(r,vec2(-d.y,d.x)); float dist=length(r-d*s); if(t<-1.5&&u0>2.) { if(dist>w) discard; if(t<-w*.45) discard; }
    float u=u0+t; float ww=w*(1.+.06*n1(u*.02)+.05*n1(u*.05+9.*sign(side))); float v=side/ww, av=abs(v);
    if(av>1.||t>l+w*.12||u<0.) discard;
    float dry=clamp(u/run,0.,1.);
    float st=.55*n2(vec2(v*5.,u*.006))+.42*n2(vec2(v*14.,u*.010+7.))+.25*n2(vec2(v*36.,u*.016+3.));
    float cov=1.-smoothstep(.50,.62,dry+.32*n2(vec2(v*13.,u*.012+5.))-.12); if(cov<.08) discard;
    float T=(1.-.55*dry)*(.5+.16*v)+.13*st*(.6+dry)+.5*exp(-pow((av-.87)/.10,2.))*(1.+.5*n1(u*.03+sign(side)*20.))*(1.-.4*dry);
    T+=.45*exp(-pow((t-l-w*.03)/(w*.06),2.))+.3*exp(-pow((u-w*.10)/(w*.08),2.))+.05*sin(u*.16+st*3.)*max(0.,n2(vec2(v*2.,u*.02)));
    float e=min(min((1.-av)*ww,u+1.),l+w*.12-t); T*=sqrt(1.-pow(1.-clamp(e/(w*.16),0.,1.),2.));
    float k=smoothstep(-.1,.75,n2(vec2(v*3.,u*.003+2.))*.8+n2(vec2(v*11.,u*.005))*.5+n2(vec2(v*30.,u*.008))*.25);
    o=vec4(max(T,.04)*w*.30,cov,0,1); c=vec4(mix(c1,c2,k*.85),1); }`;
  const FS_L = HEAD + `
  uniform sampler2D alb,nor,amb,hgt,st,sc; uniform vec2 img,view,off; uniform float zoom,warm,time; uniform vec3 lamp; uniform vec2 tip; uniform float tipOn; out vec4 o;
  vec3 lin(vec3 c){return pow(c,vec3(2.2));}
  float hg(vec2 u,float l){return textureLod(hgt,vec2(u.x,1.-u.y),l).r;}
  void main(){
    vec2 px=(vec2(q.x,1.-q.y)*view-off)/zoom, u=px/img; vec2 m=u; u=1.-abs(1.-mod(u,2.));
    vec4 k=texture(st,u); vec3 A=lin(texture(alb,u).rgb), N=texture(nor,u).xyz*2.-1.; vec3 am=lin(texture(amb,u).rgb)*1.4; float tr=texture(hgt,vec2(u.x,1.-u.y)).g;
    if(k.g>.02){ vec2 e=1./vec2(textureSize(st,0)); vec2 ps=img*e;
      float l=texture(st,u-vec2(e.x,0)).r,r=texture(st,u+vec2(e.x,0)).r,b=texture(st,u-vec2(0,e.y)).r,t=texture(st,u+vec2(0,e.y)).r;
      vec3 F=normalize(textureLod(nor,u,4.).xyz*2.-1.); F=normalize(mix(F,vec3(0,0,1),.25)); vec3 K=normalize(vec3(F.xy-vec2((r-l)/(2.*ps.x),(t-b)/(2.*ps.y)),F.z));
      N=normalize(mix(N,K,k.g)); vec4 C=texture(sc,u); A=mix(A,C.rgb/max(C.a,.01),k.g); am=mix(am,lin(textureLod(amb,u,3.).rgb)*1.4,k.g); tr*=1.-k.g; }
    N=normalize(N); float z=hg(u,0.);
    vec3 P=vec3(u*img,z), L=lamp-P; float D=length(L); L/=D; float xy=max(length(L.xy),1e-3);
    // march the height field towards the lamp; the narrowest gap sets how soft the shadow is
    float occ=0., jit=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453), maxd=min(D*xy,760.); vec2 dir=L.xy/xy;
    if(dot(N,L)>-.22) for(int i=0;i<32;i++){ if(occ>=1.) break; float f=(float(i)+.35+jit*.9)/32.; float t=2.5+f*f*maxd; vec2 s=(P.xy+dir*t)/img; float ray=z+3.+L.z/xy*t; float h=hg(s,clamp(log2(t*.03),0.,3.)); occ=max(occ,.5+(h-ray)/(6.+t*.34)); }
    float sh=1.-smoothstep(.18,1.,occ); float nl=dot(N,L);
    vec3 S=pow(vec3(sh),vec3(.72,1.,1.18));                                   // red travels furthest through butter
    vec3 dif=clamp((vec3(nl)+vec3(.20,.10,.05))/vec3(1.20,1.10,1.05),0.,1.); dif=mix(dif,vec3(max(nl,0.)*.65+.28),tr*.5);
    float fall=1./(1.+pow(length(lamp.xy-P.xy)/(img.y*.95),2.)*1.1);
    vec3 key=vec3(1.24,1.12,.95)*fall*warm;
    vec3 col=A*(am*mix(.74,.84,fall)*warm+dif*S*key);
    vec3 H=normalize(L+vec3(0,0,1)); float nh=max(dot(N,H),0.), a2=.11; float d=nh*nh*(a2-1.)+1.; col+=key*S*max(nl,0.)*.012*a2/(d*d);
    float ss=exp(-pow(length(lamp.xy-P.xy)/(img.y*.30),2.)); col*=1.+.10*ss;
    vec3 x=max(col,0.); vec3 sft=.72+.28*(1.-exp(-(x-.72)/.28)); col=mix(x,sft,step(.72,x)); o=vec4(pow(col,vec3(1./2.2)),1); }`;

  const hex = h => [1, 3, 5].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2));
  class Relief extends HTMLElement {
    connectedCallback() {
      if (this.ready) return;
      if (document.readyState === 'loading') return void document.addEventListener('DOMContentLoaded', () => this.connectedCallback(), { once: true });   // wait for the children
      this.ready = true;
      this.canvas = document.createElement('canvas'); this.canvas.className = 'ck-relief__canvas'; this.canvas.tabIndex = 0;
      this.canvas.setAttribute('role', 'img'); this.canvas.setAttribute('aria-label', this.getAttribute('label') || 'Cake relief');
      const help = this.querySelector('[data-help]'); if (help) { help.id = help.id || 'ck-help'; this.canvas.setAttribute('aria-describedby', help.id); }
      const gl = this.gl = this.canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
      if (!gl || !(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))) return this.fail();
      gl.getExtension('OES_texture_float_linear');
      this.canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.fail(); });
      const pic = this.querySelector('picture'); pic ? pic.after(this.canvas) : this.prepend(this.canvas);
      this.tall = this.clientWidth < 620; this.load(this.tall ? 'hero_tall' : 'hero').catch(e => { console.warn('ck-relief', e); this.fail(); });
    }
    fail() { this.classList.add('is-still'); this.canvas.remove(); this.dead = true; }
    prog(fs) {
      const gl = this.gl, p = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
      gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
      const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u };
    }
    tex(w, h, int, fmt, type, data, mip) {
      const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
      if (data) gl.texImage2D(gl.TEXTURE_2D, 0, int, fmt, type, data); else gl.texImage2D(gl.TEXTURE_2D, 0, int, w, h, 0, fmt, type, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
      if (mip && data) gl.generateMipmap(gl.TEXTURE_2D); return t;
    }
    async load(stem) {
      const gl = this.gl, get = async n => { const i = new Image(); i.src = `${here}assets/${stem}-${n}.webp`; await i.decode(); return createImageBitmap(i, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); };
      const [al, no, am, he] = await Promise.all(['albedo', 'normal', 'ambient', 'height'].map(get));
      this.img = [al.width, al.height]; this.rng = Relief.range[stem]; const R = [gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE];
      this.t = { alb: this.tex(0, 0, ...R, al, 1), nor: this.tex(0, 0, ...R, no, 1), amb: this.tex(0, 0, ...R, am, 1), raw: this.tex(0, 0, ...R, he) };
      gl.bindTexture(gl.TEXTURE_2D, this.t.raw); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      this.sw = Math.round(this.img[0] * .75); this.sh = Math.round(this.img[1] * .75); const F = [gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT];
      this.t.st = this.tex(this.sw, this.sh, ...F); this.t.sc = this.tex(this.sw, this.sh, ...F); this.hw = he.width; this.hh = he.height; this.t.hgt = this.tex(he.width, he.height, gl.RG16F, gl.RG, gl.HALF_FLOAT, null, 1);
      const fb = (...a) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); a.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(a.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error('framebuffer'); return f; };
      this.fk = fb(this.t.st, this.t.sc); this.fh = fb(this.t.hgt); this.pH = this.prog(FS_H); this.pK = this.prog(FS_K); this.pL = this.prog(FS_L);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      const W = this.img[0], H = this.img[1]; this.home = this.tall ? [W * .06, H * .24] : [W * .36, H * .10]; this.lamp = [...this.home]; this.aim = [...this.home]; this.warm = 1; this.knife = [W * .5, H * .5];
      this.wipe(); this.size(); if (!this.probe()) return this.fail(); this.bind(); this.size(); this.classList.add('is-live'); this.t0 = performance.now(); this.touched = calm.matches; this.kick();
      this.dispatchEvent(new CustomEvent('ck-ready', { bubbles: true }));
    }
    use(P, fb, w, h, tx) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, w, h); gl.useProgram(P.p); Object.entries(tx).forEach(([n, t], i) => { if (!P.u[n]) return; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(P.u[n], i); }); return P.u; }
    wipe() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fk); gl.viewport(0, 0, this.sw, this.sh); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); this.dirtyH = true; this.kick(); }
    heights() { const gl = this.gl, u = this.use(this.pH, this.fh, this.hw, this.hh, { raw: this.t.raw, st: this.t.st }); gl.uniform2fv(u.rng, this.rng); gl.uniform1f(u.hasSt, 1); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.t.hgt); gl.generateMipmap(gl.TEXTURE_2D); this.dirtyH = false; }
    size() {
      const r = this.canvas.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 1.5, Math.sqrt(2.4e6 / Math.max(1, r.width * r.height))) * (this.q || 1);
      this.canvas.width = Math.round(r.width * d); this.canvas.height = Math.round(r.height * d); this.d = d;
      const [W, H] = this.img, drop = parseFloat(getComputedStyle(this).getPropertyValue('--drop')) || 0, z = Math.max(r.width / W, (r.height - drop) / H) * d, fx = this.tall ? .5 : .70, fy = this.tall ? .0 : .5; this.zoom = z;
      const free = this.canvas.width - W * z; this.off = [Math.max(free, Math.min(0, this.canvas.width * (r.width < 1100 && !this.tall ? .5 : fx) - W * (this.tall ? .5 : .65) * z)), drop ? drop * d : (this.canvas.height - H * z) * fy]; this.kick();
    }
    at(e) { const r = this.canvas.getBoundingClientRect(); return [((e.clientX - r.left) * this.d - this.off[0]) / this.zoom, ((e.clientY - r.top) * this.d - this.off[1]) / this.zoom]; }
    seg(a, b, ink) {
      const gl = this.gl, k = this.sw / this.img[0], u = this.use(this.pK, this.fk, this.sw, this.sh, {}); const w = this.width * k;
      gl.uniform2f(u.size, this.sw, this.sh); gl.uniform2f(u.p0, a[0] * k, a[1] * k); gl.uniform2f(u.p1, b[0] * k, b[1] * k); gl.uniform1f(u.w, w); gl.uniform1f(u.u0, this.run * k); gl.uniform1f(u.seed, this.seed); gl.uniform1f(u.run, 1250 * k); gl.uniform3fv(u.c1, hex(ink[0])); gl.uniform3fv(u.c2, hex(ink[1]));
      gl.enable(gl.SCISSOR_TEST); const x = Math.min(a[0], b[0]) * k - w * 1.4, y = Math.min(a[1], b[1]) * k - w * 1.4; gl.scissor(Math.max(0, x), Math.max(0, y), Math.abs(a[0] - b[0]) * k + w * 2.8, Math.abs(a[1] - b[1]) * k + w * 2.8);
      gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.SCISSOR_TEST); this.run += Math.hypot(b[0] - a[0], b[1] - a[1]); this.dirtyH = true; this.kick();
    }
    get width() { return this.tall ? 46 : 58; }
    start(p) { this.pen = p; this.dir = null; this.run = 0; this.seed = Math.random() * 90; }
    drag(p) {                                                                  // a loaded blade has weight: it lags and rounds corners
      const a = this.pen, q = [a[0] + (p[0] - a[0]) * .55, a[1] + (p[1] - a[1]) * .55], l = Math.hypot(q[0] - a[0], q[1] - a[1]); if (l < 5) return; const n = Math.ceil(l / 26); let c = a;
      for (let i = 1; i <= n; i++) { const d = [a[0] + (q[0] - a[0]) * i / n, a[1] + (q[1] - a[1]) * i / n]; this.seg(c, d, this.ink()); c = d; } this.pen = q;
    }
    ink() { const c = this.querySelector('[name=ck-load]:checked'); return ((c && c.dataset.cream) || '#f7f2e6,#f3c95c').split(','); }
    bind() {
      const c = this.canvas; let on = false, id;
      c.addEventListener('pointerdown', e => { if (e.button) return; this.touched = true; on = true; id = e.pointerId; if (e.pointerType !== 'touch') c.setPointerCapture(id); this.start(this.at(e)); this.classList.add('is-spreading'); if (e.pointerType === 'touch') { this.aim = this.at(e); this.kick(); } });
      c.addEventListener('pointermove', e => { this.touched = true; const p = this.at(e); if (on && e.pointerId === id) (e.getCoalescedEvents?.() || []).concat(e).forEach(v => this.drag(this.at(v))); else { this.aim = p; } this.blade(e); this.kick(); });
      const up = () => { on = false; this.classList.remove('is-spreading'); }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('lostpointercapture', up);
      c.addEventListener('keydown', e => {
        const s = e.shiftKey ? 90 : 34, m = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[e.key];
        if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); this.down = !this.down; this.touched = true; if (this.down) { this.knife = [...this.aim]; this.start(this.knife); } this.classList.toggle('is-spreading', this.down); }
        else if (e.key === 'Escape') { this.down = false; this.classList.remove('is-spreading'); }
        else if (m) { e.preventDefault(); this.touched = true; const cl = p => [Math.max(0, Math.min(this.img[0], p[0] + m[0])), Math.max(0, Math.min(this.img[1], p[1] + m[1]))]; if (this.down) { this.knife = cl(this.knife); this.drag(this.knife); } else this.aim = cl(this.aim); this.kick(); }
      });
      this.querySelectorAll('[data-wipe]').forEach(b => b.addEventListener('click', () => this.wipe()));
      this.querySelectorAll('[data-lamp]').forEach(b => b.addEventListener('click', () => { this.touched = true; const o = [[.36, .10], [.90, .16], [.50, .95]]; this.li = ((this.li || 0) + 1) % 3; this.aim = [o[this.li][0] * this.img[0], o[this.li][1] * this.img[1]]; this.kick(); }));
      new ResizeObserver(() => this.size()).observe(this);
      new IntersectionObserver(([e]) => { this.seen = e.isIntersecting; this.kick(); }).observe(this); this.seen = true;
    }
    blade(e) { const b = this.querySelector('.ck-blade'); if (!b || e.pointerType === 'touch') return; const r = this.getBoundingClientRect(); b.style.transform = `translate(${e.clientX - r.left}px,${e.clientY - r.top}px)`; }
    kick() { if (!this.raf && !this.dead && this.t && this.t.hgt && this.pL && this.lamp) this.raf = requestAnimationFrame(t => { this.raf = 0; this.frame(t); }); }
    probe() {                                                                  // time a small patch; software graphics gets the still picture instead
      if (window.CK_RELIEF_FORCE) { this.q = window.CK_RELIEF_FORCE; return true; }
      const gl = this.gl, w = this.canvas.width, h = this.canvas.height, px = new Uint8Array(4), go = () => { this.frame(0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
      this.seen = true; this.touched = true; this.canvas.width = 8; this.canvas.height = 8; go(); this.canvas.width = 160; this.canvas.height = 100;
      let ms = 1e9; for (let i = 0; i < 2; i++) { const t = performance.now(); go(); ms = Math.min(ms, performance.now() - t); } this.canvas.width = w; this.canvas.height = h; return ms < 14;
    }
    pace(t, go) {                                                              // slow graphics: draw fewer pixels, then stop the idle drift
      if (window.CK_RELIEF_FORCE || !t) return; const dt = t - (this.last || t); this.last = go ? t : 0; this.slow = dt > 45 && dt < 4000 ? (this.slow || 0) + 1 : Math.max(0, (this.slow || 0) - .5);
      if (this.slow >= 4) { this.slow = 0; if ((this.q || 1) > .45) { this.q = (this.q || 1) * .72; this.size(); } else this.touched = true; }
    }
    frame(t) {
      if (!this.seen || !this.off) return; const gl = this.gl, age = (t - this.t0) / 1000; let go = false;
      if (!this.touched) { if (age < 26) { const k = Math.min(1, age / 3), a = age * .32; this.aim = [this.home[0] + Math.sin(a) * this.img[0] * .13 * k, this.home[1] + (1 - Math.cos(a)) * this.img[1] * .10 * k]; go = true; } else this.touched = true; }
      const e = calm.matches ? 1 : .13; for (const i of [0, 1]) { const d = this.aim[i] - this.lamp[i]; this.lamp[i] += d * e; if (Math.abs(d) > .6) go = true; }
      if (this.dirtyH) this.heights();
      const u = this.use(this.pL, null, this.canvas.width, this.canvas.height, { alb: this.t.alb, nor: this.t.nor, amb: this.t.amb, hgt: this.t.hgt, st: this.t.st, sc: this.t.sc });
      gl.uniform2fv(u.img, this.img); gl.uniform2f(u.view, this.canvas.width, this.canvas.height); gl.uniform2fv(u.off, this.off); gl.uniform1f(u.zoom, this.zoom); gl.uniform1f(u.warm, this.warm); gl.uniform3f(u.lamp, this.lamp[0], this.lamp[1], 760);
      gl.drawArrays(gl.TRIANGLES, 0, 3); this.pace(t, go); if (go) this.kick();
    }
  }
  Relief.range = { hero: [-430, 376.775], hero_tall: [-430, 376.775] };
  customElements.define('ck-relief', Relief);

  /* ---------- small behaviours ---------- */
  const init = () => {
    document.querySelectorAll('.ck-slider input').forEach(i => { const o = i.closest('.ck-slider').querySelector('output'), f = () => { i.parentElement.style.setProperty('--v', (i.value - i.min) / (i.max - i.min)); if (o) o.textContent = i.value + (i.dataset.unit || ''); }; i.addEventListener('input', f); f(); });
    document.querySelectorAll('[role=tablist]').forEach(l => {
      const t = [...l.querySelectorAll('[role=tab]')], pick = (b, foc) => { t.forEach(x => { const s = x === b; x.setAttribute('aria-selected', s); x.tabIndex = s ? 0 : -1; const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = !s; }); if (foc) b.focus(); };
      t.forEach((b, i) => { b.addEventListener('click', () => pick(b)); b.addEventListener('keydown', e => { const n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: t.length - 1 }[e.key]; if (n === undefined) return; e.preventDefault(); pick(t[(n + t.length) % t.length], true); }); }); pick(t.find(x => x.getAttribute('aria-selected') === 'true') || t[0]);
    });
    document.querySelectorAll('form').forEach(f => f.addEventListener('submit', e => { e.preventDefault(); let ok = true; f.querySelectorAll('[required]').forEach(i => { const bad = !i.value.trim(), m = document.getElementById(i.id + '-error'); i.setAttribute('aria-invalid', bad); if (m) m.hidden = !bad; if (bad && ok) { ok = false; i.focus(); } }); const s = f.querySelector('[role=status]'); if (s) s.textContent = ok ? 'This is a sample form, so nothing was sent.' : ''; }));
    document.querySelectorAll('[data-progress]').forEach(b => b.addEventListener('click', () => { const p = document.getElementById(b.dataset.progress), v = (+p.getAttribute('aria-valuenow') + 25) % 125; p.setAttribute('aria-valuenow', v); p.style.setProperty('--v', v / 100); }));
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
