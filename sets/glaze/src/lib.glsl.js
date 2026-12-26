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
