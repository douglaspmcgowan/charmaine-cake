/* Built by src/build.sh from src/lib.glsl.js and src/runtime.js. Edit those. */
/* Shared GLSL: one studio, one glaze, one renderer.
   Used live by cake.js and offline by src/bake.js. src/build.sh joins it into ../cake.js. */
(function (root) {
const COMMON = `#version 300 es
precision highp float; precision highp int;
uniform vec2 uL;        // studio light offset: yaw, pitch
uniform vec3 uFloorC;   // colour of the table, mirrored in the glaze
uniform float uAmb;     // how bright the room itself is (1 studio, .3 dark room)
const float PI = 3.14159265;
float h1(float n){ return fract(sin(n*127.1+3.1)*43758.5453); }
float h3(ivec3 p){ uvec3 q=uvec3(p)*uvec3(1597334673u,3812015801u,2798796415u); uint n=(q.x^q.y^q.z)*1597334673u; n^=n>>15; n*=2246822519u; n^=n>>13; return float(n&0xffffffu)/16777215.; }
float vn(vec3 p){ ivec3 i=ivec3(floor(p)); vec3 f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.);
  return mix(mix(mix(h3(i),h3(i+ivec3(1,0,0)),f.x),mix(h3(i+ivec3(0,1,0)),h3(i+ivec3(1,1,0)),f.x),f.y),
             mix(mix(h3(i+ivec3(0,0,1)),h3(i+ivec3(1,0,1)),f.x),mix(h3(i+ivec3(0,1,1)),h3(i+ivec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ return vn(p)*.53+vn(p*2.03+7.)*.27+vn(p*4.1+3.)*.14; }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float smax(float a,float b,float k){ return -smin(-a,-b,k); }
mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float leaf(vec3 p){ float f=vn(p*3.1+vec3(4.4,1.,7.6)); float g=vn(p*13.)*.5+vn(p*31.)*.3; return smoothstep(.0,.03,f*.78+g*.42-.87); }
float prof(float x){ x=clamp(x,0.,1.); return sin(x*PI*.5); }
float soft(vec3 d, vec3 L, vec2 b, float e){
  float z=dot(d,L); if(z<=.02) return 0.;
  vec3 u=normalize(cross(vec3(0,1,0),L)), v=cross(L,u);
  vec2 q=abs(vec2(dot(d,u),dot(d,v))/z)-b+.1;
  return 1.-smoothstep(-e,e,length(max(q,0.))+min(max(q.x,q.y),0.)-.1);
}
const vec3 KEY = vec3(-.60,.62,.505);
vec3 toStudio(vec3 d){ d.xz=rot(uL.x)*d.xz; d.yz=rot(uL.y)*d.yz; return d; }
vec3 keyDir(){ vec3 d=KEY; d.yz=rot(-uL.y*.5)*d.yz; d.xz=rot(-uL.x*.5)*d.xz; return normalize(d); }
/* The room: one big softbox upper left, a strip on the right, a rim panel behind. */
vec3 env(vec3 d, float e){
  vec3 c=mix(uFloorC*.62*uAmb, vec3(.115,.09,.08)*uAmb, smoothstep(-.16,.12+e,d.y));
  c+=vec3(.55,.49,.43)*uAmb*smoothstep(.15,1.,d.y);
  vec3 q=toStudio(d);
  float k=soft(q,normalize(KEY),vec2(.46,.34),.035+e);
  c+=vec3(1.,.965,.91)*30.*k*(.72+.28*smoothstep(-.4,.7,q.y));
  c+=vec3(1.,.93,.86)*7.*soft(q,normalize(vec3(.93,.22,.30)),vec2(.10,.80),.05+e);
  c+=vec3(1.,.95,.9)*4.*soft(q,normalize(vec3(.25,.55,-.80)),vec2(1.0,.30),.12+e);
  return c;
}
vec3 marble(vec3 p, vec3 A, vec3 B, vec3 C, float amt){
  vec3 w=vec3(fbm(p),fbm(p+vec3(5.2,1.3,8.1)),fbm(p+vec3(9.7,4.1,2.2)));
  float f=fbm(p*.9+2.7*w);
  float t=f*7.+w.x*3.;
  float a=smoothstep(.15,.85,.5+.5*sin(t*1.7));
  float v=pow(1.-abs(sin(t*1.7+.9)),5.)*smoothstep(.35,.62,w.y);
  vec3 c=mix(A,mix(A,B,amt),a*smoothstep(.3,.55,w.z));
  return mix(c,C,clamp(v*1.25,0.,1.)*amt);
}
/* Khronos PBR neutral: keeps jewel colours saturated. */
vec3 tone(vec3 c){
  float x=min(c.r,min(c.g,c.b)); float o=x<.08?x-6.25*x*x:.04; c-=o;
  float p=max(c.r,max(c.g,c.b)); const float s=.76; if(p<s) return pow(max(c,0.),vec3(1./2.2));
  float d=1.-s; float np=1.-d*d/(p+d-s); c*=np/p; float g=1.-1./(.15*(p-np)+1.);
  return pow(max(mix(c,vec3(np),g),0.),vec3(1./2.2));
}
vec3 glazeBase(vec3 n, vec3 v, vec3 alb, float sh, float ao){
  vec3 L=keyDir(); float nl=dot(n,L), nv=max(dot(n,v),0.);
  float tl=smoothstep(.15,.7,dot(alb,vec3(.3,.5,.2)));      /* pale glaze is milkier: light travels further in it */
  float wk=mix(.35,.75,tl); float wrap=max((nl+wk)/(1.+wk),0.); wrap*=wrap; sh=mix(sh,max(sh,.30),tl);
  vec3 key=vec3(1.,.96,.9)*2.15, sky=vec3(.62,.57,.53)*mix(.35,1.,uAmb);
  vec3 c=alb*(key*wrap*mix(.13,1.,sh) + sky*(.62+.38*n.y)*ao + uFloorC*.42*max(-n.y*.7+.35,0.)*ao);
  vec3 deep=pow(max(alb,vec3(.0008)),vec3(.62));
  c+=deep*pow(1.-nv,2.2)*(.08+.34*max(nl+.3,0.)*mix(.4,1.,sh))*ao;
  c+=tl*alb*vec3(.30,.13,.06)*(1.-sh*.6)*(.35+.65*ao);
  /* strip light from the right */
  c+=alb*vec3(1.,.9,.8)*.42*max(dot(n,normalize(vec3(.93,.22,.30))),0.)*ao;
  return c;
}
float fres(float nv){ return .043+.80*pow(1.-nv,5.); }
`;

/* A scene supplies: float map(vec3) (sets gM), float top (bounding height), float rad.
   Materials: 1 A, 2 B, 3 gold, 4 cherry, 5 sponge, 6 cream, 7 D */
const SCENE_HEAD = `
uniform vec3 uCol[6]; uniform float uTurn, uPour, uT; uniform vec4 uCam /* elevation, distance, look height, side */; uniform vec2 uSh; uniform vec3 uWall;
int gM; int gN;
`;
const RENDER = `
vec3 nrm(vec3 p,float e){ vec2 k=vec2(1,-1); return normalize(k.xyy*map(p+k.xyy*e)+k.yyx*map(p+k.yyx*e)+k.yxy*map(p+k.yxy*e)+k.xxx*map(p+k.xxx*e)); }
float shadow(vec3 p, vec3 L, float k){ float r=1.,t=.03; for(int i=0;i<SHN;i++){ vec3 q=p+L*t; if(q.y>TOP) break; float h=map(q); r=min(r,.5+.5*h*k/t); if(r<.0) break; t+=clamp(h,.035,.30); } r=max(r,0.); return r*r*(3.-2.*r); }
float occ(vec3 p, vec3 n){ float o=0.,s=1.; for(int i=0;i<AON;i++){ float h=.03+.13*float(i); o+=(h-map(p+n*h))*s; s*=.62; } return clamp(1.-1.15*o,0.,1.); }
vec3 flatCol(int m){ return m==1?uCol[0]:m==2?uCol[2]:m==3?vec3(.8,.5,.18):m==4?vec3(.2,.003,.012):m==5?vec3(.55,.36,.16):m==6?uCol[2]:m==8?uCol[1]*1.5:uCol[4]; }
/* bounding cylinder: entry and exit */
vec2 bound(vec3 o, vec3 d){ float a=dot(d.xz,d.xz),b=dot(o.xz,d.xz),c=dot(o.xz,o.xz)-RAD*RAD; float h=b*b-a*c; if(h<0.) return vec2(1.,-1.); h=sqrt(h);
  float n=(-b-h)/a,f=(-b+h)/a; float y0=(0.-o.y)/d.y,y1=(TOP-o.y)/d.y; return vec2(max(max(n,min(y0,y1)),0.),min(f,max(y0,y1))); }
vec3 room(vec3 rd, vec3 ro){ /* a dark wall with a pool of light on it */
  vec2 q=vec2(atan(rd.x-0.,-rd.z)*1.5+.12,rd.y*1.7-.06); q.x=rd.x*1.6+.14; return uWall*(.16+1.05*exp(-dot(q,q)*3.2)); }
vec3 look(vec3 q){ q.xz=rot(uTurn)*q.xz; return q; }
/* what a mirror ray sees */
vec3 seen(vec3 p, vec3 r, vec3 L, int n, float smear){
  vec2 b=bound(p,r); if(b.x<b.y){ float t=max(b.x,.03); for(int i=0;i<n;i++){ float h=map(p+r*t); gN++; if(h<.004){ int m=gM; vec3 q=p+r*t; 
      vec3 nn=nrm(q,.01); float nl=max(dot(nn,L),0.); vec3 c=flatCol(m)*(2.1*nl*nl+.45*max(dot(nn,vec3(.6,.3,-.2)),0.)+.16+.3*uAmb);
      vec3 rr=reflect(r,nn); rr.xz=rot(-uTurn)*rr.xz; return c+min(env(rr,.1+smear)*fres(max(dot(nn,-r),0.)),vec3(1.4)); }
    t+=max(h,.012); if(t>b.y) break; } }
  return vec3(-1.);
}
vec4 render(vec2 uv, int mode){
  float el=uCam.x, D=uCam.y; gN=0;
  vec3 ta=vec3(uCam.w,uCam.z,0), ro=ta+D*vec3(0,sin(el),cos(el));
  vec3 w=normalize(ta-ro), u=normalize(cross(w,vec3(0,1,0))), v=cross(u,w);
  uv-=uSh; vec3 rd=normalize(w*3.6+u*uv.x+v*uv.y);
  vec3 O=look(ro), d=look(rd), L=look(keyDir()), V=-rd;
  float tF=rd.y<-.0005?-ro.y/rd.y:1e3;
  vec2 b=bound(O,d); bool hit=false; float t=b.x;
  if(b.x<b.y){ b.y=min(b.y,tF); float pe=.0007*max(D-1.,.8); for(int i=0;i<STN;i++){ float h=map(O+d*t); gN++; if(h<pe){hit=true;break;} t+=h; if(t>b.y) break; } }
  if(!hit){
    vec3 bg=room(rd,ro); if(tF>60.) return mode==2?vec4(.5,.5,0,1):vec4(tone(bg),1.);
    vec3 wp=ro+rd*tF,p=look(wp); float r=length(wp.xz);
    vec3 n=vec3(0,1,0);
    /* the floor is a still pool of glaze */
    float rp=.010*sin(r*15.-uT*1.6)*exp(-r*.7)*smoothstep(1.,1.5,r); n=normalize(n+rp*vec3(wp.x,0,wp.z)/max(r,.1));
    vec3 R=reflect(rd,n); float nv=max(-rd.y,0.);
    float sh=r<4.5?shadow(p+vec3(0,.01,0),L,4.):1.; float ao=1.-.75*exp(-max(r-1.05,0.)*2.6);
    float pool=exp(-dot(wp.xz+vec2(.6,-.4),wp.xz+vec2(.6,-.4))*.10);
    vec3 c=uFloorC*(1.7*pool*mix(.12,1.,sh)+.10)*ao;
    vec3 rc=seen(p+vec3(0,.004,0),look(R),L,RFN,.1); 
    float F=.05+.75*pow(1.-nv,4.);
    c+=F*(rc.x<0.?mix(room(R,ro)*1.2,env(R,.25),.05):rc)*mix(1.,.75,smoothstep(0.,4.,r));
    c=mix(c,bg,smoothstep(3.,14.,r));
    return mode==2?vec4(.5,.5,0,1):vec4(tone(c),1.);
  }
  vec3 p=O+d*t; map(p); int m=gM;
  vec3 no=nrm(p,NEPS*max(D*.12,.35)); 
  vec3 alb; float gloss=1.; bool metal=false; albedo(p,no,m,alb,gloss,metal);
  vec3 n=no; n.xz=rot(-uTurn)*n.xz;
  float sh=shadow(p+no*.014,L,9.), ao=occ(p,no);
  float nv=max(dot(n,V),0.); vec3 R=reflect(rd,n);
  if(metal){ vec3 e=min(env(R,.28),vec3(5.)); vec3 c=(alb*(e*.62+.10)+vec3(.16,.075,.012)*(1.1+n.y))*mix(.35,1.,ao)*mix(.6,1.,sh); return mode==2?vec4(.5,.5,0,1):vec4(tone(c),1.); }
  vec3 c=glazeBase(n,V,alb,sh,ao);
  vec3 rc=vec3(-1.);
  #ifdef SELFREF
  if(SELFREF) rc=seen(p+no*.02,look(R),L,RFN,.05);
  #endif
  #ifdef CLEAR
  if(m==7){ vec3 bh=seen(p+d*.17,d,L,RFN/2+8,.1); if(bh.x<0.) bh=room(rd,ro)*1.6; vec3 am=pow(uCol[4],vec3(.8)); c=c*.62+am*bh*1.15+am*.10*pow(max(dot(-n,keyDir())*.5+.5,0.),2.); }
  #endif
  float vis=mix(1.,ao,.6)*gloss*(rc.x<0.?1.:0.);
  if(mode==2){ vec3 q=vec3(dot(n,u),dot(n,v),0.); return vec4(q.xy*.5+.5,vis,1.); }
  float F=fres(nv);
  if(rc.x>=0.) c+=F*rc*gloss; else if(mode==0){ vec3 e=env(R,gloss>.8?0.:.3); if(R.y<0.) e=mix(e,uFloorC*.5,.5); c+=F*e*vis; }
  return vec4(tone(c),1.);
}
`;

/* "Suspended": a mirror moon held up only by the glaze that pours out of it. */
const HERO = SCENE_HEAD + `
#define TOP 4.12
#define RAD 1.62
const float N1=14.;
/* frozen crown splash: foot at origin. h height, r0 foot radius */
float crown(vec3 p, float r0, float h, float N, float seed, float flare){
  float ro=length(p.xz); if(h<.02) return 9.; if(p.y<-.15) return -p.y-.05;
  if(p.y>h*2.+.22||ro>r0+flare*2.8) return max(p.y-h*1.7-.15,ro-r0-flare*2.45)+.02;
  float th=atan(p.z,p.x)+.12*sin(p.y*5.); float cw=2.*PI/N; float c=floor(th/cw); float id=mod(c,N)+seed; 
  float x=(th-(c+.5)*cw); float hh=h*mix(.62,1.18,h1(id));
  float y=p.y/h; float rw=r0+flare*y*y*(1.+.25*(h1(id+.2)-.5)*smoothstep(.4,1.,y));
  float lat=x*rw;                                     /* sideways, along the wall */
  float web=h*(.46+.10*cos(x*N));                      /* the sheet between fingers */
  float slope=1./sqrt(1.+pow(2.*flare*y/h,2.));
  float wall=max(abs(ro-rw)*slope-mix(.040,.016,smoothstep(0.,.5,y)), (p.y-web)*.8);
  float fy=clamp(p.y,0.,hh); float fr=r0+flare*(fy/h)*(fy/h);
  vec3 f=vec3(lat,p.y-fy,(ro-fr)*slope); float fw=mix(.050,.017,smoothstep(.1,.9,fy/hh));
  float fin=length(f)-fw;
  float bx=r0+flare*(hh/h)*(hh/h); float bd=length(vec3(x*bx,p.y-hh,ro-bx))-mix(.030,.052,h1(id+.6));
  fin=smin(fin,bd,.05);
  /* a drop that has let go */
  float gy=hh*1.0+.10+.10*h1(id+.4); float gr=bx+flare*.42; if(h1(id+.9)>.45) fin=min(fin,length(vec3(x*gr,p.y-gy,ro-gr))-.026*(.6+h1(id+.8)));
  return smin(wall,fin,.07)*.8;
}
float map(vec3 p){
  float ro=length(p.xz), th=atan(p.z,p.x); float d=1e3,a; int m=1;
  /* pleated foot */
  if(p.y<1.95){
    float H=.82,R=1.0,r=.30; float tw=th+p.y*.55+.25*sin(p.y*2.);
    float rr=ro/R; float pl=abs(cos(tw*N1*.5)); pl=sqrt(pl*pl+.02);
    float flute=.105*(pl-.55)*smoothstep(.45,.95,rr)*smoothstep(-.1,.25,p.y);
    vec2 q=vec2(ro-(R-r)-flute-.10*exp(-p.y*9.), abs(p.y-H*.5+.2)-(H*.5+.2-r));
    float b=length(max(q,0.))+min(max(q.x,q.y),0.)-r;
    /* the pour spreading over it, each run finding a valley */
    float g=uPour-.9; float s=ro+max(H-p.y,0.);
    float edge=(R-.02+.05*sin(th*3.+1.))*smoothstep(0.,.55,g);
    float cw=2.*PI/N1, u2=tw/cw-.5, c=floor(u2); float dd=(s-edge)*.8, bead=0.;
    { float id=mod(c,N1)+17.; float x=(u2-c-.5)*cw*max(ro,.4); float w=mix(.052,.092,h1(id+.3));
      float L=.66*mix(.10,1.,pow(h1(id+.5),1.1))*smoothstep(.35+.2*h1(id+.7),1.7+.4*h1(id+.1),g);
      float y=s-edge; float e=clamp(y,-.1,L); float cap=length(vec2(x,y-e))-w*mix(1.2,.72,smoothstep(0.,.8*L+.01,y));
      float bd=length(vec2(x,(y-L)*.86))-w*1.18*smoothstep(.0,.12,L); cap=smin(cap,bd,.05); dd=smin(dd,cap,.20);
      bead=exp(-dot(vec2(x,y-L),vec2(x,y-L))/(w*w*1.7))*smoothstep(0.,.1,L); }
    float cov=-dd/.07; float sw=(.052*prof(cov)+.040*bead*step(0.,cov))*step(.0,g);
    d=(b-sw)*.74; m=(cov>0.&&g>0.)?2:1;
    /* crown thrown up where the pour lands */
    a=crown(p-vec3(0,.86,0),.30,.52*smoothstep(1.0,1.75,uPour),13.,3.,.42); if(a<d+.02) m=2; d=smin(d,a,.09);
  }
  /* the thread of glaze that carries everything */
  { float yb=mix(1.95,.84,smoothstep(.15,.95,uPour)); float y=p.y; vec2 c=p.xz-vec2(.03*sin(y*4.1),.03*cos(y*3.3))*smoothstep(.9,1.2,y);
    float w=.050+.15*exp(-max(y-.86,0.)*7.)*smoothstep(.8,1.1,uPour)+.20*exp(-max(2.05-y,0.)*4.6)+.010*sin(y*19.);
    a=max(length(c)-w,0.); a=length(vec2(a,max(yb-y,max(y-2.4,0.))))-.02; if(a<d) m=2; d=smin(d,a*.85,.10); }
  /* the moon */
  { vec3 q=p-vec3(0,2.58,0); a=length(q)-.70; if(a<d||(p.y>2.02&&p.y<3.2&&a<.03)) m=a<d+.05&&p.y>2.0?8:m; d=smin(d,a,.16);
    if(p.y>2.9){ a=crown(p-vec3(0,3.20,0),.13,.40,9.,41.,.32); if(a<d) m=8; d=smin(d,a,.10);
      a=length(p-vec3(0.,3.80+.02*sin(uT*.7),0.))-.115; if(a<d){d=a;m=3;} } }
  /* a ribbon that has forgotten which way is down */
  { float A=clamp((uPour-1.0)/1.7,0.,1.); A=A*A*(3.-2.*A);
    if(A>.0){ const float P=2.70; float k=(p.y-.30)/P-th/(2.*PI); float n=floor(k+.5); float ph=(th/(2.*PI)+n); /* turns */
      float s=ph/1.20; float e=clamp(s,.0,A); float yr=.30+ph*P; float Rr=mix(1.36,1.0,smoothstep(0.,.75,s))+.05*sin(ph*9.); 
      float taper=smoothstep(0.,.10,s)*smoothstep(0.,.16,A-s);
      vec2 q=vec2(ro-Rr,(p.y-yr)*.93); q=rot(.5+1.1*sin(ph*4.4))*q;
      float hw=.135*taper*(.75+.25*sin(ph*17.+1.)); q.x+=.5*q.y*q.y/.14; float rim=smoothstep(.45,1.,abs(q.y)/(hw+.001));
      a=length(vec2(q.x,max(abs(q.y)-hw,0.)))-(.012+.020*taper*(.55+.75*rim*(.7+.3*sin(ph*41.)))); a=max(a,(max(-s,s-A)-.004)*5.); a=(s<-.2||s>A+.2)?max(a,.12):a;
      /* last drops, still climbing */
      a*=.5; if(a<d){d=a;m=7;} } }
  gM=m; return d;
}
void albedo(vec3 p, vec3 n, int m, out vec3 alb, out float gloss, out bool metal){
  gloss=1.; metal=false;
  if(m==1) alb=marble(p*vec3(1.15,.62,1.15)+2.,uCol[0],uCol[1],mix(uCol[1],vec3(.9,.6,.5),.35),1.);
  else if(m==2) alb=marble(p*vec3(1.5,1.1,1.5)+vec3(7.,7.+uT*.02,7.),uCol[2],uCol[3],mix(uCol[3],uCol[1],.55),.9);
  else if(m==8){ float k=smoothstep(2.42,2.0,p.y+.28*(fbm(p*3.+3.)-.5)*2.)+smoothstep(3.12,3.42,p.y); 
    alb=marble(p*vec3(1.35,1.,1.35)+vec3(21.,uT*.02,3.),uCol[1]*.55,uCol[0]*.42,mix(uCol[2],uCol[4],.35),1.); alb=mix(alb,uCol[2],clamp(k,0.,1.)); }
  else if(m==7) alb=marble(p*2.+4.,uCol[4],uCol[5],uCol[5],.8);
  else { alb=vec3(1.,.72,.34); metal=true; }
  if((m==1&&p.y>.25)||(m==8&&p.y>2.3)){ if(leaf(p)*smoothstep(.55,.9,vn(p*1.3+vec3(11.,2.,5.))+.28)>.3){ metal=true; alb=vec3(1.,.67,.24); } }
}
`;
root.GlazeGLSL = { COMMON, SCENE_HEAD, RENDER, HERO };
})(typeof window !== 'undefined' ? window : globalThis);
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
