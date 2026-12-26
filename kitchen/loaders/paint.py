"""Paint the frosting (height + colour maps) and flower petals once; Blender scenes load the npz."""
from sculpt import *
CH,PER,BUT,COR=('#f8f3e8','#eadfc9'),('#f4764a','#f8b08a'),('#f6cc5e','#f9e2a4'),('#5b7fe0','#a4baf2')
PX=420
# --- side of the cake: 2*pi around, 0.9 tall (row 0 = top)
W,H=int(2*np.pi*PX),int(.90*PX)
q=np.random.default_rng(5)
cv=Canvas(W,H,'#f8f3e8',wrapx=True)
for i in range(90):
    x=q.uniform(0,W);y=(i*37%90+.5)/90*H;l=q.uniform(220,480);s=q.choice([-1,1])
    cv.stroke(curve((x-s*l/2,y+q.uniform(-14,14)),(x,y+q.uniform(-16,16)),(x+s*l/2,y+q.uniform(-14,14))),q.uniform(60,110),*CH,load=q.uniform(9,16),seed=i,streak=.12,rag=.45)
# loose colour, swept upwards; concentrated low, breaking into the chalk
for i in range(26):
    x=(i+q.uniform(0,.8))/26*W;y=H*q.uniform(.50,.95);l=q.uniform(140,300);c=[COR,PER,BUT,COR,BUT][i%5]
    cv.stroke(curve((x-l/2,y+l*.12),(x,y-4),(x+l/2,y-l*.16)),q.uniform(38,66),c[0],c[1] if i%2 else CH[0],load=q.uniform(13,20),seed=100+i,streak=.18,rag=.65,pickup=.4)
for i in range(26):
    x=q.uniform(0,W);y=q.uniform(.05,.95)*H;l=q.uniform(130,300)
    cv.stroke(curve((x-l/2,y+l*.08),(x,y-6),(x+l/2,y-l*.1)),q.uniform(40,72),*CH,load=q.uniform(11,18),seed=200+i,streak=.1,rag=.6)
side=(cv.H/PX,cv.C)
# --- top disc
T=int(2.2*PX);ct=Canvas(T,T,'#f8f3e8');c0=T/2
for k,(n,rr) in enumerate([(11,.6),(13,.98),(12,.80),(9,.55),(6,.32),(3,.12)]):
    for i in range(n):
        a=2*np.pi*(i+q.random()*.6)/n+k;sp=q.uniform(.45,.8)*min(1.5,.75/rr);t=np.linspace(-.5,.5,6)*sp+a;R=rr*PX*(1+.10*np.linspace(-1,1,6)*q.choice([-1,1]))
        cc=CH if (i+k)%4 else [COR,PER,BUT][(i//4+k)%3]
        cv2=None
        ct.stroke(curve(*np.stack([c0+R*np.cos(t),c0+R*np.sin(t)],-1)),q.uniform(75,120)*(1 if cc is CH else .62),cc[0],cc[1],load=q.uniform(10,17),seed=300+k*20+i,streak=.12 if cc is CH else .2,rag=.5)
top=(ct.H/PX,ct.C)
# --- palette-knife ridge along the blade edge, x along the edge, y=0 row is the edge line
rw,rh=1500,420;cr=Canvas(rw,rh,'#f8f3e8',covered=False)
cr.stroke(curve((60,150),(700,140),(1440,150)),130,*CH,load=34,seed=1,streak=.05,rag=.2,lip=.6)
for i in range(30):
    x=90+(i+q.uniform(-.3,.3))/30*1330;l=q.uniform(95,190)*(.65+.5*np.sin(np.pi*x/rw))
    cr.stroke(curve((x-q.uniform(10,50),95),(x,95+l*.5),(x+q.uniform(0,45),105+l)),q.uniform(70,130),*CH,load=q.uniform(20,36),seed=20+i,streak=.05,rag=.35,lip=1.2,pickup=0)
cr.stroke(curve((70,120),(600,128),(1000,116),(1430,124)),q.uniform(60,64),*CH,load=26,seed=77,streak=.05,rag=.2,pickup=0)
# --- flowers, in units of the cake radius
class Col:
    def __init__(s): s.p=[]
    def add(s,P,C,mat=None,mask=None): s.p.append((np.asarray(P,np.float32),np.broadcast_to(np.asarray(C,np.float32),P.shape)))
per=[('#f4764a','#f7a23f'),('#f1703f','#d8421c'),('#f6946a','#ee5a2c')];but=[('#f6cc5e','#f0a23e'),('#f9de8d','#f3b945'),('#fbe9b4','#f6cc5e')]
cor=[('#5b7fe0','#2c469f'),('#6f90e8','#3f5cc0'),('#8aa4f0','#5b7fe0')];cha=[('#f8f3e8','#f3d98f'),('#fbf6ec','#cbd6f3'),('#f8f3e8','#f3c7b0'),('#2b2140','#f3b945')]
F=dict(pe=('peony',per),ra=('ranunculus',but),co=('cornflower',cor),an=('anemone',cha),bu=('bud',per),bb=('bud',but),pk=('peony',but))
out=dict(side_h=side[0],side_c=side[1],top_h=top[0],top_c=top[1],ridge_h=cr.H,ridge_a=cr.A)
S=300.
for i,(n,(kind,pal)) in enumerate(F.items()):
    w=Col();flower(w,(0,0,0),(0,0,1),.2*S,kind,40+i,pal)
    for j,(P,C) in enumerate(w.p): out[f'fl_{n}_{j}_p']=P/S/.2;out[f'fl_{n}_{j}_c']=C
for j in range(3):
    P,C=petal(60,24,'#7d8f3c','#4d6632',seed=j,cup=.25,curl=.35,trough=.5,point=1,thick=.06,blend='streak');out[f'fl_leaf{j}_0_p']=(P/60).astype(np.float32);out[f'fl_leaf{j}_0_c']=C.astype(np.float32)
np.savez('paint.npz',**out)
def sh(h,c):
    gy,gx=np.gradient(h*1.0);l=np.clip(.75-(gx+gy)*(.9),0,1.3)[...,None];return srgb(c*l)
a=sh(cv.H,cv.C);b=sh(ct.H,ct.C);r=sh(cr.H,cr.C)*cr.A[...,None]
M=np.zeros((H+max(T,rh),W,3));M[:H]=a;M[H:H+T,:T]=b;M[H:H+rh,T:T+rw]=r
Image.fromarray((np.clip(M,0,1)*255).astype(np.uint8)).resize((W*2//3,M.shape[0]*2//3)).save('paint.png')
