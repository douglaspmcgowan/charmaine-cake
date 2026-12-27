// gl.js: the small part of WebGL2 this site needs. draw() fills in every uniform by its name, from the values given or from G.
export function open(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' })
  if (!gl || !(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'))) return null
  gl.getExtension('OES_texture_float_linear')
  const G = {}, quad = gl.createVertexArray(), buf = gl.createBuffer()
  gl.bindVertexArray(quad); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
  function program(vs, fs, attrs = []) {
    const p = gl.createProgram()
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(h) + s.split('\n').slice(0, 3).join('\n')); gl.attachShader(p, h) }
    gl.bindAttribLocation(p, 0, 'q'); attrs.forEach((a, i) => gl.bindAttribLocation(p, i + 1, a)); gl.linkProgram(p)
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p))
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = [gl.getUniformLocation(p, a.name), a.type] } return { p, u }
  }
  function bind(g, vals) {
    gl.useProgram(g.p); let unit = 0
    for (const k in g.u) {
      const [at, type] = g.u[k], v = vals[k] ?? G[k]; if (v === undefined) throw new Error('missing ' + k)
      if (type === gl.SAMPLER_2D) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v.t || v); gl.uniform1i(at, unit++) }
      else if (type === gl.FLOAT) gl.uniform1f(at, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(at, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(at, v); else gl.uniform4fv(at, v)
    }
  }
  function draw(g, vals, to, w, h) { bind(g, vals); gl.bindFramebuffer(gl.FRAMEBUFFER, to || null); gl.viewport(0, 0, w, h); gl.bindVertexArray(quad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4) }
  // many small quads in one go: each has the same number of numbers, four to an attribute
  const swarms = new Map()
  function swarm(g, vals, data, n, size, to, w, h) {
    let s = swarms.get(size); if (!s) { s = { v: gl.createVertexArray(), b: gl.createBuffer() }; swarms.set(size, s); gl.bindVertexArray(s.v); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, s.b); for (let i = 0; i < size / 4; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, size * 4, i * 16); gl.vertexAttribDivisor(i + 1, 1) } }
    bind(g, vals); gl.bindFramebuffer(gl.FRAMEBUFFER, to || null); gl.viewport(0, 0, w, h); gl.bindVertexArray(s.v); gl.bindBuffer(gl.ARRAY_BUFFER, s.b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n)
  }
  const WRAP = { clamp: gl.CLAMP_TO_EDGE, repeat: gl.REPEAT, mirror: gl.MIRRORED_REPEAT }
  function texture(w, h, { half, wrap = 'clamp', wrapY = wrap, from, mips } = {}) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t)
    if (from) { gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, from) } else gl.texImage2D(gl.TEXTURE_2D, 0, half ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, half ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null)
    if (mips && from) gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, WRAP[wrap]); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, WRAP[wrapY]); return t
  }
  const mips = t => { gl.bindTexture(gl.TEXTURE_2D, t); gl.generateMipmap(gl.TEXTURE_2D) }
  const frame = (...ts) => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); return f }
  const target = (w, h, o) => { const t = texture(w, h, o); return { t, f: frame(t), w, h } }
  const clear = (f, w, h, c = [0, 0, 0, 0], box) => { gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.viewport(0, 0, w, h); if (box) { gl.enable(gl.SCISSOR_TEST); gl.scissor(...box) } gl.clearColor(...c); gl.clear(gl.COLOR_BUFFER_BIT); if (box) gl.disable(gl.SCISSOR_TEST) }
  const blend = m => { if (!m) return gl.disable(gl.BLEND); gl.enable(gl.BLEND); if (m === 'over') gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); else if (m === 'shade') gl.blendFunc(gl.ZERO, gl.SRC_COLOR); else gl.blendFunc(gl.ONE, gl.ONE) }
  const drop = (...a) => a.forEach(x => { if (!x) return; if (x.f) gl.deleteFramebuffer(x.f); gl.deleteTexture(x.t || x) })
  return { gl, G, program, draw, swarm, texture, target, frame, clear, blend, mips, drop }
}
