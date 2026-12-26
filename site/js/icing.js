/* icing.js: the whole page is one piece of icing, modelled by hand and drawn live.
   The HTML underneath stays real (links, headings, fields). This file reads where everything sits and builds one height map from it.
   Nothing is laid on top. Buttons are pushed up out of the sheet, fields and niches are pressed into it, and neighbours run into each other,
   because all of them are added into one field first (F_FIELD) and turned into height and colour together (F_BODY).
   How tight each join is changes slowly along its length: tucked in here, thumbed smooth there, with the colour dragged across.
   Mark-up it understands:
     <section data-ice data-c="#light,#deep">                     a length of icing and its colours, folded and worked into the next one
     data-slab="button" data-c="#colour"                          pushed up. Buttons close together join
     data-slab="pad"                                              a broad low swell of the sheet itself
     data-slab="field" data-c="#colour"                           a shallow hollow to write in
     data-slab="niche"                                            a deep hollow with a floor, for a cake to stand in
     data-slab="sponge" data-c="#sponge" data-c2="#filling"       cut open, down to the cake
     data-slab="cake"                                             an <img> of a rendered cake. It gets a niche of its own
     class="piped" data-c="#colour"                               lettering squeezed from a round nozzle; any other text is pressed in */
window.CC = window.CC || {};
(() => {
  const TH = 480, G = 90, calm = matchMedia('(prefers-reduced-motion: reduce)');
  const NOISE = `
  float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y)*2.-1.;}
  float fbm(vec2 p){return n2(p)*.55+n2(p*2.1+7.3)*.3+n2(p*4.3+3.1)*.15;}
  vec2 cell(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y);float k=h2(i+g+17.3);vec2 o=vec2(h2(i+g),h2(i+g+41.7));vec2 e=g+o-f;e=mat2(1.,.35*k,-.25,1.)*e;float d=length(e)/(.45+.9*k*k);if(d<a){a=d;b=k;}}return vec2(a,b);}`;
  const HEAD = `#version 300 es
  precision highp float;precision highp sampler2D;`, OUT = `layout(location=0) out vec4 A;layout(location=1) out vec4 B;`;
  // A: height, gloss, softness (light passing through), cover.  B: colour
  const QUAD = `#version 300 es
  in vec2 q;uniform vec4 box,view;out vec2 p;void main(){p=mix(box.xy,box.zw,q);vec2 c=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(c,0,1);}`;
  // the bare sheet: its colour and height anywhere on the page. Each length of icing ends in a fold that is worked into the next
  const PAL = `uniform vec3 pc[16],pd[16];uniform vec2 ps[16];uniform int pn;uniform float wide;
  float join(vec2 p){ return smoothstep(-.34,.40,n2(p*.0105)+.35*n2(p*.027+5.)); }
  float sheet(vec2 p,out vec3 col){ vec3 a=pc[0],b=pd[0]; float h=6.+4.2*fbm(p*vec2(.0026,.0034))+2.6*n2(p*vec2(.0085,.0115)+4.)+.7*n2(p*vec2(.021,.034)+11.),A=min(wide*.034,44.);
    for(int i=1;i<pn;i++){ float s=ps[i].y,yb=ps[i].x+A*(n2(vec2(p.x/wide*2.3+s*7.,s))+.42*n2(vec2(p.x/wide*6.1+s*3.,s+9.))),e=p.y-yb,J=smoothstep(-.42,.30,n2(vec2(p.x*.0021,s*5.+2.)));
      float k=smoothstep(-1.2,1.2,e-1.); a=mix(a,pc[i],k);b=mix(b,pd[i],k);
      float R=mix(20.,38.,J),q=clamp((e+R)/R,0.,1.); h+=mix(12.,25.,J)*smoothstep(-300.,-R,e)*sqrt(max(0.,1.-q*q)); }
    vec2 z=p*vec2(.0019,.0030)+.9*vec2(n2(p*.0021),n2(p*.0023+8.)); float m=.36+.42*fbm(z+20.)+.10*n2(vec2(z.x*5.,z.y*17.)); col=mix(a,b,clamp(m,0.,1.));
    return h+.05*n2(p*.31); }`;
  // cake: two layers of sponge to every band, with filling between. v runs down the cut
  const SPONGE = `uniform float jam;float sponge(vec2 p,float v,float n,vec3 c1,vec3 c2,out vec3 col,out float gl){ float y=v*n+.03*n2(vec2(p.x*.008,3.))+.016*n2(vec2(p.x*.04,9.)),k=floor(y),f=y-k; float fl=k>=0.&&k<n-1.?smoothstep(.86,.88,f)*(1.-smoothstep(.985,1.,f)):0.;
      vec2 w=p+3.*vec2(n2(p*.09),n2(p*.09+31.)); vec2 c=cell(w*vec2(.17,.20)),e=cell(w.yx*vec2(.37,.33)+9.),t=cell(w*.72+23.); float big=smoothstep(.66,.0,c.x)*smoothstep(.66,1.,c.y),mid=smoothstep(.62,.12,e.x)*smoothstep(.40,.95,e.y),wee=smoothstep(.6,.1,t.x)*smoothstep(.3,.9,t.y); float web=n2(w*.21)*.5+n2(w*.55)*.5,tone=fbm(p*.013),crust=smoothstep(.05,.0,min(f,abs(.865-f)));
      vec3 sp=c1*(1.+.06*tone+.05*web); sp*=mix(vec3(1.),vec3(.93,.82,.62),clamp(.50*big+.26*mid+.14*wee,0.,1.)); sp*=mix(vec3(1.),vec3(.90,.80,.66),crust); col=mix(sp,mix(c2,vec3(.72,.07,.12),jam*smoothstep(.930,.940,f+.014*n2(p*.05))),fl); gl=mix(.02,.5,fl); return mix(1.*web-2.1*big-.95*mid-.3*wee+1.6*tone,2.4+1.*n2(p*vec2(.03,.09)),fl); }`;
  // everything pushed up or pressed in adds itself to a field. Where two of them meet the field simply runs from one to the other
  const F_FIELD = HEAD + NOISE + OUT + `in vec2 p;uniform vec4 r;uniform float rad,lift,kind,seed,K;uniform vec3 c1;
  void main(){ vec2 s=p+vec2(n2(p*.012+seed),n2(p*.012+seed+40.))*(kind>2.5?5.:1.7); vec2 l=s-r.xy-r.zw*.5,b=r.zw*.5; float R=rad,fl=0.;
    if(kind>3.5&&kind<4.5){ R=mix(rad,min(rad,b.x*.42),smoothstep(-b.y*.2,b.y*.35,l.y)); fl=smoothstep(b.y*.42,b.y*1.02,l.y); }
    vec2 q=abs(l)-b+R; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-R; if(d>K*5.)discard; float w=exp(-max(d,-K*4.5)/K); A=vec4(c1,1.)*w; B=vec4(lift,fl,kind>2.5?0.:kind>1.5||kind<.5?1.:0.,kind>2.5?l.y/r.w+.5:0.)*w; }`;
  // the tools. ARM: where things were pushed up or pressed in, with hard edges. TOOL: a parabola rolled along one axis.
  // Shrinking then growing rounds every outside edge to the thickness of the fondant; growing then shrinking fills every inside corner to the size of a thumb
  const F_ARM = HEAD + `out vec4 o;in vec2 p;uniform vec4 view;uniform sampler2D u0,u1,d0,d1;
  void main(){ vec2 uv=(p-view.xy)/view.zw; float h=0.; vec4 a=texture(d0,uv),b; if(a.a>.012){ b=texture(d1,uv)/a.a; float d=-7.*log(a.a); if(b.b>.5) h-=b.r*smoothstep(.7,-.7,d); }
    a=texture(u0,uv); if(a.a>.012){ b=texture(u1,uv)/a.a; float d=-5.*log(a.a); h+=b.r*(smoothstep(.7,-.7,d)*.86+.14*(1.-exp(min(d,0.)/12.))); } o=vec4(h,0,0,1); }`;
  const F_TOOL = HEAD + `out vec4 o;uniform sampler2D t;uniform ivec2 dir;uniform float R,sgn;
  void main(){ ivec2 c=ivec2(gl_FragCoord.xy),m=textureSize(t,0)-1; int n=min(21,int(sqrt(R*56.))+1),b=0; float a[45],v=-1e5; for(int i=-n;i<=n;i++){ float z=texelFetch(t,clamp(c+dir*i,ivec2(0),m),0).r*sgn-float(i*i)/(2.*R); a[i+n]=z; if(z>v){v=z;b=i+n;} } if(b>0&&b<2*n){ float l=a[b-1],r=a[b+1],q=2.*v-l-r; if(q>1e-4) v+=min((r-l)*(r-l)/(8.*q),.12); } o=vec4(v*sgn,0,0,1); }`;
  const F_BODY = HEAD + NOISE + PAL + SPONGE + OUT + `in vec2 p;uniform vec4 view;uniform vec3 cream;uniform sampler2D u0,u1,d0,d1,S;
  float bic(vec2 uv){ vec2 z=vec2(textureSize(S,0)),x=uv*z-.5,f=fract(x);x-=f; vec2 w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*f*f+3.*f*f*f)/6.,w3=f*f*f/6.,w2=1.-w0-w1-w3,g0=w0+w1,g1=w2+w3,a=(x-.5+w1/g0)/z+0./z,b=(x+1.5+w3/g1)/z;
    return g0.y*(g0.x*texture(S,vec2(a.x,a.y)).r+g1.x*texture(S,vec2(b.x,a.y)).r)+g1.y*(g0.x*texture(S,vec2(a.x,b.y)).r+g1.x*texture(S,vec2(b.x,b.y)).r); }
  void main(){ vec3 col; float h=sheet(p,col),J=join(p),ro=.50,so=1.; vec2 uv=(p-view.xy)/view.zw; h+=bic(uv);
    vec4 a=texture(d0,uv); if(a.a>.012){ vec4 b=texture(d1,uv)/a.a; float d=-7.*log(a.a),D=b.r; if(b.b<.5){                    // a niche: through the icing, then into the cake
        d+=1.3*n2(p*.07); float skin=9.; vec3 c;float g2; float t=sponge(p,b.a,3.,a.rgb/a.a,cream,c,g2); float in_=1.-smoothstep(-skin-D*.55,-skin,d),cutt=1.-smoothstep(-skin-.7,-skin+.7,d);
        float hf=b.g*b.g*(3.-2.*b.g); h+=2.*exp(-pow((d-9.)/9.,2.)); h=mix(h-8.*pow(1.-smoothstep(-skin,5.,d),2.),-1.+t*.85-D*in_*(1.-.90*hf),cutt); col=mix(mix(cream,col,smoothstep(-5.4,-4.4,d+.6*n2(p*.12))),c,cutt); ro=mix(ro,mix(.95,.3,clamp(g2*1.6,0.,1.)),cutt); so=mix(so,1.25,cutt); }
      else { float in_=1.-smoothstep(-3.4,-2.2,d+.8*n2(p*.03)); col=mix(col,a.rgb/a.a,in_*step(0.,a.r)); } }
    a=texture(u0,uv); if(a.a>.012){ vec4 b=texture(u1,uv)/a.a; float d=-5.*log(a.a),e=d-2.4+.5*n2(p*.04+7.),k=b.b*(1.-smoothstep(-.6,.6,e)); h-=b.b*1.1*exp(-pow(e/1.5,2.)); col=mix(col,a.rgb/a.a,k); ro=mix(ro,.40,k); }
    A=vec4(h,ro,so,1.);B=vec4(col,1.); }`;
  // cakes, the cut, and buttons that float free of the page
  const F_SLAB = HEAD + NOISE + 'uniform float wide;' + OUT + `in vec2 p;uniform vec4 r;uniform float rad,lift,kind,seed,hard;uniform vec3 c1;uniform sampler2D pic;uniform vec4 crop;
  float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
  void main(){ vec2 l=p-r.xy-r.zw*.5,s=p+seed*17.; float gl=.40,so=1.;
    if(kind>4.5){ vec4 t=texture(pic,crop.xy+(p-r.xy)/r.zw*crop.zw); vec2 m=min(p-r.xy,r.xy+r.zw-p)/r.zw; t*=mix(smoothstep(0.,.13,min(m.x,m.y)),1.,smoothstep(.6,.9,t.a)); if(t.a<.004)discard; A=vec4(0.); B=t; return; }
    float d=sd(l,r.zw*.5,rad)+(kind<.5?1.:1.8)*fbm(s*.016)*(1.-hard),h,ha,ca; vec3 col=c1;
    if(kind<.5){                                                      // the menu button grows out of the side of the window
      vec2 k=l+vec2(n2(p*.02),n2(p*.02+9.))*2.; float a=sd(k,r.zw*.5,rad),b=wide+10.-p.x+3.*n2(p*.02),m=clamp(.5+.5*(b-a)/34.,0.,1.); d=mix(b,a,m)-34.*m*(1.-m); if(d>0.)discard; ha=ca=1.; h=1.+lift*sqrt(1.-pow(1.-clamp(-d/(lift*1.5),0.,1.),2.)); }
    if(ha<.004&&ca<.004)discard; A=vec4(h,gl,so,ha);B=vec4(col,ca); }`;
  // icing out of a round nozzle, settled into the sheet. depth keeps whichever coil sits highest
  const V_ROPE = `#version 300 es
  in vec2 q;in vec4 i0,i1,i2,i3;uniform vec4 view;out vec2 p;flat out vec4 a,b,c,d;void main(){a=i0;b=i1;c=i2;d=i3;float r=max(i1.x,i1.y)*1.15+1.;vec2 lo=min(i0.xy,i0.zw)-r,hi=max(i0.xy,i0.zw)+r;p=mix(lo,hi,q);vec2 z=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_ROPE = HEAD + NOISE + OUT + `uniform sampler2D under;uniform vec4 view;uniform float s;in vec2 p;flat in vec4 a,b,c,d;
  void main(){ vec2 e=a.zw-a.xy;float L=max(length(e),1e-4);vec2 n=e/L,w=p-a.xy;float t=clamp(dot(w,n)/L,0.,1.);vec2 o=w-e*t;float r=mix(b.x,b.y,t),u=mix(b.z,b.w,t); r*=1.+.045*n2(vec2(u*.40,d.z*9.));
    float x=length(o),cv=clamp((r-x)*s+.5,0.,1.); if(cv<=0.)discard; float v=min(1.,x/r),g=1.-v*v; float hh=r*1.12*sqrt(g)*(.90+.10*g);
    A=vec4(texture(under,(p-view.xy)/view.zw).r+hh+c.w,.26,.5,1.); B=vec4(c.rgb,cv); gl_FragDepth=clamp((hh+c.w)/60.+.05*cv,0.,1.); }`;
  // Light, worked out once for each stretch of page and kept.
  // SHADE: how much light lands. A wide lamp up on the left (five rays across it, so shadows soften with distance), the sky from eight sides with what stands in its way, and light bounced off nearby icing
  const V_FULL = `#version 300 es
  in vec2 q;out vec2 uv;void main(){uv=q;gl_Position=vec4(q*2.-1.,0,1);}`;
  const LAMP = `const vec3 KEY=vec3(-.50,-.60,.72);`;
  const F_SHADE = HEAD + NOISE + LAMP + `in vec2 uv;out vec4 o;uniform sampler2D H,C;uniform vec2 one;uniform float px;
  float z(vec2 d,float l){ return textureLod(H,uv+d*one,l).r; }
  void main(){ vec4 a=textureLod(H,uv,0.); if(a.a<.5){ float s=0.; vec2 t=normalize(KEY.xy); for(int i=0;i<6;i++) s+=textureLod(H,uv+t*(1.5+float(i)*2.6)*one,2.+float(i)*.3).a/6.; o=vec4(0,0,0,s); return; }
    float h=a.r,e=px; vec2 g=vec2(z(vec2(e,0),0.)-z(vec2(-e,0),0.),z(vec2(0,e),0.)-z(vec2(0,-e),0.))/(2.*e); vec3 N=normalize(vec3(-g,1.)),L=normalize(KEY); float sl=L.z/length(L.xy),j=h2(gl_FragCoord.xy); float az=atan(L.y,L.x),vis=0.;
    for(int k=-2;k<3;k++){ float an=az+(float(k)+j-.5)*.13; vec2 d=vec2(cos(an),sin(an)); float m=-9.; for(int i=0;i<11;i++){ float t=(.7+.25*j)*pow(1.52,float(i)); m=max(m,(z(d*t,max(0.,log2(t*.17/px)))-h)/t); } vis+=1.-smoothstep(sl-.42,sl+.30,m); } vis/=5.;
    vec3 sky=vec3(0),bo=vec3(0); float w=0.; vec3 alb=pow(texture(C,uv).rgb,vec3(2.2));
    for(int k=0;k<8;k++){ float an=(float(k)+j)*.7854; vec2 d=vec2(cos(an),sin(an)); float m=0.; for(int i=0;i<6;i++){ float t=(1.1+.5*j)*pow(2.05,float(i)); m=max(m,(z(d*t,max(0.,log2(t*.24/px)))-h)/t); } float s2=m*m/(1.+m*m),f=max(0.,N.z+dot(N.xy,d)*.85),up=.5-.5*dot(d,vec2(.55,.83));
      sky+=(1.-s2)*f*mix(vec3(.60,.60,.72),vec3(1.12,1.08,1.02),up); bo+=s2*f*vec3(.74,.70,.66)*alb; w+=1.; }
    o=vec4(max(dot(N,L),0.)*vis*vec3(.93,.885,.80)*1.03+(sky+bo)/w*.415,vis); }`;
  // SPREAD: light goes into icing and comes out a little way off, red furthest, blue least. That is what stops it looking like plastic
  const F_SPREAD = HEAD + `in vec2 uv;out vec4 o;uniform sampler2D E,H;uniform vec2 dir;
  void main(){ vec4 c=texture(E,uv),a=textureLod(H,uv,0.); if(a.a<.5){o=c;return;} const float X[7]=float[7](0.,.8,1.9,3.5,5.8,9.,13.5); const float W[7]=float[7](.8,.95,1.35,1.95,2.75,3.85,5.); vec3 s=vec3(0),w=vec3(0); vec3 n=vec3(1.9,1.15,.85),f=vec3(7.6,3.9,2.5);
    for(int i=-6;i<7;i++){ int k=abs(i); float x=X[k]*sign(float(i))*max(a.b,.15); vec2 u=uv+dir*x; float hz=textureLod(H,u,0.).r; vec3 g=(.5*exp(-X[k]*X[k]/(2.*n*n))/n+.5*exp(-X[k]*X[k]/(2.*f*f))/f)*W[k]*exp(-abs(hz-a.r)/(5.+1.4*abs(x))); s+=g*texture(E,u).rgb; w+=g; } o=vec4(s/w,c.a); }`;
  const F_FIX = HEAD + NOISE + `in vec2 uv;layout(location=0) out vec4 A;layout(location=1) out vec4 B;uniform sampler2D E,H,C;uniform vec2 one,org;uniform float px;
  float z(vec2 d){ return textureLod(H,uv+d*one,0.).r; }
  void main(){ vec4 a=textureLod(H,uv,0.),e=texture(E,uv),p=texture(C,uv); if(a.a<.5){ float s=e.a*e.a*.5; A=vec4(vec3(.09,.03,.05)*s,s); B=vec4(.5,.5,1.,0.); return; }
    vec2 g=vec2(z(vec2(px,0))-z(vec2(-px,0)),z(vec2(0,px))-z(vec2(0,-px)))/(2.*px); vec3 N=normalize(vec3(-g,1.)); vec3 c=pow(p.rgb,vec3(2.2))*e.rgb; c=pow(max(c,0.),vec3(1./2.2)); float pic=smoothstep(.02,.34,p.a);
    A=vec4(mix(p.rgb,c,pic)+(h2(gl_FragCoord.xy)-.5)/255.,1.); B=vec4(N.xy*.5+.5,a.g,e.a*pic); }`;
  const V_LIT = `#version 300 es
  in vec2 q;uniform vec4 at;uniform vec2 scr;out vec2 sp;void main(){sp=mix(at.xy,at.zw,q);gl_Position=vec4(sp.x/scr.x*2.-1.,1.-sp.y/scr.y*2.,0,1);}`;
  // LIT: every frame. Takes the kept light and adds what moves: the shine under the lamp, finger marks, the blade
  const F_LIT = HEAD + NOISE + LAMP + `in vec2 sp;uniform sampler2D H,C,D;uniform vec2 scr,tile;uniform vec3 lamp;uniform float off,dent;uniform vec4 hot;uniform float hotk;
  uniform vec4 wipe;uniform vec3 wipeC;uniform float lanes; // wipe: lane now, how far along, knife direction, on
  out vec4 o;
  float front(vec2 s){ if(wipe.w<.5)return 1e4; float lh=scr.y/lanes; float y=s.y+14.*n2(vec2(s.x*.006,3.)); float ln=clamp(floor(y/lh),0.,lanes-1.); if(ln<wipe.x)return 1e4; if(ln>wipe.x)return -1e4; float x=wipe.z>0.?s.x:scr.x-s.x; float yy=(y/lh-ln-.5)*2.; return wipe.y*(scr.x+lh*1.4)-lh*.35-x-yy*lh*.08*wipe.z; }
  float roll(vec2 s){ float f=front(s); return (f<0.&&f>-46.?sqrt(max(0.,1.-pow((f+23.)/23.,2.)))*21.:0.)*(1.+.25*n2(s*.05))+exp(-pow((f-6.)/7.,2.))*4.; }
  float dn(vec2 d){ return texture(D,(sp+d)/scr).r; }
  float ggx(float nh,float r){ float a=r*r;a*=a; float q=nh*nh*(a-1.)+1.; return a/(q*q); }
  void main(){ float f=front(sp); if(wipe.w>.5&&f<-46.){ float s=.42*smoothstep(-86.,-46.,f); o=vec4(vec3(.10,.03,.04)*s,s); return; }
    vec2 uv=vec2(sp.x/scr.x,(sp.y+off-tile.x)/tile.y); vec4 c=texture(H,uv),n=texture(C,uv); vec2 g=vec2(0); bool rl=wipe.w>.5&&f<30.;
    if(c.a<.99&&!rl){ o=c; return; }
    vec3 N=vec3(n.xy*2.-1.,0.); N.z=sqrt(max(.02,1.-dot(N.xy,N.xy))); vec3 K=normalize(KEY),col=pow(max(c.rgb,0.),vec3(2.2)); float vis=n.a,ro=n.b;
    if(dent>.5) g+=vec2(dn(vec2(1.5,0))-dn(vec2(-1.5,0)),dn(vec2(0,1.5))-dn(vec2(0,-1.5)))/3.; if(rl) g+=vec2(roll(sp+vec2(1,0))-roll(sp-vec2(1,0)),roll(sp+vec2(0,1))-roll(sp-vec2(0,1)))*.5;
    if(dot(g,g)>1e-6){ vec3 M=normalize(vec3(N.xy/N.z-g,1.)); if(rl&&f<0.){ col=pow(wipeC,vec3(2.2)); vis=1.; ro=.4; } col*=(max(dot(M,K),0.)+.42)/(max(rl&&f<0.?K.z:dot(N,K),0.)+.42); if(dent>.5) col*=1.+clamp(dn(vec2(0))*.05,-.16,.05); N=M; }
    vec3 L=normalize(KEY+vec3((lamp.xy/scr-vec2(.24,-.12))*vec2(.9,.5),0.)+vec3((vec2(.4)-sp/scr)*.16,0.)),V=normalize(vec3((scr*.5-sp)*.35,scr.x)); float a1=max(dot(N,normalize(L+V)),0.),a2=max(dot(N,normalize(normalize(vec3(.75,-.35,.75))+V)),0.);
    float mott=.86+.28*n2((sp+vec2(0,off))*.021); float fr=.04+.5*pow(1.-max(dot(N,V),0.),5.); vec3 S=vec3(1.,.975,.94)*(ggx(a1,ro)*fr*.42*vis+ggx(a1,min(.8,ro*1.7))*fr*.35*vis)+vec3(.86,.93,1.)*ggx(a2,ro)*fr*.16; col+=S*mott*step(.001,ro)*smoothstep(0.,.2,vis+.1);
    if(hotk!=0.){ float hr=min(hot.w*.5,24.); vec2 q=abs(sp-hot.xy-hot.zw*.5)-hot.zw*.5+hr; float in_=1.-smoothstep(-10.,16.,length(max(q,0.))+min(max(q.x,q.y),0.)-hr); col*=1.+.13*in_*hotk; }
    vec2 cs=sp/scr; col*=1.03-.10*length((cs-vec2(.25,.1))*vec2(.8,.8)); col=mix(col,.78+.22*(1.-exp(-(max(col,.78)-.78)/.22)),step(.78,col)); o=vec4(mix(c.rgb,pow(max(col,0.),vec3(1./2.2)),rl?1.:smoothstep(0.,.02,n.a+n.b*.0+step(.004,n.a))),1.); }`;
  // CAKE: 24 pictures with their depth. For any angle between two of them, follow the line of sight until it is inside the cake as seen from both sides,
  // which finds the surface exactly, then take its colour from whichever picture could see that point
  const F_CAKE = HEAD + `in vec2 sp;out vec4 o;uniform vec4 at,crop;uniform vec2 scr;uniform sampler2D pic,dep,still;uniform float th,k;uniform vec3 eye,geo; // eye: scale, top, tilt.  geo: height looked at, distance, depth of the cake
  float deep(vec2 u,float i){ if(u.x<0.||u.y<0.||u.x>=1.||u.y>=1.) return 99.; vec2 z=vec2(textureSize(dep,0)); float v=texelFetch(dep,ivec2(vec2((mod(i,6.)+u.x)/6.,(floor(i/6.)+u.y)/4.)*z),0).r*255.; return v<.7?99.:((v-1.)/254.-.5)*2.*geo.z; }
  vec4 look(vec2 u,float i,vec2 gx,vec2 gy){ u=clamp(u,.002,.998); return textureGrad(pic,vec2((mod(i,6.)+u.x)/6.,(floor(i/6.)+u.y)/4.),gx,gy); }
  vec3 C,F,U; vec3 see(vec3 P,float a){ vec3 Q=vec3(P.x*cos(a)+P.y*sin(a),-P.x*sin(a)+P.y*cos(a),P.z),q=Q-C; float s=dot(q,F); return vec3(q.x/s/eye.x+.5,(eye.y-dot(q,U)/s)/eye.x,Q.y); } // where a point falls in a picture taken a further round, and how far back it is there
  vec3 rim(vec2 u,float i,float z){ vec3 r=vec3(0); for(int n=0;n<8;n++){ vec2 e=vec2(cos(float(n)*.7854),sin(float(n)*.7854))*.0042; float w=smoothstep(.03,.07,abs(deep(u+e,i)-z)/geo.z); r.xy-=e*w; r.z=max(r.z,w); } return r; } // is this the edge of something in that picture, and which way is clear of it
  bool within(vec3 a,vec3 b,float i,float j,out bool one){ float x=a.z-deep(a.xy,i),y=b.z-deep(b.xy,j); one=x>=0.||y>=0.; return x>=0.&&y>=0.&&min(x,y)<.12*geo.z&&look(a.xy,i,vec2(0),vec2(0)).a>.5&&look(b.xy,j,vec2(0),vec2(0)).a>.5; }
  float edge; vec4 ray(vec2 c,float i,float j,float t,vec2 gx,vec2 gy){ float A=-t*.2618,B=(1.-t)*.2618; vec3 d=F+vec3((c.x-.5)*eye.x,0.,0.)+U*(eye.y-c.y*eye.x); float s0=(-geo.z-C.y)/d.y,ds=2.*geo.z/d.y/64.,lo=0.,hi=-1.; bool one=false,w;
    float q=s0,st=ds; for(int n=0;n<130;n++){ q+=st; if(q>s0+ds*64.) break; vec3 P=C+d*q; bool x=within(see(P,A),see(P,B),i,j,w); if(x&&(one||n==0)){ lo=q-st;hi=q;break; } if(w&&!one){ one=true; q-=st; st=ds*.2; } else if(one&&!w) st=ds; } // go finely once something is near, so no thin edge is stepped over
    if(hi<0.){ edge=one?1.:0.; return vec4(0); }
    for(int n=0;n<6;n++){ q=(lo+hi)*.5; vec3 P=C+d*q; if(within(see(P,A),see(P,B),i,j,w)) hi=q; else lo=q; }
    vec3 P=C+d*hi,a=see(P,A),b=see(P,B); float za=deep(a.xy,i),zb=deep(b.xy,j),ea=(a.z-za)/geo.z,eb=(b.z-zb)/geo.z,e0=min(abs(ea),abs(eb)); vec3 ra=rim(a.xy,i,za),rb=rim(b.xy,j,zb); edge=max(ra.z,rb.z);
    float wa=(1.-t)*exp(-min((ea*ea-e0*e0)*2500.,30.)-ra.z*5.),wb=t*exp(-min((eb*eb-e0*e0)*2500.,30.)-rb.z*5.); vec4 r=(look(a.xy+ra.xy*.5,i,gx,gy)*wa+look(b.xy+rb.xy*.5,j,gx,gy)*wb)/(wa+wb); return r.a>.15?r/r.a:vec4(0); }
  void main(){ vec2 c=(sp-at.xy)/(at.zw-at.xy),m=min(c,1.-c),dx=dFdx(c),dy=dFdy(c),gx=dx/vec2(6,4),gy=dy/vec2(6,4); vec4 s=texture(still,crop.xy+c*crop.zw),r=vec4(0);
    s*=smoothstep(.62,.92,s.a);
    if(k>0.){ float i=floor(th),t=th-i,j=mod(i+1.,24.),ce=cos(eye.z),se=sin(eye.z); C=vec3(0.,-ce*geo.y,geo.x+se*geo.y);F=vec3(0.,ce,-se);U=vec3(0.,se,ce);
      if(t<.004) r=look(c,i,gx,gy); else { r=ray(c-.375*dx-.125*dy,i,j,t,gx,gy); if(edge>.02) r=(r+ray(c+.125*dx-.375*dy,i,j,t,gx,gy)+ray(c+.375*dx+.125*dy,i,j,t,gx,gy)+ray(c-.125*dx+.375*dy,i,j,t,gx,gy))*.25; } if(t<.004) r*=smoothstep(.62,.92,r.a); }
    o=mix(s,r,k); }`;
  // what a cake does to the icing it stands on: a dark line where it touches, a soft gloom close by, and a shadow falling away from the lamp
  const F_FOOT = HEAD + `in vec2 sp;out vec4 o;uniform vec4 at0;uniform vec3 foot;uniform sampler2D mask;uniform vec2 grid;uniform float th;
  float part(vec2 c,float i,float lod){ c=clamp(.15+c*.70,.03,.97); return textureLod(mask,vec2((mod(i,grid.x)+c.x)/grid.x,(floor(i/grid.x)+c.y)/grid.y),lod).r; }
  float under(vec2 c,float lod){ if(grid.x<2.) return part(c,0.,lod); float i=floor(th); return mix(part(c,i,lod),part(c,mod(i+1.,24.),lod),th-i); }
  void main(){ vec2 c=(sp-at0.xy)/(at0.zw-at0.xy); float y=foot.x,w=foot.y; // the outline of the cake, slid a little away from the lamp and kept to the part that lies on the icing
    float a=.62*under(c-vec2(.003,.007),1.2)*smoothstep(y-.10,y-.01,c.y),b=.42*under(c-vec2(.010,.012),3.)*smoothstep(y-.20,y,c.y),d=.40*under(c-vec2(.055*w+.02,.030),3.6)*smoothstep(y-.24,y+.02,c.y); a=1.-(1.-a)*(1.-b)*(1.-d); vec2 m=min(c+.17,1.17-c); a*=smoothstep(0.,.08,min(m.x,m.y)); o=vec4(vec3(.17,.07,.035)*a,a); }`;
  // finger marks: pushed in under the pointer, slowly closing again
  const F_DENT = HEAD + `in vec2 p;uniform vec4 box;uniform sampler2D was;uniform vec2 a,b,scr,shift;uniform float k,fadeby;out vec4 o;
  void main(){ float v=texture(was,(p+shift)/scr).r*fadeby; vec2 e=b-a,w=p-a; float t=clamp(dot(w,e)/max(dot(e,e),1e-3),0.,1.); float d=length(w-e*t); float r=17.; float g=-3.4*exp(-pow(d/r,4.))+1.5*exp(-pow((d-r*1.32)/5.,2.)); if(k>0.) v=d<r*1.05?min(v,g*k):mix(v,max(v,g*k),smoothstep(r*2.2,r*1.2,d)); o=vec4(abs(v)<.02?0.:v,0,0,1); }`;

  const hex = c => { const m = /^#(\w\w)(\w\w)(\w\w)/.exec(c); return m ? m.slice(1).map(x => parseInt(x, 16) / 255) : [1, 1, 1]; };
  const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const SLAB = { button: 0, pad: 1, field: 2, sponge: 3, niche: 4, cake: 5 };

  class Icing {
    constructor(canvas) {
      this.cv = canvas; const gl = this.gl = canvas.getContext('webgl2', { alpha: true, antialias: false, premultipliedAlpha: true, powerPreference: 'high-performance' });
      if (!gl || !gl.getExtension('EXT_color_buffer_float')) throw Error('no float buffers'); this.f32 = gl.getExtension('OES_texture_float_linear');
      const prog = (v, f, at = ['q', 'i0', 'i1', 'i2', 'i3']) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } at.forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const m = gl.getActiveUniform(p, i).name; u[m.replace('[0]', '')] = gl.getUniformLocation(p, m); } return { p, u }; };
      this.P = { field: prog(QUAD, F_FIELD), body: prog(QUAD, F_BODY), slab: prog(QUAD, F_SLAB), rope: prog(V_ROPE, F_ROPE), lit: prog(V_LIT, F_LIT), dent: prog(QUAD, F_DENT), cake: prog(V_LIT, F_CAKE), foot: prog(V_LIT, F_FOOT), arm: prog(QUAD, F_ARM), tool: prog(V_FULL, F_TOOL), shade: prog(V_FULL, F_SHADE), spread: prog(V_FULL, F_SPREAD), fix: prog(V_FULL, F_FIX) };
      this.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); this.inst = gl.createBuffer();
      this.pics = new Map(); this.ink = document.createElement('canvas'); this.inkx = this.ink.getContext('2d'); this.none = this.tex(gl.RGBA8, 4, 4, gl.UNSIGNED_BYTE);
      this.scale = window.CC_SCALE; this.layers = []; this.lamp = [0, 0]; this.lampTo = null; this.hot = null; this.hotk = 0; this.wipe = null; this.dents = null; this.dirty = true; this.size();
    }
    tex(fmt, w, h, type, mip) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, fmt, w, h, 0, fmt === gl.R16F || fmt === gl.R32F ? gl.RED : gl.RGBA, type, null); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; }
    size() {
      const w = document.documentElement.clientWidth, h = innerHeight, s = this.scale || Math.min(3, Math.max(2, devicePixelRatio || 1), Math.max(1.25, 3400 / w), this.most || 3); if (w === this.w && h === this.h && s === this.s) return false;
      const wide = w !== this.w || s !== this.s; this.w = w; this.h = h; this.s = s; this.cv.width = Math.round(w * s); this.cv.height = Math.round(h * s); this.cv.style.width = w + 'px'; this.cv.style.height = h + 'px'; if (wide) this.layers.forEach(l => this.drop(l)); this.dents = null; this.dirty = true; return wide;
    }
    /* ------------ reading the page ------------ */
    read(roots, fixed) {
      const root = roots[0], all = q => roots.flatMap(r => [...(r.matches(q) ? [r] : []), ...r.querySelectorAll(q)]);
      const oy = fixed ? 0 : scrollY, L = { fixed, ground: [], slabs: [], words: [], ropes: [], tiles: new Map() }, box = e => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + oy, w: r.width, h: r.height }; }, vis = e => e.checkVisibility ? e.checkVisibility({ visibilityProperty: true }) : e.offsetParent;
      const len = (y, c, i) => { const [a, b = a] = c.split(','); return { y, w: 1 + i * 1.37 % 9, c1: hex(a), c2: hex(b) }; };
      if (!fixed) L.ground = all('[data-ice]').filter(e => e.offsetHeight).map((e, i) => len(box(e).y, e.dataset.c, i)); else if (root.querySelector('.is-open')) L.ground = [len(0, '#fbc9cc,#f4a9b4', 0)];
      for (const e of all('[data-slab]')) { if (!vis(e)) continue; const b = box(e); if (!b.w) continue; const kind = SLAB[e.dataset.slab], on = e.dataset.on && e.closest('.choice')?.querySelector('input').checked && e.dataset.on; const c = on || (kind > 3 ? e.closest('[data-crumb]')?.dataset.crumb || '#fbdc8c' : e.dataset.c) || '#fff8ea'; let img = null; if (kind === 5) { img = e.tagName === 'IMG' ? e : e.querySelector('img'); if (!img?.complete || !img.naturalWidth) img = null; }
        const lift = +(e.dataset.lift || [15, 9, 11, 46, Math.min(54, b.w * .12), 0][kind]), o = { ...b, el: e, src: kind === 5 ? img?.src || e.src : '', kind, c: hex(c), css: c, img, lift, r: kind === 0 ? Math.min(b.h / 2, 31) : kind === 1 ? 46 : kind === 4 ? Math.min(b.w, b.h) * .5 : kind === 3 ? 4 : 22 }; if (e.dataset.c2) o.c2 = hex(e.dataset.c2); L.slabs.push(o); }
      const rg = document.createRange(), M = this.inkx;
      // small writing: every letter is a line squeezed from a fine tube, never quite the same twice
      const write = (x, y, t, font, fs, c, from = 0) => { const segs = [], col = hex(c), k = fs / 1000, R = rnd(x * 13 + y * 7 | 0), fat = Math.max(1.3, fs * .078); M.font = font; let u = 0;
        for (let i = from; i < t.length; i++) { const g = CC.LINE[t[i]]; if (!g) continue; const X = x + (i ? M.measureText(t.slice(0, i)).width : 0), Y = y + (R() - .5) * fs * .045, a = (R() - .5) * .07, z = 1 + (R() - .5) * .05, f = fat * (.95 + .12 * R());
          g.s.forEach((s, si) => { let last = null; s.forEach((p, j) => { const q = [X + (p[0] + p[1] * a) * k * z, Y - (p[1] - p[0] * a) * k * z, f * (s.length < 3 && s.length > 1 && Math.hypot(s[0][0] - s[1][0], s[0][1] - s[1][1]) < 60 ? 1.18 : j ? j === s.length - 1 ? .9 : 1 : 1.16)]; if (last) { const d = Math.hypot(q[0] - last[0], q[1] - last[1]) / q[2]; segs.push([last[0], last[1], q[0], q[1], last[2], q[2], u, u + d, ...col, si * .12, 0, 0, i, 0]); u += d; } else if (s.length === 1) segs.push([q[0], q[1], q[0] + .1, q[1], q[2] * 1.15, q[2] * 1.15, u, u, ...col, 0, 0, 0, i, 0]); last = q; }); }); }
        return segs; };
      const line = (x, y, w, fs, c) => { const col = hex(c), n = Math.max(2, Math.round(w / 14)), r = Math.max(1.5, fs * .075), o = []; for (let i = 0; i < n; i++) { const p = j => [x + w * j / n, y + 1.3 * Math.sin(j * 1.3 + x)]; o.push([...p(i), ...p(i + 1), r, r, i, i + 1, ...col, 0, 0, 0, 3, 0]); } return o; };
      for (const e of all('.piped')) {
        if (!vis(e)) continue; const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), col = hex(e.dataset.c || '#fff8ea'), rope = { e, from: 0, segs: [], col }; M.font = `${fs}px Pacifico`; const m = M.measureText('x'), asc = m.fontBoundingBoxAscent; let u = 0;
        const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let t; while (t = w.nextNode()) for (let i = 0; i < t.data.length; i++) {
          const g = CC.GLYPHS[t.data[i]]; if (!g || !g.s.length) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const r = rg.getBoundingClientRect(), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, x = r.left, y = r.top + oy + (r.height - ch) / 2 + asc, k = fs / 1000, fat = +(e.dataset.fat || 1);
          g.s.forEach((s, si) => { let last = null; s.forEach((p, j) => { const q = [x + p[0] * k, y - p[1] * k, Math.max(.9, p[2] * k * fat)]; if (j === 0) q[2] *= s.length > 1 ? .92 : 1.15; if (last) { const d = Math.hypot(q[0] - last[0], q[1] - last[1]) / ((q[2] + last[2]) / 2); rope.segs.push([last[0], last[1], q[0], q[1], last[2], q[2], u, u + d, ...col, si * .35, 0, 0, i, 0]); u += d; } else if (s.length === 1) rope.segs.push([q[0], q[1], q[0] + .1, q[1], q[2], q[2], u, u, ...col, 0, 0, 0, i, 0]); last = q; }); });
        }
        rope.on = e.dataset.done || calm.matches ? rope.segs.length : 0; L.ropes.push(rope);
      }
      // everything else is written with a fine nozzle
      for (const root of roots) { const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: t => !t.data.trim() || t.parentElement.closest('.piped,.ck-vh,option,script,style,canvas,[data-plain],textarea') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT }); let t, le, st;
      while (t = w.nextNode()) { const e = t.parentElement; if (e !== le) { le = e; st = vis(e) ? getComputedStyle(e) : null; } if (!st) continue; const font = `${st.fontWeight} ${st.fontSize} ${st.fontFamily}`; M.font = font; const m = M.measureText('x'), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, fs = parseFloat(st.fontSize), col = st.getPropertyValue('--ink').trim() || '#3d1a0c';
        for (const x of t.data.matchAll(/\S+/g)) { rg.setStart(t, x.index); rg.setEnd(t, x.index + x[0].length); const r = rg.getClientRects()[0]; if (r && r.width) { const y = r.top + oy + (r.height - ch) / 2 + m.fontBoundingBoxAscent, u = !!e.closest('a[aria-current]:not(.btn),input:checked+.btn'), segs = write(r.left, y, x[0], font, fs, col); if (u) segs.push(...line(r.left, y + fs * .36, r.width, fs, col)); L.words.push({ x: r.left, y, h: r.height, t: x[0], font, col, w: r.width, u, segs }); } } } }
      for (const e of all('input:not([type=radio]):not([type=range]),textarea,select')) { if (!vis(e) || e.classList.contains('is-live')) continue; const s = getComputedStyle(e), b = box(e), ph = !e.value && e.placeholder, v = e.tagName === 'SELECT' ? e.selectedOptions[0]?.text : e.type === 'date' ? (e.value ? new Date(e.value + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : 'Choose a day') : e.value || ph; if (!v) continue;
        const font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; M.font = font; const lh = parseFloat(s.lineHeight) || 26, pl = parseFloat(s.paddingLeft), pt = parseFloat(s.paddingTop), W = b.w - pl * 2, col = ph || (e.type === 'date' && !e.value) ? '#7b5a47' : '#3d1a0c', rows = []; for (const para of String(v).split('\n')) { let line = ''; for (const wd of e.tagName === 'TEXTAREA' ? para.split(' ') : [para]) { const q = line ? line + ' ' + wd : wd; if (line && M.measureText(q).width > W) { rows.push(line); line = wd; } else line = q; } rows.push(line); }
        rows.forEach((r, i) => { const y = e.tagName === 'TEXTAREA' ? b.y + pt + lh * (i + .72) - e.scrollTop : b.y + b.h / 2 + parseFloat(s.fontSize) * .35; if (y < b.y + b.h && y > b.y) { let t = r; M.font = font; while (t && M.measureText(t).width > W + 2) t = t.slice(0, -1); L.words.push({ x: b.x + pl, y, h: lh, t, font, col, w: W, segs: write(b.x + pl, y, t, font, parseFloat(s.fontSize), col) }); } }); }
      L.h = fixed && L.ground.length ? this.h - 1 : fixed ? Math.max(...L.slabs.map(s => s.y + s.h), 0) + 40 : Math.max(document.documentElement.scrollHeight, this.h); return L;
    }
    /* ------------ building tiles ------------ */
    drop(L) { const gl = this.gl; L.tiles.forEach(t => this.free(t)); L.tiles.clear(); }
    adopt(old, L) {                                                              // keep tiles whose contents did not change
      if (!old) return L; L.ropes.forEach(r => { const o = old.ropes.find(x => x.e === r.e); if (o && !r.fixed && o.on) r.on = Math.min(r.segs.length, o.on >= o.segs.length ? r.segs.length : o.on); });
      old.tiles.forEach((t, k) => { if (this.key(L, k) === t.key) L.tiles.set(k, t), old.tiles.delete(k); }); this.drop(old); return L;
    }
    span(L, k) { const y0 = k * TH - G; return [y0, y0 + TH + 2 * G ]; }
    key(L, k) { const [a, b] = this.span(L, k), hit = o => o.y < b + 130 && o.y + o.h > a - 130; return JSON.stringify([L.ground.map(g => [g.y, g.c1]), L.slabs.filter(hit).map(s => [s.x, s.y, s.w, s.h, s.css, s.c2, s.kind]), L.words.filter(o => o.y > a - 40 && o.y < b + 40).map(o => [o.x, o.y, o.t, o.col, o.font, o.u]), L.ropes.map(r => r.segs.length && r.segs[0][1] < b + 300 && r.segs.at(-1)[1] > a - 300 ? [r.segs.length, r.segs[0][0], r.segs[0][1], r.col] : 0)]); }
    use(p) { this.gl.useProgram(p.p); return p.u; }
    quadOnly() { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); for (let i = 1; i < 5; i++) gl.disableVertexAttribArray(i); }
    many(rows, n) { const gl = this.gl; if (!rows.length) return; const f = new Float32Array(rows.length * n * 4); rows.forEach((r, i) => f.set(r, i * n * 4)); gl.bindBuffer(gl.ARRAY_BUFFER, this.inst); gl.bufferData(gl.ARRAY_BUFFER, f, gl.STREAM_DRAW); for (let i = 0; i < n; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, n * 16, i * 16); gl.vertexAttribDivisor(i + 1, 1); } gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, rows.length); }
    bind(t) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.pw, t.ph); }
    pic(img) { let t = this.pics.get(img.src); if (t) return t; const gl = this.gl; t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img.el || img); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); this.pics.set(img.src, t); return t; }
    build(L, k) {
      const gl = this.gl, s = this.s, [y0, y1] = this.span(L, k), pw = Math.round(this.w * s), ph = Math.round((y1 - y0) * s), t = { k, pw, ph, y0, y1, key: this.key(L, k) };
      t.A = this.tex(gl.RGBA16F, pw, ph, gl.HALF_FLOAT, true); t.B = this.tex(gl.RGBA8, pw, ph, gl.UNSIGNED_BYTE); t.fb = gl.createFramebuffer(); t.z = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, t.z); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, pw, ph);
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.A, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, t.B, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.z); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
      gl.viewport(0, 0, pw, ph); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.clearDepth(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); const view = [0, y0, this.w, y1 - y0];
      const hit = (o, m = 0) => o.y - m < y1 && o.y + o.h + m > y0, G = L.ground.filter((g, i) => g.y < y1 + 380 && (L.ground[i + 1]?.y ?? 1e9) > y0 - 260).slice(0, 16), flat = k => { const f = new Float32Array(48); G.forEach((g, i) => f.set(g[k], i * 3)); return f; }, P1 = flat('c1'), P2 = flat('c2'), PS = new Float32Array(32); G.forEach((g, i) => PS.set([g.y, g.w], i * 2));
      const over = () => { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); }, sheet = p => { const u = this.use(p); gl.uniform4f(u.view, ...view); gl.uniform3fv(u.pc, P1); gl.uniform3fv(u.pd, P2); gl.uniform2fv(u.ps, PS); gl.uniform1i(u.pn, G.length); gl.uniform1f(u.wide, this.w); return u; };
      if (G.length) {
        const F = this.fields(pw >> 1, ph >> 1); this.quadOnly();
        for (const n of [0, 1]) { gl.bindFramebuffer(gl.FRAMEBUFFER, F[n].fb); gl.viewport(0, 0, pw >> 1, ph >> 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); const u = this.use(this.P.field), K = n ? 7 : 5; gl.uniform4f(u.view, ...view); gl.uniform1f(u.K, K);
          for (const b of L.slabs) { if (b.kind === 5 || (b.kind < 2 ? 0 : 1) !== n || !hit(b, K * 5 + 8)) continue; const m = K * 5 + 8; gl.uniform4f(u.box, b.x - m, Math.max(y0, b.y - m), b.x + b.w + m, Math.min(y1, b.y + b.h + m)); gl.uniform4f(u.r, b.x, b.y, b.w, b.h); gl.uniform1f(u.rad, b.r); gl.uniform1f(u.lift, b.lift); gl.uniform1f(u.kind, b.kind); gl.uniform1f(u.seed, (b.x * 7 + b.y * 3) % 50); gl.uniform3f(u.c1, ...b.c); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }
        gl.disable(gl.BLEND); const four = u => [F[0].a, F[0].b, F[1].a, F[1].b].forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u[['u0', 'u1', 'd0', 'd1'][i]], i); });
        const sw = Math.round(this.w), sh = Math.round(y1 - y0), Q = this.pad('shape', gl.R32F, sw, sh, 2); gl.bindFramebuffer(gl.FRAMEBUFFER, Q[0].fb); gl.viewport(0, 0, sw, sh); { const u = this.use(this.P.arm); gl.uniform4f(u.view, ...view); gl.uniform4f(u.box, 0, y0, this.w, y1); four(u); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
        gl.activeTexture(gl.TEXTURE0); { const u = this.use(this.P.tool); gl.uniform1i(u.t, 0); let i = 0; for (const [R, sg] of [[7, -1], [7, 1], [6, 1], [6, -1]]) for (const d of [[1, 0], [0, 1]]) { gl.bindFramebuffer(gl.FRAMEBUFFER, Q[1 - i].fb); gl.bindTexture(gl.TEXTURE_2D, Q[i].t); gl.uniform1f(u.R, R); gl.uniform1f(u.sgn, sg); gl.uniform2i(u.dir, ...d); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); i = 1 - i; } }
        this.bind(t); const u = sheet(this.P.body); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, Q[0].t); gl.uniform1i(u.S, 4); const open = L.slabs.find(b => b.kind === 3); gl.uniform1f(u.jam, open ? 0 : 1); gl.uniform3f(u.cream, ...(open ? open.c2 : hex('#fff3dc'))); gl.uniform4f(u.box, 0, y0, this.w, y1); four(u); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.activeTexture(gl.TEXTURE0);
      }
      this.quadOnly(); for (const b of L.slabs) if (hit(b, 34) && !G.length && b.kind === 0) { if (b.kind === 5) { if (!b.img) continue; gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA); } else if (G.length) over(); const u = sheet(this.P.slab); gl.uniform1f(u.hard, G.length ? 0 : 1); { const m = b.kind === 5 ? 0 : 60; gl.uniform4f(u.box, b.x - m, Math.max(y0, b.y - m), b.x + b.w + m, Math.min(y1, b.y + b.h + m)); } gl.uniform4f(u.r, b.x, b.y, b.w, b.h); gl.uniform1f(u.rad, b.r); gl.uniform1f(u.lift, b.lift); gl.uniform1f(u.kind, b.kind); gl.uniform1f(u.seed, (b.x * 7 + b.y * 3) % 50); gl.uniform3f(u.c1, ...b.c); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.none); gl.uniform1i(u.pic, 0); if (b.img) { gl.activeTexture(gl.TEXTURE0); const x = this.pic(b.img); gl.useProgram(this.P.slab.p); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u.pic, 0); const ia = b.img.naturalWidth / b.img.naturalHeight, ba = b.w / b.h; gl.uniform4f(u.crop, ...(ia > ba ? [(1 - ba / ia) / 2, 0, ba / ia, 1] : [0, (1 - ia / ba) / 2, 1, ia / ba])); } gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); }
      t.Z = this.tex(gl.R16F, pw, ph, gl.HALF_FLOAT); t.fz = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fz); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.Z, 0);      // what the lettering is written on
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, t.fb); gl.readBuffer(gl.COLOR_ATTACHMENT0); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, t.fz); gl.blitFramebuffer(0, 0, pw, ph, 0, 0, pw, ph, gl.COLOR_BUFFER_BIT, gl.NEAREST); this.bind(t);
      for (const r of L.ropes) this.pipe(t, r, 0, r.on, view);
      const W = L.words.filter(o => o.y > y0 - 30 && o.y - o.h < y1 + 10); if (W.length) this.pipe(t, { segs: W.flatMap(o => o.segs) }, 0, 1e9, view);
      L.tiles.set(k, t); this.light(t); return t;
    }
    pad(name, fmt, w, h, n) {                                                    // working pictures, kept from one stretch to the next
      const gl = this.gl, K = this.pads ??= {}, o = K[name]; if (o?.w === w && o.h === h) return o; o?.forEach(x => { gl.deleteTexture(x.t); gl.deleteFramebuffer(x.fb); });
      const a = K[name] = Array.from({ length: n }, () => { const x = { t: this.tex(fmt, w, h, fmt === gl.R32F ? gl.FLOAT : gl.HALF_FLOAT), fb: gl.createFramebuffer() }; gl.bindTexture(gl.TEXTURE_2D, x.t); if (fmt === gl.R32F && !this.f32) for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, x.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x.t, 0); return x; }); a.w = w; a.h = h; return a;
    }
    light(t, y0 = t.y0, y1 = t.y1) {                                             // y0 to y1: only this much of it has changed
      const gl = this.gl, { pw, ph } = t, W = this.w, H = t.y1 - t.y0, E = this.pad('light', gl.RGBA16F, pw, ph, 2), full = this.P; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.A); gl.generateMipmap(gl.TEXTURE_2D); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
      if (!t.L) { t.L = this.tex(gl.RGBA8, pw, ph, gl.UNSIGNED_BYTE); t.N = this.tex(gl.RGBA8, pw, ph, gl.UNSIGNED_BYTE); t.fl = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fl); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.L, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, t.N, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); }
      this.quadOnly(); const set = (i, x) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); }, run = (fb, p, m, f) => { const a = Math.max(t.y0, y0 - m), b = Math.min(t.y1, y1 + m); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, pw, ph); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, Math.floor((a - t.y0) * this.s), pw, Math.ceil((b - a) * this.s) + 1); const u = this.use(p); gl.uniform1i(u.H, 0); gl.uniform1i(u.C, 1); gl.uniform1i(u.E, 2); gl.uniform2f(u.one, 1 / W, 1 / H); gl.uniform1f(u.px, 1 / this.s); f?.(u); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.SCISSOR_TEST); };
      set(0, t.A); set(1, t.B); set(2, this.none); run(E[0].fb, full.shade, 60); set(2, E[0].t); run(E[1].fb, full.spread, 45, u => gl.uniform2f(u.dir, 1 / W, 0)); set(2, E[1].t); run(E[0].fb, full.spread, 30, u => gl.uniform2f(u.dir, 0, 1 / H)); set(2, E[0].t); run(t.fl, full.fix, 30); set(2, this.none); gl.activeTexture(gl.TEXTURE0);
    }
    free(t) { const gl = this.gl; for (const x of ['A', 'B', 'Z', 'L', 'N']) gl.deleteTexture(t[x]); for (const x of ['fz', 'fb', 'fl']) gl.deleteFramebuffer(t[x] || null); gl.deleteRenderbuffer(t.z); }
    fields(w, h) {                                                               // two scratch pictures: what is pushed up, and what is pressed in
      const gl = this.gl; if (this.F?.w === w && this.F.h === h) return this.F; this.F?.forEach(f => { gl.deleteTexture(f.a); gl.deleteTexture(f.b); gl.deleteFramebuffer(f.fb); });
      this.F = [0, 1].map(() => { const f = { a: this.tex(gl.RGBA16F, w, h, gl.HALF_FLOAT), b: this.tex(gl.RGBA16F, w, h, gl.HALF_FLOAT), fb: gl.createFramebuffer() }; gl.bindFramebuffer(gl.FRAMEBUFFER, f.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, f.a, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, f.b, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]); return f; }); this.F.w = w; this.F.h = h; return this.F;
    }
    pipe(t, r, a, b, view) { const gl = this.gl, rows = r.segs.slice(a, b).filter(s => Math.min(s[1], s[3]) - 40 < t.y1 && Math.max(s[1], s[3]) + 40 > t.y0); if (!rows.length) return false; gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.GREATER); this.quadOnly(); const u = this.use(this.P.rope); gl.uniform4f(u.view, ...view); gl.uniform1f(u.s, this.s); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.Z); gl.uniform1i(u.under, 0); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); this.many(rows, 4); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); return true; }
    more(L, r, n) {                                                              // squeeze out a little more of a line of lettering
      const from = r.on; r.on = Math.min(r.segs.length, n); if (r.on <= from) return; const gl = this.gl; L.tiles.forEach(t => { this.bind(t); if (this.pipe(t, r, from, r.on, [0, t.y0, this.w, t.y1 - t.y0])) { let a = 1e9, b = -1e9; for (const s of r.segs.slice(from, r.on)) { a = Math.min(a, s[1], s[3]); b = Math.max(b, s[1], s[3]); } if (b > t.y0 - 40 && a < t.y1 + 40) this.light(t, a - 20, b + 20); } }); this.dirty = true;
    }
    /* ------------ lighting it ------------ */
    layer(L, sy, wipe) {
      const gl = this.gl, k0 = L.fixed ? 0 : Math.max(0, Math.floor(sy / TH)), k1 = L.fixed ? Math.floor(L.h / TH) : Math.floor((sy + this.h - 1) / TH); const T = []; for (let k = k0; k <= k1; k++) T.push(L.tiles.get(k) || this.build(L, k));
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.quadOnly(); const u = this.use(this.P.lit); gl.uniform1i(u.H, 0); gl.uniform1i(u.C, 1); gl.uniform1i(u.D, 2); gl.uniform2f(u.scr, this.w, this.h); gl.uniform3f(u.lamp, this.lamp[0], this.lamp[1], Math.max(520, this.w * .55)); gl.uniform1f(u.off, sy);
      const hot = this.hot && this.hot.fixed === !!L.fixed ? this.hot : null; gl.uniform1f(u.hotk, hot ? this.hotk : 0); if (hot) gl.uniform4f(u.hot, hot.x, hot.y - (L.fixed ? 0 : sy), hot.w, hot.h);
      gl.uniform4f(u.wipe, ...(wipe ? [wipe.lane, wipe.t, wipe.dir, 1] : [0, 0, 1, 0])); gl.uniform1f(u.lanes, wipe?.lanes || 1); gl.uniform3f(u.wipeC, ...(wipe?.c || [1, 1, 1])); gl.uniform1f(u.dent, this.dents && !L.fixed && !wipe ? 1 : 0); if (this.dents) { gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.dents.now); }
      for (const t of T) { const a = Math.max(0, t.k * TH - sy), b = Math.min(this.h, (t.k + 1) * TH - sy), H = t.y1 - t.y0; gl.uniform4f(u.at, 0, a, this.w, b); gl.uniform2f(u.tile, t.y0, H); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.L); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.N); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
      gl.activeTexture(gl.TEXTURE0); gl.disable(gl.BLEND);
      if (!L.fixed) for (const k of L.tiles.keys()) if (k < k0 - 1 || k > k1 + 1) { const t = L.tiles.get(k); this.free(t); L.tiles.delete(k); }
      if (L.slabs.length && !L.fixed) this.cakes(L, sy, wipe);
      return [k0, k1];
    }
    sheet(id) {                                                                   // fetched when the cake comes near the window, dropped when it is long gone
      const X = this.sheets ??= new Map(); let x = X.get(id); if (x) return x; X.set(id, x = { k: 0 }); if (!CC.SPIN?.[id]) return x; const get = q => new Promise((ok, no) => { const m = new Image(); m.onload = () => m.decode().catch(() => { }).then(() => ok(m)); m.onerror = no; m.src = `${window.CC_ASSETS || 'assets/'}spin/${id}${q}.webp`; });
      Promise.all([get(''), get('.d')]).then(([m, d]) => { if (X.get(id) !== x) return; x.f = this.foot(m, 6, 4); x.d = this.pic(d); x.t = this.pic(m); x.src = [m.src, d.src]; this.dirty = true; }, () => { }); return x;
    }
    foot(img, cols = 1, rows = 1) {                                               // the outline of a cake with its old shadow left off, small, from every side there is; and how high up its base is widest
      const F = this.feet ??= new Map(); let f = F.get(img.src); if (f) return f; const n = 128, c = document.createElement('canvas'), gl = this.gl; c.width = n * cols; c.height = n * rows; const x = c.getContext('2d', { willReadFrequently: true }), iw = img.naturalWidth / cols, ih = img.naturalHeight / rows;
      for (let i = 0; i < cols * rows; i++) x.drawImage(img, i % cols * iw, Math.floor(i / cols) * ih, iw, ih, (i % cols + .15) * n, (Math.floor(i / cols) + .15) * n, n * .7, n * .7);
      f = { y: .85, w: .7, cols, rows }; try { const d = x.getImageData(0, 0, c.width, c.height), a = d.data, wide = y => { let l = n, r = -1; for (let i = 0; i < n; i++) if (a[(y * c.width + i) * 4 + 3] > 200) { if (i < l) l = i; r = i; } return r - l + 1; };
        let y = n - 1; while (y > 0 && wide(y) < 3) y--; let best = 0, at = y; for (let k = y; k > y - n * .17 && k > 0; k--) { const q = wide(k); if (q > best + 1) { best = q; at = k; } } f.y = (at / n - .15) / .7; f.w = best / n / .7; for (let i = 0; i < a.length; i += 4) { const v = Math.max(0, Math.min(255, (a[i + 3] - 150) * 3)); a[i] = a[i + 1] = a[i + 2] = v; a[i + 3] = 255; } x.putImageData(d, 0, 0); f.t = this.pic({ src: img.src + '#foot', el: c }); } catch (e) { console.warn('No shadow:', e.message); } F.set(img.src, f); return f; }
    cakes(L, sy, wipe) {
      const gl = this.gl, near = new Set(); this.quadOnly(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.turning = false;
      let u; for (const b of L.slabs) { if (b.kind !== 5 || b.y > sy + this.h * 1.6 || b.y + b.h < sy - this.h * .6) continue; const id = /(\d{3})\.webp/.exec(b.src || '')?.[1]; near.add(id); const x = id ? this.sheet(id) : { k: 0 }; if (b.y > sy + this.h || b.y + b.h < sy) continue; if (x.t && x.k < 1) { x.k = this.scale ? 1 : Math.min(1, x.k + .06); this.dirty = true; } if (x.t) this.turning = true; if (!b.img && !x.t) continue; const e = b.el; e.spin ??= 0; if (wipe && !this.under(b, sy, wipe)) continue;
        { const S = Math.min(b.w, b.h), X = b.x + (b.w - S) / 2, Y = b.y + b.h - S - sy, f = x.f || this.foot(b.img), g = S * .17; if (f.t) { u = this.use(this.P.foot); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, f.t); gl.uniform1i(u.mask, 0); gl.uniform2f(u.scr, this.w, this.h); gl.uniform4f(u.at, X - g, Y - g, X + S + g, Y + S + g); gl.uniform4f(u.at0, X, Y, X + S, Y + S); gl.uniform3f(u.foot, f.y, f.w, 0); gl.uniform2f(u.grid, f.cols, f.rows); gl.uniform1f(u.th, ((e.spin / (Math.PI * 2) * 24) % 24 + 24) % 24); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }
        u = this.use(this.P.cake); gl.uniform2f(u.scr, this.w, this.h); gl.uniform1i(u.pic, 0); gl.uniform1i(u.still, 1); gl.uniform1i(u.dep, 2);
        gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, b.img ? this.pic(b.img) : this.none); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, x.d || this.none); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, x.t || this.none); const S = Math.min(b.w, b.h), X = b.x + (b.w - S) / 2, Y = b.y + b.h - S - sy; gl.uniform4f(u.at, X, Y, X + S, Y + S); gl.uniform4f(u.crop, 0, 0, 1, 1); gl.uniform1f(u.k, x.k * x.k * (3 - 2 * x.k)); gl.uniform1f(u.th, ((e.spin / (Math.PI * 2) * 24) % 24 + 24) % 24); { const c = CC.SPIN?.[id] || [1, 1, 0, 0, 1, 1]; gl.uniform3f(u.eye, c[0], c[1], c[2]); gl.uniform3f(u.geo, c[3], c[4], c[5]); } gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
      gl.disable(gl.BLEND); for (const [id, x] of this.sheets || []) if (!near.has(id) && (x.t || !CC.SPIN?.[id])) { if (x.t) { gl.deleteTexture(x.t); gl.deleteTexture(x.d); x.src.forEach(q => this.pics.delete(q)); } this.sheets.delete(id); }
    }
    under(b, sy, w) { const lh = this.h / w.lanes, a = Math.floor(Math.max(0, b.y - sy) / lh), z = Math.min(w.lanes - 1, Math.floor((b.y + b.h - sy) / lh)); const run = w.t * (this.w + lh * 1.4) - lh * .35 - 40; return z < w.lane || a <= w.lane && z === w.lane && (w.dir > 0 ? b.x + b.w < run : this.w - b.x < run); }
    pace(L) {                                                                     // time one stretch; a slow machine gets a coarser picture rather than a jerky one
      if (this.scale || this.paced) return; this.paced = true; const gl = this.gl, px = new Uint8Array(4), done = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; this.build(L, 0); done(); this.free(L.tiles.get(0)); L.tiles.delete(0); const t = performance.now(); this.build(L, 0); done(); const ms = performance.now() - t; this.most = ms > 260 ? 1 : ms > 110 ? 1.35 : 3; if (this.most < this.s) this.size();
    }
    ahead(L, sy) { if (this.scale) return false; const k = Math.floor((sy + this.h - 1) / TH) + 1, j = Math.floor(sy / TH) - 1; for (const n of [k, j]) if (n >= 0 && n * TH < L.h && !L.tiles.has(n)) { this.build(L, n); return true; } return false; }
    finger(a, b, k, dy) {                                                         // a: from, b: to, on screen
      const gl = this.gl, w = Math.ceil(this.w / 3), h = Math.ceil(this.h / 3); if (!this.dents) { if (!k) return; const m = () => { const t = this.tex(gl.RGBA16F, w, h, gl.HALF_FLOAT), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); return [t, f]; }; const x = m(), y = m(); this.dents = { now: x[0], fn: x[1], nxt: y[0], fx: y[1], w, h, life: 0 }; }
      const d = this.dents; if (k) d.life = 300; else if (--d.life < 0) { gl.deleteTexture(d.now); gl.deleteTexture(d.nxt); gl.deleteFramebuffer(d.fn); gl.deleteFramebuffer(d.fx); this.dents = null; return; }
      gl.bindFramebuffer(gl.FRAMEBUFFER, d.fx); gl.viewport(0, 0, d.w, d.h); this.quadOnly(); const u = this.use(this.P.dent); gl.uniform4f(u.box, 0, 0, this.w, this.h); gl.uniform4f(u.view, 0, 0, this.w, this.h); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, d.now); gl.uniform1i(u.was, 0); gl.uniform2f(u.a, ...a); gl.uniform2f(u.b, ...b); gl.uniform2f(u.scr, this.w, this.h); gl.uniform2f(u.shift, 0, dy); gl.uniform1f(u.k, k); gl.uniform1f(u.fadeby, .984); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); [d.now, d.nxt, d.fn, d.fx] = [d.nxt, d.now, d.fx, d.fn]; this.dirty = true;
    }
    clear() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
  }
  CC.Icing = Icing;
})();
