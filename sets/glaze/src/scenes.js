/* The offline scenes: four showpieces, and (panels) every control, divider and swatch. */
const MAIN3D = `
uniform vec2 uRes,uJit; uniform int uMode; uniform float uZoom; out vec4 o;
void main(){ vec2 uv=(gl_FragCoord.xy+uJit-.5*uRes)/(.5*uRes.y); o=render(uv*uZoom,uMode); }`;
const HQ = '#define MARB .8\n#define STN 220\n#define SHN 60\n#define RFN 90\n#define AON 5\n#define NEPS .0018\n#define SELFREF true\n#define CLEAR\n';
const GOLD = 'vec3(1.,.72,.34)';
const LEAFY = (cond) => `if((${cond})&&leaf(p)*smoothstep(.55,.9,vn(p*1.3+vec3(11.,2.,5.))+.28)>.3){ metal=true; alb=vec3(1.,.67,.24); }`;
const STD = `
  gloss=1.; metal=false;
  if(m==1) alb=marble(p*vec3(1.3,.8,1.3)+2.,uCol[0],uCol[1],mix(uCol[1],uCol[2],.4),MARB);
  else if(m==2) alb=marble(p*vec3(1.5,1.1,1.5)+7.,uCol[2],uCol[3],mix(uCol[3],uCol[1],.35),.9);
  else if(m==7) alb=marble(p*2.+4.,uCol[4],uCol[5],uCol[5],.8);
  else if(m==4) alb=vec3(.20,.002,.010);
  else { alb=vec3(1.,.72,.34); metal=true; }`;
const CAKES = {
  /* Gyre: hoops of cake standing inside one another, a mirror drop at the still centre */
  gyre: `
#define TOP 3.75
#define RAD 1.75
float tor(vec3 q,float R,float r){ return length(vec2(length(q.xy)-R,q.z))-r; }
float map(vec3 p){
  float d=1e3,a; int m=1;
  vec3 c=p-vec3(0,1.98,0);
  vec3 q=c; q.xz=rot(.62)*q.xz; q.xy=rot(.12)*q.xy; 
  { float th=atan(q.y,q.x); float r=.225; a=tor(q,1.36,r);
    /* milk runs over the crest of the outer hoop */
    float ph=atan(q.z,length(q.xy)-1.36); float cw=2.*PI/30., i=floor(th/cw), x=(th-(i+.5)*cw)*1.5; float top=smoothstep(-.35,.75,q.y/1.36);
    float L=(.15+1.35*h1(i+3.))*top; float s=abs(ph)*.0+acos(clamp((length(q.xy)-1.36)/max(length(vec2(length(q.xy)-1.36,q.z)),.01),-1.,1.));
    float y=(s-.55*top)*.24; float e=clamp(y,-.2,L*.24); float dd=smin(y,length(vec2(x,y-e))-.052,.07); if(top<.02) dd=1.;
    float cov=-dd/.05; a-=.034*prof(cov); a*=.7; if(a<d){d=a;m=cov>0.?2:1;} }
  q=c; q.yz=rot(.95)*q.yz; q.xz=rot(-.55)*q.xz; a=tor(q,.93,.150); { float th=atan(q.y,q.x); vec3 bq=q; float cw=2.*PI/42.; float k=(floor(th/cw)+.5)*cw; 
    float b=length(q-vec3(cos(k),sin(k),0.)*1.085)-.048; if(a<d){d=a;m=7;} if(b<d){d=b;m=3;} }
  q=c; q.yz=rot(-.55)*q.yz; q.xy=rot(.5)*q.xy; q.xz=rot(1.0)*q.xz; a=tor(q,.60,.095); if(a<d){d=a;m=2;}
  q=c; a=length(q*vec3(1.,.97,1.))-.33; if(a<d){d=a;m=8;}
  /* foot: the outer hoop is melting into the pool */
  { float t2=atan(p.z,p.x); a=(length(vec2(length(p.xz),(p.y+.01)*4.5))-.95-.08*sin(t2*3.+.6)-.05*sin(t2*5.))*.24; if(a<d) m=1; d=smin(d,a,.16); }
  gM=m; return d;
}
void albedo(vec3 p, vec3 n, int m, out vec3 alb, out float gloss, out bool metal){ ${STD}
  if(m==8){ metal=false; alb=vec3(.09,.002,.012);} ${LEAFY('m==1')} }`,
  /* Cairn: river stones of glaze, big balanced on small */
  cairn: `
#define TOP 4.0
#define RAD 1.55
float ell(vec3 p, vec3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0*(k0-1.)/k1; }
float map(vec3 p){
  float d=1e3,a; int m=1; vec3 q;
  q=p-vec3(.05,.30,0); q.xy=rot(-.04)*q.xy; a=ell(q,vec3(.62,.31,.52)); d=a; m=2;
  q=p-vec3(-.12,.98,.02); q.xy=rot(.13)*q.xy; a=ell(q,vec3(1.22,.44,.92))+.018*sin(q.x*3.+1.); if(a<d) m=1; d=smin(d,a,.05);
  q=p-vec3(.30,1.62,.0); q.xy=rot(-.25)*q.xy; a=ell(q,vec3(.40,.25,.36)); if(a<d) m=7; d=smin(d,a,.05);
  q=p-vec3(.10,2.28,.0); q.xy=rot(-.22)*q.xy; a=ell(q,vec3(.92,.46,.74)); if(a<d) m=8; d=smin(d,a,.05);
  q=p-vec3(-.34,2.93,.0); q.xy=rot(.3)*q.xy; a=ell(q,vec3(.25,.20,.24)); if(a<d) m=3; d=smin(d,a,.03);
  q=p-vec3(-.22,3.37,.0); q.xy=rot(.16)*q.xy; a=ell(q,vec3(.52,.27,.42)); if(a<d) m=2; d=smin(d,a,.04);
  { /* a slow drip bridging the stones */
    float g=length(vec2(p.x-1.0-.05*sin(p.y*3.),p.z-.12)); a=max(g-.035-.05*smoothstep(1.55,2.05,p.y)-.05*smoothstep(1.35,1.1,p.y),max(p.y-2.1,1.0-p.y)); if(a<d) m=8; d=smin(d,a*.8,.12); }
  gM=m; return d*.9;
}
void albedo(vec3 p, vec3 n, int m, out vec3 alb, out float gloss, out bool metal){ ${STD}
  if(m==8){ metal=false; alb=marble(p*vec3(.9,1.6,.9)+9.,uCol[0]*.35,uCol[0],uCol[2],1.); }
  ${LEAFY('m==1||m==8')} }`,
  /* Point: a cut heart poised on a single thread */
  point: `
#define TOP 3.95
#define RAD 1.6
float gem(vec3 q){ /* right half of a brilliant cut heart, mirrored */
  float cx=q.x; q.x=abs(q.x); q.z=abs(q.z); 
  vec3 c=q-vec3(.50,.36,0.); float d=-1e3;
  for(int i=0;i<7;i++){ float a=-2.44+float(i)*.56; vec2 n=vec2(cos(a),sin(a)); 
    float r=.66; if(i==0) r=.60; 
    float s=dot(c.xy,n);
    d=max(d,(s*.86+c.z*.51)-r*.93); d=max(d,(s*.45+c.z*.893)-r*.735); d=max(d,s-r*.965);
  }
  d=max(d,c.z-.50);
  /* the lower blades run to the point */
  vec2 nb=normalize(vec2(1.18,-1.05)); 
  return d; }
float gem2(vec3 q){ q.x=abs(q.x); q.z=abs(q.z); float d=-1e3; 
  /* convex: lobe crown plus long pavilion blades */
  const int N=6; 
  for(int i=0;i<N;i++){ float a=-.62+float(i)*.56; vec2 n=vec2(cos(a),sin(a)); float r=.62; vec2 c=q.xy-vec2(.48,.42); float s=dot(c,n);
     d=max(d,s-r*.97); d=max(d,s*.84+q.z*.543-r*.94); d=max(d,s*.42+q.z*.907-r*.80); }
  vec2 n=normalize(vec2(1.30,-1.02)); float s=dot(q.xy-vec2(0.,-1.18),n); d=max(d,s); d=max(d,s*.80+q.z*.60-.055); d=max(d,s*.46+q.z*.888-.27);
  d=max(d,dot(vec3(q.xy-vec2(.12,-.35),q.z),normalize(vec3(-.42,.0,1.)))-.44);
  return max(d,q.z-.52); }
float map(vec3 p){
  float d=1e3,a; int m=1;
  vec3 q=p-vec3(0,2.42,0); q.xy=rot(.10)*q.xy; q.xz=rot(-.42)*q.xz; a=gem2(q)-.018; d=a*.95; m=1;
  float y=p.y; vec2 c=p.xz-vec2(-.13+.02*sin(y*5.),.02*cos(y*4.));
  float w=.026+.10*exp(-max(1.34-y,0.)*6.)+.30*exp(-max(y,0.)*7.)+.018*exp(-pow((y-.72)/.07,2.));
  a=max((length(c)-w)*.75,y-1.36); if(a<d) m=1; d=smin(d,a,.14);
  /* spilled ring of beads, rising */
  float th=atan(p.z,p.x), ro=length(p.xz); 
  { float cw=2.*PI/11.; float i=floor(th/cw); float R=.95+.35*h1(i); float Y=.25+1.1*h1(i+5.); float r=.03+.055*h1(i+9.); a=length(vec3((th-(i+.5)*cw)*max(ro,.3),p.y-Y,ro-R))-r; if(a<d){d=a*.8;m=h1(i+2.)>.6?3:1;} }
  a=(length(vec2(ro,(p.y+.01)*4.))-.86-.07*sin(th*3.+1.)-.05*sin(th*5.))*.25; if(a<d) m=1; d=smin(d,a,.10);
  gM=m; return d;
}
void albedo(vec3 p, vec3 n, int m, out vec3 alb, out float gloss, out bool metal){ gloss=1.; metal=false;
  if(m==3){ metal=true; alb=vec3(1.,.72,.34);} else alb=marble(p*vec3(.9,.6,.9)+vec3(3.,1.,8.),uCol[0],uCol[1],mix(uCol[0],uCol[2],.35),.75);
  ${LEAFY('m==1&&p.y>1.8')} }`,
  /* Drift: one tall cake, sliced, and the slices have floated apart */
  drift: `
#define TOP 4.1
#define RAD 1.6
float slab(vec3 q, float R, float y0, float y1, out float top){
  float ro=length(q.xz); float full=length(max(vec2(ro-R+.16,q.y-3.05+.16),0.))+min(max(ro-R+.16,q.y-3.05+.16),0.)-.16;
  top=full; return smax(full,max(y0-q.y,q.y-y1),.03); }
float map(vec3 p){
  float d=1e3,a,f; int m=1; float bestf=0.; 
  float ys[6]=float[6](-.2,.62,1.16,1.72,2.36,3.2);
  float th=0.;
  for(int i=0;i<5;i++){ float fi=float(i); vec3 q=p; q.y-=fi*.215; float mid=(ys[i]+ys[i+1])*.5; 
    q-=vec3(.17*sin(fi*2.1),mid,.10*cos(fi*2.4)-.1)*step(.5,fi); if(i==0) q.y-=mid;
    float tl=.19*sin(fi*2.3+.4)*step(.5,fi); q.xy=rot(tl)*q.xy; q.yz=rot(.17*step(.5,fi)+.05*sin(fi*3.))*q.yz; q.y+=mid;
    a=slab(q,.92,ys[i],ys[i+1],f); if(i<4){ vec3 k=q; k.xz=rot(.10+.22*sin(fi*1.7))*k.xz; a=smax(a,k.z-.30,.03); }
    if(a<.2){
      bool cut=f<-.045;                                    /* inside the glaze shell */
      if(i==4){ float t=atan(q.z,q.x); float s=length(q.xz)+max(3.05-q.y,0.); float cw=2.*PI/17.,k=floor(t/cw),x=(t-(k+.5)*cw)*.9; float L=.55*h1(k+2.); float y=s-.93; float e=clamp(y,-.1,L); 
        float dd=smin(y,length(vec2(x,y-e))-mix(.07,.045,smoothstep(0.,L+.01,y)),.10); float cov=-dd/.07; a-=.04*prof(cov)*step(-.03,-(ys[4]-q.y+.0)); if(cov>0.&&!cut&&a<d){ d=a*.75; m=2; continue; } }
      if(cut){ float r=length(q.xz); float fr=fract(q.y/.27+.2); bool cream=fr<.30; bool jam=fr>.10&&fr<.20; a+=cream?-.012:.016*vn(q*34.)+.012*vn(q*71.)+.022*smoothstep(.6,.8,vn(q*21.+3.)); if(a*.8<d){ d=a*.8; m=cream?(jam?9:6):5; } continue; }
    }
    if(a*.9<d){ d=a*.9; m=1; } }
  /* crumbs and pearls caught in the gaps */
  { float t=atan(p.z,p.x),ro=length(p.xz); float cy=.42; float j=floor(p.y/cy); float cw=2.*PI/7.; float u=t+j*1.3; float i=floor(u/cw); float s=i+j*13.; float R=1.12+.25*h1(s); 
    a=length(vec3((u-(i+.5)*cw)*max(ro,.4),p.y-(j+.5)*cy,ro-R))-.055*h1(s+4.)-.006; if(h1(s+8.)>.45&&p.y>.42&&a*.7<d){d=a*.7;m=h1(s+3.)>.5?3:2;} }
  gM=m; return d;
}
void albedo(vec3 p, vec3 n, int m, out vec3 alb, out float gloss, out bool metal){ ${STD}
  if(m==5){ metal=false; gloss=.12; float k=vn(p*30.); alb=mix(vec3(.50,.29,.10),vec3(.72,.50,.22),k)*mix(.72,1.,smoothstep(.2,.6,vn(p*17.+3.))); }
  if(m==6){ metal=false; gloss=.5; alb=vec3(.70,.60,.47); }
  if(m==9){ metal=false; gloss=1.; alb=vec3(.42,.006,.03); }
  ${LEAFY('m==1')} }`,
};
window.sceneFS = (name) => {
  const { COMMON, SCENE_HEAD, RENDER, HERO } = GlazeGLSL;
  if (name === 'hero') return COMMON + HQ + HERO + RENDER + MAIN3D;
  if (CAKES[name]) return COMMON + HQ + SCENE_HEAD + CAKES[name] + RENDER + MAIN3D;
  return window.PANEL(name);
};

/* Panels: seen straight on, standing on a wall at z=0, transparent where there is only wall. */
const PANELHEAD = `
uniform vec3 uCol[6]; uniform vec4 uBox; /* centre x,y, size w,h */ uniform float uPer,uSeed,uPress,uDrip,uOn,uAlpha; uniform vec3 uWallC;
int gM;
float seg(vec2 p,vec2 a,vec2 b){ vec2 d=b-a; return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.)); }
float rbox(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float ext(float d2,float z,float h,float r){ vec2 w=vec2(d2+r,abs(z)-h+r); return length(max(w,0.))+min(max(w.x,w.y),0.)-r; }
float pv(vec2 p,float s){ float a=0.; for(int i=0;i<9;i++){ float f=float(i)+s; float kx=floor(1.+h1(f)*5.)*2.*PI, ky=floor(h1(f+20.)*6.-2.)*2.*PI; a+=sin(p.x*kx+p.y*ky+h1(f+40.)*6.28)/(3.+float(i)*.5); } return a*.35; }
float worley(vec2 p,out vec2 id){ vec2 i=floor(p); float d=9.; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++){ vec2 c=i+vec2(a,b); vec2 o=vec2(h3(ivec3(c,1)),h3(ivec3(c,2))); float l=length(c+.15+.7*o-p); if(l<d){d=l;id=c;} } return d; }
`;
const PSHAPE = {
  drip: `float map(vec3 p){ float N=floor(uPer/.58+.5), cw=uPer/N; float x0=p.x; float X=p.x*2.*PI/uPer;
    float edge=.05*sin(X*2.+uSeed)+.035*sin(X*5.+uSeed*2.); float d=smax(abs(p.z-.0)-.115,edge-p.y,.20);
    float c=floor(x0/cw); for(int k=-1;k<2;k++){ float i=c+float(k); float id=mod(i,N)+uSeed*7.; float x=x0-(i+.5+(h1(id)-.5)*.55)*cw; float w=mix(.075,.135,h1(id+.3)); float L=mix(.10,1.45,pow(h1(id+.5),1.7)); 
      float y=edge-p.y; float e=clamp(y,-.2,L); float cap=length(vec3(x,y-e,p.z*1.05))-w*mix(1.15,.66,smoothstep(0.,.75*L+.02,y)); float b=length(vec3(x,(y-L)*.84,p.z))-w*1.14; cap=smin(cap,b,.10); d=smin(d,cap,.20); }
    gM=1; return d*.85; }`,
  pill: `float map(vec3 p){ float hz=mix(.20,.12,uPress); vec2 b=uBox.zw; float hw=b.x*.5-.16, hh=.46+.015*uPress; vec2 q=p.xy; float d2=rbox(q,vec2(hw,hh),hh-.002);
    float d=ext(d2,p.z,hz+.10*smoothstep(-.02,-.50,d2),hz*.96);
    if(uDrip>0.){ vec3 dr[3]=vec3[3](vec3(-hw+.44,.30,.085),vec3(hw-.72,.17,.066),vec3(hw-.47,.40,.092)); 
      for(int i=0;i<3;i++){ float L=dr[i].y*(1.+.10*uPress),w=dr[i].z; float y=-.30-p.y; float e=clamp(y,-.0,L+.10); float x=p.x-dr[i].x; float zz=p.z-.05;
        float c=length(vec3(x,y-e,zz))-w*mix(1.25,.75,smoothstep(.05,L,y)); float bb=length(vec3(x,(y-L-.10)*.85,zz))-w*1.16; d=smin(d,smin(c,bb,.06),.15); } }
    gM=uOn<.5?6:1; if(gM==6) d-=.004*sin(p.x*3.+sin(p.y*7.)*1.4); return d*.9; }`,
  frame: `float map(vec3 p){ vec2 b=uBox.zw*.5-.16; float d2=rbox(p.xy,b,.42); float d=length(vec2(d2+.13,p.z*1.05-.01))-.125-.006*sin(p.x*4.+p.y*3.);
    float fl=max(d2+.13,p.z-.012); gM=1; if(uOn<.5) gM=6; if(fl<d&&uFloorOn>.5){ d=fl; gM=8; } return d*.9; }`,
  check: `float map(vec3 p){ float w=.40; float d2=uSeed<.5?rbox(p.xy,vec2(w),.17):length(p.xy)-w; float d=length(vec2(d2+.07,p.z))-.085; gM=6; float fl=max(d2+.07,p.z-.01); if(fl<d){d=fl;gM=8;}
    if(uOn>.5){ float a=ext(d2+.105+.01*sin(atan(p.y,p.x)*5.)*(1.-uSeed),p.z-.03,.15+(uSeed>.5?.10*smoothstep(.0,-.3,d2+.1):.0),.13); if(a<d){d=a;gM=1;}
      if(uSeed<.5){ float t=min(seg(p.xy,vec2(-.155,.0),vec2(-.045,-.12)),seg(p.xy,vec2(-.045,-.12),vec2(.17,.14))); a=length(vec2(t,p.z-.18))-.042; if(a<d) gM=2; d=smin(d,a,.015); } }
    return d*.85; }`,
  toggle: `float map(vec3 p){ float d2=rbox(p.xy,vec2(.80,.40),.399); float d=length(vec2(d2+.07,p.z))-.085; gM=6; float fl=max(d2+.07,p.z-.01); if(fl<d){d=fl;gM=8;}
    float a; if(uOn>.5){ a=ext(d2+.11,p.z,.10,.09); if(a<d){d=a;gM=1;} } vec3 q=p-vec3(uOn>.5?.40:-.40,0,.20); a=length(q*vec3(1,1,1.1))-.30; if(a<d) gM=uOn>.5?2:6; d=smin(d,a,uOn>.5?.06:.01); return d*.85; }`,
  pearl: `float map(vec3 p){ float d=length(p-vec3(0,0,.12))-.40; float r=length(p.xy); float f=length(vec2(r-.40,p.z-.02))-.055; gM=1; if(f<d) gM=3; return min(d,f); }`,
  seal: `float map(vec3 p){ float a=atan(p.y,p.x),r=length(p.xy); float d2=r-.76-.075*abs(cos(a*9.)); float d=ext(d2,p.z,.10,.07); d=smin(d,length(vec2(r-.66,p.z-.10))-.022,.03); gM=3; return d*.8; }`,
  puddle: `float map(vec3 p){ vec2 b=uBox.zw*.5-.55; float a=atan(p.y/b.y,p.x/b.x); float d2=rbox(p.xy,b,1.5)+.13*sin(a*3.+1.)+.10*sin(a*5.+2.)+.05*sin(a*9.); d2*=.8;
    float d=ext(d2,p.z,.17,.165); for(int i=0;i<5;i++){ float f=float(i); vec2 c=vec2(mix(-1.,1.,h1(f+3.))*b.x*1.02,(h1(f+8.)>.5?1.:-1.)*(b.y+.22+.12*h1(f+2.))); float r=.07+.10*h1(f+6.); d=min(d,(length(vec3(p.xy-c,p.z*1.6))-r)*.6); } gM=1; return d*.85; }`,
  kiss: `float map(vec3 p){ float N=floor(uPer/.72+.5), cw=uPer/N; float d=9.; gM=6; float c=floor(p.x/cw);
    for(int k=-1;k<2;k++){ float i=c+float(k); float id=mod(i,N); vec3 q=p-vec3((i+.5)*cw,0,.45); float H=.92+.10*h1(id); float y=clamp(q.y/H,0.,1.2); q.x-=.10*(h1(id+3.)-.5)*y*y*2.; float a=atan(q.z,q.x)+y*2.6+h1(id)*6.; 
      float R=.46*pow(max(1.-y,0.),.78)*(1.+.35*sin(min(y*4.2,3.14)))*(.90); float fl=pow(abs(cos(a*3.5)),.7); float a1=(length(q.xz)-R*(.80+.24*fl)-.012)*.5; a1=max(a1,-q.y); a1=max(a1,q.y-H*1.02);
      if(a1<d){ d=a1; gM=6; } 
      vec3 g=p-vec3((i)*cw,.13,.62); float b=length(g)-.13; if(b<d){d=b;gM=mod(id,2.)<.5?3:1;} }
    return d; }`,
  rope: `float map(vec3 p){ float pul=.5+.5*cos(p.y*2.*PI/uPer*4.); vec3 q=p-vec3(.02*sin(p.y*2.*PI/uPer),0,.14); float a=atan(q.z,q.x)+p.y*2.*PI/uPer*4./5.*2.+.5*pul; float fl=pow(abs(cos(a*2.5)),.65); float R=.285+.045*pul; gM=6; return (length(q.xz)-R*(.76+.26*fl))*.45; }`,
  tile: `float map(vec3 p){ vec2 u=p.xy/uPer; float h; gM=6; if(uSeed<.5){ float a=u.y*2.*PI*3.+.7*sin(u.x*2.*PI)+.35*sin(u.x*4.*PI+1.); h=.022*pow(abs(cos(a*.5)),.7)+.020*pv(u,1.)+.006*pv(u*5.,4.); } else { gM=1; h=.10*pv(u,7.); } return (p.z-.4-h)*.6; }`,
  board: `float map(vec3 p){ float cw=.25; float x=(fract(p.x/cw)-.5)*cw; float d=ext(rbox(p.xy-vec2(0,-.30),vec2(99.,.52),.05),p.z,.10,.05); float s=length(vec2(x,p.z*.8-.10))-.118; s=max(s,abs(p.y+.02)-.19); d=smin(d,s,.03); d=min(d,length(vec2(p.y-.21,p.z-.08))-.045); d=min(d,length(vec2(p.y+.24,p.z-.09))-.035); gM=3; return d*.8; }`,
  cut: `float hf(vec2 p,out int m){ float X=p.x*2.*PI/uPer; float wob=.035*sin(X*2.+1.)+.02*sin(X*5.); float y=p.y+wob; m=5; float h=0.; vec2 id; vec2 pp=vec2(mod(p.x,uPer),p.y); float ed=.5; 
      if(y>1.18){ m=1; h=.10; ed=y-1.18; }
      else if(y>.42){ m=6; h=.02; ed=min(1.18-y,y-.42); float w=worley(pp*9.,id); h-=.028*smoothstep(.30,.10,w)*step(.62,h3(ivec3(id,5))); h+=.006*vn(vec3(pp*22.,0.)); }
      else if(y>.14){ m=9; h=.035; ed=min(.42-y,y-.14); h+=.02*vn(vec3(pp*6.,3.)); }
      else if(y>-.12){ m=6; h=.02; ed=min(.14-y,y+.12); }
      else if(y>-1.02){ m=5; h=.055; ed=min(-.12-y,y+1.02); vec2 q=pp*vec2(1.,1.25); float w=worley(q*7.,id); float o=h3(ivec3(id,7)); h-=.13*smoothstep(.10+.30*o,.03,w); w=worley(q*17.+3.,id); h-=.05*smoothstep(.42,.12,w)*h3(ivec3(id,3)); h+=.05*(vn(vec3(q*30.,1.))-.5)+.02*vn(vec3(q*70.,1.)); }
      else { m=10; h=.06; ed=-1.02-y; float w=worley(pp*8.,id); h+=.10*(h3(ivec3(id,2))-.3)-.12*smoothstep(.25,.6,w)+.03*vn(vec3(pp*30.,2.)); }
      return h-.05*smoothstep(.05,.0,ed); }
    float map(vec3 p){ int m; float h=hf(p.xy,m); gM=m; float d=(p.z-.4-h)*.45; float X=p.x*2.*PI/uPer; float N=floor(uPer/.62),cw=uPer/N,c=floor(p.x/cw); float e=1.10+.03*sin(X*3.);
      float g=smax(abs(p.z-.44)-.13,e-p.y,.2); for(int k=-1;k<2;k++){ float i=c+float(k),id=mod(i,N)+31.; float x=p.x-(i+.5+(h1(id)-.5)*.5)*cw,w=mix(.07,.12,h1(id+.3)),L=mix(.05,.62,pow(h1(id+.5),1.8)),y=e-p.y,ee=clamp(y,-.2,L); g=smin(g,length(vec3(x,y-ee,p.z-.46))-w*mix(1.15,.95,smoothstep(0.,L,y)),.2); } if(g*.8<d){d=g*.8;gM=1;} return d; }`,
  swatch: `float map(vec3 p){ vec2 q=p.xy; vec2 id; float h=0.; int k=int(uSeed+.5); gM=k;
      if(k==1||k==2){ vec2 w=vec2(fbm(vec3(q*.8,1.)),fbm(vec3(q*.8,5.))); h=.34*sin(q.x*1.5+q.y*2.3+w.x*5.)*.5+.16*sin(q.y*4.-q.x*1.7+w.y*4.)*.5; }
      else if(k==6){ float a=q.y*2.6+.55*sin(q.x*1.7)+.4*q.x; h=.13*pow(abs(cos(a*1.6)),.6)+.01*vn(vec3(q*30.,1.)); }
      else if(k==11){ h=.06*vn(vec3(q*38.,1.))+.05*vn(vec3(q*80.,1.))+.12*sin(q.x*1.3+q.y); }
      else if(k==5){ float w=worley(q*4.6,id); float o=h3(ivec3(id,7)); h-=.17*smoothstep(.10+.32*o,.02,w); w=worley(q*11.+3.,id); h-=.07*smoothstep(.42,.12,w)*h3(ivec3(id,3)); h+=.07*(vn(vec3(q*20.,1.))-.5)+.03*vn(vec3(q*50.,1.)); }
      else if(k==10){ float w=worley(q*4.2+.3*vn(vec3(q*4.,1.)),id); h=.26*(h3(ivec3(id,2))-.3)-.22*smoothstep(.25,.62,w)+.04*vn(vec3(q*24.,2.))+.25*(q.x-floor(q.x))*0.; }
      else if(k==9){ float w=worley(q*2.1,id); h=.16*sqrt(max(1.-w*w*1.6,0.)); h+=.03*vn(vec3(q*5.,3.)); }
      else if(k==3){ vec3 z=vec3(q*2.2,0.); h=.14*abs(vn(z)-.5)+.12*abs(vn(z*2.3+4.)-.5)+.05*abs(vn(z*6.)-.5); }
      return (p.z-.4-h)*(k==1||k==2?.62:.42); }`,
};
const PANELTAIL = `
vec3 nrm(vec3 p,float e){ vec2 k=vec2(1,-1); return normalize(k.xyy*map(p+k.xyy*e)+k.yyx*map(p+k.yyx*e)+k.yxy*map(p+k.yxy*e)+k.xxx*map(p+k.xxx*e)); }
float shadow(vec3 p, vec3 L, float k){ float r=1.,t=.02; for(int i=0;i<44;i++){ vec3 q=p+L*t; if(q.z>1.2) break; float h=map(q); r=min(r,.5+.5*h*k/t); if(r<.0) break; t+=clamp(h,.02,.14); } r=max(r,0.); return r*r*(3.-2.*r); }
float occ(vec3 p, vec3 n){ float o=0.,s=1.; for(int i=0;i<5;i++){ float h=.02+.07*float(i); o+=(h-map(p+n*h))*s; s*=.65; } return clamp(1.-1.5*o,0.,1.); }
uniform vec2 uRes,uJit; uniform int uMode; out vec4 o;
void main(){
  vec2 P=uBox.xy+(gl_FragCoord.xy+uJit-.5*uRes)/uRes*uBox.zw; vec3 L=keyDir(), V=vec3(0,0,1);
  float t=1.3; bool hit=false; for(int i=0;i<180;i++){ float h=map(vec3(P,t)); if(h<.0008){hit=true;break;} t-=h; if(t<0.) break; }
  if(!hit){ if(uNoWall>0.){ o=vec4(0); return; } vec3 p=vec3(P,0.); float s=shadow(p+vec3(0,0,.004),L,3.5), a=occ(p,vec3(0,0,1)); float A=(1.-mix(1.,s,.55)*mix(.55,1.,a))*.62; if(uFade>0.){ vec2 e=1.-abs(P-uBox.xy)/(uBox.zw*.5); A*=smoothstep(0.,uFade,min(e.x,e.y)); } o=vec4(vec3(.13,.035,.03)*A,A); return; }
  vec3 p=vec3(P,t); map(p); int m=gM; vec3 n=nrm(p,.0016); float sh=shadow(p+n*.008,L,7.),ao=occ(p,n); float nv=max(n.z,0.); vec3 R=reflect(-V,n); vec3 alb=vec3(0); float gloss=1.; 
  vec3 bare=vec3(.70,.60,.48);
  if(m==3){ vec3 e=min(env(R,.22),vec3(6.)); vec3 c=(vec3(1.,.72,.34)*(e*.62+.12)+vec3(.20,.095,.016))*mix(.4,1.,ao)*mix(.6,1.,sh); o=vec4(tone(c),1.); return; }
  if(m==1) alb=uMarb>0.?marble(vec3(P*uMs,uSeed+t*.4),uCol[0],uCol[1],mix(uCol[1],uCol[2],.6),uMarb):uCol[0];
  else if(m==2) alb=uCol[2];
  else if(m==6){ alb=bare; gloss=.22; }
  else if(m==8){ alb=vec3(.86,.80,.71); gloss=0.; }
  else if(m==5){ float k=vn(vec3(P*9.,1.)); alb=mix(vec3(.52,.29,.09),vec3(.74,.50,.21),k)*mix(.55,1.05,smoothstep(.30,.46,t)); gloss=.05; }
  else if(m==9){ alb=vec3(.40,.006,.028)*mix(.6,1.3,vn(vec3(P*4.,2.))); }
  else if(m==10){ vec2 id; float w=worley(P*(uSeed>9.?4.2:8.),id); alb=mix(vec3(.42,.17,.04),vec3(.70,.38,.11),h3(ivec3(id,9))); if(h3(ivec3(id,4))>.8) alb=vec3(.10,.035,.015); gloss=.6; }
  else if(m==11){ alb=uCol[0]*1.2; gloss=0.; }
  vec3 c=glazeBase(n,V,alb,sh,ao);
  if(m==11) c+=alb*1.2*pow(1.-nv,1.5);
  c+=fres(nv)*(env(R,gloss>.8?0.:.35)+vec3(1.,.96,.9)*15.*soft(toStudio(R),normalize(vec3(.0,.66,.62)),vec2(2.2,.085),gloss>.8?.035:.3))*mix(1.,ao,.6)*gloss*mix(.55,1.,sh);
  o=vec4(tone(c),1.);
}`;
window.PANEL = (name) => GlazeGLSL.COMMON + PANELHEAD + 'uniform float uNoWall,uFade,uFloorOn,uMarb,uMs;\n' + PSHAPE[name] + PANELTAIL;
