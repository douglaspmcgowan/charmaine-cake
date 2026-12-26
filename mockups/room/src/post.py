import json,os,glob,sys; import numpy as np; from PIL import Image; from scipy import ndimage as ndi
S=os.path.dirname(os.path.abspath(__file__)); R="/home/user/charmaine-cake/mockups/room"; raw=f"{S}/raw"; cfg=json.load(open(f"{S}/boxes.json"))
PARTS="f-gilt f-cookie f-choc f-icing plaque card btn btn-on shelf post strip-wall strip-photo icons knife title tile candy crumbs pipe".split()
op=lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float)
def sv(a,p,q=86): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p,quality=q,method=6)
# room from four overlapping strips
if all(os.path.exists(f"{raw}/room-t{i}.png") for i in range(4)):
    acc=np.zeros((1000,1600,3)); w=np.zeros((1000,1600,1))
    for i in range(4):
        t=op(f"{raw}/room-t{i}.png"); x0=int(round(max(0,i/4-.012)*1600)); x0=min(x0,1600-t.shape[1]); n=t.shape[1]; k=np.ones(n)
        r=np.linspace(.02,1,36)
        if i: k[:36]=r
        if i<3: k[-36:]=r[::-1]
        acc[:,x0:x0+n]+=t*k[None,:,None]; w[:,x0:x0+n]+=k[None,:,None]
    room=acc/w; sv(room,f"{R}/img/room.webp",88); np.save(f"{S}/room.npy",room)
    for m,c in cfg.items():
        p=f"{raw}/room-{m}.png"
        if not os.path.exists(p): continue
        t=op(p); rb=c["rbox"]; x0,y0=int(round(rb[0]*1600)),int(round(rb[1]*1000)); h,w_=t.shape[:2]; full=np.zeros((1000,1600,4)); base=room[y0:y0+h,x0:x0+w_]; t=t[:base.shape[0],:base.shape[1]]
        d=np.abs(ndi.gaussian_filter(t-base,(2,2,0))).max(-1); a=ndi.binary_opening(d>9,iterations=2); lab,n=ndi.label(ndi.binary_dilation(a,iterations=8)); 
        if n: s=ndi.sum(a,lab,range(1,n+1)); a=np.isin(lab,1+np.where(s>s.max()*.06)[0])
        a=ndi.gaussian_filter(ndi.binary_closing(a,iterations=6).astype(float),2.5); full[y0:y0+a.shape[0],x0:x0+a.shape[1]]=np.dstack([t,a*255]); Image.fromarray(np.clip(full,0,255).astype(np.uint8),"RGBA").save(f"{R}/img/room-{m}.webp",quality=84,method=6)
if 1:
  pass
for p in glob.glob(f"{raw}/*-0.png")+glob.glob(f"{raw}/*-c*.png")+glob.glob(f"{raw}/*-t*.png"):
    n=os.path.basename(p)[:-4]
    if n.split("-")[0] not in cfg: continue
    q=f"{R}/img/{n}.webp"
    if os.path.exists(q) and os.path.getmtime(q)>os.path.getmtime(p): continue
    m,k=n.split("-",1); t=op(p)
    if k!="0":                                   # ease the patch edges into the still picture behind
        b=op(f"{raw}/{m}-0.png"); x0,y0=int(round(cfg[m]["box"][0]*b.shape[1])),int(round(cfg[m]["box"][1]*b.shape[0])); h,w=t.shape[:2]; b=b[y0:y0+h,x0:x0+w]
        if b.shape!=t.shape: print("size",n,b.shape,t.shape); b=t
        X=np.minimum(np.arange(w),np.arange(w)[::-1]); Y=np.minimum(np.arange(h),np.arange(h)[::-1]); r=np.clip(np.minimum(X[None],Y[:,None])/30,0,1)[...,None]; t=b*(1-r)+t*r
    sv(t,q,84)
for p in [p for p in glob.glob(f"{raw}/*.png") if os.path.basename(p)[:-4] in PARTS]:
    n=os.path.basename(p)[:-4]; im=Image.open(p); im=im.convert("RGB") if n in("tile","strip-wall","strip-photo") else im.convert("RGBA"); im.save(f"{R}/parts/{n}.webp",quality=88,method=6)
mp=json.load(open(f"{R}/src/map.json")) if os.path.exists(f"{R}/src/map.json") else json.load(open(f"{S}/map.json"))
M={}
for m,c in cfg.items():
    have=lambda k: os.path.exists(f"{R}/img/{m}-{k}.webp"); n=0
    while have(f"c{n+1}"): n+=1
    t=0
    while have(f"t{t+1}") and have(f"t-{t+1}"): t+=1
    M[m]=dict(box=c["box"],obj=c["obj"],cuts=n,turns=t,knife=c["knife"])
open(f"{R}/data.js","w").write("// written by src/post.py from the renders\nexport const MAP="+json.dumps(mp)+";\nexport const MODELS="+json.dumps(M)+";\n"); print({k:(v["cuts"],v["turns"]) for k,v in M.items()})
