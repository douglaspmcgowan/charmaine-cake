// icing.js: the icing as a material that holds its shape. A texture keeps, for every spot, how far it has been pushed down or heaped up
// (r) and how far the icing there has been dragged sideways (g, b). Every step a knife or finger moves it, then it settles:
//   frosting  is a yield-stress paste: a slope steeper than it can hold slides, anything gentler stays put for good
//   fondant   is a stretched skin: it dents broadly under a finger, springs most of the way back and keeps a faint mark
import * as T from 'three'
export const W = 3.9, H = 8.44
export const quad = new T.PlaneGeometry(2, 2)
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'
export const pass = (fs, u) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false })
const cam = new T.Camera(), scn = new T.Scene(), msh = new T.Mesh(quad); msh.frustumCulled = false; scn.add(msh)
export function draw(r, m, to) { msh.material = m; r.setRenderTarget(to || null); r.render(scn, cam); r.setRenderTarget(null) }
export const target = (w, h, near) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: false, minFilter: near ? T.NearestFilter : T.LinearFilter, magFilter: near ? T.NearestFilter : T.LinearFilter })

// the saved height is split over two colours; join it once and keep height, slope and the moment it was laid
export function unpack(r, tex, when) {
  const w = tex.image.width, h = tex.image.height, t = target(w, h)
  draw(r, pass(`precision highp float;varying vec2 v;uniform sampler2D a,wh;uniform float has;uniform vec2 px;
    float h(vec2 o){vec3 c=texture2D(a,v+o*px).rgb;return (floor(c.r*255.+.5)*256.+floor(c.g*255.+.5))/65535.*2.5-.3;}
    void main(){float tm=0.;for(int i=-2;i<3;i++)for(int j=-2;j<3;j++)tm=max(tm,texture2D(a,v+vec2(float(i),float(j))*px).b);vec2 d=vec2(${W}.0*px.x,${H.toFixed(3)}*px.y)*8.;float a1=h(vec2(-1,1)),a2=h(vec2(0,1)),a3=h(vec2(1,1)),b1=h(vec2(-1,0)),b3=h(vec2(1,0)),c1=h(vec2(-1,-1)),c2=h(vec2(0,-1)),c3=h(vec2(1,-1));
    gl_FragColor=vec4(h(vec2(0)),((a3+2.*b3+c3)-(a1+2.*b1+c1))/d.x,((a1+2.*a2+a3)-(c1+2.*c2+c3))/d.y,has>.5?(floor(texture2D(wh,v).r*255.+.5)*256.+floor(texture2D(wh,v).g*255.+.5))/65535.:(tm>.002?.7+.3*tm:0.));}`.replace('3.9.0', '3.9'), { a: { value: tex }, wh: { value: when || tex }, has: { value: when ? 1 : 0 }, px: { value: new T.Vector2(1 / w, 1 / h) } }), t); return t }

export class Icing {
  constructor(r) {
    this.r = r; this.n = [312, 676]; this.a = target(...this.n); this.b = target(...this.n); this.kind = 0; this.q = []
    this.m = pass(`precision highp float;varying vec2 v;uniform sampler2D s;uniform vec2 px;uniform vec4 seg;uniform vec4 tool;uniform float fr,fresh,dt;
      const vec2 P=vec2(${W},${H});
      vec4 S(vec2 u){return texture2D(s,u);}
      void main(){ if(fresh>.5){gl_FragColor=vec4(0.);return;}
        vec2 p=v*P, a=seg.xy, d=seg.zw-seg.xy; float L=length(d); vec2 dir=L>1e-4?d/L:vec2(0.,1.); float k=clamp(dot(p-a,d)/max(L*L,1e-6),0.,1.); vec2 q=p-a-d*k; float w=tool.x, r=length(q)/w;
        float on=tool.y; vec4 c=S(v);
        if(on>0.){
          if(fr>.5){                                                          // a blade: the paste under it goes with it, and what it scrapes up heaps at the sides and in front
            float in_=smoothstep(1.,.72,r); vec2 pull=d*exp(-r*r*1.1)*.62; vec4 b=S(v-pull/P); c=vec4(b.r,b.gb+pull,0.);
            float bowl=-tool.z*(1.-r*r*.75); c.r=mix(c.r,min(c.r,bowl+0.004*sin(dot(q,vec2(-dir.y,dir.x))*95.)),in_*on);
            float al=dot(p-a,dir), ac=abs(dot(p-a,vec2(-dir.y,dir.x)))/w; float side=exp(-pow((ac-1.1)/.16,2.))*smoothstep(-.3*w,.2*w,al)*smoothstep(L+.5*w,L-.1*w,al); c.r+=side*tool.z*on*min(L/w,1.)*.8*smoothstep(.09,.0,c.r);
          } else { float dip=-tool.z*exp(-r*r*2.2); c.r=mix(c.r,min(c.r,dip),.5*on); c.g+=0.; }
        }
        vec4 l=S(v-vec2(px.x,0)),R=S(v+vec2(px.x,0)),u=S(v+vec2(0,px.y)),e=S(v-vec2(0,px.y));
        float hold=fr>.5?.95:0.; float cell=P.x*px.x;                          // the steepest slope the paste can carry
        vec4 df=vec4(l.r,R.r,u.r,e.r)-c.r, over=sign(df)*max(abs(df)-hold*cell,0.);
        c.r+=(fr>.5?.2:.06)*dot(over,vec4(1.));
        if(fr<.5){ float keep=clamp(c.r*.12,-.014,0.); c.r=mix(c.r,keep,on>0.?.0:1.-exp(-dt*1.1)); }
        gl_FragColor=c; }`, { s: { value: null }, px: { value: new T.Vector2(1 / this.n[0], 1 / this.n[1]) }, seg: { value: new T.Vector4() }, tool: { value: new T.Vector4() }, fr: { value: 0 }, fresh: { value: 1 }, dt: { value: .016 } })
    this.clear() }
  clear() { this.m.uniforms.fresh.value = 1; this.go(); this.go(); this.m.uniforms.fresh.value = 0; this.busy = 0 }
  go() { this.m.uniforms.s.value = this.a.texture; draw(this.r, this.m, this.b);[this.a, this.b] = [this.b, this.a] }
  push(a, b, width, on, deep) { this.q.push([a, b, width, on, deep]); this.busy = 150 }
  step(dt) { if (!this.busy) return false; this.busy--; const u = this.m.uniforms; u.fr.value = this.kind; u.dt.value = dt
    for (const [a, b, w, on, deep] of this.q.splice(0)) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.min(16, Math.max(1, Math.ceil(L / (w * .22)))); for (let i = 0; i < n; i++) { const f = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], p = f(i / n), q = f((i + 1) / n); u.seg.value.set(p[0], p[1], q[0], q[1]); u.tool.value.set(w, on, deep, 0); this.go() } }
    u.tool.value.set(1, 0, 0, 0); this.go(); return true }
}

// what both the live and the mixed page need to know about a spot: how much of the new page has been laid there, the ridge of icing at the knife, the piping, and the dents
export const COMMON = `
uniform sampler2D hA,hB,sim;uniform float t,fr;
const vec2 P=vec2(${W},${H});
vec2 fold(vec2 u){return vec2(1.-abs(mod(u.x,2.)-1.),1.-abs(mod(u.y,2.)-1.));}
float inside(vec2 u){return step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);}
float laid(vec2 u){float T=texture2D(hA,u).a,w=mix(.05,.016,fr),d=(t-T)/w;return smoothstep(0.,1.,d);}
float heap(vec2 u){float T=texture2D(hA,u).a,w=mix(.05,.016,fr),d=(t-T)/w;return mix(.16,.10,fr)*smoothstep(0.,.6,d)*exp(-d*d*mix(.35,.5,fr))*step(t,.74);}
float piped(vec2 u){float T=texture2D(hB,u).a;return T>.68?smoothstep(0.,.008,t-T):0.;}
struct Spot{vec2 u;float a,b,d,c;vec2 g,g0;float h;};
Spot spot(vec2 raw){Spot s;float in_=inside(raw);vec2 f=fold(raw);vec4 m=texture2D(sim,f)*in_;s.d=m.r;s.u=clamp(f-m.gb/P,.001,.999);
 vec2 flip=mix(vec2(mod(floor(raw.x),2.)>.5?-1.:1.,mod(floor(raw.y),2.)>.5?-1.:1.),vec2(1.),in_);
 vec4 A=texture2D(hA,s.u),B=texture2D(hB,s.u);s.a=laid(s.u);{float w=mix(.05,.016,fr);s.c=smoothstep(0.,.22,(t-texture2D(hA,s.u).a)/w);}s.b=piped(s.u)*in_;vec2 e=vec2(1.5/600.,1.5/1298.);
 vec2 k=vec2(heap(s.u+vec2(e.x,0.))-heap(s.u-vec2(e.x,0.)),heap(s.u+vec2(0.,e.y))-heap(s.u-vec2(0.,e.y)))/(2.*e*P);
 vec2 st=vec2(2./312.,2./676.);vec2 dg=vec2(texture2D(sim,f+vec2(st.x,0.)).r-texture2D(sim,f-vec2(st.x,0.)).r,texture2D(sim,f+vec2(0.,st.y)).r-texture2D(sim,f-vec2(0.,st.y)).r)/(2.*st*P)*in_;
 s.g0=mix(A.yz,B.yz,s.b)*flip;s.g=(mix(A.yz,B.yz,s.b)*s.a+k)*flip+dg;s.h=mix(A.x,B.x,s.b)*s.a+heap(s.u)+s.d;return s;}
`
