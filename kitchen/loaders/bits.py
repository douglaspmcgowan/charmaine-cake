"""piping nozzle and shell strip, seen straight on. 1 unit = 100 px"""
from common import *
SPP=int(sys.argv[1]); what=sys.argv[2].split(",")
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fresh(w,h):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=max(w,h)/100; o=bpy.data.objects.new("c",c); s.collection.objects.link(o); o.location=(0,0,30); s.camera=o; engine(w,h,SPP)
def pipe(P,r,lobes,depth,seed,m,twist=0):
    N=len(P); g=np.random.default_rng(seed); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; A=np.zeros_like(P); a=np.array([0,0,1.])-T[0]*T[0][2]; A[0]=a/np.linalg.norm(a)
    for i in range(1,N): a=A[i-1]-T[i]*(A[i-1]@T[i]); A[i]=a/(np.linalg.norm(a)+1e-9)
    B=np.cross(T,A); seg=lobes*16; ph=np.linspace(0,2*np.pi,seg,endpoint=False)[None]; q=lobes*(ph-np.linspace(0,twist,N)[:,None])/2; gf=lambda s:ndi.gaussian_filter(g.standard_normal((N,seg)),s,mode=("nearest","wrap"))
    soft=gf((9,9)); soft/=soft.std(); tear=np.abs(np.cos(q))**10*np.clip(gf((1.3,1))*4,-1,.5); K=r[:,None]*(1-depth*np.sqrt(np.sin(q)**2+.012)*(.92+.64*gf((7,1)))+.022*soft+.022*tear)
    return grid("pipe",P[:,None]+K[...,None]*(np.cos(ph)[...,None]*A[:,None]+np.sin(ph)[...,None]*B[:,None]),m,wrap=True)
if "shells" in what:
    fresh(1200,120); m=butter("#fbf4e6",.14,.02,sss=.5,size=.5); catcher(0)
    for i in range(16):
        g=np.random.default_rng(50+i); t=np.linspace(0,1,130); f=g.normal(1,.035,4); prof=np.sin(np.pi*t**(.50*f[0]))**.62*(1-.64*t)**1.05; z=.30+.30*np.sin(np.pi*np.clip(t*1.1,0,1)**.62)*f[1]-.22*t
        P=np.c_[.56-1.24*t,.03*np.sin(3*t)*g.normal(),z]*.93; o=pipe(P,(.48*prof+.004)*.93,8,.46,i,m,twist=g.normal()*.2)
        for k in (-1,0,1):
            c=o if k==0 else o.copy(); c.location=(-6+.375+.75*i+12*k,.07,0)
            if k: bpy.context.scene.collection.objects.link(c)
    studio((1,.965,.91),.34,(0,0,1),[(0,.6),(1,.9)]); 
    sd=bpy.data.lights.new("sun","SUN"); sd.energy=2.25; sd.angle=rad_=math.radians(16); sd.color=(1,.955,.89); so=bpy.data.objects.new("sun",sd); bpy.context.scene.collection.objects.link(so); so.rotation_euler=Vector((-.75,.72,.62)).to_track_quat("Z","Y").to_euler(); render("shells")
if "nozzle" in what:
    fresh(360,500); ZC=1.45; th=np.linspace(0,2*np.pi,420,endpoint=False)[None]; TIP=-2.32
    # steel: a cone whose end is cut into teeth and pinched into a star
    v=np.linspace(0,1,120)[:,None]; star=(1-ss(0,.50,v)); r=.155+(.43-.155)*v**1.05; R=r*(1-star*.40*np.abs(np.sin(3*th))**1.3); y=TIP+1.35*v+(1-ss(0,.16,v))*.115*np.abs(np.sin(3*th))**1.6
    st=steel(.11,.02,(1,1,1)); grid("noz",np.stack([R*np.cos(th),np.broadcast_to(y,R.shape),ZC+R*np.sin(th)],-1),st,wrap=True)
    grid("nozin",np.stack([(R-.012)*np.cos(th),np.broadcast_to(y,R.shape),ZC+(R-.012)*np.sin(th)],-1),mat("#2a2622",rough=.5,sss=0),wrap=True)
    # cloth
    v=np.linspace(0,1,420)[:,None]; Y=-1.28+3.66*v; kn=spline([(-1.28,.40),(-1.18,.455),(-.98,.52),(-.4,.80),(.25,1.08),(.72,1.10),(1.12,.80),(1.42,.40),(1.60,.27),(1.76,.33),(2.05,.62),(2.38,.80)],400)
    r=np.interp(Y,kn[:,0],kn[:,1]); neck=np.exp(-((Y-1.58)/.42)**2); up_=ss(1.5,2.2,Y); tw=2.2*ss(.6,2.1,Y); g=np.random.default_rng(6)
    def per(n,sd): q=np.random.default_rng(sd); return lambda a:sum(q2*np.cos(k*a+p) for k,q2,p in zip(q.integers(*n,6),q.uniform(.4,1,6),q.uniform(0,6,6)))/2.2
    f1,f2,f3=per((7,14),1),per((3,6),2),per((14,26),3); a=th+tw
    fold=np.tanh(f1(a)*1.3)*(.10*neck+.13*up_+.012*ss(-.2,.8,Y))+f3(a)*(.035*neck+.03*up_)+f2(a+Y*.3)*(.018+.05*up_)
    low=np.exp(-((Y+1.05)/.28)**2); fold+=low*.020*f3(th*1.0+Y*1.5)+low*.02*np.tanh(2*f1(th-Y*1.2))
    n2=ndi.gaussian_filter(g.standard_normal(fold.shape),(26,20),mode=("nearest","wrap")); fold+=n2/n2.std()*.012; R=r*(1+fold*(.6+.5/np.maximum(r,.4)*.4))
    seam=np.exp(-(((th-1.05+.10*Y+np.pi)%(2*np.pi)-np.pi)*r/.030)**2); R=R+.022*seam*(1-neck)
    ye=Y+.07*up_*f1(a)*ss(2.0,2.38,Y); P=np.stack([R*np.cos(th),np.broadcast_to(ye,R.shape),ZC+R*np.sin(th)],-1)
    cl=mat("#f3ead6",rough=.85,sss=.15,scale=.02,spec=.25,sheen=.3); n,l=cl.node_tree.nodes,cl.node_tree.links; tc=n.new("ShaderNodeTexCoord"); bs=n.new("ShaderNodeBump"); bs.inputs["Strength"].default_value=.35; bs.inputs["Distance"].default_value=.012; w=[]
    for d in ("X","Y"): q=n.new("ShaderNodeTexWave"); q.bands_direction=d; q.inputs["Scale"].default_value=9; q.inputs["Distortion"].default_value=.8; l.new(tc.outputs["Object"],q.inputs["Vector"]); w.append(q)
    ad=n.new("ShaderNodeMath"); ad.operation="ADD"; l.new(w[0].outputs["Fac"],ad.inputs[0]); l.new(w[1].outputs["Fac"],ad.inputs[1]); l.new(ad.outputs[0],bs.inputs["Height"]); l.new(bs.outputs[0],n["Principled BSDF"].inputs["Normal"])
    o=grid("bag",P,cl,wrap=True); md=o.modifiers.new("t","SOLIDIFY"); md.thickness=.03; md.offset=-1
    # hem ring where the cloth grips the steel
    t=np.linspace(0,2*np.pi,24,endpoint=False)[:,None]; q=.425+.028*np.cos(t)+0*th; grid("hem",np.stack([q*np.cos(th),-1.27+.038*np.sin(t)+0*th,ZC+q*np.sin(th)],-1),cl,wrap=True)
    catcher(0)
    studio((1,.965,.91),.42,Vector((.92,.18,.35)).normalized(),[(0,.5),(.10,1.3),(.24,1.5),(.30,.12),(.46,.09),(.55,.30),(.64,.20),(.70,.9),(.80,.8),(.86,.10),(1,.3)],1.); area((-6,6.5,11),(0,0,0),(4.5,4.5),1500,(1,.955,.89))
    print("tip px",180,round(250-TIP*100,1)); render("nozzle")
TURN.release()
