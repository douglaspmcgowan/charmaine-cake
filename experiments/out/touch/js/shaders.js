// shaders.js: the icing as a material, in page units (one unit is 100 css pixels, y runs down the page).
// The state is one small picture: r is how high the icing now stands above or below where it was laid, g and b how far the icing
// here has been carried, a how much of the old surface has been scraped away.
export const VS = `#version 300 es
in vec2 q;out vec2 v;void main(){v=q*.5+.5;gl_Position=vec4(q,0.,1.);}`
const HEAD = `#version 300 es
precision highp float;precision highp sampler2D;in vec2 v;const vec2 P=vec2(3.9,8.44);uniform float fr;
float sq(float x){return x*x;}
float hash(float n){return fract(sin(n*127.1)*43758.5453);}
float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(hash(i),hash(i+1.),f)*2.-1.;}
float n2(vec2 x){vec2 i=floor(x),f=x-i;f=f*f*(3.-2.*f);float a=i.x+i.y*57.;return mix(mix(hash(a),hash(a+1.),f.x),mix(hash(a+57.),hash(a+58.),f.x),f.y)*2.-1.;}
uniform sampler2D field;
float away(vec2 p){return (texture(field,p/P).r-.5)*2.;}                      // distance from the cake
vec2 out_(vec2 p){float e=.03;vec2 g=vec2(away(p+vec2(e,0.))-away(p-vec2(e,0.)),away(p+vec2(0.,e))-away(p-vec2(0.,e)));return g/max(length(g),1e-4);}
`
export const STEP = HEAD + `out vec4 o;
uniform sampler2D s;uniform vec4 seg,tool,extra;uniform float dt,heal,relax;uniform vec4 lean;
// seg: from, to. tool: half width, depth, pressure (0 when only settling), distance travelled. extra: this stroke's own number, load left, -, -
vec4 S(vec2 p){return texture(s,p/P);}
float ridge(float u,float along,float id){return .55*n2(vec2(u*5.5+id*13.,along*1.1))+.45*n2(vec2(u*12.+id*31.,along*1.7+9.));}
void main(){vec2 p=v*P,c1=P/vec2(textureSize(s,0));vec4 c=S(p);float sd=away(p);vec2 n=out_(p);float foot=texture(field,p/P).g;
 if(tool.z>0.){vec2 a=seg.xy,b=seg.zw,d=b-a;float L=length(d);vec2 dir=L>1e-4?d/L:vec2(0.,1.),side=vec2(-dir.y,dir.x);float k=L>1e-4?clamp(dot(p-a,dir)/L,0.,1.):0.;vec2 near=a+d*k,off=p-near;float w=tool.x,on=tool.z;
  if(fr>.5){
   float run=clamp(dot(p-a,dir)/max(L,1e-3),-4.,1.),deep=mix(extra.z,tool.y,run);w=mix(extra.w,tool.x,run);float r=length(off)/w+.11*n2(p*5.3+extra.x)+.05*n2(p*13.),u=dot(p-a,side)/w;
   float go=tool.w+dot(p-a,dir),ease=smoothstep(-.05,.30,go),load=extra.y*exp(-max(go,0.)/.16),ri=ridge(u,go,extra.x)*smoothstep(0.,.01,L);
   // what the blade touches goes with it, more under some hairs of the blade than others
   float hair=clamp(.5+.75*n2(vec2(u*2.8+extra.x*7.,go*.9))+.40*n2(vec2(u*6.+extra.x*3.,go*1.3)),0.,1.);vec2 pull=d*smoothstep(1.35,.40,r)*mix(.22,.92,hair)*min(1.,.45+on*.55);float room=length(c.gb+pull)/mix(.26,.52,hair);if(dot(pull,c.gb)>0.)pull*=1.-smoothstep(.05,1.,room);
   float into=max(0.,-dot(pull,n))*smoothstep(.20,.02,sd);pull+=n*into;pull*=smoothstep(-.03,.07,sd);
   c.gb=S(p-pull).gb+pull;
   // the blade takes off whatever stands above it, leaving walls as steep as the paste can hold, and fills a little of what lies below
   float target=-deep*ease*(1.-.45*u*u)*(1.+.14*n1(go*1.4+extra.x*5.))+load*deep*1.25+deep*.20*ri+.0035*ri,wall=target+max(0.,r-.80)*w*.95;
   float ahead=L>1e-4?smoothstep(-.045,.0,dot(p-a,dir)):1.;if(c.r>wall)c.r=mix(c.r,wall,.97*on*ahead);else c.r=mix(c.r,target,.62*on*ahead*smoothstep(1.0,.75,r));   // only from the blade forward: behind it the work is done
   float tone=.5+.5*clamp(.8*n2(vec2(u*1.6+extra.x*5.,go*.8))+.5*n2(vec2(u*7.+extra.x*9.,go*1.1)),-1.,1.);c.a=mix(c.a,.7+.3*tone,ahead*smoothstep(1.04,.84,r+.06*ri)*smoothstep(0.,.6,on));
   // what comes off is squeezed out at the sides. It is laid by the length, so it comes out the same however the stroke is cut up
   float al=dot(p-a,dir),lay=smoothstep(-.3*w,.3*w,al)-smoothstep(-.3*w,.3*w,al-L),au=abs(u)+.10*n2(p*5.3+extra.x)+.05*n2(p*13.);
   if(lay>0.){vec2 q=p-side*(u-sign(u)*.5)*w+dir*(1.35*w-al);float dug=clamp(S(q).r+deep,0.,.12)*on*ease;c.r+=lay*dug*.95*exp(-sq((au-1.14)/(au>1.14?.34:.14)))*.72*(1.+.5*n1(go*6.+sign(u)*20.+extra.x))*smoothstep(.12,.03,c.r);}
   c.r+=into*foot*1.6*smoothstep(.17,.05,c.r);
  }else{
   float r=length(off)/w,dip=-tool.y*exp(-r*r*1.5);c.r=mix(c.r,min(c.r,dip),.30*on);c.a=max(c.a,-c.r);                                  // fondant only dents; the stretch is drawn from where the finger is
   }
 }
 if(tool.z>0.){o=c;return;}                                                                              // settling looks at the neighbours, so it gets passes of its own
 vec2 ex=vec2(c1.x,0.),ey=vec2(0.,c1.y);vec4 l=S(p-ex),R=S(p+ex),t=S(p-ey),e=S(p+ey);
 vec4 wall=step(vec4(-.004),vec4(away(p-ex),away(p+ex),away(p-ey),away(p+ey)));vec4 df=(vec4(l.r,R.r,t.r,e.r)-c.r)*wall;
 float hold=fr>.5?.62:.40;vec4 over=sign(df)*max(abs(df)-hold*c1.x,0.);c.r+=.13*dot(over,vec4(1.));       // too steep to stand: it slides
 float bend=dot(df,vec4(1.)),lim=.012;c.r+=.10*sign(bend)*max(abs(bend)-lim,0.);                         // and too sharp a crease melts
 if(fr<.5){float keep=-min(c.a*.42,.040);c.r=mix(c.r,keep,relax*(1.-exp(-dt*.55)));c.gb*=exp(-dt*1.2);}
 // the carried icing may be stretched, never folded: where it is close to folding it evens out
 vec2 dx=(R.gb-l.gb)/(2.*c1.x),dy=(e.gb-t.gb)/(2.*c1.y);float det=(1.-dx.x)*(1.-dy.y)-dx.y*dy.x,big=dot(dx,dx)+dot(dy,dy);vec2 av=.25*(l.gb+R.gb+t.gb+e.gb);if(det<.3||big>7.)av=.5*av+.125*(S(p+2.5*ex+ey).gb+S(p-2.5*ex-ey).gb+S(p+2.5*ey-ex).gb+S(p-2.5*ey+ex).gb);
 c.gb=mix(c.gb,av,clamp(smoothstep(.26,.06,det)+smoothstep(7.,20.,big),0.,1.)*.7);
 if(heal>0.){float nl=max(texture(field,p/P).b,texture(field,(p-c.gb)/P).b);c.gb*=exp(-dt*heal*nl);c.gb=mix(c.gb,av,.05*nl*heal);}
 if(lean.z>0.){float push=dot(n,lean.xy);float band=smoothstep(.16,.03,sd)*smoothstep(-.06,.0,sd)*foot;c.r=mix(c.r,max(c.r,.040*max(push,0.)),band*lean.z*.35);}
 c.r=clamp(c.r,-.40,.17);if(sd<-.05)c=mix(c,vec4(0.,0.,0.,c.a),.0);o=c;}`

// Everything passing (a finger resting on fondant, the button going in, the cake rocking) is added here and never stored. Out come the slope, the shade and what has been carried.
export const LIVE = HEAD + `layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
uniform sampler2D s;uniform vec4 fin,pull,lean;uniform vec3 press;uniform float wr;uniform vec4 bow;uniform float heap;
// fin: finger x, y, how far it is in, half width. pull: how far it drags the skin (x, y). press: button x, y, how far in. wr: strength of the tension wrinkles
float pillow(vec2 p,float g){float k=mix(.37,.24,fr);vec2 d=abs(p-press.xy)-mix(vec2(1.31,.37),vec2(1.42,.43),fr)+k;return length(max(d,0.))+min(max(d.x,d.y),0.)-k;}
float extra(vec2 p,float sd){float h=0.;
 if(heap>.001){vec2 d=p-bow.xy;float r=length(d);float f=dot(d,bow.zw)/max(r,1e-3);h+=heap*exp(-sq((r-.215-.03*n2(p*9.))/.055))*smoothstep(.15,.85,f)*smoothstep(-.02,.06,sd);}
 if(fin.z>0.){vec2 d=p-fin.xy;float r=length(d)/fin.w;float m=length(pull.xy);vec2 f=m>1e-4?pull.xy/m:vec2(0.,1.);float al=dot(d,f),ac=dot(d,vec2(-f.y,f.x));float lop=1.+.25*clamp(al/fin.w,-1.,1.)*min(1.,m*8.);
  h-=fin.z*(exp(-r*r*1.6)*.80+.20*exp(-r*r*.35))*lop;h+=fin.z*.10*exp(-sq((r-1.9)/.55));
  if(wr>.001){float R=length(vec2(al,ac*.82)),A=al/max(R,1e-3);float x=(R-fin.w*.92)/.15*(1.+.22*n1(ac*4.+al*1.3+7.));float e=smoothstep(.0,1.,x)*exp(-x*.62)*smoothstep(.50,.97,A+.16*n1(ac*5.+3.))*(.65+.6*n2(p*4.+2.))*wr;float ph=x*3.1+1.5*n2(p*3.2)-ac*ac*2.;float cr=.5+.5*sin(ph);h+=e*.055*(cr*cr*cr-.3);
   float y=(-al-fin.w*.9)/.5;if(y>0.)h+=wr*.010*smoothstep(0.,.5,y)*exp(-y*1.6)*sin(ac*30./(1.+y*.9)+n1(y*2.)*1.5)*exp(-ac*ac*9.);}}
 if(lean.z>.0){vec2 n=out_(p);float f=texture(field,p/P).g;h+=.035*dot(n,lean.xy)*f*exp(-sq((sd-.05)/.07))*lean.z;}
 return h;}
float sunk(vec2 p){float h=0.;if(press.z>.001){float g=pillow(p,0.);h-=press.z*.060*smoothstep(.10,-.12,g);h+=press.z*.014*exp(-sq((g-.17)/.11));}return h;}
float H(vec2 p){vec4 c=texture(s,p/P);return c.r+extra(p,away(p))+sunk(p);}
void main(){vec2 p=v*P;vec2 e=P/vec2(textureSize(s,0));vec4 c=texture(s,v);float h=H(p);
 float a=H(p-vec2(e.x,0.)),b=H(p+vec2(e.x,0.)),t=H(p-vec2(0.,e.y)),d=H(p+vec2(0.,e.y));vec2 g=vec2(b-a,d-t)/(2.*e);
 float hh=h-sunk(p);float oc=0.;for(int i=1;i<7;i++){float x=float(i*i)*.0045+.008;vec2 q=p+vec2(-.6,-.8)*x;oc=max(oc,(texture(s,q/P).r-hh-x*.62)/(.012+x*.30));}
 float ao=0.;for(int i=0;i<6;i++){float w=float(i)*1.047+.3;ao+=max(0.,texture(s,(p+.075*vec2(cos(w),sin(w)))/P).r-hh);}
 float shade=(1.-.42*clamp(oc,0.,1.))*(1.-min(.30,ao*.9));
 vec2 D=c.gb;if(fin.z>0.){vec2 q=p-fin.xy;float r=dot(q,q)/(fin.w*fin.w);D+=pull.xy*exp(-r*.32)*smoothstep(-.02,.12,away(p));}
 if(press.z>.001){float g_=smoothstep(.35,-.1,pillow(p,0.));D-=(p-press.xy)*vec2(.014,.04)*press.z*g_;}
 o0=vec4(g,shade,h);o1=vec4(D,c.a,1.);}`

export const CUBIC = `
vec4 cub(sampler2D t,vec2 u){vec2 n=vec2(textureSize(t,0)),x=u*n-.5,f=fract(x);x-=f;vec2 f2=f*f,f3=f2*f,w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*f2+3.*f3)/6.,w3=f3/6.,w2=1.-w0-w1-w3,a=w0+w1,b=w2+w3,p=x-.5+w1/a,q=x+1.5+w3/b;p=(p+.0)/n;q=(q+.0)/n;
 return (texture(t,vec2(p.x,p.y))*a.x+texture(t,vec2(q.x,p.y))*b.x)*a.y+(texture(t,vec2(p.x,q.y))*a.x+texture(t,vec2(q.x,q.y))*b.x)*b.y;}`
const LAMP = `
vec3 lit(vec2 g){vec3 n=normalize(vec3(-g,1.));float a=max(0.,dot(n,normalize(vec3(-6.,-8.,6.6)))),b=max(0.,dot(n,normalize(vec3(7.,3.,8.)))),c=max(0.,dot(n,normalize(vec3(0.,-9.,9.))));return .30+a*vec3(.62,.58,.55)+b*.16+c*.18;}
float shine(vec2 g){vec3 n=normalize(vec3(-g,1.));float a=max(0.,dot(n,normalize(normalize(vec3(-6.,-8.,6.6))+vec3(0.,0.,1.)))),c=max(0.,dot(n,normalize(normalize(vec3(0.,-9.,9.))+vec3(0.,0.,1.))));return pow(a,60.)*.75+pow(a,14.)*.25+pow(c,40.)*.22;}`
// The icing itself: still light, dragged detail, lettering, new marks, and last the cake's shadow, which falls on whatever is there now.
export const PAGE = HEAD + CUBIC + LAMP + `out vec4 o;
uniform vec4 map;uniform sampler2D a0,a1,low,detail,over,pressed,shadow,slope;uniform float pressin;uniform vec2 rock;
vec2 fold(vec2 u){return 1.-abs(mod(u,2.)-1.);}
void main(){vec2 raw=gl_FragCoord.xy*map.xy+map.zw;vec2 u=fold(raw);float in_=step(0.,raw.x)*step(raw.x,1.)*step(0.,raw.y)*step(raw.y,1.);vec2 p=u*P;
 vec4 A=cub(a0,u),B=cub(a1,u);vec2 from=clamp((p-B.xy)/P,.0005,.9995);vec2 jx=dFdx(from),jy=dFdy(from),kx=dFdx(raw),ky=dFdy(raw);float thin=abs(jx.x*jy.y-jx.y*jy.x)/max(abs(kx.x*ky.y-kx.y*ky.x),1e-12);if(in_<.5)thin=1.;
 float worn=smoothstep(0.,.68,B.z)*mix(.0,.94,fr);
 vec3 soft=texture(low,u).rgb;vec3 c=soft*(mix(texture(detail,from).rgb,vec3(.5),worn)+.5)*(1.+worn*(clamp((B.z-.7)/.3,0.,1.)-.5)*vec3(.05,.13,.12));
 vec4 t=texture(over,from);if(pressin>.001){float y=(from.y-.79)/(287./1688.);if(y>.0&&y<1.)t=mix(t,texture(pressed,vec2(from.x,y)),pressin*smoothstep(0.,.08,y)*smoothstep(1.,.92,y));}
 float gone=length(B.xy);if(fr>.5&&gone>.004){vec4 film=vec4(0.);float j0=.5+.35*n2(p*41.);for(int i=0;i<5;i++)film+=textureLod(over,(p-B.xy*(float(i)+j0)/5.)/P,1.5);t=mix(t,film*.2,smoothstep(.02,.20,gone)*.62);}
 t*=in_*mix(1.,(.18+.82*smoothstep(.02,.40,thin)),fr);c=c*(1.-t.a)+t.rgb;float over_=t.a*smoothstep(.10,.0,length(B.xy))*fr;
 vec2 g0=(texture(slope,u).rg-.5)*4.,g=A.xy*(1.-.62*over_);g/=1.+.35*length(g);vec3 r=lit(g0+g)/lit(g0);
 float wet=mix(.075,.19,fr);r=pow(clamp(r,vec3(.3),vec3(1.8)),mix(vec3(.55),vec3(.30,.66,.56),step(r,vec3(1.))));
 vec3 sh=mix(vec3(.80,.42,.48),vec3(1.),A.z);
 vec3 e=c*r*sh+max(shine(g0+g)-shine(g0),-.12)*wet*vec3(1.,.97,.95);
 vec2 su=u+(vec2(.55,.7)*A.w*.8-rock*.35)/P;e*=mix(vec3(1.),texture(shadow,su).rgb*1.25,in_);
 e+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)/255.;o=vec4(e,1.);}`

// The gold flowers lie on the icing, so they ride with it, whole.
export const BITV = `#version 300 es
in vec2 q;uniform vec3 bit;uniform vec4 screen;uniform sampler2D a1,field;out vec2 w;const vec2 P=vec2(3.9,8.44);
void main(){vec2 c=bit.xy,x=c;for(int i=0;i<7;i++)x=c+textureLod(a1,x/P,0.).xy;for(int i=0;i<4;i++){float s=(textureLod(field,x/P,0.).r-.5)*2.;if(s<.11){vec2 e=vec2(.04,0.),g=vec2(textureLod(field,(x+e)/P,0.).r-textureLod(field,(x-e)/P,0.).r,textureLod(field,(x+e.yx)/P,0.).r-textureLod(field,(x-e.yx)/P,0.).r);x+=g/max(length(g),1e-4)*(.11-s);}}w=vec2((bit.z+q.x*.5+.5)/3.,q.y*.5+.5);vec2 u=(x+q*.16)/P;gl_Position=vec4(u*screen.xy+screen.zw,0.,1.);}`
export const BITF = `#version 300 es
precision highp float;in vec2 w;uniform sampler2D bits;out vec4 o;void main(){vec3 c=texture(bits,vec2(w.x,w.y*.5)).rgb;float a=texture(bits,vec2(w.x,w.y*.5+.5)).r;o=vec4(c*a,a);}`

// The cake: solid, a little loose on its foot. Icing heaped against the foot covers the bottom of it.
export const CAKEV = `#version 300 es
in vec2 q;uniform vec4 box,screen;uniform vec3 tilt;out vec2 w,at;const vec2 P=vec2(3.9,8.44);
void main(){w=q*.5+.5;vec2 p=mix(box.xy,box.zw,w),f=vec2(1.95,4.62),d=p-f;float up=max(0.,-d.y);d=vec2(d.x*cos(tilt.z)-d.y*sin(tilt.z),d.x*sin(tilt.z)+d.y*cos(tilt.z));p=f+d+tilt.xy;at=p;vec2 u=p/P;gl_Position=vec4(u*screen.xy+screen.zw,0.,1.);}`
export const CAKEF = HEAD.replace('in vec2 v;', '') + CUBIC + LAMP + `in vec2 w,at;out vec4 o;uniform sampler2D cake,a0,low,slope,shadow;uniform vec4 tint;
void main(){vec4 c=texture(cake,w);if(c.a<.004)discard;float sd=away(at);
 if(sd>-.10){vec2 n=out_(at);float f=smoothstep(.1,.7,texture(field,at/P).g);if(f>.01){vec2 q=at+n*(max(-sd,0.)+.04);vec4 A=cub(a0,q/P);
  float pile=.042*(1.-exp(-max(0.,A.w-.014)*14.))*f*(1.+.35*n2(at*9.)),d=-sd,k=smoothstep(pile+.005,pile-.007,d)*smoothstep(.004,.014,pile);
  c.rgb*=1.-.30*smoothstep(pile+.05,pile,d)*smoothstep(.0,.02,pile);                                         // the icing shades what it climbs
  if(k>0.){float t=clamp(d/max(pile,.01),0.,1.);vec2 g0=(texture(slope,q/P).rg-.5)*4.,g=mix(A.xy*.6,n*.55,t*t);vec3 r_=pow(clamp(lit(g0+g)/lit(g0),vec3(.4),vec3(1.7)),vec3(.35,.66,.58));
   vec3 e=(texture(low,q/P).rgb*r_*mix(vec3(.82,.5,.55),vec3(1.),A.z)+max(0.,shine(g0+g)-shine(g0))*.15)*texture(shadow,q/P).rgb*1.25;c=mix(c,vec4(e,1.)*c.a,k*step(.0,c.a));}}}
 o=c;}`

// distances come in as bytes; smooth the steps out of them once
export const SMOOTH = `#version 300 es
precision highp float;in vec2 v;uniform sampler2D c;out vec4 o;void main(){vec2 e=1./vec2(textureSize(c,0));vec4 s=vec4(0.);float w=0.;for(int i=-3;i<4;i++)for(int j=-3;j<4;j++){float k=exp(-float(i*i+j*j)*.22);s+=k*texture(c,v+vec2(i,j)*e);w+=k;}o=s/w;}`
