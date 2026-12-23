/* spread.js: the page loader. A palette knife covers the screen in buttercream, then scrapes it off again.
   CC.spread.cover({ cream: [a, b], quick }) and CC.spread.clear() both return promises. Never blocks: any failure falls back to a CSS mask. */
window.CC = window.CC || {};
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const V = `#version 300 es
  in vec2 a; out vec2 q; void main(){ q=a*.5+.5; gl_Position=vec4(a,0,1); }`;
  const HEAD = `#version 300 es
  precision highp float; precision highp sampler2D; in vec2 q; uniform vec2 size; uniform float seed;
  float h1(float n){return fract(sin(n*127.1+seed*3.7)*43758.5453);}
  float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f)*2.-1.;}
  float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+seed*1.3)*43758.5453);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y)*2.-1.;}`;
  // one short length of a pass. scrape = 0 lays cream, 1 takes it off and leaves a film and two ridges
  const F_PASS = HEAD + `
  uniform vec2 p0,p1; uniform float w,u0,run,scrape,k; uniform vec3 c1,c2; layout(location=0) out vec4 o; layout(location=1) out vec4 c;
  void main(){ vec2 p=q*size, d=p1-p0; float l=length(d); d/=max(l,1e-3); vec2 r=p-p0; float t=dot(r,d); float s=clamp(t,0.,l);
    float side=dot(r,vec2(-d.y,d.x)); if(t<-2.&&u0>2.){ if(length(r-d*s)>w||t<-w*.45) discard; }
    float u=u0+t, uu=u/k; float ww=w*(1.+.05*n1(uu*.018)+.04*n1(uu*.05+9.*sign(side))); float v=side/ww, av=abs(v);
    if(av>1.||t>l+w*.10||u<0.) discard;
    vec3 col=mix(c1,c2,smoothstep(-.05,.8,n2(vec2(v*3.,uu*.003+2.))*.8+n2(vec2(v*11.,uu*.005))*.5+n2(vec2(v*30.,uu*.008))*.25)*.85);
    if(scrape>.5){ float film=smoothstep(.30,.75,n2(vec2(v*46.,uu*.006))*.7+n2(vec2(v*17.,uu*.011+4.))*.6); float ridge=smoothstep(.93,.965,av)*(1.-smoothstep(.985,1.,av));
      float cov=max(film*.8,ridge); if(cov<.25){ o=vec4(0.); c=vec4(col,1); return; } o=vec4((film*.05+ridge*.42*(1.+.6*n1(uu*.05)))*w*.22,cov,0,1); c=vec4(col,1); return; }
    float dry=clamp(u/run,0.,1.)*.42;
    float st=.62*n2(vec2(v*4.+.5*n1(uu*.011),uu*.011))+.36*n2(vec2(v*13.,uu*.016+7.))+.22*n2(vec2(v*36.,uu*.022+3.)); st+=.34*n2(vec2(v*1.6,uu*.017+11.));
    float T=(1.-.55*dry)*(.5+.16*v)+.21*st*(.7+dry)+.5*exp(-pow((av-.88)/.09,2.))*(1.+.5*n1(uu*.03+sign(side)*20.))*(1.-.4*dry);
    T+=.45*exp(-pow((t-l-w*.03)/(w*.06),2.))+.05*sin(uu*.22+st*3.)*max(0.,n2(vec2(v*2.,uu*.02)))*.35;
    float e=min(min((1.-av)*ww,u+1.),l+w*.10-t); T=mix(.42,1.,sqrt(1.-pow(1.-clamp(e/(w*.13),0.,1.),2.)))*max(T,.3);
    o=vec4(max(T,.04)*w*.25,1,0,1); c=vec4(col,1); }`;
  // light everything: cream over the live page, with the roll of cream in front of a scraping blade
  const F_LIT = HEAD + `
  uniform sampler2D st,sc; uniform vec2 bp,bd; uniform float bw,bs,fade,k; uniform vec3 c1; out vec4 o; vec4 S(vec2 p){ return texture(st,p/size); }
  float roll(vec2 p){ if(bs<=0.) return 0.; vec2 r=p-bp; float t=dot(r,bd), v=dot(r,vec2(-bd.y,bd.x)); float W=26.*k*bs*(1.+.35*n1(v/k*.03+seed)+.25*n1(v/k*.09)); if(abs(v)>bw||t<0.||t>W) return 0.; float x=t/W*2.-1.; return sqrt(max(0.,1.-x*x))*W*.8*sqrt(max(0.,1.-pow(abs(v)/bw,6.)))*(1.+.2*n2(vec2(v/k*.12,t/k*.2))); }
  float H(vec2 p){ float r=roll(p); vec4 s=S(p); return r>0.?max(r,s.r):s.r; }
  void main(){ vec2 p=q*size; float r=roll(p); vec4 s=S(p); float cov=r>0.?1.:s.g; float h=max(r,s.r);
    vec2 toL=normalize(vec2(-.72,.70));                                                     // light from the upper left; y runs up here
    if(cov<.2){ float sh=0.; for(int i=1;i<5;i++){ vec2 a=p+toL*float(i)*4.*k; float z=H(a)*step(.2,max(S(a).g,step(.01,roll(a)))); sh=max(sh,smoothstep(0.,3.*k,z-float(i)*2.2*k)); } o=vec4(vec3(.17,.08,.12)*sh*.34,sh*.34)*fade; return; }
    float e=1.; float gx=(H(p+vec2(e,0))-H(p-vec2(e,0)))/(2.*e), gy=(H(p+vec2(0,e))-H(p-vec2(0,e)))/(2.*e); vec3 N=normalize(vec3(-gx,-gy,1.));
    float ao=0.; for(int i=0;i<6;i++){ float a=float(i)*1.047; ao+=clamp((H(p+vec2(cos(a),sin(a))*9.*k)-h)/(9.*k),0.,1.2); } ao=1.-ao/6.*.75;
    float shd=0.; for(int i=1;i<6;i++){ float t=float(i)*3.6*k; shd=max(shd,smoothstep(0.,2.5*k,H(p+toL*t)-h-t*.62)); }
    vec3 L=normalize(vec3(-.60,.58,.62)); vec3 A=pow(r>0.?mix(c1,texture(sc,p/size).rgb,.55):texture(sc,p/size).rgb,vec3(2.2));
    float nl=dot(N,L); vec3 dif=clamp((vec3(nl)+vec3(.24,.14,.08))/vec3(1.24,1.14,1.08),0.,1.)*(1.-shd*vec3(.62,.70,.74));
    vec3 col=A*(vec3(.40,.385,.42)*ao+dif*vec3(1.08,1.0,.88)); float nh=max(dot(N,normalize(L+vec3(0,0,1))),0.); col+=.16*pow(nh,26.)*(1.-shd)*vec3(1.,.97,.9);
    col=mix(col,.72+.28*(1.-exp(-(max(col,.72)-.72)/.28)),step(.72,col)); o=vec4(pow(col,vec3(1./2.2))*fade,fade); }`;
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), ease = x => x < .5 ? 2 * x * x : 1 - (2 - 2 * x) ** 2 / 2;

  class Spread {
    constructor() {
      this.el = document.getElementById('loader'); this.knife = this.el.querySelector('.knife'); this.mode = 'css'; this.knife.innerHTML = CC.KNIFE.html(); this.knife.style.transformOrigin = `${CC.KNIFE.x}px ${CC.KNIFE.y}px`;
      const c = this.cv = this.el.querySelector('canvas'), gl = this.gl = c.getContext('webgl2', { alpha: true, antialias: false, premultipliedAlpha: true });
      if (!gl || !(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))) return;
      gl.getExtension('OES_texture_float_linear'); c.addEventListener('webglcontextlost', e => { e.preventDefault(); this.mode = 'css'; this.finish?.(); });
      try {
        const prog = f => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, V], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; };
        this.pass = prog(F_PASS); this.lit = prog(F_LIT);
        gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
        this.budget = 7e5; this.size(); const px = new Uint8Array(4); let ms = 1e9; for (let i = 0; i < 3; i++) { const t = performance.now(); this.draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); ms = Math.min(ms, performance.now() - t); }
        if (ms > 24 && !window.CC_FORCE) { this.budget = 7e5 * 20 / ms; if (this.budget < 9e4) return; this.size(); } if (window.CC_FORCE) this.budget = 7e5 * window.CC_FORCE;
        this.mode = 'gl';
      } catch (e) { console.warn('spread', e); }
    }
    size() {
      const gl = this.gl, w = innerWidth, h = innerHeight, k = Math.min(1, Math.sqrt(this.budget / (w * h))); this.k = k; const W = this.W = Math.round(w * k), H = this.H = Math.round(h * k); if (this.cv.width === W && this.cv.height === H && this.fb) return; this.cv.width = W; this.cv.height = H;
      const tex = (i, t) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, i, W, H, 0, gl.RGBA, t, null); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return x; };
      if (this.fb) { gl.deleteTexture(this.st); gl.deleteTexture(this.sc); gl.deleteFramebuffer(this.fb); } this.st = tex(gl.RGBA16F, gl.HALF_FLOAT); this.sc = tex(gl.RGBA8, gl.UNSIGNED_BYTE); this.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.st, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, this.sc, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error('framebuffer'); this.empty();
    }
    empty() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, this.W, this.H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
    seg(a, b, w, u0, seed, scrape, run) {                                                   // page pixels in, y down
      const gl = this.gl, k = this.k, u = this.pass.u, f = p => [p[0] * k, this.H - p[1] * k], A = f(a), B = f(b), r = w * k * 1.5; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, this.W, this.H); gl.useProgram(this.pass.p);
      gl.uniform2f(u.size, this.W, this.H); gl.uniform2f(u.p0, ...A); gl.uniform2f(u.p1, ...B); gl.uniform1f(u.w, w * k); gl.uniform1f(u.u0, u0 * k); gl.uniform1f(u.run, run * k); gl.uniform1f(u.seed, seed); gl.uniform1f(u.scrape, scrape); gl.uniform1f(u.k, k); gl.uniform3fv(u.c1, this.c[0]); gl.uniform3fv(u.c2, this.c[1]);
      gl.enable(gl.SCISSOR_TEST); gl.scissor(Math.max(0, Math.min(A[0], B[0]) - r), Math.max(0, Math.min(A[1], B[1]) - r), Math.abs(A[0] - B[0]) + 2 * r, Math.abs(A[1] - B[1]) + 2 * r); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.SCISSOR_TEST);
    }
    draw(fade = 1, blade) {
      const gl = this.gl, u = this.lit.u, k = this.k; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.W, this.H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.useProgram(this.lit.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.st); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.sc); gl.uniform1i(u.st, 0); gl.uniform1i(u.sc, 1);
      gl.uniform2f(u.size, this.W, this.H); gl.uniform1f(u.seed, 3); gl.uniform1f(u.k, k); gl.uniform1f(u.fade, fade); gl.uniform3fv(u.c1, (this.c || [[1, 1, 1]])[0]); gl.uniform1f(u.bs, blade ? blade.s : 0); if (blade) { gl.uniform2f(u.bp, blade.p[0] * k, this.H - blade.p[1] * k); gl.uniform2f(u.bd, blade.d[0], -blade.d[1]); gl.uniform1f(u.bw, blade.w * k); } gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE0);
    }
    hold(p, deg, size) {                                                                    // the cream rides on the leading side, so the knife turns over when it travels left
      const back = Math.abs(deg) > 90; if (back) deg -= 180 * Math.sign(deg); const K = CC.KNIFE, s = size / K.blade;
      this.knife.classList.toggle('is-clean', !!this.c && Math.min(...this.c[0]) < .7);           // white cream on the blade only suits pale icing
      this.knife.style.opacity = 1; this.knife.style.transform = `translate(${p[0] - K.x}px,${p[1] - K.y}px) rotate(${deg}deg) scale(${back ? -s : s},${s}) rotate(${K.turn}deg)`;
    }
    // legs: straight pulls with a small bow. each leg = [from, to, half width, bow]
    run(legs, ms, scrape, tail) {
      const total = legs.reduce((s, l) => s + Math.hypot(l[1][0] - l[0][0], l[1][1] - l[0][1]) + 260, 0); let i = 0, last = null, u = 0, t0;
      const at = (l, x) => { const e = ease(x), nx = -(l[1][1] - l[0][1]), ny = l[1][0] - l[0][0], b = Math.sin(Math.PI * e) * l[3]; return [l[0][0] + (l[1][0] - l[0][0]) * e + nx * b, l[0][1] + (l[1][1] - l[0][1]) * e + ny * b]; };
      const span = legs.map(l => (Math.hypot(l[1][0] - l[0][0], l[1][1] - l[0][1]) + 260) / total * ms), start = span.map((_, j) => span.slice(0, j).reduce((a, b) => a + b, 0)), done = {};
      const id = this.id = (this.id || 0) + 1;
      return new Promise(res => {
        this.finish = res; const step = now => {
          if (this.mode !== 'gl' || id !== this.id) return res(); t0 ??= now; const t = now - t0; let blade;
          while (i < legs.length) {
            const l = legs[i], x = Math.min(1, (t - start[i]) / span[i]), from = done.x || 0; if (x < from) break; const n = Math.max(1, Math.ceil((x - from) * Math.hypot(l[1][0] - l[0][0], l[1][1] - l[0][1]) / 70));
            for (let j = 1; j <= n; j++) { const p = at(l, from + (x - from) * j / n); if (last) { const s = Math.hypot(p[0] - last[0], p[1] - last[1]); if (s > .5) { this.seg(last, p, l[2], u, 7 + i * 13.7, scrape, 5200); u += s; } } else last = at(l, 0); last = p; }
            const a = at(l, Math.max(0, x - .02)), b = at(l, Math.min(1, x + .02)), d = [b[0] - a[0], b[1] - a[1]], m = Math.hypot(...d) || 1; blade = { p: last, d: [d[0] / m, d[1] / m], w: l[2], s: scrape ? Math.min(1, .35 + x) : 0 };
            this.hold(last, Math.atan2(d[1], d[0]) * 180 / Math.PI + (scrape ? 0 : 8 * Math.sin(t / 60)), l[2] * 2);
            if (x >= 1) { i++; done.x = 0; last = null; u = 0; continue; } done.x = x; break;
          }
          const over = t - ms; this.draw(tail ? Math.max(0, 1 - Math.max(0, over) / tail) : 1, i < legs.length ? blade : null); if (over > 0) this.knife.style.opacity = 0;
          over > (tail || 0) ? res() : requestAnimationFrame(step);
        }; requestAnimationFrame(step);
      });
    }
    css(on, ms) { const c = this.el.querySelector('.cream'); c.style.setProperty('--ms', ms + 'ms'); c.className = 'cream ' + (on ? 'is-on' : 'is-off'); this.hold([innerWidth / 2, innerHeight / 2], 0, 300); this.knife.style.opacity = 0; return new Promise(r => setTimeout(r, ms + 30)); }
    async cover({ cream = ['#f8f0de', '#f3cf78'], quick = true } = {}) {
      this.c = cream.map(rgb); this.el.style.setProperty('--c', cream[0]); this.el.hidden = false; this.up = true; if (calm.matches) return this.still(true);
      if (this.mode !== 'gl') return this.css(true, 620);
      try { this.size(); } catch { this.mode = 'css'; return this.css(true, 620); } this.empty(); this.el.querySelector('.cream').className = 'cream';
      const W = innerWidth, H = innerHeight, w = Math.max(74, Math.min(W * .22, H * .16)), n = Math.ceil(H / (w * 1.5)) + 1, L = []; for (let i = 0; i < n; i++) { const y = (i + .35) / (n - .3) * H, a = [-w * .7, y + w * .35], b = [W + w * .7, y - w * .35]; L.push(i % 2 ? [b, a, w, .03] : [a, b, w, .03]); }
      await this.run(L, (quick ? 105 : 190) * n * (.75 + .25 * Math.min(1.4, W / 1000)), 0, 0); this.el.querySelector('.cream').className = 'cream is-full';     // a plain layer underneath, so nothing shows through
    }
    async clear() {
      if (!this.up) return; this.up = false; if (calm.matches) return this.still(false);
      if (this.mode !== 'gl') await this.css(false, 620);
      else {
        const W = innerWidth, H = innerHeight, n = W < 620 ? 3 : 2, w = H / n * .56, L = [];
        if (!this.c) { this.c = ['#f8f0de', '#f3cf78'].map(rgb); }
        if (this.first) { this.size(); this.empty(); for (let i = 0; i < 7; i++) { const y = (i + .3) / 6.2 * H, a = [-60, y + 40], b = [W + 60, y - 40]; const [p, q] = i % 2 ? [b, a] : [a, b]; this.seg(p, q, H * .13, 3, i * 9.1, 0, 5200); } this.first = false; }
        this.draw(1); this.el.querySelector('.cream').className = 'cream';
        for (let i = 0; i < n; i++) { const y = (i + .5) / n * H, a = [-w * .2, y + 20], b = [W + w * .3, y - 20]; L.push(i % 2 ? [b, a, w, .02] : [a, b, w, .02]); }
        await this.run(L, n * 330 * (.7 + .3 * Math.min(1.5, W / 1000)), 1, 260);
      }
      if (this.up) return;                                                                   // another page was asked for meanwhile
      this.el.hidden = true; this.el.querySelector('.cream').className = 'cream';
    }
    still(on) { this.el.querySelector('.cream').className = on ? 'cream is-full' : 'cream'; this.el.hidden = !on; return Promise.resolve(); }
  }
  /* where the knife sits in its picture: size, the middle of the blade edge that touches the cream, blade length, and the turn that makes it lie across a pull to the right */
  // the rendered knife: x, y is the middle of its working edge and blade is that edge's length, in pixels of the picture; turn stands it upright
  CC.KNIFE = { x: 250, y: 692, blade: 400, turn: -32, html: () => ['knife', 'knife-clean'].map(n => `<img class="is-${n}" src="assets/loaders/${n}.webp" alt="" width="720" height="900">`).join('') };
  CC.Spread = Spread;
})();
