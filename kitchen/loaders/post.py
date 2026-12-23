"""png -> webp: clean faint shadow haze, feather the outer rim of the frame, keep under a byte budget"""
import sys,os,io,numpy as np;from PIL import Image
src,dst,kb,fe=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4])
a=np.asarray(Image.open(src).convert("RGBA")).astype(float);h,w=a.shape[:2];al=a[...,3]/255
solid=np.clip((al-.80)/.15,0,1);s=np.clip((al-.012)/(1-.012),0,1);al=np.where(al>.95,al,s)
if fe:
    y,x=np.mgrid[:h,:w];d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))/fe;t=np.clip(d,0,1);t=t*t*(3-2*t);hard=np.clip(d*6,0,1) if len(sys.argv)>5 else 1
    al=al*(t*(1-solid)+hard*solid)
a[...,3]=al*255;a[al<.004]=0;im=Image.fromarray((a+.5).clip(0,255).astype(np.uint8));os.makedirs(os.path.dirname(dst),exist_ok=True)
for q in (90,86,82,78,74,70,66,62,58,54,50):
    b=io.BytesIO();im.save(b,"WEBP",quality=q,method=6,alpha_quality=80)
    if b.tell()<kb*1000:break
open(dst,"wb").write(b.getvalue());print(dst,im.size,q,b.tell())
