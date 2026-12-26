"""offset palette knife from above. 1 unit = 100 px. local x: heel to tip, +y: working edge"""
from common import *
from mathutils import Matrix
SPP=int(sys.argv[1]); SC=float(sys.argv[2]); which=sys.argv[3].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
root=bpy.data.objects.new("root",None); S.collection.objects.link(root)
# --- blade + crank + tang, one forged strip. s runs from the handle to the tip
L,CR=5.2,1.0; HW=.54; RISE=.50
s=np.concatenate([np.linspace(-CR-.5,0,90,endpoint=False),np.linspace(0,L-.55,150,endpoint=False),L-.55+.55*np.sin(np.linspace(0,np.pi/2,60))])
hw=.15+(HW*.86-.15)*ss(-.10,.75,s)+(HW*.14)*ss(.4,L*.9,s); k=np.clip((s-(L-.55))/.55,0,1); hw=hw*np.maximum(1-k**2.3,0)**(1/2.3)+.004
v=np.linspace(-1,1,61); v=np.sign(v)*np.abs(v)**.75; X,V=np.meshgrid(s,v,indexing="ij"); Y=V*hw[:,None]
flex=lambda x:.20*np.clip(x/L,0,1)**2                        # spring steel bends as it presses down
crank=lambda x:RISE*(1-ss(-CR,.02,x))
TILT=math.tan(math.radians(7))
def zblade(x,y): return .05+crank(x)+flex(L-x)*1.0+(HW-y)*TILT*ss(-.6,.6,x)+HW*TILT*(1-ss(-.6,.6,x))+.05*(1-(y/HW)**2)*ss(0,1,x)
Zt=zblade(X,Y); bev=.016*np.minimum(1,(1-np.abs(V))*9)
top=np.stack([X,Y,Zt+bev],-1); bot=np.stack([X,Y,Zt-.012],-1)
st=steel(.10,.035,(.25,14,14)); parts=[grid("top",top,st,flip=True),grid("bot",bot,st)]
rim=np.concatenate([top[:,0],top[::-1,-1]]); rb=np.concatenate([bot[:,0],bot[::-1,-1]]); parts.append(grid("rim",np.stack([rim,rb]),st))
# --- bolster and handle
x1=-CR-.28; HL=3.75; zc=.05+RISE+flex(L-x1)+HW*TILT+.0
def tube(x,a,b,m,pw=2.5,n=120,zoff=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False); c,q=np.cos(t),np.sin(t); f=lambda u:np.sign(u)*np.abs(u)**(2/pw)
    P=np.stack([np.broadcast_to(x[:,None],(len(x),n)),a[:,None]*f(c),zc+zoff+b[:,None]*f(q)],-1); return grid("tube",P,m,wrap=True)
u=np.linspace(0,1,40); xb=x1-.42*u; parts.append(tube(xb,(.17+.17*ss(0,.55,u))*np.where(u<.03,.9,1),(.09+.15*ss(0,.55,u)),steel(.12,.02,(1,1,1)),pw=2.2))
u=np.r_[np.linspace(0,.02,8),np.linspace(.025,.93,120),.93+.07*np.sin(np.linspace(0,np.pi/2,40))[1:]]; xh=x1-.40-HL*u
cap=np.maximum(1-np.clip((u-.93)/.07,0,1)**2.2,0)**(1/2.2)+.002; ein=np.sqrt(np.clip(u/.018,0.05,1))
a=(.345+.075*np.sin(np.pi*np.clip(u/.62,0,1))+.085*ss(.55,.95,u))*cap*(.93+.07*ein); b=(.24+.05*np.sin(np.pi*u))*cap*(.93+.07*ein)
wd=wood(.8); parts.append(tube(xh,a,b,wd,pw=2.7))
rv=steel(.16,.03,(1,1,1),(.86,.70,.42))
for q in (.17,.46,.75):
    r=np.linspace(0,1,14); t=np.linspace(0,2*np.pi,48,endpoint=False); R=.092*np.sin(r*np.pi/2); x=x1-.40-HL*q; i=np.argmin(abs(u-q))
    P=np.stack([x+R[:,None]*np.cos(t),R[:,None]*np.sin(t),np.broadcast_to((zc+b[i]-.012+.030*np.cos(r*np.pi/2))[:,None],(14,48))],-1); parts.append(grid("rivet",P,rv,wrap=True))
    R=np.array([.092,.108,.118]); P=np.stack([x+R[:,None]*np.cos(t),R[:,None]*np.sin(t),np.broadcast_to((zc+b[i]+np.array([-.012,-.004,-.03]))[:,None],(3,48))],-1); parts.append(grid("seat",P,mat("#2b1408",rough=.6,sss=0),wrap=True))
# --- cream heaped in front of the working edge
rng=np.random.default_rng(3); G=300; X0,X1=.25,L+.10; w=int((X1-X0)*140); h=int(1.5*140); xx=np.linspace(X0,X1,w); yy=np.linspace(-.55,.95,h)     # yy measured from the edge
def n1(f,sd): return ndi.gaussian_filter1d(np.random.default_rng(sd).standard_normal(w),w/f,mode="reflect")
def nn(f,sd): z=n1(f,sd); return z/z.std()
endt=ss(X0,X0+.9,xx)*(1-ss(L-1.05,L-.10,xx)); edge=np.interp(xx,s,hw)           # follows the rounded tip
out=(.40+.055*nn(9,1)+.035*nn(28,2)+.02*nn(70,8))*(.25+.75*endt)*(1+.35*ss(2,L-.8,xx)); inn=(.10+.035*nn(10,3)+.02*nn(40,4))*(.3+.7*endt)
XX,YY=np.meshgrid(xx,yy); sh=XX-.25*YY                                                                              # folds lean backwards
t=np.where(YY>0,YY/out,-YY/inn); body=np.sqrt(np.clip(1-t**2.4,0,1))
def W2(fx,fy,sd):
    z=ndi.gaussian_filter(np.random.default_rng(sd).standard_normal((h,w)),(h/fy,w/fx)); z/=z.std(); return ndi.map_coordinates(z,[np.broadcast_to(np.arange(h)[:,None],(h,w)),(sh-X0)/(X1-X0)*w],order=1,mode="reflect")
fold=W2(26,3,5); fine=W2(110,3,6); lumps=W2(12,5,7)
# cream rolls up in front of the blade: long folds lapped over each other, running with the edge
def lin1(f,sd): return nn(f,sd)[None]
pk=sum(h_*np.exp(-np.abs((xx-c)/w_)**(1.5 if xx is None else 1.7)) for c,h_,w_ in ((1.15,.10,.22),(2.35,.20,.20),(2.95,.08,.30),(4.05,.16,.26)))
out2=out*(.86+.10*nn(5,41)+.04*nn(16,42))+pk*endt; t=np.where(YY>0,YY/out2,-YY/inn); body=np.sqrt(np.clip(1-np.abs(t)**2.2,0,1))
sk=XX+.55*YY; xi=np.clip((sk-X0)/(X1-X0)*(w-1),0,w-1)
def al(f,sd): return ndi.map_coordinates(nn(f,sd),[xi],order=1)
H=body*(.20+.05*al(6,43)+.02*al(17,44))*(.4+.6*endt)
for q,(c,wd,am) in enumerate(((.15,.30,.12),(.46,.26,.10),(.74,.22,.075))):              # each fold: slow rise, sharp lip
    u=(t-c-.13*al(5,50+q)-.05*al(13,60+q))/wd; H+=body**.7*am*np.clip(.75+.55*al(7,70+q),0,1.5)*np.where(u<0,np.exp(-(u/.95)**2),np.exp(-(u/.20)**2))
ln=W2(5,60,31)*.6+W2(9,130,32)*.4; ob=W2(90,7,33)
H+=(.010*ln+.006*ob+.010*lumps)*np.clip(H*7,0,1); H=np.maximum(H,0)
H=ndi.gaussian_filter(H,.8); ok=(H>.010)&(xx[None]<L-.13)
yl=edge[None]+YY; base=np.where(YY>0,0,zblade(XX,np.minimum(yl,HW))+.012); base=np.where(YY>0,np.maximum(0,(zblade(XX,yl))*np.exp(-YY/.05)),base)
P=np.stack([XX,yl,base+H-.012],-1); cr=butter("#fbf4e6",.10,.02,size=.35,sss=.35)
i=np.arange(h*w).reshape(h,w); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)[:,::-1]; f=f[ok.ravel()[f].all(1)]
ridge=mesh("ridge",P.reshape(-1,3),f,cr); 
# thin greasy film the blade has picked up
g2=int(L*90),70; a_,b_=np.meshgrid(np.linspace(.5,L-.25,g2[0]),np.linspace(-.42,.5,g2[1]),indexing="ij"); z=ndi.gaussian_filter(rng.standard_normal(g2),(26,1.6)); z/=z.std(); z2=ndi.gaussian_filter(rng.standard_normal(g2),(8,5)); z2/=z2.std()
m=z*.55+z2*.35+(b_-.30)*5.2; ok2=m>.25; P=np.stack([a_,b_,zblade(a_,b_)+.017+.028*np.sqrt(np.clip(m-.25,0,1.2))],-1)
i=np.arange(g2[0]*g2[1]).reshape(g2); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); f=f[ok2.ravel()[f].all(1)]; film=mesh("film",P.reshape(-1,3),f,cr)
for o in parts+[ridge,film]: o.parent=root
ANG=238; root.rotation_euler=(0,0,math.radians(ANG)); catcher(0)
# --- frame: 900 px long side
M=Matrix.Rotation(math.radians(ANG),4,"Z"); ends=[M@Vector((L,0,0)),M@Vector((x1-.4-HL,0,0))]; ex=M@Vector((L*.5,HW,0))
hgt=9.0; wid=7.2; cx=(ends[0].x+ends[1].x)/2+.10; cy=(ends[0].y+ends[1].y)/2-.08
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=max(hgt,wid)/float(os.environ.get("FIT",".925")); co=bpy.data.objects.new("c",c); S.collection.objects.link(co); S.camera=co; co.location=(cx,cy,30); c.clip_end=100
engine(round(wid*100*SC),round(hgt*100*SC),SPP)
px=lambda p:(round((p.x-cx)*900/c.ortho_scale+wid*50,1),round(hgt*50-(p.y-cy)*900/c.ortho_scale,1))
print("EDGE heel",px(M@Vector((.75,float(np.interp(.75,s,hw)),0))),"tip",px(M@Vector((L-.45,float(np.interp(L-.45,s,hw)),0))),"point",px(M@Vector((L,0,0))),"end",px(ends[1]))
ax=(M@Vector((1,.45,0))).normalized(); ax=(ax.x*.98,ax.y*.98,.2)
studio((.97,.95,.93),.60,ax,[(0,.06),(.38,.10),(.47,.16),(.515,.95),(.59,.80),(.62,.22),(.675,.16),(.70,1.05),(.77,.85),(.80,.12),(1,.4)],1.0)
area((-6,6.5,12),(0,0,0),(5,5),1750,(1,.95,.88)); area((8,3,9),(0,0,0),(2.5,8),160,(.9,.94,1),False)
for n in which:
    ridge.hide_render=film.hide_render=(n=="knife-clean"); render(n)
TURN.release()
