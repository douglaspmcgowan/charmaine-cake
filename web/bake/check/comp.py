# comp.py OUT FILE...: put baked words back on plain icing, as the browser will, plus the raw panels
import sys, json, numpy as np; from PIL import Image
R=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../assets/words/'; idx=json.load(open(R+'index.json')); byf={d['file']:d for s in idx.values() for t in s.values() for d in t.values()}
ims=[]
for f in sys.argv[2:]:
    raw=f.startswith('raw:'); f=f.removeprefix('raw:'); d=byf[f]; a=np.asarray(Image.open(R+f).convert('RGB'),float)/255
    if raw: ims.append((a*255).astype(np.uint8)); continue
    w,h=d['px']; c,k=a[:h],a[h:2*h,:,:1]; s=np.asarray(Image.fromarray((a[2*h:,:w//2,1]*255).astype(np.uint8)).resize((w,h),2),float)/255*1.25; s=s[...,None]**np.array([d['tint'][0],1,d['tint'][1]])
    g=np.array([246,196,69] if 'brown' in f or f.endswith('see-the-cakes.webp') else [240,160,176])/255; o=g*s*(1-k)+c*k; ims.append((np.clip(o,0,1)*255).astype(np.uint8))
w=max(i.shape[1] for i in ims); Image.fromarray(np.vstack([np.pad(i,((0,4),(0,w-i.shape[1]),(0,0)),constant_values=255) for i in ims])).save(sys.argv[1])
