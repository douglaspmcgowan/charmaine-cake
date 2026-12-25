// shaders.js: the icing as a material, in page units (y runs down the page). The behaviour under a finger is the approved one from experiments/out/touch;
// what is new is that the page can be any size, scrolls, has hollows pressed in it, and carries words, buttons and cakes.
// The state is one small picture that wraps round as the page scrolls: r is how far the icing has been pressed down, g and b how far it has been carried,
// and a, for frosting, the soft lip squeezed up beside a stroke, which melts; for fondant, the deepest it has been dented.
const V3 = '#version 300 es\n'
export const VS = V3 + `in vec2 q;out vec2 v;void main(){v=q*.5+.5;gl_Position=vec4(q,0.,1.);}`
const NOISE = `
float sq(float x){return x*x;}
float hash(float n){return fract(sin(n*127.1)*43758.5453);}
float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(hash(i),hash(i+1.),f)*2.-1.;}
float n2(vec2 x){vec2 i=floor(x),f=x-i;f=f*f*(3.-2.*f);float a=i.x+i.y*57.;return mix(mix(hash(a),hash(a+1.),f.x),mix(hash(a+57.),hash(a+58.),f.x),f.y)*2.-1.;}
`
const PREC = 'precision highp float;precision highp sampler2D;\n'
// V: units per canvas pixel, unit at the left, unit at the top, canvas height. SM: the piece of page the state covers: left, top, width, height.
const HEAD = V3 + PREC + `in vec2 v;uniform float fr,home;uniform vec4 V,SM;uniform vec2 HP;` + NOISE + `
uniform sampler2D field;
vec2 tor(vec2 p){return vec2((p.x-SM.x)/SM.z,p.y/SM.w);}
vec2 here(){return vec2(SM.x+v.x*SM.z,SM.y+mod(v.y*SM.w-SM.y,SM.w));}
float away(vec2 p){return home<.5?9.:(texture(field,p/HP).r-.5)*2.;}         // distance from the cake sunk in the icing
float footing(vec2 p){return home<.5?0.:texture(field,p/HP).g;}
vec2 out_(vec2 p){if(home<.5)return vec2(0.,1.);float e=.03;vec2 g=vec2(away(p+vec2(e,0.))-away(p-vec2(e,0.)),away(p+vec2(0.,e))-away(p-vec2(0.,e)));return g/max(length(g),1e-4);}
`
export const STEP = HEAD + `out vec4 o;
uniform sampler2D s;uniform vec4 seg,tool,extra;uniform float dt,heal,relax;uniform vec4 lean;
// seg: from, to. tool: half width, depth, pressure (0 when only settling), -. extra: depth and half width where this piece starts, -, -
vec4 S(vec2 p){return texture(s,tor(p));}
void main(){vec2 p=here(),c1=SM.zw/vec2(textureSize(s,0));vec4 c=S(p);float sd=away(p);vec2 n=out_(p);float foot=footing(p);
 if(tool.z>0.){vec2 a=seg.xy,b=seg.zw,d=b-a;float L=length(d);vec2 dir=L>1e-4?d/L:vec2(0.,1.);float k=L>1e-4?clamp(dot(p-a,dir)/L,0.,1.):0.;vec2 near=a+d*k,off=p-near;float w=tool.x,on=tool.z;
  if(fr>.5){
   float deep=mix(extra.x,tool.y,k);w=mix(extra.y,tool.x,k)*(1.+.07*n2(p*1.7));float r=length(off)/w;
   vec4 av=vec4(0.);for(int i=0;i<8;i++){float t=float(i)*.7854;av+=S(p+vec2(cos(t),sin(t))*(i%2==0?.125:.06));}av*=.125;c=mix(c,av,(1.-exp(-(L/.07+on*.15)))*smoothstep(2.1,.6,r)*smoothstep(-.02,.08,sd));
   float q=clamp(1.-r*r,0.,1.),dug=smoothstep(-.035,-.004,c.r);c.r=min(c.r,-deep*q*sqrt(q));
   float lip=min(.024,deep*.36)*exp(-sq((r-1.20)/.27))*dug*(1.+1.2*foot*smoothstep(.16,.04,sd));c.a=max(c.a*smoothstep(.72,1.12,r),lip);
   vec2 pull=d*exp(-r*r*.75)*.8;pull+=n*max(0.,-dot(pull,n))*smoothstep(.20,.02,sd);float far=length(c.gb+pull);if(dot(pull,c.gb)>0.)pull*=1.-smoothstep(.03,.10,far);c.gb+=pull*smoothstep(-.03,.07,sd);c.gb*=min(1.,.10/max(length(c.gb),1e-4));
  }else{float r=length(off)/w,dip=-tool.y*exp(-r*r*1.5);c.r=mix(c.r,min(c.r,dip),.30*on);c.a=max(c.a,-c.r);}
  o=c;return;}
 vec2 ex=vec2(c1.x,0.),ey=vec2(0.,c1.y);vec4 l=S(p-ex),R=S(p+ex),t=S(p-ey),e=S(p+ey);
 vec4 wall=step(vec4(-.004),vec4(away(p-ex),away(p+ex),away(p-ey),away(p+ey)));vec4 df=(vec4(l.r,R.r,t.r,e.r)-c.r)*wall;
 float hold=fr>.5?.62:.40;vec4 over=sign(df)*max(abs(df)-hold*c1.x,0.);c.r+=.13*dot(over,vec4(1.));
 float bend=dot(df,vec4(1.)),lim=.012;c.r+=.10*sign(bend)*max(abs(bend)-lim,0.);
 if(fr<.5){float keep=-min(c.a*.42,.040);c.r=mix(c.r,keep,relax*(1.-exp(-dt*.55)));c.gb*=exp(-dt*1.2);}
 if(fr>.5){c.gb=mix(c.gb,.25*(l.gb+R.gb+t.gb+e.gb),.30);c.a+=.12*dot((vec4(l.a,R.a,t.a,e.a)-c.a)*wall,vec4(1.));c.a*=exp(-dt*2.8);c.r*=exp(-dt*relax);c.gb*=exp(-dt*heal);}
 if(lean.z>0.){float push=dot(n,lean.xy);float band=smoothstep(.16,.03,sd)*smoothstep(-.06,.0,sd)*foot;c.r=mix(c.r,max(c.r,.040*max(push,0.)),band*lean.z*.35);}
 c.r=clamp(c.r,-.40,.17);o=c;}`

// Hollows pressed in for fields, choices and buttons, and the ring round whatever the keyboard is on. One soft rounded shape each, added up.
export const PRESSV = V3 + `in vec2 q;in vec4 box,how;uniform vec4 SM;flat out vec4 b,h;out vec2 p;
void main(){b=box;h=how;vec2 m=box.zw+.42;p=box.xy+q*m;float y=p.y/SM.w-floor(SM.y/SM.w)-how.w;vec2 u=vec2((p.x-SM.x)/SM.z,y);gl_Position=vec4(u*2.-1.,0.,1.);}`
export const PRESSF = V3 + PREC + NOISE + `flat in vec4 b,h;in vec2 p;uniform float fr;uniform vec4 SM;out vec4 o;
// b: middle and half size. h: depth, corner, ring, which copy
// frosting: the back of a spoon set down at the left and drawn to the right, icing heaped where it stops. fondant: pushed down with the thumbs, a little deeper here than there.
float two(float a,float far,float v){return mix(n1(a),n1(a+far),smoothstep(-.7,.7,v));}   // the upper edge wanders one way, the lower another
void main(){if(p.y<SM.y-.05||p.y>SM.y+SM.w+.05)discard;float sd=b.x*3.1+b.y*7.7,small=min(1.,b.w/.30),x=p.x-b.x,y=p.y-b.y,u=clamp(x/b.z,-1.,1.);float H=b.w,W=b.z,floor_=1.,lip=1.;
 float bow=small*(.020*n1(x*1.1+sd)+.008*n1(x*3.1+sd));y-=bow;
 if(fr>.5){H*=1.+small*(.03*cos(u*2.6+.7)-.05*smoothstep(.2,1.,u))+.05*small*two(x*1.9+sd*1.7,9.,y/b.w);floor_=1.10-.22*smoothstep(-1.,1.,u)-.06*n2(vec2(p.x*1.1,p.y*11.))-.035*n2(vec2(p.x*.5+3.,p.y*27.));lip=.45+.5*two(x*1.3+sd,5.,y/b.w)+2.6*smoothstep(.72,1.02,x/W)*(1.+.3*n1(p.y*9.+sd));}
 else{H*=1.+small*(.075*two(x*1.55+sd*1.3,7.,y/b.w)+.03*two(x*3.6+sd,3.,y/b.w));W*=1.+.02*n1(y*4.+sd+step(0.,x)*5.);floor_=1.+.20*small*n1(x*1.5+sd*2.1)+.10*n2(p*vec2(1.9,2.7)+sd);lip=.75+.9*two(x*1.7+sd,5.,y/b.w);}
 float R=min(min(W,H),max(h.y,mix(.17,.24,small*fr)));vec2 d=abs(vec2(x,y))-vec2(W,H)+R;float g=length(max(d,0.))+min(max(d.x,d.y),0.)-R+mix(.007,.012,fr)*n2(p*mix(2.2,3.4,fr)+b.xy);float z=0.;
 if(h.x!=0.){float t=smoothstep(.040,mix(-.165,-.105,fr),g);z-=h.x*t*floor_;z+=abs(h.x)*.075*max(lip,0.)*exp(-sq((g-.07)/.048));}
 if(h.z>0.)z-=h.z*.085*(.8+.35*n1(atan(y,x)*2.3+sd))*exp(-sq((g-.10)/(.036+.010*n1(atan(y,x)*3.1+sd+4.))));
 o=vec4(z,0.,0.,0.);}`

// Everything passing (a finger resting on fondant, the cake rocking) is added here and never stored. Out come the slope, the shade and what has been carried.
export const LIVE = HEAD + `layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
uniform sampler2D s,hol;uniform vec4 fin,pull,lean;uniform float wr;
float extra(vec2 p,float sd){float h=0.;
 if(fin.z>0.){vec2 d=p-fin.xy;float r=length(d)/fin.w;float m=length(pull.xy);vec2 f=m>1e-4?pull.xy/m:vec2(0.,1.);float al=dot(d,f),ac=dot(d,vec2(-f.y,f.x));float lop=1.+.25*clamp(al/fin.w,-1.,1.)*min(1.,m*8.);
  h-=fin.z*(exp(-r*r*1.6)*.80+.20*exp(-r*r*.35))*lop;h+=fin.z*.10*exp(-sq((r-1.9)/.55));
  if(wr>.001){float R=length(vec2(al,ac*.82)),A=al/max(R,1e-3);float x=(R-fin.w*.92)/.15*(1.+.22*n1(ac*4.+al*1.3+7.));float e=smoothstep(.0,1.,x)*exp(-x*.62)*smoothstep(.50,.97,A+.16*n1(ac*5.+3.))*(.65+.6*n2(p*4.+2.))*wr;float ph=x*3.1+1.5*n2(p*3.2)-ac*ac*2.;float cr=.5+.5*sin(ph);h+=e*.080*(cr*cr*cr-.3);
   float y=(-al-fin.w*.9)/.5;if(y>0.)h+=wr*.010*smoothstep(0.,.5,y)*exp(-y*1.6)*sin(ac*30./(1.+y*.9)+n1(y*2.)*1.5)*exp(-ac*ac*9.);}}
 if(lean.z>.0){vec2 n=out_(p);float f=footing(p);h+=.035*dot(n,lean.xy)*f*exp(-sq((sd-.05)/.07))*lean.z;}
 return h;}
float top(vec2 p){vec4 c=texture(s,tor(p));return c.r+c.a*fr+texture(hol,tor(p)).r;}
float H(vec2 p){return top(p)+extra(p,away(p));}
void main(){vec2 p=here();vec2 e=SM.zw/vec2(textureSize(s,0));vec4 c=texture(s,v);float h=H(p);
 float a=H(p-vec2(e.x,0.)),b=H(p+vec2(e.x,0.)),t=H(p-vec2(0.,e.y)),d=H(p+vec2(0.,e.y));vec2 g=vec2(b-a,d-t)/(2.*e);
 float hh=top(p);float oc=0.;for(int i=1;i<7;i++){float x=float(i*i)*.0045+.008;vec2 q=p+vec2(-.6,-.8)*x;oc=max(oc,(top(q)-hh-x*.62)/(.012+x*.30));}
 float ao=0.;for(int i=0;i<6;i++){float w=float(i)*1.047+.3;ao+=max(0.,top(p+.075*vec2(cos(w),sin(w)))-hh);}
 float shade=(1.-.42*clamp(oc,0.,1.))*(1.-min(.30,ao*.9));if(fin.z>0.){vec2 q=(p-fin.xy)/fin.w;shade*=1.-.9*fin.z*exp(-dot(q,q)*1.1);}
 vec2 D=c.gb;if(fin.z>0.){vec2 q=p-fin.xy;float r=dot(q,q)/(fin.w*fin.w);D+=pull.xy*exp(-r*.32)*smoothstep(-.02,.12,away(p));}
 o0=vec4(g,shade,h);o1=vec4(D,mix(c.a,smoothstep(.0,.05,-c.r),fr),1.);}`

const CUBIC = `
vec4 cub(sampler2D t,vec2 u){vec2 n=vec2(textureSize(t,0)),x=u*n-.5,f=fract(x);x-=f;vec2 f2=f*f,f3=f2*f,w0=(1.-f)*(1.-f)*(1.-f)/6.,w1=(4.-6.*f2+3.*f3)/6.,w3=f3/6.,w2=1.-w0-w1-w3,a=w0+w1,b=w2+w3,p=x-.5+w1/a,q=x+1.5+w3/b;p/=n;q/=n;
 return (texture(t,vec2(p.x,p.y))*a.x+texture(t,vec2(q.x,p.y))*b.x)*a.y+(texture(t,vec2(p.x,q.y))*a.x+texture(t,vec2(q.x,q.y))*b.x)*b.y;}`
const LAMP = `
vec3 lit(vec2 g){vec3 n=normalize(vec3(-g,1.));float a=max(0.,dot(n,normalize(vec3(-6.,-8.,6.6)))),b=max(0.,dot(n,normalize(vec3(7.,3.,8.)))),c=max(0.,dot(n,normalize(vec3(0.,-9.,9.))));return .30+a*vec3(.62,.58,.55)+b*.16+c*.18;}
float shine(vec2 g){vec3 n=normalize(vec3(-g,1.));float a=max(0.,dot(n,normalize(normalize(vec3(-6.,-8.,6.6))+vec3(0.,0.,1.)))),c=max(0.,dot(n,normalize(normalize(vec3(0.,-9.,9.))+vec3(0.,0.,1.))));return pow(a,60.)*.75+pow(a,14.)*.25+pow(c,40.)*.22;}
// what new marks do to something already lit: g0 is how it leans already, A the marks, own how far it hides them
vec3 touched(vec3 c,vec2 g0,vec4 A,float own){g0/=1.+fr*2.2*length(g0);vec2 g=A.xy*(1.-.45*own);g/=1.+.35*length(g);vec3 r=pow(clamp(lit(g0+g)/lit(g0),vec3(.3),vec3(1.8)),mix(vec3(.55),vec3(.30,.66,.56),step(lit(g0+g)/lit(g0),vec3(1.))));
 return c*r*mix(vec3(.80,.42,.48),vec3(1.),A.z)+max(shine(g0+g)-shine(g0),-.12)*mix(.075,.19,fr)*(1.-.85*own)*vec3(1.,.97,.95);}`
// The strokes are bent a little by waves longer than the tile, so that on a wide screen no two copies of it look the same.
// The bare icing anywhere: the seamless page, or the home hill, softened at its edge where the window shows more than the picture (tablets). HP: the size of the home picture, tall or wide.
const GROUND = `
uniform sampler2D pl,pd,ps,hl,hd,hs;uniform vec4 off;uniform vec2 PG,gap;
float hill(vec2 p){if(home<.5)return 0.;vec2 e=min(p,HP-p),s=clamp(gap*3.,0.,1.);return (1.-s.x*(1.-smoothstep(-.3,.7,e.x)))*(1.-s.y*(1.-smoothstep(-.3,.7,e.y)));}
vec3 bare(vec2 p,vec2 B,float worn,out vec2 g0){float m=hill(p);vec2 q=p*off.w+off.xy;q.y+=fr*(.46*sin(q.x*.36+.9)+.12*sin(q.x*.73+2.));q/=PG;vec2 d=B*off.w/PG;vec3 c=vec3(0.);g0=vec2(0.);
 if(m<1.){c=texture(pl,q).rgb*(mix(texture(pd,q-d).rgb,vec3(.5),worn)+.5);g0=(texture(ps,q).rg-.5)*4.;}
 if(m>0.){vec2 u=clamp(p/HP,0.,1.);vec2 f=clamp(u-B/HP,.0005,.9995);c=mix(c,texture(hl,u).rgb*(mix(texture(hd,f).rgb,vec3(.5),worn)+.5),m);g0=mix(g0,(texture(hs,u).rg-.5)*4.,m);}return c;}
float grain(){return (fract(sin(dot(gl_FragCoord.xy,vec2(12.99,78.23)))*43758.5)-.5)/255.;}`
export const PAGE = HEAD + CUBIC + LAMP + GROUND + `out vec4 o;uniform sampler2D a0,a1,shadow;uniform vec2 rock;uniform float stand;
void main(){vec2 p=vec2(gl_FragCoord.x,V.w-gl_FragCoord.y)*V.x+V.yz;vec4 A=cub(a0,tor(p)),B=cub(a1,tor(p));vec2 g0;vec3 c=bare(p,B.xy,B.z*.25*fr,g0);vec3 e=touched(c,g0,A,0.);
 if(home>.5&&stand>0.){vec2 u=p/HP;float in_=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);vec2 su=u+(vec2(.55,.7)*A.w*.8-rock*.35)/HP;e*=mix(vec3(1.),texture(shadow,su).rgb*1.25,in_*stand);}
 o=vec4(e+grain(),1.);}`

// Things that lie on the icing go with it when it is dragged, and take the light of any new mark under them.
const LIE = V3 + PREC + 'uniform float fr;uniform vec4 V,SM;' + NOISE + `vec2 tor(vec2 p){return vec2((p.x-SM.x)/SM.z,p.y/SM.w);}` + CUBIC + LAMP + 'uniform sampler2D a0,a1;'
const PUT = `uniform vec4 V;uniform vec2 C;vec4 put(vec2 p){vec2 u=(p-V.yz)/(V.x*C);return vec4(u.x*2.-1.,1.-u.y*2.,0.,1.);}`
// Words: many pieces in one go. Each piece has its place, where it is in the picture, when it is laid, and its icing.
export const WORDV = V3 + `in vec2 q;in vec4 box,uv,when,how,more;flat out vec4 b,t,w,h,m4;flat out vec3 lie;flat out vec2 lean;out vec2 p;` + PUT + `uniform float clock,setting,lay;
// more: how high a capital is, a number of its own (0 to 1), and for piped letters how much of its time the nozzle takes to go its own width
// lie: a set letter's height off the icing, how much it still leans on one edge, and how far through its setting down it is (1: done)
void main(){b=box;m4=more;lie=vec3(0.,0.,1.);t=uv;w=when;h=how;h.w=0.;lean=vec2(cos(how.w),sin(how.w));float k=clamp((clock-when.x)/max(when.y,.001),0.,1.);vec2 mid=box.xy+box.zw*.5;
 if(setting>.5&&when.y>0.&&k<1.){float a=clamp((k-when.z)/max(when.w-when.z,.001),0.,1.),q0=1.-clamp(a/.34,0.,1.),sd=more.y*2.-1.;   // brought in close from in front, one edge touches, it is laid down, then pressed twice
  float up=.64*pow(q0,1.2),tip=1.-smoothstep(.34,.50,a),sq=smoothstep(.52,.60,a)*(1.-smoothstep(.62,.72,a))+smoothstep(.72,.80,a)*(1.-smoothstep(.82,.94,a));lie=vec3(up,tip,a);
  float below=V.z+V.w*V.x-b.y+.3*more.x;if(more.w>.5){q0=1.-clamp(a/.20,0.,1.);b.y+=below*pow(q0,2.3);lie=vec3(q0,1.,a);}else{b.xy+=vec2(.40*sd*pow(q0,1.3)*more.x,below*pow(q0,2.3));mid=b.xy+b.zw*.5;                                                                                    // it comes in over the front edge of the board, fast, and slows as it nears its place
  }if(lay>.5&&more.w<.5){float g=(1.+.85*up)*(1.+.035*sq+.055*(1.-.5*smoothstep(.52,.60,a)-.5*smoothstep(.72,.80,a)));    // it stands a little proud until the fingertips have pushed it down
   b.w*=1.-.06*tip;b.y+=box.w*.06*tip*step(0.,sd);vec2 c=b.xy+b.zw*.5;b.zw*=g;b.xy=c-b.zw*.5;float r=how.w+sd*(.11*tip+.30*q0);lean=vec2(cos(r),sin(r));}}
 vec2 m=b.zw*.5+.14+(setting>.5&&lay<.5&&lie.z<.34?1.6*more.x:0.)+(more.w>.5&&lie.z<1.?1.1*more.x:0.);p=b.xy+b.zw*.5+q*m;if(clock<when.x+when.y*when.z&&when.y>0.)p=vec2(-99.);gl_Position=put(p);}`
export const WORDF = LIE + `flat in vec4 b,t,w,h,m4;flat in vec3 lie;flat in vec2 lean;in vec2 p;uniform sampler2D ink,shed,timing;uniform float clock,setting,exact;uniform vec2 tone;uniform float lay;out vec4 o;   // lay 0: only the shade, 1: only the icing, so no letter darkens its neighbour
// h: icing (0 cream, 1 chocolate), how far the button under it is pushed in (2 more when it is on a button), fading, and for a set piece how far it still is from the icing
// a strand: how far each spot of it is still held up, in capitals (x along it, 0 to 1), and where it has been laid to. It goes down a letter at a time: laid, pressed, on to the next
float laid(){float n=max(1.,b.z/(.60*m4.x)),x=clamp((lie.z-.16)/.78,0.,1.)*n,i=floor(x);return(i+smoothstep(0.,.72+.2*fract(sin(i*7.7+m4.y*31.)*91.),x-i))/n*1.06-.03;}
float held(float x,float f){float d=max(0.,(x-f)*b.z/m4.x);return .62*(1.-exp(-d*d*.30))*(1.-smoothstep(.93,1.,lie.z))+.25*lie.x;}
void main(){vec4 A=cub(a0,tor(p)),B=texture(a1,tor(p));vec2 l=p-B.xy-b.xy-b.zw*.5;if(m4.w>.5&&lie.z<1.){l=l/b.zw+.5;vec2 z=m4.x/b.zw;float f=laid(),up=held(l.x,f),cv=0.;
  if(lay<.5){vec2 o0=l-vec2(.42,.55)*up*z;float r=.03+.20*up,lod=max(0.,log2(r*.5*z.y*(t.w-t.y)*float(textureSize(ink,0).y)));for(int i=0;i<14;i++){float q=sqrt((float(i)+.5)/14.),g=float(i)*2.39996;vec2 e=o0+vec2(cos(g),sin(g))*q*r*z;if(e.x>0.&&e.y>0.&&e.x<1.&&e.y<1.)cv+=textureLod(ink,mix(t.xy,t.zw,e),lod).a;}
   float dk=cv/14.*.36*smoothstep(.0,.10,up)*h.z,s1=1.;if(l.x>0.&&l.y>0.&&l.x<1.&&l.y<1.)s1=mix(1.,pow(min(texture(shed,mix(t.xy,t.zw,l)).r*1.25,1.),1.3),(1.-smoothstep(.0,.12,up))*h.z);s1*=1.-dk;vec3 un=mix(vec3(.93,.62,.68),vec3(.93,.70,.17),step(1.5,h.y)),ti=vec3(pow(s1,tone.x),s1,pow(s1,tone.y))-s1;o=vec4(un*max(ti,0.),1.-s1);return;}
  l.y+=.62*up*z.y;if(l.x<0.||l.y<0.||l.x>1.||l.y>1.)discard;vec4 c=texture(ink,mix(t.xy,t.zw,l));float d=(l.x-f)/z.x,pr=exp(-pow((d+.34)/.26,2.))*step(.15,lie.z)*(1.-smoothstep(.93,1.,lie.z));vec3 col=c.rgb;
  if(h.x>.5){float y=dot(col,vec3(.35,.45,.2));col=vec3(.40,.165,.085)*(.22+.86*y*y)+vec3(.55,.42,.36)*smoothstep(.90,1.,y)*.45;}col=touched(col,vec2(0.),vec4(A.xy*.8,mix(1.,A.z,.8),A.w),.75)*(1.-.10*max(0.,h.y-2.))*(1.+.05*min(up,.5))*mix(vec3(1.),vec3(.985,.925,.88),pr);float a=c.a*h.z;o=vec4(col*a,a);return;}
 l=vec2(l.x*lean.x+l.y*lean.y,l.y*lean.x-l.x*lean.y)/b.zw+.5;
 if(setting>.5&&lay<.5&&lie.z<.50){                                   // its shadow while it is held above the icing: away from the light and soft, drawn in as it comes down
  float L=lie.x/.64,cv=0.;vec2 z=m4.x/b.zw,o0=l-vec2(.58,.77)*L*z,px=(t.zw-t.xy)*vec2(textureSize(ink,0));float r=mix(.07,.28,L),lod=max(0.,log2(r*.5*z.y*px.y));
  for(int i=0;i<14;i++){float f=sqrt((float(i)+.5)/14.),g=float(i)*2.39996;vec2 e=o0+vec2(cos(g),sin(g))*f*r*z;if(e.x>0.&&e.y>0.&&e.x<1.&&e.y<1.)cv+=textureLod(ink,mix(t.xy,t.zw,e),lod).a;}
  float dk=cv/14.*mix(.42,.34,L)*lie.y*h.z;vec3 un=mix(vec3(.93,.62,.68),vec3(.93,.70,.17),step(1.5,h.y));float q1=1.-dk;vec3 ti=vec3(pow(q1,tone.x),q1,pow(q1,tone.y))-q1;o=vec4(un*max(ti,0.),dk);
  if(lie.z<.34||l.x<0.||l.y<0.||l.x>1.||l.y>1.)return;float s1=pow(min(texture(shed,mix(t.xy,t.zw,l)).r*1.25,1.),1.3),on=1.-lie.y;s1=mix(1.,s1,on*h.z)*(1.-dk);ti=vec3(pow(s1,tone.x),s1,pow(s1,tone.y))-s1;o=vec4(un*max(ti,0.),1.-s1);return;}
 if(l.x<0.||l.y<0.||l.x>1.||l.y>1.)discard;vec2 u=mix(t.xy,t.zw,l);vec4 c=setting>.5&&lie.x>.03?texture(ink,u,lie.x*4.):texture(ink,u);vec4 s=texture(shed,u);float a=c.a,sh=pow(min(s.r*1.25,1.),1.3);
 float k=w.y>0.?clamp((clock-w.x)/w.y,0.,1.):1.;
 if(k<1.){if(setting<.5){                                                         // piped: the end of the rope is round and a little fuller where the nozzle is
   float ro=max(m4.z,.002),px=(t.w-t.y)*float(textureSize(ink,0).y)/b.w*m4.x,mid=clamp(textureLod(ink,u,max(0.,log2(px*.16))).a*1.5-.5,0.,1.),kk=(k-w.z)/max(w.w-w.z,.001)*(1.+2.6*ro);
   float d=exact>.5?(kk-texture(timing,u).r)/ro:(kk-textureLod(shed,u,max(1.,log2(px*.03))).g)/ro-1.3*(1.-mid)*(1.-mid);float on=exact>.5?smoothstep(0.,.12,d):smoothstep(0.,.35,d);a*=on;sh=mix(1.,sh,smoothstep(-.1,1.3,d));if(k>=w.z)c.rgb*=1.+.07*exp(-pow((d-.9)/.5,2.))-.16*exp(-max(d,0.)*2.6)*on;}
  else{c.rgb*=1.-.05*lie.y*(m4.y*2.-1.);}}
 if(setting>.5&&m4.x>.05){vec2 f=(l-.5)*b.zw/m4.x;float sd=m4.y*2.-1.,left=.34*smoothstep(.16,.34,m4.x);      // pressed with a fingertip, twice; a little of each dent stays
   float p1=smoothstep(.52,.60,lie.z)*mix(1.,left,smoothstep(.62,.72,lie.z)),p2=smoothstep(.72,.80,lie.z)*mix(1.,left,smoothstep(.82,.94,lie.z)),dn=max(p1*(1.-smoothstep(.62,.72,lie.z)),p2*(1.-smoothstep(.82,.94,lie.z)));sh=mix(sh,sh*sh,.7*dn);vec2 e1=f-vec2(.10*sd,.17),e2=f-vec2(-.08*sd,-.22);float g1=p1*exp(-dot(e1,e1)/.034),g2=p2*exp(-dot(e2,e2)/.030),sl=(e1.x*.6+e1.y*.8)*g1+(e2.x*.6+e2.y*.8)*g2;c.rgb=mix(c.rgb,c.rgb*vec3(.90,.84,.81),clamp(.85*(g1+g2)-3.4*min(sl,0.),0.,1.))*(1.+1.1*max(sl,0.));}
 vec3 col=c.rgb;if(h.x>.5){float y=dot(col,vec3(.35,.45,.2));col=vec3(.40,.165,.085)*(.22+.86*y*y)+vec3(.55,.42,.36)*smoothstep(.90,1.,y)*.45;}
 col=touched(col,vec2(0.),vec4(A.xy*.8,mix(1.,A.z,.8),A.w),.75)*(1.-.10*max(0.,h.y-2.));
 a*=h.z;sh=mix(1.,sh,h.z);vec3 under=mix(vec3(.93,.62,.68),vec3(.93,.70,.17),step(1.5,h.y));vec3 tint=vec3(pow(sh,tone.x),sh,pow(sh,tone.y))-sh;o=vec4(under*max(tint,0.),1.-sh);if(lay>.5)o=vec4(col*a,a);}   // the shade darkens green most: light that has been through icing is pink`

// The yellow button, any width: the ends are kept as they were made and the middle is drawn out.
export const BUTV = V3 + `in vec2 q;uniform vec4 box;out vec2 p;` + PUT + `void main(){vec2 m=box.zw*.5+.3;p=box.xy+box.zw*.5+q*m;gl_Position=put(p);}`
export const BUTF = LIE + `in vec2 p;uniform vec4 box,cut,src;uniform sampler2D but,butp;uniform float pressin,show,air;out vec4 o;
// src: the plain button in its picture (left, top, width, height, 0 to 1). cut: units of the picture's width and height, end length in units, seed
float flat_(float x){float s=0.;for(int i=0;i<3;i++){float t=.46+.16*float(i);s=max(s,smoothstep(t,t+.10,show)*smoothstep(.75,.15,abs(x-(.18+.32*float(i)))/.34));}return max(s,smoothstep(.86,1.,show));}
void main(){vec4 A=cub(a0,tor(p)),B=texture(a1,tor(p));vec2 l=p-B.xy-box.xy;if(fr<.5&&show<1.){float f=flat_(clamp(l.x/box.z,0.,1.)),dent=0.;for(int i=0;i<3;i++){float t=.46+.16*float(i);dent+=smoothstep(t,t+.06,show)*(1.-smoothstep(t+.09,t+.17,show))*exp(-pow((l.x/box.z-(.18+.32*float(i)))*box.z/(box.w*.55),2.));}l.y=box.w*.5+(l.y-box.w*.5)/mix(.62,1.+.05*dent,f);}
 float hs=box.w/(src.w*cut.y),pad=.28;float W=src.z*cut.x*hs,e=min(cut.z*hs,box.z*.5);float x=l.x,far=box.z-l.x;float X;if(x<e)X=x;else if(far<e)X=W-far;else{float mid=max(W-2.*e,.01),has=max(box.z-2.*e,.01),t=(x-e)/has;X=has<mid?e+t*mid*1.:e+t*mid;}
 vec2 u=src.xy+vec2(X/(cut.x*hs),l.y/(cut.y*hs));if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)discard;
 float ld=max(0.,log2(float(textureSize(but,0).x)/(cut.x*hs)*V.x));vec4 c=mix(textureLod(but,u,ld),textureLod(butp,u,ld),pressin);
 float near=min(e*.8,.22),mix_=smoothstep(-near,near,x-box.z*.5);if(box.z<e*2.6&&mix_>0.&&mix_<1.){vec2 ul=vec2(src.x+x/(cut.x*hs),u.y),ur=vec2(src.x+(W-far)/(cut.x*hs),u.y);c=mix(mix(textureLod(but,ul,ld),textureLod(butp,ul,ld),pressin),mix(textureLod(but,ur,ld),textureLod(butp,ur,ld),pressin),mix_);}   // a small one: its two ends run into each other
 float a=c.a;
 if(show<1.){float on=1.;if(fr>.5){float y=(l.y-box.w*.5)/(box.w*.5),d=show*(box.z+.5)-.12-l.x-.10*y*y+.035*n1(l.y*3.7+box.x)+.012*n1(l.y*11.);on=smoothstep(-.012,.012,d);c.rgb*=1.+(.13*exp(-pow((d-.09)/.05,2.))-.26*exp(-max(d,0.)*26.))*step(show,.999);}c*=on;a=c.a;}      // laid by the knife: a round lip runs ahead of the stroke
 vec3 col=touched(c.rgb,vec2(0.),vec4(A.xy*.5,mix(1.,A.z,.5),A.w),.6);
 if(air>.001){vec2 su=u-vec2(.16,.24)*air*vec2(1./(cut.x*hs),1./(cut.y*hs));float k=0.;for(int i=0;i<10;i++){float f=sqrt((float(i)+.5)/10.),g=float(i)*2.39996;vec2 e=su+vec2(cos(g),sin(g))*f*(.03+.12*air)/vec2(cut.x*hs,cut.y*hs);k+=step(0.,e.x)*step(e.x,1.)*step(0.,e.y)*step(e.y,1.)*textureLod(but,e,ld+2.).a;}k*=.034;o=vec4(col*(1.-.06*pressin)*1.,a);o=vec4(o.rgb+vec3(.45,.12,.18)*k*(1.-a),a+k*(1.-a));return;}
 o=vec4(col*(1.-.06*pressin),a);}`

// A cake standing clear of the icing. h: how far off it (0 resting height, more as it is lifted towards us). First its shadow, then the cake.
export const FLOATV = V3 + `in vec2 q;uniform vec4 box;uniform vec4 pose;out vec2 w,p;` + PUT + `uniform float big;
void main(){w=q*big*.5+.5;vec2 d=(w-vec2(.5,.62))*box.zw*pose.y;float c=cos(pose.z),s=sin(pose.z);d=vec2(d.x*c-d.y*s,d.x*s+d.y*c);p=box.xy+vec2(.5,.62)*box.zw+d+vec2(0.,-pose.x*.35);gl_Position=put(p);}`
export const SHADEF = V3 + PREC + `in vec2 w,p;uniform sampler2D cake,a0;uniform vec4 box,pose,part,part2,SM;uniform float solid,between;out vec4 o;
float a(vec2 u,float l){vec2 k=step(vec2(0.),u)*step(u,vec2(1.));u=clamp(u,.01,.99);float c=textureLod(cake,part.xy+u*part.zw,l).a;if(between>0.)c=mix(c,textureLod(cake,part2.xy+u*part2.zw,l).a,between);return c*k.x*k.y;}
float soft(vec2 u,float r,float l){float s=0.,t=0.;for(int i=0;i<20;i++){float f=(float(i)+.5)/20.,g=float(i)*2.39996;vec2 d=vec2(cos(g),sin(g))*sqrt(f)*r;float k=1.-.6*f;s+=k*a(u+d,l);t+=k;}return s/t;}
void main(){float h=pose.x;float z=texture(a0,vec2((p.x-SM.x)/SM.z,p.y/SM.w)).w;vec2 u=w-vec2(.045,.060)*(1.+h*2.2)-vec2(.02,.03)*z*8.;
 float near=soft(u,.030+.05*h,3.),far=soft(u-vec2(.035,.05)*(1.+h),.085+.12*h,4.5);float k=(near*.50/(1.+h*1.6)+far*.36/(1.+h*.6))*pose.w;
 o=vec4(mix(vec3(1.),vec3(.60,.20,.28),clamp(k,0.,1.)),1.);}`
export const FLOATF = V3 + PREC + `in vec2 w,p;uniform sampler2D cake;uniform vec4 pose;uniform float pre;out vec4 o;
void main(){if(w.x<0.||w.y<0.||w.x>1.||w.y>1.)discard;vec4 c=texture(cake,w);if(pre<.5)c.rgb*=c.a;o=c*pose.w;}`
// A cake being turned: 16 pictures with their depth. For an angle between two of them, follow the line of sight until it is inside the cake as seen from both sides,
// which finds the surface, then take its colour from whichever picture could see that point.
// eye: scale, top, tilt. geo: height looked at, distance, depth of the cake. th: which picture, and how far towards the next
export const ROUNDF = V3 + PREC + `in vec2 w,p;out vec4 o;uniform sampler2D cake,dep;uniform vec4 pose;uniform vec3 eye,geo;uniform float th;const float N=16.,S=.25,A=.392699;
vec2 cell(vec2 u,float i){return (vec2(mod(i,4.),floor(i/4.))+u)*S;}
float deep(vec2 u,float i){if(u.x<0.||u.y<0.||u.x>=1.||u.y>=1.)return 99.;float v=texelFetch(dep,ivec2(cell(u,i)*vec2(textureSize(dep,0))),0).r*255.;return v<.7?99.:((v-1.)/254.-.5)*2.*geo.z;}
vec4 look(vec2 u,float i,vec2 gx,vec2 gy){vec4 c=textureGrad(cake,cell(clamp(u,.003,.997),i),gx,gy);c.rgb*=c.a;return c;}
float solid(vec2 u,float i){return textureLod(cake,cell(clamp(u,.003,.997),i),0.).a;}
vec3 C,F,U;
vec3 see(vec3 P,float a){vec3 Q=vec3(P.x*cos(a)+P.y*sin(a),-P.x*sin(a)+P.y*cos(a),P.z),q=Q-C;float s=dot(q,F);return vec3(q.x/s/eye.x+.5,(eye.y-dot(q,U)/s)/eye.x,Q.y);}   // where a point falls in a picture taken a further round, and how far back it is there
vec3 rim(vec2 u,float i,float z){vec3 r=vec3(0.);for(int n=0;n<8;n++){vec2 e=vec2(cos(float(n)*.7854),sin(float(n)*.7854))*.0042;float k=smoothstep(.03,.07,abs(deep(u+e,i)-z)/geo.z);r.xy-=e*k;r.z=max(r.z,k);}return r;}   // is this the edge of something in that picture, and which way is clear of it
bool within(vec3 a,vec3 b,float i,float j,out bool one){float x=a.z-deep(a.xy,i),y=b.z-deep(b.xy,j);one=x>=0.||y>=0.;return x>=0.&&y>=0.&&min(x,y)<.12*geo.z&&solid(a.xy,i)>.5&&solid(b.xy,j)>.5;}
float edge;
vec4 ray(vec2 c,float i,float j,float t,vec2 gx,vec2 gy){float a0=-t*A,b0=(1.-t)*A;vec3 d=F+vec3((c.x-.5)*eye.x,0.,0.)+U*(eye.y-c.y*eye.x);float s0=(-geo.z-C.y)/d.y,ds=2.*geo.z/d.y/56.,lo=0.,hi=-1.;bool one=false,k;
 float q=s0,st=ds;for(int n=0;n<110;n++){q+=st;if(q>s0+ds*56.)break;vec3 P=C+d*q;bool x=within(see(P,a0),see(P,b0),i,j,k);if(x&&(one||n==0)){lo=q-st;hi=q;break;}if(k&&!one){one=true;q-=st;st=ds*.2;}else if(one&&!k)st=ds;}
 if(hi<0.){edge=one?1.:0.;return vec4(0.);}
 for(int n=0;n<6;n++){q=(lo+hi)*.5;vec3 P=C+d*q;if(within(see(P,a0),see(P,b0),i,j,k))hi=q;else lo=q;}
 vec3 P=C+d*hi,a=see(P,a0),b=see(P,b0);float za=deep(a.xy,i),zb=deep(b.xy,j),ea=(a.z-za)/geo.z,eb=(b.z-zb)/geo.z,e0=min(abs(ea),abs(eb));vec3 ra=rim(a.xy,i,za),rb=rim(b.xy,j,zb);edge=max(ra.z,rb.z);
 float wa=(1.-t)*exp(-min((ea*ea-e0*e0)*2500.,30.)-ra.z*5.),wb=t*exp(-min((eb*eb-e0*e0)*2500.,30.)-rb.z*5.);vec4 r=(look(a.xy+ra.xy*.5,i,gx,gy)*wa+look(b.xy+rb.xy*.5,j,gx,gy)*wb)/(wa+wb);return r.a>.15?r/r.a:vec4(0.);}
void main(){if(w.x<0.||w.y<0.||w.x>1.||w.y>1.)discard;vec2 dx=dFdx(w),dy=dFdy(w),gx=dx*S,gy=dy*S;float i=floor(th),t=th-i,j=mod(i+1.,N),ce=cos(eye.z),se=sin(eye.z);C=vec3(0.,-ce*geo.y,geo.x+se*geo.y);F=vec3(0.,ce,-se);U=vec3(0.,se,ce);vec4 r;
 if(t<.004)r=look(w,i,gx,gy);else if(t>.996)r=look(w,j,gx,gy);else{r=ray(w-.375*dx-.125*dy,i,j,t,gx,gy);if(edge>.02)r=(r+ray(w+.125*dx-.375*dy,i,j,t,gx,gy)+ray(w+.375*dx+.125*dy,i,j,t,gx,gy)+ray(w-.125*dx+.375*dy,i,j,t,gx,gy))*.25;}
 o=r*pose.w;}`
// A film of a cake being made: colour on the left, cover on the right. Its own shadow is the dark, half covering part.
export const FILMF = V3 + PREC + `in vec2 w,p;uniform sampler2D film;uniform vec4 pose;out vec4 o;
void main(){if(w.x<.002||w.y<.002||w.x>.998||w.y>.998)discard;vec2 e=vec2(.5/960.,0.);vec3 c=texture(film,vec2(clamp(w.x*.5,e.x,.5-e.x*2.),w.y)).rgb;float a=texture(film,vec2(clamp(.5+w.x*.5,.5+e.x*2.,1.),w.y)).r;a=smoothstep(.02,.98,a);float dark=(1.-smoothstep(.06,.30,max(c.r,max(c.g,c.b))))*(1.-smoothstep(.70,.92,a));o=vec4(c*a+dark*a*vec3(.44,.0,.06),a)*pose.w;   // its shadow is pink, like every other one here
}`

// The home cake: solid, a little loose on its foot. Icing heaped against the foot covers the bottom of it.
export const CAKEV = V3 + `in vec2 q;uniform vec4 box;uniform vec3 tilt;out vec2 w,at;` + PUT + `
void main(){w=q*.5+.5;vec2 p=mix(box.xy,box.zw,w),f=vec2(1.95,4.62),d=p-f;d=vec2(d.x*cos(tilt.z)-d.y*sin(tilt.z),d.x*sin(tilt.z)+d.y*cos(tilt.z));p=f+d+tilt.xy;at=p;gl_Position=put(p);}`
export const CAKEF = HEAD.replace('in vec2 v;', 'const vec2 v=vec2(0.);') + CUBIC + LAMP + `in vec2 w,at;out vec4 o;uniform sampler2D cake,a0,hl,hs,shadow;uniform float alpha;
void main(){vec4 c=texture(cake,w);if(c.a<.004)discard;float sd=away(at);
 if(sd>-.10){vec2 n=out_(at);float f=smoothstep(.1,.7,footing(at));if(f>.01){vec2 q=at+n*(max(-sd,0.)+.04);vec4 A=cub(a0,tor(q));
  float pile=.042*(1.-exp(-max(0.,A.w-.014)*14.))*f*(1.+.35*n2(at*9.)),d=-sd,k=smoothstep(pile+.005,pile-.007,d)*smoothstep(.004,.014,pile);
  c.rgb*=1.-.30*smoothstep(pile+.05,pile,d)*smoothstep(.0,.02,pile);
  if(k>0.){float t=clamp(d/max(pile,.01),0.,1.);vec2 g0=(texture(hs,q/HP).rg-.5)*4.,g=mix(A.xy*.6,n*.55,t*t);vec3 r_=pow(clamp(lit(g0+g)/lit(g0),vec3(.4),vec3(1.7)),vec3(.35,.66,.58));
   vec3 e=(texture(hl,q/HP).rgb*r_*mix(vec3(.82,.5,.55),vec3(1.),A.z)+max(0.,shine(g0+g)-shine(g0))*.15)*texture(shadow,q/HP).rgb*1.25;c=mix(c,vec4(e,1.)*c.a,k*step(.0,c.a));}}}
 o=c*alpha;}`
// The gold flowers lie on the icing, so they ride with it, whole.
export const BITV = V3 + `in vec2 q;uniform vec3 bit;uniform vec4 SM;uniform sampler2D a1,field;out vec2 w;uniform vec2 HP;` + PUT + `vec2 tor(vec2 p){return vec2((p.x-SM.x)/SM.z,p.y/SM.w);}
void main(){vec2 c=bit.xy,x=c;for(int i=0;i<7;i++)x=c+textureLod(a1,tor(x),0.).xy;for(int i=0;i<4;i++){float s=(textureLod(field,x/HP,0.).r-.5)*2.;if(s<.11){vec2 e=vec2(.04,0.),g=vec2(textureLod(field,(x+e)/HP,0.).r-textureLod(field,(x-e)/HP,0.).r,textureLod(field,(x+e.yx)/HP,0.).r-textureLod(field,(x-e.yx)/HP,0.).r);x+=g/max(length(g),1e-4)*(.11-s);}}w=vec2((bit.z+q.x*.5+.5)/3.,q.y*.5+.5);gl_Position=put(x+q*.16);}`
export const BITF = V3 + PREC + `in vec2 w;uniform sampler2D bits;uniform float alpha;out vec4 o;void main(){vec3 c=texture(bits,vec2(w.x,w.y*.5)).rgb;float a=texture(bits,vec2(w.x,w.y*.5+.5)).r;o=vec4(c*a,a)*alpha;}`

// Reworking the page. The picture of the old page lies on top of the new icing and is taken away by the tool.
// Scrape: a slanted knife is put down where the finger was; the blade pushes a roll of icing with the old words in it and leaves a thin smear.
// org: where the finger was (units), which way the knife runs, and how far the farthest corner is.
// Smooth: broad palms press one after another, outward from where the finger was; under each the old letters flatten, melt into the sheet and are gone.
const TOOL = `uniform vec4 turn,org;uniform float way,top;  // turn: time 0 to 1, screen width and height in units, seed
float ease(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
// One knife, put down where the finger was. turns/scrape.js makes the list of its strokes. rowOf: middle and half height of a stroke, how it slants and how it bows. run: where it starts and ends, when it starts and how long it takes.
// For stroke i: how far this place is in front of the blade, how far it is from the middle of the stroke (1 at its edge), which way it runs, and how far the blade has come.
uniform vec4 rowOf[7],run[7];uniform float count;
vec4 stroke(vec2 s,int i){vec4 R=rowOf[i],M=run[i];float d=sign(M.y-M.x),q=s.x/turn.y-.5,fi=float(i)+turn.w;float t=(turn.x-M.z)/M.w;
 float y=(s.y-R.x-q*R.z-(q*q*4.-.33)*R.w+.045*n1(s.x*.8+fi*7.)+.020*n1(s.x*3.1+fi*3.))/R.y;
 float p=mix(M.x,M.y,ease(t)),x=d*(s.x-p)+.10*y*n1(fi*2.3)+.05*y*y+.012*n1(s.y*2.6+fi);if(t<=0.||d*(s.x-M.x)<-.06-.10*(1.-y*y)+.03*n1(s.y*9.+fi))x=9.;return vec4(x,y,d,abs(p-M.x));}
const int PALMS=9;
vec4 palms(vec2 s){float done=0.,h=0.;vec2 g=vec2(0.);float asp=turn.z/turn.y;for(int i=0;i<PALMS;i++){float fi=float(i);float row=floor(fi/ (asp>1.2?2.:asp>.75?3.:3.));float n=asp>1.2?2.:3.;float rows=ceil(9./n);vec2 c=vec2((mod(fi,n)+.5+.18*n1(fi*7.3+turn.w))/n*turn.y,(row+.5+.16*n1(fi*3.1+2.))/rows*turn.z);if(asp>1.2&&i==8)c.x=turn.y*.5;float R=.78*max(turn.y/n,turn.z/rows);float t0=min(length(c-org.xy)/org.w,1.)*.62;float k=clamp((turn.x-t0)/.38,0.,1.);vec2 d=(s-c);d.y*=.92;float r=length(d)/R*(1.+.10*n2(s*1.1+fi));float grow=ease(k*1.6);float on=smoothstep(grow*1.25+.02,grow*1.25-.45,r)*smoothstep(0.,.12,k);done=max(done,on*ease(k*1.5));float push=sin(3.1416*min(k*1.05,1.))*exp(-r*r*2.2);h=max(h,push);vec2 dg=d*push*4.4/(R*R);g+=dg*.055;}return vec4(done,h,g);}
`
export const TURN = V3 + PREC + 'in vec2 v;uniform float fr;uniform vec4 V;uniform vec2 C;' + NOISE + LAMP + TOOL + `uniform sampler2D old,oldw;out vec4 o;
void main(){vec2 u=vec2(gl_FragCoord.x/C.x,gl_FragCoord.y/C.y);vec2 s=vec2(u.x*turn.y,(1.-u.y)*(turn.z+top)-top);if(s.y<0.)discard;
 if(way<.5){int n=int(count);float done=0.,dir=1.,a=9.,yl=0.,W=.2,hit=0.,lip=0.,k0=0.,come=0.,pull=0.;vec2 px=vec2(1./turn.y,0.);
  for(int i=0;i<n;i++){vec4 b=stroke(s,i);float rag=.97-.07*max(0.,n1(s.x*2.3+float(i)*4.)+.5*n1(s.x*9.+s.y*5.));if(b.x>8.)continue;float by=(abs(b.y)-rag)/.16;if(by>0.){if(by<1.&&b.x<=0.)pull=b.z*sq(1.-by)*.20*(.65+.35*n1(s.x*3.+float(i)))*smoothstep(0.,.3,b.w+b.x);continue;}     // the last stroke to have come here is the one that counts; beside it the icing is dragged along
   float full=smoothstep(.05,1.7,b.w),r=sqrt(max(0.,1.-pow(abs(b.y)/rag,3.5)));float w=(.13+.19*full)*(.16+.84*r)*(1.+.24*n1(s.y*1.7+float(i)*5.+turn.w)+.10*n1(s.y*4.3+float(i)));
   if(b.x<=0.){done=1.;hit=0.;a=b.x;yl=b.y;dir=b.z;k0=float(i);come=b.w+b.x;lip=smoothstep(.62,.95,abs(b.y));}else if(b.x<w){hit=1.;a=b.x;yl=b.y;W=w;dir=b.z;k0=float(i);}}
  float shade=0.;for(int i=0;i<n;i++){if(done>.5&&hit<.5&&float(i)==k0)continue;vec4 b=stroke(s+vec2(-.05,-.07),i);if(b.x>0.&&b.x<.8&&abs(b.y)<1.)shade=max(shade,exp(-max(b.x-.16,0.)*4.)*smoothstep(.8,.45,b.x)*smoothstep(1.,.55,abs(b.y)));}
  vec4 gather=vec4(0.);float wt=0.,ragged=.5+.5*n1(s.y*55.)*.7+.3*n1(s.y*140.);if(hit>.5||done>.5&&a>-1.8)for(int i=0;i<20;i++){float d=(float(i)+ragged)*.12;float g=exp(-d*.55);vec2 q=u-px*dir*(d-max(a,0.)*.2);if(hit>.5)q.y+=(n1(d*6.+s.y*3.)*.10+n1(s.y*31.+d*17.)*.045)/turn.z;gather+=g*texture(oldw,q);wt+=g;}
  gather/=max(wt,.001);gather.a=clamp(gather.a*1.7,0.,1.);gather.rgb*=1.7;
  if(hit>.5){                                                                                     // the roll in front of the blade: tall and round against it, thinning to its two ends, the old words marbled through it
   float t=a/W,e=clamp((t-.30)/.70,-.55,.965),slope=e/sqrt(1.-e*e),in_=1.-smoothstep(.93,1.,t);float along=(n1(s.y*3.1+k0*3.)-n1(s.y*3.1+.16+k0*3.))*1.3+sign(yl)*pow(abs(yl),6.)*1.1;
   vec2 g=vec2(-dir*slope*.60,along*-.55);vec3 r=lit(g)/lit(vec2(0.));float turnd=asin(e)*1.2+a*0.+turn.x*9.;float vein=n1(s.y*4.+turnd*1.3)+.6*n1(s.y*11.-turnd*2.1);
   vec3 pink=textureLod(old,u+px*dir*(W+.3),6.).rgb;pink=mix(vec3(.945,.62,.665),pink,.5);vec3 col=mix(pink,gather.rgb/max(gather.a,.01),clamp(gather.a*1.5,0.,1.)*smoothstep(-.25,.8,vein)*.85);
   col*=pow(clamp(r,vec3(.35),vec3(1.5)),mix(vec3(.6),vec3(.45,.9,.8),step(r,vec3(1.))));col+=max(shine(g)-shine(vec2(0.)),0.)*.17;
   vec4 under=done>.5?vec4(vec3(.62,.28,.36),1.)*shade*.47:vec4(texture(old,u).rgb*mix(vec3(1.),vec3(.76,.58,.63),shade*.64),1.);o=vec4(col,1.)*in_+under*(1.-in_);}
  else if(done>.5){float streak=.5+.5*n1(s.y*13.+k0*5.)*(.6+.4*n1(s.y*41.));float g=exp(a*1.9)*gather.a*(.14+.45*streak*streak);o=vec4(gather.rgb/max(gather.a,.01)*g,g);
   float fresh=exp(a*.55),edge=.20*smoothstep(-.07,0.,a)+lip*fresh*.11*(yl>0.?1.:.4)*(.55+.45*n1(s.x*1.9+k0*5.));o=o*(1.-edge)+vec4(vec3(.66,.30,.38)*edge,edge);o.rgb+=(1.-smoothstep(.0,.15,abs(abs(yl)-.80)))*fresh*.07*max(0.,.5+.9*n1(s.x*1.7+k0*3.));float d=shade*.47;o=o*(1.-d)+vec4(vec3(.62,.28,.36)*d,d);
   float left=smoothstep(.55,.0,come+.22*n1(s.y*17.+k0)+.10*n1(s.y*43.))*smoothstep(-1.9,-.4,a)*step(k0,.5);if(left>0.)o=mix(o,vec4(texture(old,u-px*dir*max(come,0.)*.6).rgb,1.),left);}      // where the blade was put down it has not bitten yet: the old icing is drawn out from there, then taken      // a thin ridge is left at the side of a stroke; it settles as the next page is laid
  else o=vec4(texture(old,u-px*pull).rgb*mix(vec3(1.),vec3(.76,.58,.63),shade*.64),1.);
 }else{vec4 k=palms(s);float m=k.x;vec4 c=textureLod(old,u,m*4.5);float a=1.-smoothstep(.45,1.,m);vec3 r=lit(k.zw*2.6)/lit(vec2(0.));o=vec4(c.rgb*a,a);float d=1.-min(r.g,1.),l=max(r.g-1.,0.);o=o*(1.-d*.75)+vec4(vec3(.55,.22,.30)*d*.75,d*.75);o.rgb+=l*.35*vec3(1.,.93,.92)*o.a+l*.18;}
}`
export const COPY = V3 + PREC + `in vec2 v;uniform sampler2D c;out vec4 o;void main(){o=texture(c,v);}`
// A loading film laid exactly where the home icing will be, going over into it at the end; outside the picture it is not drawn: nothing is flipped.
export const LOAD = V3 + PREC + `in vec2 v;uniform vec4 V;uniform sampler2D film;uniform float alpha;out vec4 o;uniform vec2 HP;
void main(){vec2 p=vec2(gl_FragCoord.x,V.w-gl_FragCoord.y)*V.x+V.yz;vec2 u=p/HP;float in_=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);o=vec4(texture(film,clamp(u,.002,.998)).rgb*alpha*in_,alpha*in_);}`
export const SMOOTH = V3 + PREC + `in vec2 v;uniform sampler2D c;out vec4 o;void main(){vec2 e=1./vec2(textureSize(c,0));vec4 s=vec4(0.);float w=0.;for(int i=-3;i<4;i++)for(int j=-3;j<4;j++){float k=exp(-float(i*i+j*j)*.22);s+=k*texture(c,v+vec2(i,j)*e);w+=k;}o=s/w;}`
export const JOIN = V3 + PREC + `in vec2 v;uniform sampler2D c,a;out vec4 o;void main(){float k=texture(a,v).r;k=k<.008?0.:k;o=vec4(texture(c,v).rgb*k,k);}`
// a baked picture of words has colour, then cover, then shade and time below each other: put them where the word shader reads them
export const SPLIT = V3 + PREC + `in vec2 v;uniform sampler2D c;uniform float half_;out vec4 o;void main(){if(half_<.5)o=vec4(texture(c,vec2(v.x,v.y*.4)).rgb,texture(c,vec2(v.x,.4+v.y*.4)).r);else o=vec4(texture(c,vec2(v.x*.5,.8+v.y*.2)).r,texture(c,vec2(.5+v.x*.5,.8+v.y*.2)).r,0.,1.);}`
