/* icing.js: the whole page is one sheet of icing, drawn live.
   The HTML underneath stays real (links, headings, fields). This file reads where everything sits and builds it
   into a height map: buttercream strokes, rolled fondant, sponge, ganache, cut-out buttons, and lettering piped along nozzle paths.
   One lamp lights the lot, so letters throw shadows on the strokes beside them.
   Mark-up it understands:
     <section data-ice="cream|fondant|quilt|sponge|ganache" data-c="#light,#deep">   the ground
       data-cut="scallop"                                                       fondant only: the top edge is cut in scallops with eyelets, and lies over the section above
       data-trim="pearls|shells|rope|ruffle:#colour"                            what is piped or laid along the join with the section above
     data-slab="button|panel|plaque|field|bar" data-c="#colour"                 a fondant cut-out (stitched, scalloped, or scalloped small), or something pressed in
     data-slab="cake"                                                           an <img> of a rendered cake, standing on the page with its own light and shadow
     data-rope="#colour"                                                       a piped shell border round the element
     class="piped" data-c="#colour"                                            piped lettering; any other text is fine line icing */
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
  const F_GROUND = HEAD + NOISE + OUT + `in vec2 p;uniform vec3 c1,c2;uniform float top,bot,kind,first,seed,cut;
  void main(){ vec2 s=p+seed*91.; float wob=fbm(vec2(s.x*.012,seed))*16.+n2(vec2(s.x*.06,seed+4.))*4.; float e=p.y-top-wob; bool fon=(kind>.5&&kind<1.5)||kind>3.5;
    if(fon&&first<.5){ e=p.y-top-2.5*n2(vec2(s.x*.012,seed)); if(cut>.5){ float W=46.,qx=(fract(p.x/W)-.5)*W; e=max(e,25.-length(vec2(qx,p.y-top))); e=min(e,length(vec2(qx,p.y-top+9.))-5.2); e=min(e,length(vec2(abs(qx)-9.5,p.y-top-3.))-2.6); } }
    if(first<.5&&(fon||kind<2.5)&&e<0.)discard; float lip=first>.5?1.:clamp(e/(fon?6.:9.),0.,1.); lip=sqrt(1.-(1.-lip)*(1.-lip));
    float h,g=.25,soft=.5; vec3 c;
    if(kind<.5){ h=2.+1.5*fbm(s*.01); c=mix(c1,c2,.35+.3*fbm(s*.006)); }
    else if(kind<1.5){ h=5.+1.3*fbm(s*.0045)+.10*n2(s*.035)+.035*n2(s*.5)+(first>.5?0.:8.*exp(-max(e,0.)/70.)); c=mix(c1,c2,.22+.30*fbm(s*.003)); g=.52; soft=.8; }
    else if(kind<2.5){ vec2 w=vec2(fbm(s*.021),fbm(s*.021+31.))*22.; vec2 a=cell((s+w)*.045),b=cell((s+w*.6)*.105+3.),d=cell(s*.24+9.); float big=smoothstep(.62,.18,a.x)*step(.3,a.y), mid=smoothstep(.66,.2,b.x), sm=smoothstep(.7,.2,d.x), patchy=fbm(s*.011);
      h=6.-big*3.6-mid*1.7*(.7+.5*patchy)-sm*.75+1.3*fbm(s*.05)+.55*fbm(s*.33); c=mix(c1,c2,clamp(.16+big*.42+mid*.22+sm*.10+.34*patchy+.10*n2(s*.6),0.,1.)); g=.02; soft=.95; }
    else if(kind>3.5){ vec2 u=vec2(p.x+p.y-top,p.x-p.y+top)/118.; vec2 f=abs(fract(u)-.5); float m=min(.5-f.x,.5-f.y); m=min(m,.5); float puff=1.-pow(1.-clamp(m*2.6,0.,1.),2.4); h=4.+8.5*puff-1.6*exp(-pow(m*118./2.2,2.))+.8*fbm(s*.006)+(first>.5?0.:7.*exp(-max(e,0.)/60.)); c=mix(c1,c2,.55-.40*puff+.2*fbm(s*.003)); g=.55; soft=.8; }
    else { float d=(bot-6.+7.*n2(vec2(s.x*.013,seed)))-p.y; d=-d; for(int k=0;k<2;k++){ float w=k==0?104.:151.; float id0=floor(s.x/w); for(int m=-1;m<2;m++){ float id=id0+float(m); float q=h2(vec2(id,seed+float(k)*7.)), cx=(id+.5+.5*(h2(vec2(id,3.+float(k)))-.5))*w, R=8.+9.*h2(vec2(id,9.+float(k))), L=(k==0?18.:38.)+66.*q*q; vec2 e=vec2(s.x-cx+2.*n2(vec2(p.y*.03,id)),p.y-(bot-10.)); float yy=clamp(e.y,0.,L); float rr=R*(.80+.32*smoothstep(L*.35,L,yy)); float cap=length(vec2(e.x,e.y-yy))-rr; float kk=17.; float hh=clamp(.5+.5*(cap-d)/kk,0.,1.); d=mix(cap,d,hh)-kk*hh*(1.-hh); } }
      if(d>0.||e<-6.)discard; float k=clamp(-d/15.,0.,1.); h=3.+9.*sqrt(1.-(1.-k)*(1.-k))+2.2*fbm(s*.0045)+1.1*fbm(vec2(s.x*.012,s.y*.004)); lip=1.; c=mix(c1,c2,.4+.4*fbm(s*.004)); g=.95; soft=.25; }
    A=vec4(h*lip,g,soft,1.);B=vec4(c,1.); }`;
  // a pull of the palette knife
  const V_STROKE = `#version 300 es
  in vec2 q;in vec4 i0,i1,i2;uniform vec4 view;out vec2 t;out float yy;flat out vec4 a,b,c;void main(){a=i0;b=i1;c=i2;float L=i0.w,w=i1.x*1.25;vec2 l=vec2(mix(-w*.35,L+w*.35,q.x),mix(-w*1.5,w*1.5,q.y));t=l;float cs=cos(i0.z),sn=sin(i0.z);vec2 p=i0.xy+vec2(cs*l.x-sn*l.y,sn*l.x+cs*l.y);yy=p.y;vec2 z=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_STROKE = HEAD + NOISE + OUT + `in vec2 t;in float yy;flat in vec4 a,b,c;uniform vec3 c1[8],c2[8];uniform float roof;
  void main(){ if(c.w<.5&&yy<roof)discard; float L=a.w,w=b.x,sd=b.y,bow=b.z; float u=t.x,k=u/L; float side=t.y-bow*(k-.5)*(k-.5)*4.; w*=1.+.07*n2(vec2(u*.013,sd))+.03*n2(vec2(u*.06,sd+side*.001)); float v=side/w,av=abs(v); if(av>1.)discard;
    float start=u+4.*n2(vec2(v*1.4,sd))+1.2*n2(vec2(v*7.,sd))+w*.30*v*v; if(start<0.)discard; float dry=smoothstep(.55,1.02,k); float br=n2(vec2(v*9.,u*.006+sd))*.6+n2(vec2(v*27.,u*.01+sd*2.))*.4; if(dry*1.15+br*.6*dry>1.02||u>L+w*.2*br)discard;
    float s=.55*n2(vec2(v*3.2+sd,u*.006))+.30*n2(vec2(v*10.+sd,u*.009+7.))+.16*n2(vec2(v*28.,u*.016+3.+sd)); float ed=exp(-pow((av-.93)/.055,2.))*(.65+.5*n2(vec2(u*.02,sd+sign(v)*5.)));
    float e=min((1.-av)*w,start); float lip=sqrt(1.-pow(1.-clamp(e/5.,0.,1.),2.)); float T=(1.-.55*dry)*(2.6+1.0*v)+2.3*s*(.75+.5*dry)+2.4*ed+1.8*exp(-pow((start-5.)/5.,2.));
    int j=int(c.x); vec3 col=mix(c1[j],c2[j],clamp(.35+.55*s+c.y,0.,1.)); A=vec4(2.+lip*max(T,.4)*c.z,.32,.5,1.);B=vec4(col,1.); }`;
  // raised or pressed shapes
  const F_SLAB = HEAD + NOISE + OUT + `in vec2 p;uniform vec4 r;uniform float rad,lift,kind,seed;uniform vec3 c1;uniform sampler2D pic;uniform vec4 crop;
  float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
  // how far round the edge we are, measured so the pattern always closes
  vec2 rim(vec2 l,vec2 b,float r){ vec2 m=abs(l),a=b-r; float arc=r*1.5708,Q=a.x+arc+a.y,u; if(m.x>a.x&&m.y>a.y)u=a.x+atan(m.x-a.x,m.y-a.y)*r; else if(b.y-m.y<b.x-m.x)u=min(m.x,a.x); else u=a.x+arc+a.y-min(m.y,a.y); return vec2(u,Q); }
  void main(){ vec2 c=r.xy+r.zw*.5,l=p-c,s=p+seed*17.; float h,g=.55,soft=.75; vec3 col=c1;
    if(kind>4.5&&kind<5.5){ vec4 t=texture(pic,crop.xy+(p-r.xy)/r.zw*crop.zw); if(t.a<.004)discard; A=vec4(0.); B=t; return; }
    if(kind>6.5){ float fold=0.,yb=0.; int k=0; for(;k<3;k++){ float q=float(k); fold=sin(p.x*.062+q*2.1+2.6*n2(vec2(p.x*.011,q+seed))); yb=r.y+30.+q*21.+4.5*fold+3.*n2(vec2(p.x*.045,q*7.+seed)); if(p.y<yb)break; } if(k>2)discard;
      float e=yb-p.y,t=clamp(1.-e/34.,0.,1.),lp=clamp(e/3.5,0.,1.); h=5.+(k==0?smoothstep(0.,26.,p.y-r.y):1.)*((2.-float(k))*2.+10.*t*t+4.5*t*fold+1.2*t*sin(p.x*.17+float(k)*4.)); h*=.55+.45*sqrt(1.-(1.-lp)*(1.-lp)); A=vec4(h,.5,.85,1.); B=vec4(c1*(.93+.07*t),1.); return; }
    float w=kind<.5?.3:kind<2.5?.15:0.; float d=sd(l,r.zw*.5,rad)+w*(fbm(s*.028)*1.6+.4*n2(s*.11)); vec2 q=rim(l,r.zw*.5,rad); bool plq=(kind>.5&&kind<1.5)||kind>5.5;
    if(plq){ float T=kind>5.5?19.:31.,n=max(1.,floor(q.y/T+.5)); T=q.y/n; d+=(kind>5.5?4.5:7.5)*(1.-abs(sin(3.14159*q.x/T))); }
    if(kind>3.5&&kind<4.5){ float W=40.,qx=(fract(p.x/W)-.5)*W,yb=r.w*.5-20.; d=l.y-yb; d=min(d,length(vec2(qx,l.y-yb))-21.); d=max(d,4.2-length(vec2(qx,l.y-yb-7.))); d=max(d,2.-length(vec2(abs(qx)-8.5,l.y-yb+3.))); }
    if(d>0.)discard; float E=kind<.5?lift*1.25:plq?8.:kind<2.5?5.:6.,k=clamp(-d/E,0.,1.),dome=sqrt(1.-(1.-k)*(1.-k));
    if(kind<.5){ float T=q.y/max(1.,floor(q.y/9.5+.5)); h=5.+lift*dome+1.6*smoothstep(0.,r.w*.5,-d)+.25*fbm(s*.03)-1.7*exp(-pow((d+8.)/1.25,2.))*smoothstep(-.35,.25,cos(6.28318*q.x/T)); }
    else if(plq){ float D=kind>5.5?9.:19.; h=4.+lift*dome+.7*fbm(s*.007)+.04*n2(s*.5)-1.3*exp(-pow((d+D)/1.3,2.))+.7*exp(-pow((d+D+4.)/2.,2.)); col*=1.+.025*fbm(s*.006); }
    else if(kind<2.5){ h=9.-lift*dome+.10*n2(s*.2)+1.3*exp(-pow((d+2.)/2.,2.)); g=.4; }
    else { h=5.+lift*dome+.8*fbm(s*.004)-1.2*exp(-pow((l.y-r.w*.5+30.)/1.2,2.))*smoothstep(-.35,.25,cos(p.x*6.28318/10.)); }
    A=vec4(h,g,soft,1.);B=vec4(col,1.); }`;
  // icing out of a star nozzle. depth keeps whichever coil sits highest
  const V_ROPE = `#version 300 es
  in vec2 q;in vec4 i0,i1,i2,i3;uniform vec4 view;out vec2 p;flat out vec4 a,b,c,d;void main(){a=i0;b=i1;c=i2;d=i3;float r=max(i1.x,i1.y)*1.15+1.;vec2 lo=min(i0.xy,i0.zw)-r,hi=max(i0.xy,i0.zw)+r;p=mix(lo,hi,q);vec2 z=(p-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_ROPE = HEAD + NOISE + OUT + `in vec2 p;flat in vec4 a,b,c,d;
  void main(){ vec2 e=a.zw-a.xy;float L=max(length(e),1e-4);vec2 n=e/L,w=p-a.xy;float t=clamp(dot(w,n)/L,0.,1.);vec2 o=w-e*t;float r=mix(b.x,b.y,t),u=mix(b.z,b.w,t); r*=1.+.028*sin(u*1.1+d.z*3.)+.035*n2(vec2(u*.45,d.z*9.));
    float x=length(o); if(x>r)discard; float v=x/r*sign(n.x*o.y-n.y*o.x+1e-6), th=asin(clamp(v,-1.,1.)); float rib=cos(th*d.y+u*d.x+d.z); float hh=r*(sqrt(max(0.,1.-v*v))*1.02+.155*rib*(1.-v*v*v*v)*step(.5,d.y));
    float h=c.w+hh; A=vec4(h,.42,.62,1.); vec3 col=vec3(c.rgb)*(1.+.03*rib); B=vec4(col,1.); gl_FragDepth=clamp(h/90.,0.,1.); }`;
  // the ground is smoothed over with the flat of the knife wherever small writing goes
  const V_CALM = `#version 300 es
  in vec2 q;in vec4 i0,i1;uniform vec4 view;out vec2 l;flat out vec4 a,b;void main(){a=i0;b=i1;vec2 e=i0.zw*.5+22.;l=mix(-e,e,q);vec2 z=(i0.xy+i0.zw*.5+l-view.xy)/view.zw*2.-1.;gl_Position=vec4(z,0,1);}`;
  const F_CALM = HEAD + OUT + `in vec2 l;flat in vec4 a,b;void main(){ vec2 q=abs(l)-a.zw*.5+4.; float d=length(max(q,0.))+min(max(q.x,q.y),0.); float k=smoothstep(24.,2.,d)*b.a; A=vec4(4.4,.3,.5,k); B=vec4(b.rgb,k*.62); }`;
  // fine lettering: a thin bead of line icing from the 2D drawing of the text
  const F_FINE = HEAD + OUT + `in vec2 p;uniform vec4 box;uniform sampler2D txt;uniform vec2 px;uniform float s;
  void main(){ vec2 uv=(p-box.xy)/(box.zw-box.xy); vec4 c=texture(txt,uv); float b=c.a*.28; for(int i=0;i<8;i++){float a=float(i)*.785;b+=texture(txt,uv+vec2(cos(a),sin(a))*px*s*.75).a*.06;b+=texture(txt,uv+vec2(cos(a+.39),sin(a+.39))*px*s*1.5).a*.03;}
    if(b<.004)discard; A=vec4(b*b*(3.-2.*b)*2.3,0.,0.,0.); B=vec4(c.rgb,c.a); }`;
  const V_LIT = `#version 300 es
  in vec2 q;uniform vec4 at;uniform vec2 scr;uniform vec4 part;out vec2 uv,sp;void main(){uv=mix(part.xy,part.zw,q);sp=mix(at.xy,at.zw,q);gl_Position=vec4(sp.x/scr.x*2.-1.,1.-sp.y/scr.y*2.,0,1);}`;
  const F_LIT = HEAD + NOISE + `in vec2 uv,sp;uniform sampler2D H,C,D;uniform vec2 one,scr;uniform vec3 lamp;uniform float fixedLayer,dent;uniform vec4 hot;uniform float hotk;
  uniform vec4 wipe;uniform vec3 wipeC;uniform float lanes; // wipe: lane now, how far along, knife direction, on
  out vec4 o;
  float front(vec2 s){ if(wipe.w<.5)return 1e4; if(wipe.w>1.5)return wipe.y*(scr.y+110.)-40.-s.y+5.*n2(vec2(s.x*.008,3.)); float lh=scr.y/lanes; float y=s.y+14.*n2(vec2(s.x*.006,3.)); float ln=clamp(floor(y/lh),0.,lanes-1.); if(ln<wipe.x)return 1e4; if(ln>wipe.x)return -1e4; float x=wipe.z>0.?s.x:scr.x-s.x; float yy=(y/lh-ln-.5)*2.; return wipe.y*(scr.x+lh*1.4)-lh*.35-x-yy*lh*.08*wipe.z; }
  float roll(float f){ return f<0.&&f>-46.?sqrt(max(0.,1.-pow((f+23.)/23.,2.)))*21.:0.; }
  float ht(vec2 d){ float h=texture(H,uv+d*one).r; if(dent>.5) h+=texture(D,vec2((sp.x+d.x)/scr.x,(sp.y+d.y)/scr.y)).r; if(wipe.w>.5){ float f=front(sp+d); h+=roll(f)*(1.+.25*n2((sp+d)*.05)); h+=exp(-pow((f-6.)/7.,2.))*4.; } return h; }
  void main(){ vec4 a=texture(H,uv); float f=front(sp); float rl=roll(f); if(wipe.w>.5&&f<-46.){ float s=.42*smoothstep(-86.,-46.,f); o=vec4(vec3(.10,.03,.04)*s,s); return; }
    vec3 toL=lamp-vec3(sp,0.); vec3 L=normalize(vec3(toL.xy,lamp.z)); vec2 tl=normalize(toL.xy+1e-3);
    if(a.a<.5&&rl<=0.){ float s=0.; for(int i=1;i<7;i++){ float t=float(i)*3.4; s=max(s,texture(H,uv+tl*t*one).a*(1.-float(i)/9.)); } o=vec4(vec3(.09,.03,.05)*s*.42,s*.42); return; }
    float h=ht(vec2(0)); vec2 g=vec2(ht(vec2(.8,0))-ht(vec2(-.8,0)),ht(vec2(0,.8))-ht(vec2(0,-.8)))/1.6; vec3 N=normalize(vec3(-g*.95,1.));
    float b1=textureLod(H,uv,3.2).r,b2=textureLod(H,uv,5.).r; float ao=clamp(1.-max(0.,b1-a.r)*.085-max(0.,b2-a.r)*.04,.42,1.); float bulge=clamp((a.r-b1)*.05,0.,.16);
    float sh=0.; float jit=h2(sp)*.7; for(int i=1;i<9;i++){ float t=(float(i)+jit-.35)*(1.1+float(i)*.42); float z=ht(tl*t); sh=max(sh,smoothstep(0.,1.6+t*.14,z-h-t*.60)); }
    vec4 paint=texture(C,uv); vec3 alb=paint.rgb; if(rl>0.) alb=mix(alb,wipeC,.8); alb=pow(alb,vec3(2.2)); float soft=a.b, gl=a.g;
    float nl=dot(N,L); vec3 wrap=vec3(.34,.20,.13)*soft; vec3 dif=clamp((vec3(nl)+wrap)/(1.+wrap),0.,1.)*(1.-sh*vec3(.66,.74,.78)); vec3 bounce=pow(alb,vec3(1.35))*.20*(1.-ao+.15);
    float far=1./(1.+dot(toL.xy,toL.xy)/(scr.x*scr.x+scr.y*scr.y)*1.15);
    vec3 col=alb*(vec3(.36,.35,.385)*ao+dif*vec3(1.13,1.05,.93)*far*(1.+bulge))+bounce;
    vec3 V=vec3(0,0,1),Hf=normalize(L+V); float nh=max(dot(N,Hf),0.),fr=.04+.5*pow(1.-max(N.z,0.),4.); float sp1=pow(nh,mix(14.,70.,gl))*mix(.05,.30,gl); vec3 R=reflect(-V,N); float gg=smoothstep(.75,1.,gl); float win=(smoothstep(.0,.09,.17-abs(R.x+.40))*smoothstep(0.,.09,.24-abs(R.y+.34))+.35*smoothstep(0.,.3,.4-abs(R.y-.5))*smoothstep(0.,.3,R.x+.2))*gg; sp1*=mix(1.,.35,gg);
    col+=(sp1+win*.42)*(1.-sh)*vec3(1.,.97,.92)*far+fr*.10*gl;
    if(hotk>0.){ vec2 hc=hot.xy+hot.zw*.5; vec2 q=abs(sp-hc)-hot.zw*.5; float in_=1.-smoothstep(-2.,1.,max(q.x,q.y)); col*=1.+.14*in_*hotk; }
    col=mix(col,.74+.26*(1.-exp(-(max(col,.74)-.74)/.26)),step(.74,col)); o=vec4(mix(paint.rgb,pow(max(col,0.),vec3(1./2.2)),max(smoothstep(.02,.34,paint.a),step(.001,rl))),1.); }`;
  // finger marks: pushed in under the pointer, slowly closing again
  const F_DENT = HEAD + `in vec2 p;uniform vec4 box;uniform sampler2D was;uniform vec2 a,b,scr,shift;uniform float k,fadeby;out vec4 o;
  void main(){ float v=texture(was,(p+shift)/scr).r*fadeby; vec2 e=b-a,w=p-a; float t=clamp(dot(w,e)/max(dot(e,e),1e-3),0.,1.); float d=length(w-e*t); float r=17.; float g=-3.4*exp(-pow(d/r,4.))+1.5*exp(-pow((d-r*1.32)/5.,2.)); if(k>0.) v=d<r*1.05?min(v,g*k):mix(v,max(v,g*k),smoothstep(r*2.2,r*1.2,d)); o=vec4(abs(v)<.02?0.:v,0,0,1); }`;

  const hex = c => { const m = /^#(\w\w)(\w\w)(\w\w)/.exec(c); return m ? m.slice(1).map(x => parseInt(x, 16) / 255) : [1, 1, 1]; };
  const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const KIND = { cream: 0, fondant: 1, sponge: 2, ganache: 3, quilt: 4 }, SLAB = { button: 0, panel: 1, field: 2, bar: 4, cake: 5, plaque: 6, ruffle: 7 };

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
      const wide = w !== this.w || s !== this.s; this.w = w; this.h = h; this.s = s; this.cv.width = Math.round(w * s); this.cv.height = Math.round(h * s); this.cv.style.width = w + 'px'; this.cv.style.height = h + 'px'; if (wide) this.layers.forEach(l => this.drop(l)); this.dents = null; this.dirty = true; return wide;
    }
    /* ------------ reading the page ------------ */
    read(root, fixed) {
      const oy = fixed ? 0 : scrollY, L = { fixed, ground: [], slabs: [], words: [], ropes: [], tiles: new Map(), root }, box = e => { const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + oy, w: r.width, h: r.height }; }, vis = e => e.checkVisibility ? e.checkVisibility({ visibilityProperty: true }) : e.offsetParent;
      let n = 0; for (const e of root.querySelectorAll('[data-ice]')) { const b = box(e), [a, c = a] = e.dataset.c.split(','); const up = L.ground.at(-1)?.kind === 3 ? 46 : 0; if (b.h) L.ground.push({ ...b, y: b.y - up, h: b.h + up, kind: KIND[e.dataset.ice], c1: hex(a), c2: hex(c), a: +(e.dataset.amp || 1), i: n++, cut: e.dataset.cut ? 1 : 0, trim: e.dataset.trim }); }
      const lifts = []; for (const e of [...(root.matches('[data-slab]') ? [root] : []), ...root.querySelectorAll('[data-slab]')]) { if (!vis(e)) continue; const b = box(e); if (!b.w) continue; const kind = SLAB[e.dataset.slab], on = e.dataset.on && e.closest('.choice')?.querySelector('input').checked && e.dataset.on; const c = on || e.dataset.c || '#fff8ea'; let img = null; if (kind === 5) { img = e.tagName === 'IMG' ? e : e.querySelector('img'); if (!img?.complete || !img.naturalWidth) img = null; }
        const lift = +(e.dataset.lift || [9, 7, 4, 3, 8, 0, 6][kind]), o = { ...b, kind, c: hex(c), css: c, img, lift, r: kind === 0 ? Math.min(b.h / 2, 26) : kind === 1 ? 26 : kind === 2 ? 13 : kind === 6 ? 16 : 6 }; L.slabs.push(o); if (kind !== 5) lifts.push([e, kind === 2 ? 5 : 5 + lift]); }
      const base = e => { for (let k = lifts.length - 1; k >= 0; k--) if (lifts[k][0].contains(e)) return lifts[k][1]; return 5; };
      const rg = document.createRange(), M = this.inkx;
      for (const e of root.querySelectorAll('.piped')) {
        if (!vis(e)) continue; const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), col = hex(e.dataset.c || '#fff8ea'), b0 = base(e), rope = { e, from: 0, segs: [], col }; M.font = `${fs}px Pacifico`; const m = M.measureText('x'), asc = m.fontBoundingBoxAscent; let u = 0;
        const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let t; while (t = w.nextNode()) for (let i = 0; i < t.data.length; i++) {
          const g = CC.GLYPHS[t.data[i]]; if (!g || !g.s.length) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const r = rg.getBoundingClientRect(), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, x = r.left, y = r.top + oy + (r.height - ch) / 2 + asc, k = fs / 1000, fat = +(e.dataset.fat || 1);
          g.s.forEach((s, si) => { let last = null; s.forEach((p, j) => { const q = [x + p[0] * k, y - p[1] * k, Math.max(.9, p[2] * k * fat)]; if (j === 0) q[2] *= s.length > 1 ? .92 : 1.15; if (last) { const d = Math.hypot(q[0] - last[0], q[1] - last[1]) / ((q[2] + last[2]) / 2); rope.segs.push([last[0], last[1], q[0], q[1], last[2], q[2], u, u + d, ...col, b0 + si * .35, .3, fs > 52 ? 7 : 0, 0, 0]); u += d; } else if (s.length === 1) rope.segs.push([q[0], q[1], q[0] + .1, q[1], q[2], q[2], u, u, ...col, b0, .5, 0, 0, 0]); last = q; }); });
        }
        rope.on = e.dataset.done || calm.matches ? rope.segs.length : 0; L.ropes.push(rope);
      }
      for (const e of root.querySelectorAll('[data-rope]')) {
        if (!vis(e)) continue; const b = box(e), col = hex(e.dataset.rope), R = +(e.dataset.r || 7), segs = [], step = R * 1.75, b0 = 5; const P = 2 * (b.w + b.h), n = Math.round(P / step), at = d => { d = (d % P + P) % P; if (d < b.w) return [b.x + d, b.y]; d -= b.w; if (d < b.h) return [b.x + b.w, b.y + d]; d -= b.h; if (d < b.w) return [b.x + b.w - d, b.y + b.h]; return [b.x, b.y + b.h - (d - b.w)]; };
        for (let i = 0; i < n; i++) { const d0 = i / n * P, j = Math.sin(i * 12.9) * .06 + 1; for (let k = 0; k < 4; k++) { const f = k / 4, f2 = (k + 1) / 4, a = at(d0 + f * step * 1.35), c = at(d0 + f2 * step * 1.35), rr = x => R * j * (.62 + .5 * Math.sin(Math.min(1, x * 1.9 + .25) * Math.PI * .5) - .85 * x * x * .9); segs.push([...a, ...c, Math.max(1, rr(f)), Math.max(1, rr(f2)), f * step, f2 * step, ...col, b0, 0, 7, 1.57, 0]); } }
        L.ropes.push({ e, segs, on: segs.length, fixed: true });
      }
      for (const g of L.ground) {                                                // the joins between the sections
        const [kind, css] = (g.trim || '').split(':'), segs = [], y = g.y, col = hex(css), W = this.w, n = Math.ceil(W / 23); if (!g.i && kind) continue;
        if (kind === 'ruffle') { const u = L.ground[g.i - 1]; L.slabs.unshift({ x: 0, y: y - 22, w: W, h: 104, kind: 7, c: u.c1, css: u.c1.join(), lift: 0, r: 0 }); }
        if (kind === 'pearls') for (let i = 0, k = Math.ceil(W / 19); i <= k; i++) { const x = (i + .5) * W / k, R = i % 4 ? 8.2 : 11; segs.push([x, y + 9, x + .1, y + 9, R, R, 0, 0, ...col, 6, 0, 0, 0, 0]); }
        if (kind === 'shells') for (let i = -1; i <= n; i++) for (let k = 0; k < 5; k++) { const f = k / 5, f2 = (k + 1) / 5, R = 15 + Math.sin(i * 12.9), rr = x => Math.max(1.2, R * (.60 + .5 * Math.sin(Math.min(1, x * 1.9 + .25) * Math.PI * .5) - .9 * x * x)); segs.push([i * 23 + f * 33, y + 6 - 5 * Math.sin(f * 3), i * 23 + f2 * 33, y + 6 - 5 * Math.sin(f2 * 3), rr(f), rr(f2), f * 23, f2 * 23, ...col, 5, 0, 7, 1.57, 0]); }
        if (kind === 'rope') for (let i = -1, k = Math.ceil(W / 15); i <= k; i++) segs.push([i * 15 - 5, y + 13, i * 15 + 11, y - 3, 7, 7, 0, 2, ...col, 6, 0, 0, 0, 0]);
        if (segs.length) L.ropes.push({ e: root, segs, on: segs.length, fixed: true, trim: true });
      }
      // everything else is written with a fine nozzle
      const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: t => !t.data.trim() || t.parentElement.closest('.piped,.ck-vh,option,script,style,canvas,[data-plain],textarea') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT }); let t, le, st;
      while (t = w.nextNode()) { const e = t.parentElement; if (e !== le) { le = e; st = vis(e) ? getComputedStyle(e) : null; } if (!st) continue; const font = `${st.fontWeight} ${st.fontSize} ${st.fontFamily}`; M.font = font; const m = M.measureText('x'), ch = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, col = st.getPropertyValue('--ink').trim() || '#3d1a0c';
        for (const x of t.data.matchAll(/\S+/g)) { rg.setStart(t, x.index); rg.setEnd(t, x.index + x[0].length); const r = rg.getClientRects()[0]; if (r && r.width) L.words.push({ x: r.left, y: r.top + oy + (r.height - ch) / 2 + m.fontBoundingBoxAscent, h: r.height, t: x[0], font, col, w: r.width }); } }
      for (const e of root.querySelectorAll('input:not([type=radio]):not([type=range]),textarea,select')) { if (!vis(e) || e.classList.contains('is-live')) continue; const s = getComputedStyle(e), b = box(e), ph = !e.value && e.placeholder, v = e.tagName === 'SELECT' ? e.selectedOptions[0]?.text : e.type === 'date' ? (e.value ? new Date(e.value + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : 'Choose a day') : e.value || ph; if (!v) continue;
        const font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; M.font = font; const lh = parseFloat(s.lineHeight) || 26, pl = parseFloat(s.paddingLeft), pt = parseFloat(s.paddingTop), W = b.w - pl * 2, col = ph || (e.type === 'date' && !e.value) ? '#7b5a47' : '#3d1a0c', rows = []; for (const para of String(v).split('\n')) { let line = ''; for (const wd of e.tagName === 'TEXTAREA' ? para.split(' ') : [para]) { const q = line ? line + ' ' + wd : wd; if (line && M.measureText(q).width > W) { rows.push(line); line = wd; } else line = q; } rows.push(line); }
        rows.forEach((r, i) => { const y = e.tagName === 'TEXTAREA' ? b.y + pt + lh * (i + .72) - e.scrollTop : b.y + b.h / 2 + parseFloat(s.fontSize) * .35; if (y < b.y + b.h && y > b.y) L.words.push({ x: b.x + pl, y, h: lh, t: r, font, col, w: Math.min(W, M.measureText(r).width), clip: [b.x, b.y, b.w, b.h] }); }); }
      this.strokes(L); L.h = fixed ? Math.max(...L.slabs.filter(s => s.kind === 4).map(s => s.y + s.h), 0) + 40 : Math.max(document.documentElement.scrollHeight, this.h); return L;
    }
    strokes(L) {                                                                 // the same section always gets the same strokes
      L.strokes = []; L.ground.forEach((g, i) => { if (g.kind) return; const R = rnd(977 * (i + 3)), w0 = Math.max(34, Math.min(74, this.w * .055)), len = Math.max(210, Math.min(560, this.w * .42)), n = Math.ceil(g.w * g.h / (len * w0 * 2) * 2.5), rows = Math.ceil(g.h / (w0 * 1.1));
        for (let k = 0; k < n; k++) { const f = (k * .61803) % 1, y = g.y + 20 + ((k * .75488) % 1) * (g.h - 10), x = -len * .4 + f * (g.w + len * .5), a = (-.16 + .24 * Math.sin(x * .003 + y * .004 + i) + (R() - .5) * .34) + (R() < .3 ? Math.PI : 0), l = len * (.6 + .7 * R()); L.strokes.push([x, y, a, l, w0 * (.65 + .6 * R()), R() * 60, (R() - .5) * 60, 0, i % 8, (R() - .5) * .35, g.a, 0]); }
        if (i) for (let k = 0, c = Math.ceil(g.w / (len * .55)) + 1; k < c; k++) L.strokes.push([k * len * .55 - len * .3, g.y + 26 + (R() - .5) * 26, (R() - .5) * .16, len * (.9 + .3 * R()), w0 * .62, R() * 60, (R() - .5) * 26, 0, i % 8, (R() - .5) * .3, g.a, 1]); });
    }
    /* ------------ building tiles ------------ */
    drop(L) { const gl = this.gl; L.tiles.forEach(t => { gl.deleteTexture(t.A); gl.deleteTexture(t.B); gl.deleteFramebuffer(t.fb); gl.deleteRenderbuffer(t.z); }); L.tiles.clear(); }
    adopt(old, L) {                                                              // keep tiles whose contents did not change
      if (!old) return L; L.ropes.forEach(r => { const o = old.ropes.find(x => x.e === r.e); if (o && !r.fixed && o.on) r.on = Math.min(r.segs.length, o.on >= o.segs.length ? r.segs.length : o.on); });
      old.tiles.forEach((t, k) => { if (this.key(L, k) === t.key) L.tiles.set(k, t), old.tiles.delete(k); }); this.drop(old); return L;
    }
    span(L, k) { const y0 = k * TH - G; return [y0, y0 + TH + 2 * G]; }
    key(L, k) { const [a, b] = this.span(L, k), hit = o => o.y < b + 130 && o.y + o.h > a - 130; return JSON.stringify([L.ground.filter(hit).map(g => [g.i, g.y, g.h, g.kind, g.c1, g.trim]), L.slabs.filter(hit).map(s => [s.x, s.y, s.w, s.h, s.css, s.kind, s.img?.src]), L.words.filter(o => o.y > a - 40 && o.y < b + 40).map(o => [o.x, o.y, o.t, o.col, o.font]), L.ropes.map(r => r.segs.length && r.segs[0][1] < b + 300 && r.segs.at(-1)[1] > a - 300 ? [r.segs.length, r.segs[0][0], r.segs[0][1], r.col] : 0)]); }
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
      const hit = (o, m = 0) => o.y - m < y1 && o.y + o.h + m > y0, G1 = L.ground.filter(g => hit(g, 130));
      const ground = g => { this.quadOnly(); const u = this.use(this.P.ground); gl.uniform4f(u.box, 0, Math.max(y0, g.y - 34), this.w, Math.min(y1, g.y + g.h + (g.kind === 3 ? 130 : 26))); gl.uniform4f(u.view, ...view); gl.uniform3f(u.c1, ...g.c1); gl.uniform3f(u.c2, ...g.c2); gl.uniform1f(u.top, g.y); gl.uniform1f(u.bot, g.y + g.h); gl.uniform1f(u.kind, g.kind); gl.uniform1f(u.cut, g.cut || 0); gl.uniform1f(u.first, g.i ? 0 : 1); gl.uniform1f(u.seed, g.i + 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        const rows = L.strokes.filter(r => r[8] === g.i % 8 && Math.abs(r[1] - (y0 + y1) / 2) < (y1 - y0) / 2 + r[3] + 90 && r[1] > g.y - 20 && r[1] < g.y + g.h + 20); if (rows.length) { const u = this.use(this.P.stroke); gl.uniform4f(u.view, ...view); const c1 = new Float32Array(24), c2 = new Float32Array(24); c1.set(g.c1, (g.i % 8) * 3); c2.set(g.c2, (g.i % 8) * 3); gl.uniform3fv(u.c1, c1); gl.uniform3fv(u.c2, c2); gl.uniform1f(u.roof, g.i ? g.y + 30 : -1e4); this.many(rows, 3); } };
      G1.filter(g => g.kind !== 3).forEach(ground); G1.filter(g => g.kind === 3).forEach(ground);
      const on = []; for (const o of L.words) { if (o.y < y0 - 50 || o.y - o.h > y1 + 40) continue; const cy = o.y - o.h * .3, g = L.ground.findLast(g => cy > g.y && cy < g.y + g.h); if (!g || g.kind === 1 || g.kind === 3) continue; on.push([o.x, o.y - o.h * .62, o.w, o.h * .72, ...g.c1.map((c, i) => c * .62 + g.c2[i] * .38), g.kind === 2 ? .5 : g.kind === 4 ? .9 : .72, 0, 0, 0, 0]); }
      if (on.length) { this.quadOnly(); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); const u = this.use(this.P.calm); gl.uniform4f(u.view, ...view); this.many(on.map(r => r.slice(0, 8)), 2); gl.disable(gl.BLEND); }
      this.quadOnly(); for (const b of L.slabs) if (hit(b, 14)) { if (b.kind === 5) { if (!b.img) continue; gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA); } const u = this.use(this.P.slab); gl.uniform4f(u.box, b.x - 12, Math.max(y0, b.y - 12), b.x + b.w + 12, Math.min(y1, b.y + b.h + 14)); gl.uniform4f(u.view, ...view); gl.uniform4f(u.r, b.x, b.y, b.w, b.h); gl.uniform1f(u.rad, b.r); gl.uniform1f(u.lift, b.lift); gl.uniform1f(u.kind, b.kind); gl.uniform1f(u.seed, (b.x * 7 + b.y * 3) % 50); gl.uniform3f(u.c1, ...b.c); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.inkt); gl.uniform1i(u.pic, 0); if (b.img) { gl.activeTexture(gl.TEXTURE0); const x = this.pic(b.img); gl.useProgram(this.P.slab.p); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u.pic, 0); const ia = b.img.naturalWidth / b.img.naturalHeight, ba = b.w / b.h; gl.uniform4f(u.crop, ...(ia > ba ? [(1 - ba / ia) / 2, 0, ba / ia, 1] : [0, (1 - ia / ba) / 2, 1, ia / ba])); } gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); }
      for (const r of L.ropes) this.pipe(t, r, 0, r.on, view);
      const W = L.words.filter(o => o.y > y0 - 30 && o.y - o.h < y1 + 10); if (W.length) { const c = this.ink, x = this.inkx; if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; } else { x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, pw, ph); } x.setTransform(s, 0, 0, s, 0, -y0 * s); x.fontKerning = 'normal';
        for (const o of W) { x.font = o.font; x.fillStyle = o.col; if (o.clip) { x.save(); x.beginPath(); x.rect(...o.clip); x.clip(); } x.fillText(o.t, o.x, o.y); if (o.clip) x.restore(); } gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.inkt); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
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
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.quadOnly(); const u = this.use(this.P.lit); gl.uniform1i(u.H, 0); gl.uniform1i(u.C, 1); gl.uniform1i(u.D, 2); gl.uniform2f(u.scr, this.w, this.h); gl.uniform3f(u.lamp, this.lamp[0], this.lamp[1], Math.max(420, this.w * .5)); gl.uniform1f(u.fixedLayer, L.fixed ? 1 : 0);
      const hot = this.hot && this.hot.fixed === !!L.fixed ? this.hot : null; gl.uniform1f(u.hotk, hot ? this.hotk : 0); if (hot) gl.uniform4f(u.hot, hot.x, hot.y - (L.fixed ? 0 : sy), hot.w, hot.h);
      gl.uniform4f(u.wipe, ...(wipe ? [wipe.lane, wipe.t, wipe.dir, wipe.pin ? 2 : 1] : [0, 0, 1, 0])); gl.uniform1f(u.lanes, wipe?.lanes || 1); gl.uniform3f(u.wipeC, ...(wipe?.c || [1, 1, 1])); gl.uniform1f(u.dent, this.dents && !L.fixed && !wipe ? 1 : 0); if (this.dents) { gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.dents.now); }
      for (const t of T) { const a = Math.max(0, t.k * TH - sy), b = Math.min(this.h, (t.k + 1) * TH - sy), H = t.y1 - t.y0; gl.uniform4f(u.at, 0, a, this.w, b); gl.uniform4f(u.part, 0, (a + sy - t.y0) / H, 1, (b + sy - t.y0) / H); gl.uniform2f(u.one, 1 / this.w, 1 / H); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.A); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t.B); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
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
