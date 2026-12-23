/* icing.js: the whole page is one tiered cake, drawn live.
   The HTML underneath stays real (links, headings, fields). This file reads where everything sits and builds one height map from it.
   Every section is a tier, and so is every row marked data-row inside one. Tiers get wider on the way down and the footer is the cake board.
   The icing is painted flat, in tiles, then bent round the front of its tier and over the ledge while it is lit (trace() in F_LIT).
   Buttons are one swipe of a palette knife and fields are pressed in, so nothing has an outline of its own.
   One lamp lights the lot: letters throw shadows on the icing beside them, and each tier throws one on the ledge below.
   Mark-up it understands:
     <section data-ice data-c="#light,#deep">   a tier and its colours. data-ombre="#a,#b" shades its rows; data-back is the colour behind the cake
     data-row="top"                                               a new tier starts at the top of this element
     data-row="feet"                                              a new tier starts under the cake in this element, so the cake stands on its ledge
     data-row="phone"                                             the same as top, on narrow screens only
     data-slab="button|field" data-c="#colour"                    a swipe of icing, or a pressed hollow
     data-slab="sponge" data-c="#sponge" data-c2="#filling"       the tier cut open
     data-slab="cake"                                             an <img> of a rendered cake, standing on the page with its own light and shadow
     class="piped" data-c="#colour"                               piped lettering; any other text is fine line icing */
window.CC = window.CC || {};
(() => {
  const TH = 480, G = 28, calm = matchMedia('(prefers-reduced-motion: reduce)');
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
  // the colour at a height on the page: every section's colour, worked into the next
  const PAL = `uniform vec3 pc[16],pd[16];uniform vec2 ps[16];uniform int pn;
  void pal(float y,out vec3 a,out vec3 b){ a=pc[0]*pc[0];b=pd[0]*pd[0]; for(int i=1;i<pn;i++){ float k=smoothstep(ps[i].x-ps[i].y,ps[i].x+ps[i].y,y); a=mix(a,pc[i]*pc[i],k);b=mix(b,pd[i]*pd[i],k); } a=sqrt(a);b=sqrt(b); }
  float drag(vec2 p){ return 5.*fbm(vec2(p.x*.006,p.y*.004))+3.*n2(vec2(p.x*.03+9.,p.y*.05)); }`;
  const F_GROUND = HEAD + NOISE + PAL + OUT + `in vec2 p;
  void main(){ vec3 a,b; pal(p.y+drag(p),a,b); float h=5.+3.2*fbm(p*vec2(.0021,.0034))+1.0*fbm(p*.009+4.)+.05*n2(p*.4); vec3 c=mix(a,b,.30+.34*fbm(p*vec2(.0018,.003)+20.));
    A=vec4(h,.3,.5,1.);B=vec4(c,1.); }`;
  // a pull of the palette knife
  const V_STROKE = `#version 300 es
  in vec2 q;in vec4 i0,i1,i2;uniform vec4 view;out vec2 t;out float yy;flat out vec4 a,b,c;void main(){a=i0;b=i1;c=i2;float L=i0.w,w=i1.x*1.25;vec2 l=vec2(mix(-w*.35,L+w*.35,q.x),mix(-w*1.5,w*1.5,q.y));t=l;float cs=cos(i0.z),sn=sin(i0.z);vec2 p=i0.xy+vec2(cs*l.x-sn*l.y,sn*l.x+cs*l.y);yy=p.y;vec2 z=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_STROKE = HEAD + NOISE + PAL + OUT + `in vec2 t;in float yy;flat in vec4 a,b,c;
  void main(){ float L=a.w,w=b.x,sd=b.y,bow=b.z; float u=t.x,k=u/L; float side=t.y-bow*(k-.5)*(k-.5)*4.; w*=1.+.06*n2(vec2(u*.009,sd)); float v=side/w,av=abs(v); if(av>1.)discard;
    float start=u+9.*n2(vec2(v*1.3,sd))+3.*n2(vec2(v*5.,sd))+w*.5*v*v; if(start<0.)discard; float br0=n2(vec2(v*6.,sd+3.)); float on=smoothstep(0.,46.,start+22.*br0); float br=n2(vec2(v*4.,u*.006+sd))*.6+n2(vec2(v*11.,u*.01+sd*2.))*.4;
    float s=.70*n2(vec2(v*1.7+sd,u*.0042))+.30*n2(vec2(v*4.2+sd,u*.0065+7.))+.07*n2(vec2(v*12.,u*.012+3.+sd)); float end=k+br*.16;
    float edge=smoothstep(1.,.93+.05*sin(sd),v)*smoothstep(-1.,-.35,v)*on*(1.-smoothstep(.5,.95,end)); float lip=on*pow(smoothstep(-.9,.86,v),3.)*(.62+.38*n2(vec2(u*.009,sd))); float comb=n2(vec2(v*9.+sd,u*.0035));
    float body=(1.-.75*smoothstep(.35,.9,end))*(1.-.5*av*av); vec3 q,r; pal(yy+c.y*9.,q,r); vec3 col=mix(q,r,clamp(.30+.04*s+c.y*.07,0.,1.));
    A=vec4(5.+(1.1*body+2.2*s*(.5+.5*body)+2.5*lip+.26*comb+.07*n2(vec2(u*.5,v*w*.5)))*c.z,.36,.55,edge);B=vec4(col,edge); }`;
  // raised or pressed shapes
  const F_SLAB = HEAD + NOISE + PAL + OUT + `in vec2 p;uniform vec4 r;uniform float rad,lift,kind,seed,hard,base;uniform vec3 c1,c2;uniform sampler2D pic;uniform vec4 crop;
  float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
  void main(){ vec2 l=p-r.xy-r.zw*.5,s=p+seed*17.; float gl=.34,so=.5;
    if(kind>4.5){ vec4 t=texture(pic,crop.xy+(p-r.xy)/r.zw*crop.zw); vec2 m=min(p-r.xy,r.xy+r.zw-p)/r.zw; t*=mix(smoothstep(0.,.13,min(m.x,m.y)),1.,smoothstep(.6,.9,t.a)); if(t.a<.004)discard; A=vec4(0.); B=t; return; }
    float d=sd(l,r.zw*.5,rad)+(kind<.5?1.:1.8)*fbm(s*.016)*(1.-hard),h,ha,ca; vec3 q,w; pal(p.y+drag(p),q,w); vec3 col=c1;
    if(kind<.5&&hard<.5){                                            // a button is one pull of the knife: it lands on the left and runs out on the right
      vec2 e=r.zw*.5; float v=l.y/(e.y*(1.+.05*n2(vec2(l.x*.02,seed)))),av=abs(v),st=l.x+e.x+5.*n2(vec2(v*1.1,seed))+1.2*n2(vec2(v*4.,seed))-e.y*.75*v*v*v*v,en=l.x-e.x+15.*n2(vec2(l.y*.21,seed+4.))+7.*n2(vec2(l.y*.6,seed+9.))+8.*v*v;
      float on=smoothstep(-7.,1.,st)*(1.-smoothstep(4.,17.,en))*(1.-smoothstep(.93,1.03,av)); float rg=.6*n2(vec2(l.x*.004+seed,l.y*.17))+.4*n2(vec2(l.x*.007,l.y*.45+seed)); float run=smoothstep(-e.x,e.x+16.,l.x);
      h=base+lift*(.62-.30*run)*(1.-.35*av*av)+1.5*rg+lift*.42*exp(-pow((av-.86)/.09,2.))*(.6+.5*n2(vec2(l.x*.013,sign(v)*7.+seed)))+lift*.45*exp(-pow((st-7.)/8.,2.)); ha=ca=on; col=c1*(1.+.035*rg); so=.6; }
    else if(kind<.5){ h=base+lift*(1.-smoothstep(-13.,7.,d))+2.4*smoothstep(0.,r.w*.5,-d); ha=1.-smoothstep(5.,24.,d); ca=1.-smoothstep(1.,7.5,d); }
    else if(kind>2.5){                                               // the tier cut open: three layers of sponge, two of filling
      float dd=sd(l,r.zw*.5,10.)+3.*fbm(s*.03); float y=(l.y/r.w+.5)*3.24+.05*n2(vec2(p.x*.008,3.))+.025*n2(vec2(p.x*.04,9.)); y=max(y,.02); float k=floor(y/1.12),f=y-k*1.12; float fl=k<1.5?smoothstep(.945,.965,f)*(1.-smoothstep(1.105,1.12,f)):0.;
      vec2 w2=p+6.*vec2(n2(p*.05),n2(p*.05+31.)); vec2 c=cell(w2*.052); float hole=smoothstep(.40,.10,c.x)*step(.62,c.y)+.5*smoothstep(.22,.6,n2(w2*.19)); float crumb=fbm(w2*.13)*.6+n2(w2*.42)*.4; float crust=smoothstep(.10,.0,min(f,abs(.99-f)));
      h=base-lift+mix(1.5*crumb-1.9*hole,1.6+1.5*n2(p*vec2(.03,.09)),fl); col=mix(c1*(1.+.05*crumb-.11*hole-.10*crust),c2*(1.+.05*n2(p*.05)),fl); gl=mix(.03,.62,fl); so=mix(.9,.7,fl); ha=ca=1.-smoothstep(-3.,1.,dd); h=mix(base+1.5,h,smoothstep(0.,-9.,dd)); }
    else if(kind<1.5){ h=base+lift*(1.-smoothstep(-16.,12.,d))+.8*fbm(s*.006); ha=1.-smoothstep(6.,30.,d); col=mix(q,c1,max(.72,hard)); ca=1.-smoothstep(-6.,14.,d); }
    else { float rg=n2(vec2(l.x*.004+seed,l.y*.2)); h=base-lift*(1.-smoothstep(-10.,3.,d))+.22*rg+2.*exp(-pow((d-4.)/4.,2.))*(.7+.5*n2(p*.03)); ha=1.-smoothstep(4.,16.,d); col=mix(q,c1,.66); ca=1.-smoothstep(-5.,3.,d); }
    if(hard>.5){ if(d>0.)discard; ha=ca=1.; if(kind<1.5)h=4.+lift*sqrt(1.-pow(1.-clamp(-d/(lift*1.4),0.,1.),2.)); }
    if(ha<.004&&ca<.004)discard; A=vec4(h,gl,so,ha);B=vec4(col,ca); }`;
  // icing out of a star nozzle. depth keeps whichever coil sits highest
  const V_ROPE = `#version 300 es
  in vec2 q;in vec4 i0,i1,i2,i3;uniform vec4 view;out vec2 p;flat out vec4 a,b,c,d;void main(){a=i0;b=i1;c=i2;d=i3;float r=max(i1.x,i1.y)*1.15+1.;vec2 lo=min(i0.xy,i0.zw)-r,hi=max(i0.xy,i0.zw)+r;p=mix(lo,hi,q);vec2 z=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_ROPE = HEAD + NOISE + OUT + `in vec2 p;flat in vec4 a,b,c,d;
  void main(){ vec2 e=a.zw-a.xy;float L=max(length(e),1e-4);vec2 n=e/L,w=p-a.xy;float t=clamp(dot(w,n)/L,0.,1.);vec2 o=w-e*t;float r=mix(b.x,b.y,t),u=mix(b.z,b.w,t); r*=1.+.028*sin(u*1.1+d.z*3.)+.035*n2(vec2(u*.45,d.z*9.));
    float x=length(o); if(x>r)discard; float v=x/r*sign(n.x*o.y-n.y*o.x+1e-6), th=asin(clamp(v,-1.,1.)); float rib=cos(th*d.y+u*d.x+d.z); float hh=r*(sqrt(max(0.,1.-v*v))*1.02+.155*rib*(1.-v*v*v*v)*step(.5,d.y));
    float h=c.w+hh; A=vec4(h,.42,.62,1.); vec3 col=vec3(c.rgb)*(1.+.03*rib); B=vec4(col,1.); gl_FragDepth=clamp(h/90.,0.,1.); }`;
  // the ground is smoothed over with the flat of the knife wherever small writing goes
  const V_CALM = `#version 300 es
  in vec2 q;in vec4 i0,i1;uniform vec4 view;out vec2 l;flat out vec4 a,b;void main(){a=i0;b=i1;vec2 e=i0.zw*.5+34.;l=mix(-e,e,q);vec2 z=(i0.xy+i0.zw*.5+l-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_CALM = HEAD + NOISE + PAL + OUT + `in vec2 l;flat in vec4 a,b;void main(){ vec2 q=abs(l)-a.zw*.5+4.; float d=length(max(q,0.))+min(max(q.x,q.y),0.); float k=smoothstep(36.,0.,d)*b.a; vec2 p=a.xy+a.zw*.5+l; vec3 u,v; pal(p.y+drag(p),u,v); A=vec4(5.,.34,.5,k); B=vec4(mix(u,v,.32),k*.6); }`;
  // fine lettering: a thin bead of line icing from the 2D drawing of the text
  const F_FINE = HEAD + OUT + `in vec2 p;uniform vec4 box;uniform sampler2D txt;uniform vec2 px;uniform float s;
  void main(){ vec2 uv=(p-box.xy)/(box.zw-box.xy); vec4 c=texture(txt,uv); float b=c.a*.28; for(int i=0;i<8;i++){float a=float(i)*.785;b+=texture(txt,uv+vec2(cos(a),sin(a))*px*s*.75).a*.06;b+=texture(txt,uv+vec2(cos(a+.39),sin(a+.39))*px*s*1.5).a*.03;}
    if(b<.004)discard; A=vec4(b*b*(3.-2.*b)*2.3,0.,0.,0.); B=vec4(c.rgb,c.a); }`;
  const V_LIT = `#version 300 es
  in vec2 q;uniform vec4 at;uniform vec2 scr;out vec2 sp;void main(){sp=mix(at.xy,at.zw,q);gl_Position=vec4(sp.x/scr.x*2.-1.,1.-sp.y/scr.y*2.,0,1);}`;
  // The page is a tiered cake seen from a little above. Tiles hold what is spread and written on it, laid out flat.
  // Here every pixel is traced to a tier: its side, its rounded edge or its top. The flat icing is then bent round that shape and lit.
  const F_LIT = HEAD + NOISE + `in vec2 sp;uniform sampler2D H,C,D;uniform vec2 one,scr,tile;uniform vec3 lamp,back;uniform float off,dent;uniform vec4 hot;uniform float hotk;
  uniform vec4 tr[10];uniform vec4 tw[10];uniform int tn;      // tr: back of the ledge, front edge, foot, 1 for the board.  tw: half width, depth of the curve, corner, half width of the tier above
  uniform vec4 wipe;uniform vec3 wipeC;uniform float lanes; // wipe: lane now, how far along, knife direction, on
  out vec4 o; vec2 uv,sv;
  const float PN=3.1,SE=.27,CE=.963;
  float front(vec2 s){ if(wipe.w<.5)return 1e4; float lh=scr.y/lanes; float y=s.y+14.*n2(vec2(s.x*.006,3.)); float ln=clamp(floor(y/lh),0.,lanes-1.); if(ln<wipe.x)return 1e4; if(ln>wipe.x)return -1e4; float x=wipe.z>0.?s.x:scr.x-s.x; float yy=(y/lh-ln-.5)*2.; return wipe.y*(scr.x+lh*1.4)-lh*.35-x-yy*lh*.08*wipe.z; }
  float roll(float f){ return f<0.&&f>-46.?sqrt(max(0.,1.-pow((f+23.)/23.,2.)))*21.:0.; }
  float ht(vec2 d){ float h=texture(H,uv+d*one).r; if(dent>.5) h+=texture(D,vec2((sp.x+d.x)/scr.x,(sp.y+d.y)/scr.y)).r; if(wipe.w>.5){ float f=front(sp+d); h+=roll(f)*(1.+.25*n2((sp+d)*.05)); h+=exp(-pow((f-6.)/7.,2.))*4.; } return h; }
  float bow(float t){ return pow(max(0.,1.-pow(min(abs(t),1.),PN)),1./PN); }
  vec3 N0; float occ,shd,cov;
  bool trace(vec2 p){ float dx=p.x-scr.x*.5; N0=vec3(0,0,1);occ=1.;shd=0.;cov=1.; if(tn==0){ sv=p; return true; }
    for(int i=0;i<tn;i++){ vec4 a=tr[i],b=tw[i]; float D=b.y,rr=b.z,c=a.y-D; if(p.y>a.z+2.)continue; float wob=1.6*n2(vec2(p.y*.011,float(i)*7.+a.x*.01+sign(dx)*3.)); float W=b.x+wob; float t=dx/W; float Dr=a.x>1.?D+a.y-a.x+12.:D; if(p.y<c-Dr-2.)continue; if(abs(t)>=1.)continue;
      float f=D*bow(t),v=p.y+D-f; float ed=a.y+1.5*n2(vec2(dx*.008,a.x)); if(v>a.z)continue; float side=(W-abs(dx));
      float nx=sign(dx)*pow(abs(t),PN-1.)/W,nf=pow(max(0.,1.-pow(abs(t),PN)),(PN-1.)/PN)*SE/D; vec2 m=normalize(vec2(nx,nf)); vec3 wall=vec3(m.x,m.y*SE,m.y*CE),up=vec3(0,-CE,SE); float ax=dx+sign(dx)*rr*1.6*pow(abs(t),9.);
      if(v>=ed-3.){ float s=clamp((v-ed+3.)/rr,0.,1.),e=1.-s; e*=e; N0=normalize(mix(wall,up,e*.96)); float ft=clamp((a.z-v)/20.,0.,1.); N0=normalize(mix(up*.22+wall,N0,smoothstep(0.,1.,ft))); occ=1.-.42*exp(-(a.z-v)/20.); sv=vec2(scr.x*.5+ax,v); cov=clamp(side,0.,1.); return true; }
      if(p.y>c-Dr*bow(t)){ N0=up; float x2=b.w; sv=vec2(scr.x*.5+ax,max(v,a.x+3.)); cov=clamp(min(p.y-c+Dr*bow(t),side),0.,1.);
        if(x2>0.){ float D2=D*(x2/b.x),cy=a.x-D; vec2 z=vec2(dx-30.,p.y-cy-9.)/vec2(x2,D2+(D-D2)); float q=pow(pow(abs(z.x),PN)+pow(abs(z.y),PN),1./PN); shd=1.-smoothstep(.95,1.10,q); vec2 z2=vec2(dx,p.y-cy)/vec2(x2,D); float q2=pow(pow(abs(z2.x),PN)+pow(abs(z2.y),PN),1./PN); occ=1.-.46*exp(-max(0.,q2-1.)*D/11.); }
        return true; }
    } return false; }
  void main(){ float f=front(sp),rl=roll(f); vec2 pg=vec2(sp.x,sp.y+off);
    vec2 cs=sp/scr; vec3 bk=back*(1.06-.16*length((cs-vec2(.32,.2))*vec2(.9,.7))); vec3 bc=bk;
    { float lo=0.; for(int i=0;i<tn;i++){ if(tr[i].w>.5){ vec2 z=vec2(sp.x-scr.x*.5-16.,pg.y-tr[i].z+tw[i].y*.72)/vec2(tw[i].x+14.,tw[i].y); float q=pow(pow(abs(z.x),PN)+pow(abs(z.y),PN),1./PN); lo=max(lo,1.-smoothstep(.93,1.32,q)); } } bk*=1.-.38*lo*vec3(.8,.95,1.); }
    bool on=trace(pg); if(!on){ float A=wipe.w>.5?smoothstep(-150.,190.,(wipe.x+clamp(wipe.y,0.,1.))/lanes*(scr.y+340.)-190.-sp.y):1.; o=vec4(bk*A,A); return; }
    if(wipe.w>.5&&f<-46.){ float s=.42*smoothstep(-86.,-46.,f); o=vec4(vec3(.10,.03,.04)*s,s); return; }
    uv=vec2(sv.x/scr.x,(sv.y-tile.x)/tile.y); uv.x=clamp(uv.x,1.5/scr.x,1.-1.5/scr.x);
    vec4 a=texture(H,uv); bool flat_=tn==0; vec3 L=flat_?normalize(vec3(lamp.xy-sp,lamp.z)):normalize(vec3(-.50+(lamp.x/scr.x-.24)*.7,-.60-(lamp.y/scr.y+.12)*.4,.70)); vec2 tl=normalize(L.xy);
    if(a.a<.5&&rl<=0.){ float s=0.; for(int i=0;i<5;i++) s+=textureLod(H,uv+tl*(2.+float(i)*2.6)*one,3.2).a*.2; s*=s*.42; o=vec4(vec3(.09,.03,.05)*s,s); return; }
    float h=ht(vec2(0)); vec2 g=vec2(ht(vec2(.8,0))-ht(vec2(-.8,0)),ht(vec2(0,.8))-ht(vec2(0,-.8)))/1.6; vec3 G=vec3(-g*.95,0.); G-=N0*dot(G,N0); vec3 N=normalize(N0+G);
    float b1=textureLod(H,uv,3.2).r,b2=textureLod(H,uv,5.).r; float ao=clamp(1.-max(0.,b1-a.r)*.085-max(0.,b2-a.r)*.04,.42,1.)*occ; float bulge=clamp((a.r-b1)*.05,0.,.16);
    float sh=0.; float jit=h2(sp)*.7; for(int i=1;i<9;i++){ float t=(float(i)+jit-.35)*(1.1+float(i)*.42); float z=ht(tl*t); sh=max(sh,smoothstep(0.,1.6+t*.14,z-h-t*.60)); } sh=max(sh,shd*.8);
    vec4 paint=texture(C,uv); vec3 alb=paint.rgb; if(rl>0.) alb=mix(alb,wipeC,.8); alb=pow(alb,vec3(2.2)); float soft=a.b, gl=a.g;
    float nl=dot(N,L); vec3 wrap=vec3(.42,.27,.19)*soft; vec3 dif=clamp((vec3(nl)+wrap)/(1.+wrap),0.,1.)*(1.-sh*vec3(.62,.70,.74)); vec3 bounce=pow(alb,vec3(1.35))*.20*(1.-ao+.15);
    float far=flat_?.82:1.; alb*=1.-.13*smoothstep(.45,.95,-N0.y); vec3 sky=mix(vec3(.30,.27,.27),vec3(.40,.39,.42),.5-.5*N.y); vec3 bnc=back*back*.12*max(0.,N.x);
    vec3 col=alb*(sky*ao+dif*vec3(1.16,1.07,.95)*far*(1.+bulge)*mix(1.,occ,.5)+bnc)+bounce;
    vec3 V=vec3(0,0,1),Hf=normalize(L+V); float nh=max(dot(N,Hf),0.),fr=.04+.5*pow(1.-max(N.z,0.),4.); float sp1=pow(nh,mix(14.,70.,gl))*mix(.04,.30,gl);
    col+=sp1*(1.-sh)*vec3(1.,.97,.92)*far+min(fr,.25)*.10*gl*occ;
    if(hotk>0.){ float hr=min(hot.w*.5,20.); vec2 z=vec2(sv.x,flat_?sp.y:sv.y-off); vec2 q=abs(z-hot.xy-hot.zw*.5)-hot.zw*.5+hr; float in_=1.-smoothstep(-8.,6.,length(max(q,0.))+min(max(q.x,q.y),0.)-hr); col*=1.+.14*in_*hotk; }
    col=mix(col,.74+.26*(1.-exp(-(max(col,.74)-.74)/.26)),step(.74,col)); vec3 lit=mix(paint.rgb*mix(1.,occ,.0),pow(max(col,0.),vec3(1./2.2)),max(smoothstep(.02,.34,paint.a),step(.001,rl))); o=vec4(mix(bk,lit,flat_?1.:cov),1.); }`;
  // finger marks: pushed in under the pointer, slowly closing again
  const F_DENT = HEAD + `in vec2 p;uniform vec4 box;uniform sampler2D was;uniform vec2 a,b,scr,shift;uniform float k,fadeby;out vec4 o;
  void main(){ float v=texture(was,(p+shift)/scr).r*fadeby; vec2 e=b-a,w=p-a; float t=clamp(dot(w,e)/max(dot(e,e),1e-3),0.,1.); float d=length(w-e*t); float r=17.; float g=-3.4*exp(-pow(d/r,4.))+1.5*exp(-pow((d-r*1.32)/5.,2.)); if(k>0.) v=d<r*1.05?min(v,g*k):mix(v,max(v,g*k),smoothstep(r*2.2,r*1.2,d)); o=vec4(abs(v)<.02?0.:v,0,0,1); }`;

  const hex = c => { const m = /^#(\w\w)(\w\w)(\w\w)/.exec(c); return m ? m.slice(1).map(x => parseInt(x, 16) / 255) : [1, 1, 1]; };
  const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const SLAB = { button: 0, panel: 1, field: 2, sponge: 3, cake: 5 };

  class Icing {
    constructor(canvas) {
      this.cv = canvas; const gl = this.gl = canvas.getContext('webgl2', { alpha: true, antialias: false, premultipliedAlpha: true, powerPreference: 'high-performance' });
      if (!gl || !gl.getExtension('EXT_color_buffer_float')) throw Error('no float buffers');
      const prog = (v, f, at = ['q', 'i0', 'i1', 'i2', 'i3']) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } at.forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const m = gl.getActiveUniform(p, i).name; u[m.replace('[0]', '')] = gl.getUniformLocation(p, m); } return { p, u }; };
      this.P = { ground: prog(QUAD, F_GROUND), stroke: prog(V_STROKE, F_STROKE), slab: prog(QUAD, F_SLAB), rope: prog(V_ROPE, F_ROPE), fine: prog(QUAD, F_FINE), calm: prog(V_CALM, F_CALM), lit: prog(V_LIT, F_LIT), dent: prog(QUAD, F_DENT) };
      this.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); this.inst = gl.createBuffer();
      this.pics = new Map(); this.ink = document.createElement('canvas'); this.inkx = this.ink.getContext('2d'); this.inkt = this.tex(gl.RGBA8, 4, 4, gl.UNSIGNED_BYTE);
      this.scale = window.CC_SCALE; this.layers = []; this.lamp = [0, 0]; this.lampTo = null; this.hot = null; this.hotk = 0; this.wipe = null; this.dents = null; this.dirty = true; this.size();
    }
    tex(fmt, w, h, type, mip) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, fmt, w, h, 0, gl.RGBA, type, null); for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_NEAREST : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; }
    size() {
      const w = document.documentElement.clientWidth, h = innerHeight, s = this.scale || Math.min(2, Math.max(1.5, devicePixelRatio || 1), Math.max(1, 2500 / w)); if (w === this.w && h === this.h && s === this.s) return false;
      const wide = w !== this.w || s !== this.s; const small = w < 900; this.geo = { ledge: small ? 50 : 84, bow: small ? 30 : 54, corner: small ? 17 : 26, max: small ? w / 2 - 5 : Math.min(w / 2 - 26, 730), slack: small ? 14 : Math.min(120, w * .075) }; for (const [k, v] of Object.entries({ ledge: this.geo.ledge, bow: this.geo.bow, inner: (this.geo.max - this.geo.slack) * (small ? 1.84 : 1.74) })) document.documentElement.style.setProperty('--' + k, v + 'px'); this.w = w; this.h = h; this.s = s; this.cv.width = Math.round(w * s); this.cv.height = Math.round(h * s); this.cv.style.width = w + 'px'; this.cv.style.height = h + 'px'; if (wide) this.layers.forEach(l => this.drop(l)); this.dents = null; this.dirty = true; return wide;
    }
    /* ------------ reading the page ------------ */
    read(roots, fixed) {
      const root = roots[0], all = q => roots.flatMap(r => [...(r.matches(q) ? [r] : []), ...r.querySelectorAll(q)]);
      const oy = fixed ? 0 : scrollY, L = { fixed, ground: [], slabs: [], words: [], ropes: [], tiles: new Map() }, box = e => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + oy, w: r.width, h: r.height }; }, vis = e => e.checkVisibility ? e.checkVisibility({ visibilityProperty: true }) : e.offsetParent;
      if (!fixed) { const T = [], sec = all('[data-ice]').filter(e => e.offsetHeight), g = this.geo; for (const e of sec) {                 // every section is a tier, and so is every row of cakes in it
        const b = box(e), [a, c = a] = e.dataset.c.split(','), shades = (e.dataset.ombre || '').split(',').filter(Boolean).map(hex), rows = new Map(); T.push({ y: b.y, c1: hex(a), c2: hex(c), board: e.matches('.foot') });
        for (const x of e.querySelectorAll('[data-row]')) { if (!vis(x) || x.dataset.row === 'phone' && this.w > 900) continue; const pic = x.dataset.row === 'feet' && x.querySelector('.cake'), q = box(pic || x), y = pic ? q.y + q.h - g.ledge * .62 : q.y, k = Math.round(y / 24); if (!rows.has(k) && !rows.has(k - 1) && !rows.has(k + 1)) rows.set(k, y); }
        const ys = [...rows.values()].sort((p, q) => p - q); ys.forEach((y, i) => { const f = (i + 1) / ys.length; let c1, c2; if (shades.length) { const p = f * (shades.length - 1), n = Math.min(shades.length - 2, Math.floor(p)); c1 = shades[n].map((v, j) => v + (shades[n + 1][j] - v) * (p - n)); c2 = c1.map((v, j) => v * [.97, .92, .86][j]); } else { const m = (i % 2 ? 0 : .42); c1 = hex(a).map((v, j) => v + (hex(c)[j] - v) * m); c2 = c1.map((v, j) => v + (hex(c)[j] - v) * .8 - .02); } T.push({ y, c1, c2 }); }); }
        T.sort((p, q) => p.y - q.y); const end = document.documentElement.scrollHeight, n = T.length, step = Math.min(30, g.slack / Math.max(1, n - 1)); T.forEach((t, i) => { t.w = i ? 7 : 1; t.foot = i < n - 1 ? T[i + 1].y : end - (t.board ? g.bow * 1.1 : 0); t.edge = i ? t.y + g.ledge : g.bow * 2 + 14; t.half = g.max - step * (n - 1 - i); if (t.board) { t.edge = t.foot - 24; t.half = Math.min(g.max + 18, this.w / 2 - 2); } t.above = i ? T[i - 1].half : 0; }); L.ground = T; const B = roots[0].querySelector('[data-back]')?.dataset.back; L.back = hex(B || '#f3e3d3'); }
      else if (root.querySelector('.is-open')) { const g = this.geo, foot = this.h - g.bow - 46, c = v => [v, v.map((x, j) => x * [.98, .94, .88][j])], tier = (o, v) => ({ w: 7, c1: c(hex(v))[0], c2: c(hex(v))[1], ...o }), half = Math.min(g.max - 8, 330);      // the open menu is a small cake of its own
        L.ground = [tier({ y: 0, edge: g.bow * 2 + 14, foot, half, above: 0 }, '#f9b9c3'), tier({ y: foot, edge: this.h - g.bow * 1.1 - 18, foot: this.h - g.bow * 1.1, half: Math.min(half + 26, this.w / 2 - 2), above: half, board: true }, '#fdf8ee')]; L.back = hex('#e9d9d0'); }
      const lifts = []; for (const e of all('[data-slab]')) { if (!vis(e)) continue; const b = box(e); if (!b.w) continue; const kind = SLAB[e.dataset.slab], on = e.dataset.on && e.closest('.choice')?.querySelector('input').checked && e.dataset.on; const c = on || e.dataset.c || '#fff8ea'; let img = null; if (kind === 5) { img = e.tagName === 'IMG' ? e : e.querySelector('img'); if (!img?.complete || !img.naturalWidth) img = null; }
        const lift = +(e.dataset.lift || [9, 7, 4.2, 5, 0, 0][kind]), under = lifts.findLast(q => q[0].contains(e.parentElement))?.[1] || 5, o = { ...b, base: under, kind, c: hex(c), css: c, img, lift, r: kind === 0 ? Math.min(b.h / 2, 29) : kind === 1 ? 34 : 18 }; if (e.dataset.c2) o.c2 = hex(e.dataset.c2); L.slabs.push(o); if (kind < 3) lifts.push([e, kind === 2 ? under - lift : under + lift]); }
      const base = e => { for (let k = lifts.length - 1; k >= 0; k--) if (lifts[k][0].contains(e)) return lifts[k][1]; return 5; };
      const rg = document.createRange(), M = this.inkx;
      for (const e of all('.piped')) {
        if (!vis(e)) continue; const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), col = hex(e.dataset.c || '#fff8ea'), b0 = base(e), rope = { e, from: 0, segs: [], col }; M.font = `${fs}px Pacifico`; const m = M.measureText('x'), asc = m.fontBoundingBoxAscent; let u = 0;
        const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let t; while (t = w.nextNode()) for (let i = 0; i < t.data.length; i++) {
          const g = CC.GLYPHS[t.data[i]]; if (!g || !g.s.length) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const r = rg.getBoundingClientRect(), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, x = r.left, y = r.top + oy + (r.height - ch) / 2 + asc, k = fs / 1000, fat = +(e.dataset.fat || 1);
          g.s.forEach((s, si) => { let last = null; s.forEach((p, j) => { const q = [x + p[0] * k, y - p[1] * k, Math.max(.9, p[2] * k * fat)]; if (j === 0) q[2] *= s.length > 1 ? .92 : 1.15; if (last) { const d = Math.hypot(q[0] - last[0], q[1] - last[1]) / ((q[2] + last[2]) / 2); rope.segs.push([last[0], last[1], q[0], q[1], last[2], q[2], u, u + d, ...col, b0 + si * .35, .3, fs > 52 ? 7 : 0, 0, 0]); u += d; } else if (s.length === 1) rope.segs.push([q[0], q[1], q[0] + .1, q[1], q[2], q[2], u, u, ...col, b0, .5, 0, 0, 0]); last = q; }); });
        }
        rope.on = e.dataset.done || calm.matches ? rope.segs.length : 0; L.ropes.push(rope);
      }
      // everything else is written with a fine nozzle
      for (const root of roots) { const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: t => !t.data.trim() || t.parentElement.closest('.piped,.ck-vh,option,script,style,canvas,[data-plain],textarea') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT }); let t, le, st;
      while (t = w.nextNode()) { const e = t.parentElement; if (e !== le) { le = e; st = vis(e) ? getComputedStyle(e) : null; } if (!st) continue; const font = `${st.fontWeight} ${st.fontSize} ${st.fontFamily}`; M.font = font; const m = M.measureText('x'), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, col = st.getPropertyValue('--ink').trim() || '#3d1a0c';
        for (const x of t.data.matchAll(/\S+/g)) { rg.setStart(t, x.index); rg.setEnd(t, x.index + x[0].length); const r = rg.getClientRects()[0]; if (r && r.width) L.words.push({ x: r.left, y: r.top + oy + (r.height - ch) / 2 + m.fontBoundingBoxAscent, h: r.height, t: x[0], font, col, w: r.width, u: !!e.closest('a[aria-current]:not(.btn),input:checked+.btn') }); } } }
      for (const e of all('input:not([type=radio]):not([type=range]),textarea,select')) { if (!vis(e) || e.classList.contains('is-live')) continue; const s = getComputedStyle(e), b = box(e), ph = !e.value && e.placeholder, v = e.tagName === 'SELECT' ? e.selectedOptions[0]?.text : e.type === 'date' ? (e.value ? new Date(e.value + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : 'Choose a day') : e.value || ph; if (!v) continue;
        const font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; M.font = font; const lh = parseFloat(s.lineHeight) || 26, pl = parseFloat(s.paddingLeft), pt = parseFloat(s.paddingTop), W = b.w - pl * 2, col = ph || (e.type === 'date' && !e.value) ? '#7b5a47' : '#3d1a0c', rows = []; for (const para of String(v).split('\n')) { let line = ''; for (const wd of e.tagName === 'TEXTAREA' ? para.split(' ') : [para]) { const q = line ? line + ' ' + wd : wd; if (line && M.measureText(q).width > W) { rows.push(line); line = wd; } else line = q; } rows.push(line); }
        rows.forEach((r, i) => { const y = e.tagName === 'TEXTAREA' ? b.y + pt + lh * (i + .72) - e.scrollTop : b.y + b.h / 2 + parseFloat(s.fontSize) * .35; if (y < b.y + b.h && y > b.y) L.words.push({ x: b.x + pl, y, h: lh, t: r, font, col, w: Math.min(W, M.measureText(r).width), clip: [b.x, b.y, b.w, b.h] }); }); }
      L.h = fixed && L.ground.length ? this.h - 1 : fixed ? Math.max(...L.slabs.map(s => s.y + s.h), 0) + 40 : Math.max(document.documentElement.scrollHeight, this.h); this.strokes(L); return L;
    }
    strokes(L) {                                                                 // long pulls of the scraper, the same ones every time
      L.strokes = []; if (!L.ground.length) return; const w0 = Math.max(44, Math.min(84, this.w * .062)), len = w0 * 5.4, gx = len * .40, gy = w0 * .80;
      for (let j = -1, n = Math.ceil(L.h / gy) + 1; j < n; j++) { const R = rnd(977 * (j + 3)); for (let x = -len * R(); x < this.w + len * .3; x += gx) { const X = x + (R() - .5) * gx, y = j * gy + (R() - .5) * gy * 1.3, a = .13 * Math.sin(X * .0034 + y * .0023) + .09 * Math.sin(X * .0061 - y * .0047 + 2) + (R() - .5) * .22, back = R() < .3, l = len * (.7 + .6 * R()); L.strokes.push([X + (back ? l * .8 : 0), y, a + (back ? Math.PI : 0), l, w0 * (.75 + .6 * R()), R() * 60, (R() - .5) * w0 * 1.7, 0, 0, (R() - .5) * .8, 1, 0]); } }
      for (let i = L.strokes.length - 1, R = rnd(5); i > 0; i--) { const k = Math.max(0, i - Math.floor(R() * 14)); [L.strokes[i], L.strokes[k]] = [L.strokes[k], L.strokes[i]]; }      // no row lies wholly on top of another
    }
    /* ------------ building tiles ------------ */
    drop(L) { const gl = this.gl; L.tiles.forEach(t => { gl.deleteTexture(t.A); gl.deleteTexture(t.B); gl.deleteFramebuffer(t.fb); gl.deleteRenderbuffer(t.z); }); L.tiles.clear(); }
    adopt(old, L) {                                                              // keep tiles whose contents did not change
      if (!old) return L; L.ropes.forEach(r => { const o = old.ropes.find(x => x.e === r.e); if (o && !r.fixed && o.on) r.on = Math.min(r.segs.length, o.on >= o.segs.length ? r.segs.length : o.on); });
      old.tiles.forEach((t, k) => { if (this.key(L, k) === t.key) L.tiles.set(k, t), old.tiles.delete(k); }); this.drop(old); return L;
    }
    span(L, k) { const y0 = k * TH - G; return [y0, y0 + TH + 2 * G + (L.ground.length ? this.geo.bow * 2 + 20 : 0)]; }
    key(L, k) { const [a, b] = this.span(L, k), hit = o => o.y < b + 130 && o.y + o.h > a - 130; return JSON.stringify([L.ground.map(g => [g.y, g.c1]), L.slabs.filter(hit).map(s => [s.x, s.y, s.w, s.h, s.css, s.c2, s.kind, s.img?.src]), L.words.filter(o => o.y > a - 40 && o.y < b + 40).map(o => [o.x, o.y, o.t, o.col, o.font, o.u]), L.ropes.map(r => r.segs.length && r.segs[0][1] < b + 300 && r.segs.at(-1)[1] > a - 300 ? [r.segs.length, r.segs[0][0], r.segs[0][1], r.col] : 0)]); }
    use(p) { this.gl.useProgram(p.p); return p.u; }
    quadOnly() { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); for (let i = 1; i < 5; i++) gl.disableVertexAttribArray(i); }
    many(rows, n) { const gl = this.gl; if (!rows.length) return; const f = new Float32Array(rows.length * n * 4); rows.forEach((r, i) => f.set(r, i * n * 4)); gl.bindBuffer(gl.ARRAY_BUFFER, this.inst); gl.bufferData(gl.ARRAY_BUFFER, f, gl.STREAM_DRAW); for (let i = 0; i < n; i++) { gl.enableVertexAttribArray(i + 1); gl.vertexAttribPointer(i + 1, 4, gl.FLOAT, false, n * 16, i * 16); gl.vertexAttribDivisor(i + 1, 1); } gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, rows.length); }
    bind(t) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.viewport(0, 0, t.pw, t.ph); }
    pic(img) { let t = this.pics.get(img.src); if (t) return t; const gl = this.gl; t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); this.pics.set(img.src, t); return t; }
    build(L, k) {
      const gl = this.gl, s = this.s, [y0, y1] = this.span(L, k), pw = Math.round(this.w * s), ph = Math.round((y1 - y0) * s), t = { k, pw, ph, y0, y1, key: this.key(L, k) };
      t.A = this.tex(gl.RGBA16F, pw, ph, gl.HALF_FLOAT, true); t.B = this.tex(gl.RGBA8, pw, ph, gl.UNSIGNED_BYTE); t.fb = gl.createFramebuffer(); t.z = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, t.z); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, pw, ph);
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.A, 0); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, t.B, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.z); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
      gl.viewport(0, 0, pw, ph); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.clearDepth(0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); const view = [0, y0, this.w, y1 - y0];
      const hit = (o, m = 0) => o.y - m < y1 && o.y + o.h + m > y0, G = L.ground.filter((g, i) => g.y < y1 + 80 && (L.ground[i + 1]?.y ?? 1e9) > y0 - 80).slice(0, 16), flat = k => { const f = new Float32Array(48); G.forEach((g, i) => f.set(g[k], i * 3)); return f; }, P1 = flat('c1'), P2 = flat('c2'), PS = new Float32Array(32); G.forEach((g, i) => PS.set([g.y, g.w], i * 2));
      const over = () => { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); }, sheet = p => { const u = this.use(p); gl.uniform4f(u.view, ...view); gl.uniform3fv(u.pc, P1); gl.uniform3fv(u.pd, P2); gl.uniform2fv(u.ps, PS); gl.uniform1i(u.pn, G.length); return u; };
      if (G.length) { this.quadOnly(); const u = sheet(this.P.ground); gl.uniform4f(u.box, 0, y0, this.w, y1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); const rows = L.strokes.filter(r => r[1] > y0 - 260 && r[1] < y1 + 260); if (rows.length) { over(); sheet(this.P.stroke); this.many(rows, 3); gl.disable(gl.BLEND); } }
      if (G.length) { const on = L.words.filter(o => o.y > y0 - 60 && o.y - o.h < y1 + 60).map(o => [o.x, o.y - o.h * .62, o.w, o.h * .72, 0, 0, 0, .8]); if (on.length) { this.quadOnly(); over(); sheet(this.P.calm); this.many(on, 2); gl.disable(gl.BLEND); } }
      this.quadOnly(); for (const b of L.slabs) if (hit(b, 34)) { if (b.kind === 5) { if (!b.img) continue; gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA); } else if (G.length) over(); const u = sheet(this.P.slab); gl.uniform1f(u.hard, G.length ? 0 : 1); { const m = b.kind === 5 ? 0 : 32; gl.uniform4f(u.box, b.x - m, Math.max(y0, b.y - m), b.x + b.w + m, Math.min(y1, b.y + b.h + m)); } gl.uniform4f(u.r, b.x, b.y, b.w, b.h); gl.uniform1f(u.rad, b.r); gl.uniform1f(u.lift, b.lift); gl.uniform1f(u.kind, b.kind); gl.uniform1f(u.base, b.base); gl.uniform1f(u.seed, (b.x * 7 + b.y * 3) % 50); gl.uniform3f(u.c1, ...b.c); gl.uniform3f(u.c2, ...(b.c2 || b.c)); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.inkt); gl.uniform1i(u.pic, 0); if (b.img) { gl.activeTexture(gl.TEXTURE0); const x = this.pic(b.img); gl.useProgram(this.P.slab.p); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u.pic, 0); const ia = b.img.naturalWidth / b.img.naturalHeight, ba = b.w / b.h; gl.uniform4f(u.crop, ...(ia > ba ? [(1 - ba / ia) / 2, 0, ba / ia, 1] : [0, (1 - ia / ba) / 2, 1, ia / ba])); } gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); }
      for (const r of L.ropes) this.pipe(t, r, 0, r.on, view);
      const W = L.words.filter(o => o.y > y0 - 30 && o.y - o.h < y1 + 10); if (W.length) { const c = this.ink, x = this.inkx; if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; } else { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, pw, ph); } x.setTransform(s, 0, 0, s, 0, -y0 * s); x.fontKerning = 'normal';
        for (const o of W) { x.font = o.font; x.fillStyle = o.col; if (o.clip) { x.save(); x.beginPath(); x.rect(...o.clip); x.clip(); } x.fillText(o.t, o.x, o.y); if (o.u) x.fillRect(o.x - 1, o.y + 6, o.w + 5, 2.4); if (o.clip) x.restore(); } gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.inkt); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        this.quadOnly(); const u = this.use(this.P.fine); gl.uniform4f(u.box, 0, y0, this.w, y1); gl.uniform4f(u.view, ...view); gl.uniform1i(u.txt, 0); gl.uniform2f(u.px, 1 / pw, 1 / ph); gl.uniform1f(u.s, s); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); }
      gl.bindTexture(gl.TEXTURE_2D, t.A); gl.generateMipmap(gl.TEXTURE_2D); L.tiles.set(k, t); return t;
    }
    pipe(t, r, a, b, view) { const gl = this.gl, rows = r.segs.slice(a, b).filter(s => Math.min(s[1], s[3]) - 40 < t.y1 && Math.max(s[1], s[3]) + 40 > t.y0); if (!rows.length) return false; gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.GREATER); this.quadOnly(); const u = this.use(this.P.rope); gl.uniform4f(u.view, ...view); this.many(rows, 4); gl.disable(gl.DEPTH_TEST); return true; }
    more(L, r, n) {                                                              // squeeze out a little more of a line of lettering
      const from = r.on; r.on = Math.min(r.segs.length, n); if (r.on <= from) return; const gl = this.gl; L.tiles.forEach(t => { this.bind(t); if (this.pipe(t, r, from, r.on, [0, t.y0, this.w, t.y1 - t.y0])) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.A); gl.generateMipmap(gl.TEXTURE_2D); } }); this.dirty = true;
    }
    /* ------------ lighting it ------------ */
    layer(L, sy, wipe) {
      const gl = this.gl, k0 = L.fixed ? 0 : Math.max(0, Math.floor(sy / TH)), k1 = L.fixed ? Math.floor(L.h / TH) : Math.floor((sy + this.h - 1) / TH); const T = []; for (let k = k0; k <= k1; k++) T.push(L.tiles.get(k) || this.build(L, k));
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.quadOnly(); const u = this.use(this.P.lit); gl.uniform1i(u.H, 0); gl.uniform1i(u.C, 1); gl.uniform1i(u.D, 2); gl.uniform2f(u.scr, this.w, this.h); gl.uniform3f(u.lamp, this.lamp[0], this.lamp[1], Math.max(420, this.w * .5)); gl.uniform1f(u.off, sy); gl.uniform3f(u.back, ...(L.back || [1, 1, 1]));
      const near = L.ground.filter(t => t.edge !== undefined && t.y < sy + this.h + 60 && t.foot > sy - 120).slice(0, 10), tr = new Float32Array(40), tw = new Float32Array(40); near.forEach((t, i) => { tr.set([t.y, t.edge, t.foot, t.board ? 1 : 0], i * 4); tw.set([t.half, this.geo.bow, t.board ? 7 : this.geo.corner, t.above], i * 4); }); gl.uniform4fv(u.tr, tr); gl.uniform4fv(u.tw, tw); gl.uniform1i(u.tn, near.length);
      const hot = this.hot && this.hot.fixed === !!L.fixed ? this.hot : null; gl.uniform1f(u.hotk, hot ? this.hotk : 0); if (hot) gl.uniform4f(u.hot, hot.x, hot.y - (L.fixed ? 0 : sy), hot.w, hot.h);
      gl.uniform4f(u.wipe, ...(wipe ? [wipe.lane, wipe.t, wipe.dir, 1] : [0, 0, 1, 0])); gl.uniform1f(u.lanes, wipe?.lanes || 1); gl.uniform3f(u.wipeC, ...(wipe?.c || [1, 1, 1])); gl.uniform1f(u.dent, this.dents && !L.fixed && !wipe ? 1 : 0); if (this.dents) { gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.dents.now); }
      for (const t of T) { const a = Math.max(0, t.k * TH - sy), b = Math.min(this.h, (t.k + 1) * TH - sy), H = t.y1 - t.y0; gl.uniform4f(u.at, 0, a, this.w, b); gl.uniform2f(u.tile, t.y0, H); gl.uniform2f(u.one, 1 / this.w, 1 / H); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.A); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.B); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
      gl.activeTexture(gl.TEXTURE0); gl.disable(gl.BLEND);
      if (!L.fixed) for (const k of L.tiles.keys()) if (k < k0 - 1 || k > k1 + 1) { const t = L.tiles.get(k); gl.deleteTexture(t.A); gl.deleteTexture(t.B); gl.deleteFramebuffer(t.fb); gl.deleteRenderbuffer(t.z); L.tiles.delete(k); }
      return [k0, k1];
    }
    ahead(L, sy) { const k = Math.floor((sy + this.h - 1) / TH) + 1, j = Math.floor(sy / TH) - 1; for (const n of [k, j]) if (n >= 0 && n * TH < L.h && !L.tiles.has(n)) { this.build(L, n); return true; } return false; }
    finger(a, b, k, dy) {                                                         // a: from, b: to, on screen
      const gl = this.gl, w = Math.ceil(this.w / 3), h = Math.ceil(this.h / 3); if (!this.dents) { if (!k) return; const m = () => { const t = this.tex(gl.RGBA16F, w, h, gl.HALF_FLOAT), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); return [t, f]; }; const x = m(), y = m(); this.dents = { now: x[0], fn: x[1], nxt: y[0], fx: y[1], w, h, life: 0 }; }
      const d = this.dents; if (k) d.life = 300; else if (--d.life < 0) { gl.deleteTexture(d.now); gl.deleteTexture(d.nxt); gl.deleteFramebuffer(d.fn); gl.deleteFramebuffer(d.fx); this.dents = null; return; }
      gl.bindFramebuffer(gl.FRAMEBUFFER, d.fx); gl.viewport(0, 0, d.w, d.h); this.quadOnly(); const u = this.use(this.P.dent); gl.uniform4f(u.box, 0, 0, this.w, this.h); gl.uniform4f(u.view, 0, 0, this.w, this.h); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, d.now); gl.uniform1i(u.was, 0); gl.uniform2f(u.a, ...a); gl.uniform2f(u.b, ...b); gl.uniform2f(u.scr, this.w, this.h); gl.uniform2f(u.shift, 0, dy); gl.uniform1f(u.k, k); gl.uniform1f(u.fadeby, .984); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); [d.now, d.nxt, d.fn, d.fx] = [d.nxt, d.now, d.fx, d.fn]; this.dirty = true;
    }
    clear() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
  }
  CC.Icing = Icing;
})();
