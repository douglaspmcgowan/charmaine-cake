"""cut sequence. usage: cake.py size spp prefix frame,frame,...   1 unit = cake radius. azimuth 0 faces the camera, + to the right"""
from common import *
SZ,SPP,PRE,FR=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],[int(x) for x in sys.argv[4].split(",")]
Q=float(os.environ.get("Q","1"))                    # mesh density
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; rng=np.random.default_rng(4)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); rad=math.radians
H,b,PX=.78,.07,420; C1,C2=rad(64),rad(16)
dirv=lambda a:np.array([math.sin(a),-math.cos(a),0.]); perp=lambda a:np.array([math.cos(a),math.sin(a),0.])
# ================= knife choreography: (azimuth deg, tip height, tilt deg, radial slide)
POSE={0:(64,1.20,15,.02),1:(64,.94,14,.0),2:(64,.52,10,.05),3:(64,.13,4,.0),4:(64,.003,0,.02),5:(64,.55,6,.06),6:(41,1.12,14,.02),7:(16,.83,13,.0),8:(16,.30,7,.05),9:(16,.003,0,.02),10:(16,.62,7,.05),11:(14,1.42,17,.04),12:(12,2.05,22,.05)}
def cut_depth(c,f,r):
    """lowest point the edge has reached at radius r, for cut c, up to frame f"""
    z=np.full(np.shape(r),9.)
    fs=[k for k in range(min(f,12)+1) if abs(rad(POSE[k][0])-c)<.01]
    for i,k in enumerate(fs):
        for t in ((1.,) if i==0 else np.linspace(0,1,12)):
            p0=POSE[fs[i-1]] if i else POSE[k]; p=[(1-t)*x+t*y for x,y in zip(p0,POSE[k])]; z=np.minimum(z,p[1]+(r-p[3])*math.tan(rad(p[2])))
    return z
kn=[ndi.gaussian_filter(np.random.default_rng(s).standard_normal((200,200)),6) for s in (1,2)]; kn=[k/k.std() for k in kn]
def kerf(c,f,r,z):
    zc=cut_depth(c,f,r); op=ss(-.002,.05,z-zc)*ss(-.004,.05,r); p=POSE.get(f)
    here=p and abs(rad(p[0])-c)<.01; blade=ss(0,.05,z-(p[1]+(r-p[3])*math.tan(rad(p[2])))) if here else 0
    n=ndi.map_coordinates(kn[0 if c==C1 else 1],[np.clip(z*180,0,199),np.clip(r*180,0,199)],order=1)
    return op*np.maximum(.0135*blade,.0065+.0022*n)
# ================= frosting shell
sh_,sc_,th_,tc_=(PN[k] for k in ("side_h","side_c","top_h","top_c")); sh_=ndi.gaussian_filter(sh_,1.0,mode=("nearest","wrap")); th_=ndi.gaussian_filter(th_,1.0)
sm,tm=sh_.mean(),th_.mean()
def smp(im,y,x,wrap):
    x=np.mod(x,im.shape[1]-1) if wrap else x; y,x=np.broadcast_arrays(y,x)
    if im.ndim==2: return ndi.map_coordinates(im,[y,x],order=1,mode="nearest")
    return np.stack([ndi.map_coordinates(im[...,k],[y,x],order=1,mode="nearest") for k in range(3)],-1)
nz=int(230*Q); nc=int(26*Q); nt=int(300*Q); ph=np.linspace(0,np.pi/2,nc)
pr=np.r_[np.ones(nz),1-b+b*np.cos(ph)[1:],np.linspace(1-b,0,nt)[1:]]; pz=np.r_[np.linspace(0,H-b,nz),H-b+b*np.sin(ph)[1:],np.full(nt-1,H)]
nr=np.r_[np.ones(nz),np.cos(ph)[1:],np.zeros(nt-1)]; nzz=np.r_[np.zeros(nz),np.sin(ph)[1:],np.ones(nt-1)]
def shell(name,az):
    A=az[None]; R,Z,NR,NZ=(q[:,None] for q in (pr,pz,nr,nzz)); arc=Z+np.where(NZ>0,(np.arcsin(np.clip(NZ,0,1))*b-(Z-(H-b)))*(NZ<1),0)
    row=(.86-arc)*PX; hs=smp(sh_,row,A/(2*np.pi)*sh_.shape[1],True)-sm; cs=smp(sc_,row,A/(2*np.pi)*sh_.shape[1],True)
    x,y=R*np.sin(A),-R*np.cos(A); c0=th_.shape[0]/2; ht=smp(th_,c0-y*PX,c0+x*PX,False)-tm; ct=smp(tc_,c0-y*PX,c0+x*PX,False)
    w=ss(.25,.85,NZ); h=(hs*(1-w)+ht*w)*1.45+.012*(1-ss(0,.05,Z))*(NR>.9); col=cs*(1-w[...,None])+ct*w[...,None]
    rr=R+NR*h; zz=Z+NZ*h
    return np.stack([rr*np.sin(A),-rr*np.cos(A),np.broadcast_to(zz,rr.shape)],-1),col
def azr(a0,a1,fine):
    """fine near the knife cuts and where the camera sees it"""
    a=[a0]; 
    while a[-1]<a1:
        e=min(a[-1]-a0,a1-a[-1]); m=(a[-1]+np.pi)%(2*np.pi)-np.pi; st=.0036 if abs(m)<rad(112) else .02
        a.append(a[-1]+max(.0008,min(st,.0012+e*.12))/Q)
    a=np.array(a); return a0+(a-a0)*(a1-a0)/(a[-1]-a0)
cream=butter("#ffffff",.10,.024,attr="col",sss=.6); cream.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value=(1.,.86,.72)
azA,azB=azr(C1,C2+2*np.pi,1),azr(C2,C1,1); PA,cA=shell("A",azA); PB,cB=shell("B",azB); print("verts",PA.size//3,PB.size//3,flush=True)
oA=oB=None
def drop(o):
    if o: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def whole(a,b,f):
    """one skin while the slice is still in place: welded wherever the blade has not been yet"""
    nA,nB=a.shape[1],b.shape[1]; n=a.shape[0]; ia=np.arange(n*nA).reshape(n,nA); ib=np.arange(n*nB).reshape(n,nB)+n*nA
    for c,ca,cb_ in ((C1,0,-1),(C2,-1,0)):
        q=a[:,ca]; shut=kerf(c,f,np.maximum(q@dirv(c),0),q[:,2])<1e-5; ib[shut,cb_]=ia[shut,ca]
    fs=[np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4) for i in (ia,ib)]
    return mesh("cake",np.vstack([a.reshape(-1,3),b.reshape(-1,3)]),np.vstack(fs),cream,colors=np.vstack([cA.reshape(-1,3),cB.reshape(-1,3)]))
def deform(P,sg1,sg2,f):
    P=P.copy(); z=P[...,2]
    for c,sg in ((C1,sg1),(C2,sg2)):
        al=P[...,0]*math.sin(c)-P[...,1]*math.cos(c); d=np.abs(P[...,0]*math.cos(c)+P[...,1]*math.sin(c)); near=(d<.2)&(al>-.05)
        k=np.zeros(z.shape); k[near]=kerf(c,f,al[near],z[near]); w=np.exp(-d/.04); P[...,:2]+=(sg*k*w)[...,None]*perp(c)[:2]
        n=ndi.map_coordinates(kn[0],[np.clip(al*190,0,199),np.full(al.shape,60+40*sg)],order=1); cutk=np.clip(k/.006,0,1); tp=ss(H-.09,H-.02,z)
        P[...,2]-=cutk*tp*(np.exp(-(d/.014)**2)*(.013+.005*n)-np.exp(-((d-.036)/.016)**2)*(.006+.003*n))      # blade drags the lip down, cream swells beside it
        ot=cutk*(1-tp)*(np.exp(-((d-.022)/.014)**2)*(.006+.003*n)); er=P[...,:2]/(np.linalg.norm(P[...,:2],axis=-1,keepdims=True)+1e-6); P[...,:2]+=ot[...,None]*er
    return P
def setco(o,P): o.data.vertices.foreach_set("co",P.astype(np.float32).ravel()); o.data.update()
# ================= the inside
def interior(seed):
    n=1100; h=950; X,Z=np.meshgrid(np.arange(n)/1000,np.arange(h)/1000); f=lambda k,s:noise(1100,k,seed*10+s)[:h,:n]
    warp=.008*f(5,1)+.003*f(22,2); cr=np.zeros(X.shape,bool); ja=cr.copy(); lay=[(.262,.050,.024),(.515,.052,.022)]
    for q,(c,th,tj) in enumerate(lay):
        dz=Z-c-warp-.005*np.sin(X*7+q*2); cr|=np.abs(dz)<th/2*(1+.26*f(9,3+q)); ja|=(dz>th/2*.8)&(dz<th/2+tj*(1+.45*f(12,7+q)))
    coat=(X>1-.062+.007*f(12,11))|(Z>H-.058+.006*f(12,12))
    # what the blade pulled down with it
    ln=noise(1100,150,seed+70)[0]*.55+noise(1100,34,seed+71)[0]*.8; ln2=noise(1100,190,seed+72)[0]*.6+noise(1100,40,seed+73)[0]*.7
    def drag(m,L,l,thick):
        out=np.zeros(m.shape); Ln=np.clip(L*(.25+l),0,L*2.4)
        for s in range(1,int(L*2400),2): out[:-s]=np.maximum(out[:-s],m[s:]*np.clip((Ln*1000-s)/18,0,1))
        return out*np.clip(thick+.35*f(120,80),0,1)
    sc=drag(coat&(Z>H-.075)&(X<.96),.034,ln,.70); sf=drag(cr,.012,ln2,.6); sj=drag(ja,.020,ln,.7)*(~cr*.6+.4)
    pores=np.zeros(X.shape)
    for cnt,dep,s in ((300,1.,1),(1700,.62,2),(8000,.36,3)):
        d_,_=worley(1100,cnt,seed*7+s); d_=d_[:h,:n]; rd=1100/math.sqrt(cnt)*(.35+.13*f(16,20+s)); pores=np.maximum(pores,dep*np.sqrt(np.clip(1-(d_/np.maximum(rd,1))**2,0,1))*(f(9,30+s)>-.35))
    pores=ndi.gaussian_filter(pores,.7); fl=.5*f(60,40)+.35*f(130,41)+.3*f(260,42)
    hs=-.026*pores+.0045*fl+.004*f(7,43)-.004; soft=np.clip(np.maximum.reduce([cr*1.,coat*1.,sc,sf]),0,1); jj=np.clip(np.maximum(ja*1.,sj),0,1)
    sme=noise(1100,60,seed*3,aniso=(1,.12))[:h,:n]; hc=.001+.0014*sme; Hh=hs*(1-soft)+hc*soft; Hh=np.where(ja,.002+.003*f(26,46),Hh*(1-jj)+jj*np.maximum(Hh,-.002)); e=ndi.binary_dilation(cr|ja|coat,iterations=2); Hh=np.where(e,ndi.gaussian_filter(Hh,1.5),Hh)
    base,dark,pale=(np.array(lin(x)) for x in ("#f2bf68","#bb7a2e","#fbe2a4")); k=np.clip(pores*.58+.09*f(6,50)+.04,0,1)[...,None]; col=base*(1-k)+dark*k; q=np.clip(.28*fl,0,.5)[...,None]; col=col*(1-q)+pale*q
    ed=np.min([np.abs(Z-c-s*(th/2+tj*(s>0))) for c,th,tj in lay for s in (-1,1)]+[np.abs(Z-H+.06),np.abs(Z)],axis=0); t=np.clip(1-ed/.02,0,1)[...,None]*.38; col=col*(1-t)+np.array(lin("#c07a34"))*t
    bl=ndi.gaussian_filter(ja*1.,6)[...,None]*.6; col=col*(1-bl)+np.array(lin("#a81f33"))*bl
    col=col*(1-soft[...,None])+np.array(lin("#f8f3e8"))*soft[...,None]; col=col*(1-jj[...,None]*.93)+np.array(lin("#9c1024"))*jj[...,None]*.93
    wet=.86*(1-soft)+.42*soft; wet=wet*(1-jj)+.12*jj; return Hh,col,wet
fm=mat("#ffffff",rough=.8,sss=.7,scale=.03,attr="col",spec=.35); fm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value=(1.,.82,.66); n_,l_=fm.node_tree.nodes,fm.node_tree.links; at=n_.new("ShaderNodeVertexColor"); at.layer_name="wet"; l_.new(at.outputs["Color"],n_["Principled BSDF"].inputs["Roughness"])
class Face:
    """a cut side, stitched to the shell's own edge vertices so it can never gap"""
    def __init__(s,c,sg,n,seed): s.c,s.sg,s.n=c,sg,n; s.tex=interior(seed); s.o=s.col=None
    def update(s,seam,f):
        d,p=dirv(s.c),perp(s.c); ar=seam@d; az=seam[:,2]; off=seam@p; t=np.linspace(0,1,s.n)[:,None]; R,Z=t*ar,t*az
        k=kerf(s.c,f,np.maximum(R,0),Z)*s.sg; rim=np.clip((1-t)/.02,0,1); k=k*(rim)+off*(1-rim); T=[np.clip(Z*1000,0,949),np.clip(R*1000,0,1099)]
        hh=ndi.map_coordinates(s.tex[0],T,order=1)*rim*np.clip(np.abs(R)/.03,0,1); P=R[...,None]*d+Z[...,None]*np.array([0,0,1.])+(k-hh*s.sg)[...,None]*p
        if s.col is None: s.col=np.stack([ndi.map_coordinates(s.tex[1][...,i],T,order=1) for i in range(3)],-1).reshape(-1,3); s.w=ndi.map_coordinates(s.tex[2],T,order=1).ravel()
        drop(s.o); s.o=None; h_,w_=P.shape[:2]; i=np.arange(h_*w_).reshape(h_,w_); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        if f<11: ok=(Z>cut_depth(s.c,f,R)-.004).ravel(); F=F[ok[F].all(1)]
        if len(F)<9: return
        s.o=mesh("face",P.reshape(-1,3),F[:,::-1] if s.sg>0 else F,fm,colors=s.col); w=np.zeros(len(s.o.data.vertices)); w[:]=s.w
        a=s.o.data.color_attributes.new("wet","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.c_[w,w,w,np.ones_like(w)].astype(np.float32).ravel())
nf=int(520*Q); fA1,fA2,fB1,fB2=Face(C1,1,nf,1),Face(C2,-1,70,3),Face(C1,-1,70,3),Face(C2,1,nf,2)
# signs: A lies beyond C1 (+) and before C2 (-); B the other way round
for fc in (fA1,fA2,fB1,fB2): pass
# ================= flowers
pm=butter("#ffffff",.08,.012,attr="col",sss=.12,size=2.); root=bpy.data.objects.new("slice",None); S.collection.objects.link(root)
def bloom(kind,x,y,R,rot=0,tip=(0,0),z=H+.02,parent=None):
    M=Vector((tip[0],tip[1],1)).to_track_quat("Z","Y").to_matrix().to_4x4(); from mathutils import Matrix
    M=Matrix.Translation((x,y,z))@M@Matrix.Rotation(rot,4,"Z")@Matrix.Scale(R,4); j=0
    while f"fl_{kind}_{j}_p" in PN:
        o=grid("petal",PN[f"fl_{kind}_{j}_p"].astype(float),pm,PN[f"fl_{kind}_{j}_c"]*(np.array([1.35,1.38,1.25]) if kind in('ra','bb','pk') else 1.12),flip=True); o.matrix_world=M; j+=1
        if parent:o.parent=parent
def leaf(x,y,a,L,lift=.35,parent=None,z=H+.03):
    from mathutils import Matrix
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,"Z")@Matrix.Rotation(-lift,4,"Y")@Matrix.Scale(L,4); i=int(rng.integers(3)); o=grid("leaf",PN[f"fl_leaf{i}_0_p"].astype(float),pm,PN[f"fl_leaf{i}_0_c"],flip=True); o.matrix_world=M
    if parent:o.parent=parent
for a in [(-.44,.20,3.6,.26),(-.62,.36,2.4,.24),(-.18,.36,1.2,.24),(-.62,-.12,4.1,.22),(.10,.62,.5,.24),(-.28,-.05,5.2,.18),(.34,.50,.1,.2)]: leaf(*a)
bloom("pe",-.42,.22,.30,0,(-.12,-.45)); bloom("ra",-.02,.46,.22,1,(.1,-.35)); bloom("an",-.66,-.16,.20,2,(-.3,-.6)); bloom("co",-.24,-.08,.15,.4,(.1,-.6),z=H+.03); bloom("co",.27,.60,.15,1.4,(.3,-.3),z=H+.03); bloom("bu",.24,.36,.12,0,(.3,-.4)); bloom("ra",-.80,.18,.16,.3,(-.5,-.3))
fx,fy=(.66*dirv(rad(40)))[:2]; leaf(fx-.08,fy+.05,2.5,.20,parent=root); leaf(fx+.06,fy+.08,.9,.17,parent=root); bloom("ra",fx,fy,.155,2,(.05,-.35),parent=root); bloom("co",fx+.13,fy-.10,.085,1,(.2,-.5),parent=root)
# ================= stand, crumbs, table
def lathe(pts,m,c=(0,0),n=220):
    p=spline(np.array(pts),260); a=np.linspace(0,2*np.pi,n,endpoint=False); v=np.stack([p[:,:1]*np.cos(a)+c[0],p[:,:1]*np.sin(a)+c[1],np.broadcast_to(p[:,1:],(260,n))],-1); return grid("lathe",v,m,wrap=True)
SD=rad(40); PC=.24*dirv(SD); FLOOR=-1.02; china=mat("#f6f3ec",rough=.16,sss=.12,scale=.02,coat=.7)
lathe([(.001,-.002),(.8,-.002),(1.45,-.002),(1.56,.006),(1.62,.022),(1.665,.024),(1.675,.0),(1.67,-.05),(1.60,-.085),(1.2,-.105),(.5,-.12),(.29,-.17),(.19,-.30),(.165,-.50),(.19,-.70),(.32,-.85),(.62,-.94),(.80,-.965),(.83,-.99),(.81,FLOOR+.002)],china,PC[:2])
cm=mat("#f3c98a",rough=.9,sss=.3,scale=.01,bump=.8,bscale=30); cb=[]
for s in range(6):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,28,endpoint=False),np.linspace(.01,np.pi-.01,18)); r=1+.9*ndi.gaussian_filter(np.random.default_rng(s).standard_normal(u.shape),1.3,mode=("nearest","wrap")); o=grid("crumb",np.stack([r*np.sin(v)*np.cos(u),r*np.sin(v)*np.sin(u),.75*r*np.cos(v)],-1),cm,wrap=True); o.location=(0,0,-50); cb.append(o)
crumbs=[]
def crumb(p,sz,f0,par=None):
    c=inst(cb[rng.integers(6)],tuple(p),tuple(rng.random(3)*6),sz)
    if par:c.parent=par
    crumbs.append((c,f0))
for i in range(95):
    a=rng.choice([C1,C2],p=[.55,.45])+rng.normal(0,.05); r=rng.uniform(.1,1.36); 
    if rng.random()<.5: a=rng.uniform(C2+.03,C1-.03)
    sz=.006+.017*rng.random()**3
    crumb(dirv(a)*r+[0,0,sz*.55],sz,(4 if a>rad(40) else 9)+(r>1.05))
for i in range(26):
    c=(C1,C2)[i%2]; r=rng.uniform(.25,.98); s_=rng.choice([-1,1]); sz=.004+.007*rng.random()**2; ins=(c==C1)==(s_<0)
    crumb(dirv(c)*r+perp(c)*s_*rng.uniform(.018,.05)+[0,0,H+.016],sz,5 if c==C1 else 10,root if ins else None)
catcher(FLOOR)
# ================= the cake knife: x from tip to handle, z up from the edge
kr=bpy.data.objects.new("knife",None); S.collection.objects.link(kr); BL,BH=1.30,.225
x=np.concatenate([BL*.30*(1-np.cos(np.linspace(0,np.pi/2,70)))**1.2,np.linspace(BL*.30,BL,90)[1:]]); sp=.004+(BH-.004)*np.clip(1-(1-np.clip(x/(BL*.30),0,1))**2.1,0,1)**.62; v=np.linspace(0,1,40)**1.2
half=.0006+.0105*np.clip(v[None]*sp[:,None]/(BH*.55),0,1); st=steel(.09,.03,(3,3,30)); pr_=[]
smn,sml=st.node_tree.nodes,st.node_tree.links                                  # cream and jam the blade carries away
tc=smn.new("ShaderNodeTexCoord"); mp=smn.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(5,5,26); nn_=smn.new("ShaderNodeTexNoise"); nn_.inputs["Detail"].default_value=7; nn_.inputs["Scale"].default_value=1.4; sml.new(tc.outputs["Object"],mp.inputs[0]); sml.new(mp.outputs[0],nn_.inputs["Vector"])
SM=smn.new("ShaderNodeMapRange"); SM.inputs["From Min"].default_value=.52; SM.inputs["From Max"].default_value=.60; SM.inputs["To Max"].default_value=0; sml.new(nn_.outputs[0],SM.inputs[0])
cb_=smn.new("ShaderNodeBsdfPrincipled"); cb_.inputs["Base Color"].default_value=(*lin("#f6ecd8"),1); cb_.inputs["Roughness"].default_value=.45; bb=smn.new("ShaderNodeBump"); bb.inputs["Distance"].default_value=.01; bb.inputs["Strength"].default_value=.7; sml.new(nn_.outputs[0],bb.inputs["Height"]); sml.new(bb.outputs[0],cb_.inputs["Normal"])
mx=smn.new("ShaderNodeMixShader"); ot=next(q for q in smn if q.type=="OUTPUT_MATERIAL"); sml.new(SM.outputs[0],mx.inputs[0]); sml.new(smn["Principled BSDF"].outputs[0],mx.inputs[1]); sml.new(cb_.outputs[0],mx.inputs[2]); sml.new(mx.outputs[0],ot.inputs["Surface"])
X=np.broadcast_to(x[:,None],half.shape); Zb=v[None]*sp[:,None]
for sg in (1,-1): pr_.append(grid("blade",np.stack([X,sg*half,Zb],-1),st,flip=sg<0))
pr_.append(grid("spine",np.stack([np.stack([x,half[:,-1],sp],-1),np.stack([x,-half[:,-1],sp],-1)],1),st))
def tube(xs,a,bb_,zc,m,pw=2.4,n=72):
    t=np.linspace(0,2*np.pi,n,endpoint=False); g=lambda u:np.sign(u)*np.abs(u)**(2/pw); return grid("tube",np.stack([np.broadcast_to(xs[:,None],(len(xs),n)),a[:,None]*g(np.cos(t)),zc+bb_[:,None]*g(np.sin(t))],-1),m,wrap=True)
u=np.linspace(0,1,24); pr_.append(tube(BL-.03+.10*u,.012+.036*ss(0,.7,u),.105+(-.035)*ss(0,.9,u),.128,steel(.12,.02,(1,1,1))))
u=np.r_[np.linspace(0,.9,70),.9+.1*np.sin(np.linspace(0,np.pi/2,24))[1:]]; cap=np.maximum(1-np.clip((u-.9)/.1,0,1)**2.2,0)**(1/2.2)+.003; HX=BL+.065; HL=.54
pr_.append(tube(HX+HL*u,(.048+.010*np.sin(np.pi*np.clip(u/.7,0,1))+.010*ss(.6,.95,u))*cap,(.070+.006*np.sin(np.pi*np.clip(u/.6,0,1))+.014*ss(.6,.95,u))*cap,.132,wood(5.,"#4d2410","#a5642e")))
brass=steel(.16,.02,(1,1,1),(.86,.70,.42))
for q in (.16,.45,.74):
    for sg in (-1,1):
        t=np.linspace(0,2*np.pi,32,endpoint=False); r=np.linspace(0,1,8); R=.0165*np.sin(r*np.pi/2)[:,None]; a=.048+.010*math.sin(math.pi*min(q/.7,1))+.010*ss(.6,.95,q)
        pr_.append(grid("rivet",np.stack([HX+HL*q+R*np.cos(t),np.broadcast_to(sg*(a-.002+.005*np.cos(r*np.pi/2))[:,None],(8,32)),.132+R*np.sin(t)],-1),brass,wrap=True))
for o in pr_: o.parent=kr
# ================= light and lens
studio((1,.95,.89),.42,Vector((-.45,-.1,.88)).normalized(),[(0,.35),(.14,.75),(.22,1.1),(.30,.55),(.36,.16),(.50,.30),(.62,.9),(.74,1.6),(.86,.5),(1,.8)],1.)
area((-4.3,-1.0,3.7),(0,0,.3),(1.8,1.8),168,(1,.955,.89)); area((3.4,2.6,2.6),(0,0,.6),(1.2,2.4),38,(1,.90,.80)); area((2.0,-5.0,1.6),(.4,0,.4),(2.6,2.2),15,(1,.97,.93))
cd=bpy.data.cameras.new("c"); cd.lens=100; cd.sensor_width=36; co=bpy.data.objects.new("c",cd); S.collection.objects.link(co); S.camera=co
el=rad(28); tg=Vector((.235,-.05,.24)); D=3.72*100/36; co.location=tg+Vector((0,-math.cos(el),math.sin(el)))*D; co.rotation_euler=(co.location-tg).to_track_quat("Z","Y").to_euler()
engine(SZ,SZ,SPP,thr=.05); S.cycles.max_bounces=5
# ================= frames
ez=lambda t:t*t*(3-2*t)
def slicepose(f):
    e=ez(max(0,f-10)/7); e=.55*e+.45*(max(0,f-10)/7)**2*(3-2*(max(0,f-10)/7)) if f<17 else 1.; d=.80*e; turn=rad(20)*ss(.35,1,e); c=.6*dirv(SD); ca,sa=math.cos(turn),math.sin(turn)
    return d,turn,(c+d*dirv(SD)-np.array([ca*c[0]-sa*c[1],sa*c[0]+ca*c[1],0]))
last=None
for f in FR:
    ff=min(f,11)
    if last is None or ff!=last:
        a,b_=deform(PA,1,-1,ff),deform(PB,-1,1,ff); drop(oA); drop(oB); oA=oB=None
        if ff<11: oA=whole(a,b_,ff)
        else: oA,oB=grid('A',a,cream,cA),grid('B',b_,cream,cB); oB.parent=root
        fA1.update(a[:,0],ff); fA2.update(a[:,-1],ff); fB2.update(b_[:,0],ff); fB1.update(b_[:,-1],ff); last=ff
        if ff>10: fB1.o.parent=fB2.o.parent=root
        if f==FR[0]: print("collide check",flush=True)
    d,turn,loc=slicepose(f); root.location=loc; root.rotation_euler=(0,0,turn)
    q=PB[::6,::6].reshape(-1,3); w=np.c_[math.cos(turn)*q[:,0]-math.sin(turn)*q[:,1]+loc[0],math.sin(turn)*q[:,0]+math.cos(turn)*q[:,1]+loc[1]]; r=np.hypot(*w.T); az=np.arctan2(w[:,0],-w[:,1])
    print("f",f,"slide %.2f"%d,"overlap verts",int(((r<.97)&(r>.03)&((az<C2-.02)|(az>C1+.02))).sum()),"reach %.2f"%np.hypot(w[:,0]-PC[0],w[:,1]-PC[1]).max(),flush=True)
    for c,f0 in crumbs: c.hide_render=f<f0
    p=POSE.get(f); hide=p is None
    for o in pr_: o.hide_render=hide
    if p:
        c=rad(p[0]); from mathutils import Matrix
        M=Matrix((Vector(dirv(c)),Vector(perp(c)),Vector((0,0,1)))).transposed().to_4x4()@Matrix.Rotation(-rad(p[2]),4,"Y"); M.translation=Vector(dirv(c)*p[3]+np.array([0,0,p[1]])); kr.matrix_world=M
        SM.inputs["To Max"].default_value=.92*min(1,max(0,f-1)/3)
    render(f"{PRE}{f:02d}")
TURN.release()
