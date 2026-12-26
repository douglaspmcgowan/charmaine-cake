/* Runs in the page: accumulates jittered samples of a scene into a float buffer. */
const FULL = `#version 300 es
in vec2 a; void main(){ gl_Position=vec4(a,0,1); }`;
const cv = document.createElement('canvas');
const gl = cv.getContext('webgl2', { premultipliedAlpha: true, preserveDrawingBuffer: true, alpha: true, antialias: false });
gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_float_blend');
function prog(fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, FULL], [gl.FRAGMENT_SHADER, fs]]) {
    const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o));
    gl.attachShader(p, o);
  }
  gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  return p;
}
const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
const show = prog(`#version 300 es
precision highp float; uniform sampler2D t; uniform float n; uniform int flat_; out vec4 o;
void main(){ vec4 c=texelFetch(t,ivec2(gl_FragCoord.xy),0)/n; if(flat_==1) c.a=1.; o=c; }`);
function setU(p, u) {
  for (const k in u) { const v = u[k]; const arr = Array.isArray(v[0]); const l = gl.getUniformLocation(p, arr ? k + '[0]' : k); if (!l) continue;
    if (arr) gl.uniform3fv(l, v.flat()); else if (typeof v === 'number') gl.uniform1f(l, v); else if (v.length === 2) gl.uniform2fv(l, v); else if (v.length === 3) gl.uniform3fv(l, v); else gl.uniform4fv(l, v); }
}
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const cache = {};
/* A bake is a generator so the caller can pause between strips and share the machine. */
function* bake(j) {
  const { w, h, spp } = j; cv.width = w; cv.height = h;
  const p = cache[j.fs] || (cache[j.fs] = prog(window.sceneFS(j.fs)));
  const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, w, h);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tx, 0);
  gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(p); setU(p, { uL: [0, 0], uAmb: 1, uT: 0, uZoom: 1, uSh: [0, 0], ...j.u }); gl.uniform2f(gl.getUniformLocation(p, 'uRes'), w, h);
  gl.uniform1i(gl.getUniformLocation(p, 'uMode'), j.mode || 0);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) console.log("fb incomplete");
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.enable(gl.SCISSOR_TEST);
  for (let s = 0; s < spp; s++) {
    gl.uniform2f(gl.getUniformLocation(p, 'uJit'), halton(s + 1, 2) - .5, halton(s + 1, 3) - .5);
    for (let y = 0; y < h; y += 128) { gl.scissor(0, y, w, 128); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); yield; }
  }
  gl.disable(gl.SCISSOR_TEST); gl.disable(gl.BLEND);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(show);
  gl.uniform1f(gl.getUniformLocation(show, 'n'), spp); gl.uniform1i(gl.getUniformLocation(show, 'flat_'), j.opaque ? 1 : 0);
  gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
  const er = gl.getError(); if (er) console.log("GL error", er, gl.getSupportedExtensions().filter(x => /float/.test(x)).join());
  gl.deleteTexture(tx); gl.deleteFramebuffer(fb);
  return cv.toDataURL(j.png ? 'image/png' : 'image/webp', j.q ?? .9);
}
let run;
window.start = (j) => { run = bake(j); };
/* Works for about `ms`, then reports the finished image, or null when there is more to do. */
window.work = (ms) => { const t = performance.now(); for (;;) { const r = run.next(); if (r.done) return r.value; if (performance.now() - t > ms) return null; } };
