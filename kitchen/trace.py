# python3 trace.py font.ttf out.js NAME [weight]
# Letters as nozzle paths: thin each glyph to its middle line, order the branches into strokes, keep the half width.
import json, math, sys, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import medial_axis, skeletonize
from scipy import ndimage as nd
SRC,OUTF,NAME=sys.argv[1:4]; WT=int(sys.argv[4]) if len(sys.argv)>4 else 0
f=TTFont(SRC); gs=f.getGlyphSet(); cm=f.getBestCmap(); U=f['head'].unitsPerEm; S=220/U*1.0
CH="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&!?.,'-"+("’:;/()<>@+×−–#%\"_=*" if WT else '’')
PF=ImageFont.truetype(SRC,220)
if WT: PF.set_variation_by_axes([WT])
N8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def strokes(c):
    l=Image.new('L',(620,620)); ImageDraw.Draw(l).text((160,400),c,font=PF,fill=255,anchor='ls'); im=np.array(l)>110; H=W=620; x0=-160/S; y1=400/S
    if not im.any(): return []
    im=nd.binary_closing(im,iterations=2)|im; D=nd.distance_transform_edt(im); sk=skeletonize(im); pts=set(map(tuple,np.argwhere(sk)))
    nb=lambda p:[(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in pts]
    deg={p:len(nb(p)) for p in pts}
    # junction clusters
    J=np.zeros_like(im); 
    for p,d in deg.items():
        if d>2: J[p]=1
    lab,n=nd.label(J,np.ones((3,3))); cen={i:np.argwhere(lab==i).mean(0) for i in range(1,n+1)}
    edges=[];used=set()
    def walk(s,q):
        path=[s,q]
        while True:
            if lab[q]: return path
            used.add(q); o=[r for r in nb(q) if r!=path[-2] and r not in used and not(lab[r] and lab[r]==lab[path[0]] and len(path)<4)]
            if not o: return path
            j=[r for r in o if lab[r]]; q=j[0] if j else o[0]; path.append(q)
    for p in pts:
        if lab[p]:
            for q in nb(p):
                if not lab[q] and q not in used: edges.append(walk(p,q))
    for p in pts:
        if deg[p]==1 and p not in used and not lab[p]:
            used.add(p); q=nb(p)[0]; edges.append(walk(p,q))
    for p in pts:
        if p not in used and not lab[p] and nb(p):
            used.add(p); e=walk(p,nb(p)[0]); edges.append(e+[p])
        elif not nb(p) and p not in used: edges.append([p,p]); used.add(p)
    E=[]
    for e in edges:
        a,b=lab[e[0]],lab[e[-1]]; q=[np.array(cen[a]) if a else np.array(e[0],float)]+[np.array(x,float) for x in e[1:-1]]+[np.array(cen[b]) if b else np.array(e[-1],float)]
        L=sum(np.linalg.norm(q[i+1]-q[i]) for i in range(len(q)-1)); r=D[tuple(np.round(q[len(q)//2]).astype(int))]
        if (a==0)!=(b==0) and L<r*1.15: continue                    # a spur, not a stroke
        E.append([a,b,q])
    # join the straightest pairs at every junction
    def dirn(e,end):
        q=e[2] if end==0 else e[2][::-1]; k=min(len(q)-1,14); v=q[k]-q[0]; return v/(np.linalg.norm(v)+1e-6)
    for j in range(1,n+1):
        while True:
            inc=[(i,end) for i,e in enumerate(E) for end in (0,1) if e[end]==j]; best=None
            for x in range(len(inc)):
                for y in range(x+1,len(inc)):
                    if inc[x][0]==inc[y][0]: continue
                    c=-dirn(E[inc[x][0]],inc[x][1])@dirn(E[inc[y][0]],inc[y][1])
                    if best is None or c>best[0]: best=(c,inc[x],inc[y])
            if best is None or best[0]<.35: break
            _,(i,a),(k,b)=best; A=E[i][2] if a==1 else E[i][2][::-1]; B=E[k][2] if b==0 else E[k][2][::-1]
            sa=E[i][1-a]; sb=E[k][1-b]; new=[sa,sb,A+B[1:]]; E=[e for m,e in enumerate(E) if m not in(i,k)]+[new]
            # mark the joined ends used by giving them their own ids elsewhere
    out=[]
    for a,b,q in E:
        q=np.array(q); r=np.array([D[int(round(min(H-1,p[0]))),int(round(min(W-1,p[1])))] for p in q])
        if len(q)>8:
            m='wrap' if np.allclose(q[0],q[-1]) else 'nearest'; q=np.stack([nd.gaussian_filter1d(q[:,i],3.2,mode=m) for i in(0,1)],1); r=nd.gaussian_filter1d(r,8,mode=m)
        # carry open ends out to the edge of the letter less one radius: already so for a skeleton
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n_=max(2,int(L[-1]/5)+1) if L[-1]>1 else 1; t=np.linspace(0,L[-1],n_) if n_>1 else [0]
        X=np.interp(t,L,q[:,1]) if len(q)>1 and L[-1]>0 else [q[0,1]]; Y=np.interp(t,L,q[:,0]) if len(q)>1 and L[-1]>0 else [q[0,0]]; R=np.interp(t,L,r) if len(q)>1 and L[-1]>0 else [r[0]]
        s=[[round((x/S+x0)/U*1000),round((y1-y/S)/U*1000),round(rr/S/U*1000)] for x,y,rr in zip(X,Y,R)]
        if s[0][0]>s[-1][0]+60 and (s[0][1]<=s[-1][1]+200): s=s[::-1]
        elif abs(s[0][0]-s[-1][0])<=60 and s[0][1]<s[-1][1]: s=s[::-1]
        out.append(s)
    out.sort(key=lambda s:(min(p[0] for p in s) - (200 if len(s)>12 else 0)))
    return out
G={}
for c in CH:
    g=cm[ord(c)]; G[c]={'w':round(f['hmtx'][g][0]/U*1000),'s':strokes(c)}
G[' ']={'w':round(f['hmtx'][cm[32]][0]/U*1000*1.1),'s':[]}
def thin(q,tol):                                    # fewer points where the line is nearly straight
    if len(q)<3: return q
    a,b=np.array(q[0][:2],float),np.array(q[-1][:2],float); d=b-a; n=np.linalg.norm(d); P=np.array([p[:2] for p in q],float)-a
    e=np.abs(P[:,0]*d[1]-P[:,1]*d[0])/n if n>1 else np.linalg.norm(P,axis=1); k=int(e.argmax()); return thin(q[:k+1],tol)[:-1]+thin(q[k:],tol) if e[k]>tol else [q[0],q[-1]]
if WT:
    for g in G.values(): g['s']=[thin(s,5) for s in g['s']]
open(OUTF,'w').write('window.CC=window.CC||{};/* nozzle paths traced from '+f['name'].getDebugName(1)+' (SIL Open Font License) by kitchen/trace.py: [x, y, half width] in thousandths of an em */CC.'+NAME+'='+json.dumps(G,separators=(',',':'),ensure_ascii=False)+';')
import os; print(os.path.getsize(OUTF), sum(len(s) for g in G.values() for s in g['s'])/len(G))
im=Image.new('RGB',(1900,1000),'white'); d=ImageDraw.Draw(im); x,y=20,130; cols=['#c33','#36c','#292','#a3a','#c80']
for t in ["Charmaine’s Cakes","ABCDEFGHIJKLMNOPQRST","UVWXYZ abcdefghijklmnop","qrstuvwxyz 0123456789 &!?","Her cakes Flavours How a cake is made"]:
    x=20
    for c in t:
        for i,s in enumerate(G[c]['s']):
            for X,Y,R in s: r=R*.13; d.ellipse([x+X*.13-r,y-Y*.13-r,x+X*.13+r,y-Y*.13+r],outline='#ddd')
            if len(s)>1: d.line([(x+p[0]*.13,y-p[1]*.13) for p in s],fill=cols[i%5],width=3)
        x+=G[c]['w']*.13
    y+=190
im.save(OUTF+'.png')
